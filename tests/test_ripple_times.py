"""Tests for ripple's generalized multiplication, times_f (x *_f y).

The requirement is requests/2026-12-14-times-f.md and the section
"Generalized multiplication" of explorations/woven-numbrals/background.md:
the product is 0 if either operand is 0, and otherwise the left fold, from 0,
in increasing bit index k of the multiplier y, of the summands x * 2^k under
+_f. The algebra of *_f (commuting, associating, distributing) is deferred
there, and nothing here tests it.
"""

import math
import unittest

from ripple import plus_f, scale, skip_chain, times_f

# The sanity square of the request: operands 0 through 64 inclusive.
SQUARE = 64

# Carry rules for the fold check: the first family and the skip chains.
# Under each of these the order of the summands made no difference for x, y
# below 32. Under scale(3) it does (252 of those pairs change if the order is
# reversed), so scale(3) is the rule that pins the left fold down.
RULES = [scale(0), scale(1), scale(2), scale(3), scale(4), scale(8), skip_chain]


def left_fold(x, y, f):
    """The specification, written out: P_0 = 0, P_{k+1} = P_k +_f s_k."""
    if x * y == 0:
        return 0
    product = 0
    for k in range(y.bit_length() + 1):
        summand = x * 2**k if (y >> k) & 1 else 0
        product = plus_f(product, summand, f)
    return product


def carryless(x, y):
    """XOR of the shifted copies of x: the fold when +_f is XOR."""
    out = 0
    for k in range(y.bit_length()):
        if (y >> k) & 1:
            out ^= x << k
    return out


def ored(x, y):
    """OR of the shifted copies of x: the fold when +_f is inclusive OR."""
    out = 0
    for k in range(y.bit_length()):
        if (y >> k) & 1:
            out |= x << k
    return out


def never_called(z):
    raise AssertionError("the carry rule should not be called")


class TestSanity(unittest.TestCase):
    def test_ordinary_addition_gives_ordinary_product(self):
        # The request's sanity check: with scale(2), x *_f y = x * y for
        # every x, y from 0 through 64 inclusive, zeros included.
        f = scale(2)
        for x in range(SQUARE + 1):
            for y in range(SQUARE + 1):
                self.assertEqual(times_f(x, y, f), x * y, (x, y))


class TestSpecification(unittest.TestCase):
    def test_zero_is_absorbing(self):
        # 0 *_f y = x *_f 0 = 0, without consulting the carry rule.
        for n in (0, 1, 2, 7, 64, 2**100 + 1):
            with self.subTest(n=n):
                self.assertEqual(times_f(0, n, never_called), 0)
                self.assertEqual(times_f(n, 0, never_called), 0)

    def test_single_bit_multiplier_is_a_shift(self):
        # One summand: 0 +_f s = s, under any rule.
        for f in RULES:
            for x in (1, 5, 37, 2**70 + 3):
                for k in (0, 1, 6, 65):
                    self.assertEqual(times_f(x, 1 << k, f), x << k)

    def test_left_fold(self):
        # Equal to the written-out fold for x, y below 32 under each rule,
        # including rules for which +_f is not ordinary addition.
        for f in RULES:
            for x in range(32):
                for y in range(32):
                    self.assertEqual(
                        times_f(x, y, f), left_fold(x, y, f),
                        (f.__name__, x, y),
                    )

    def test_left_fold_large(self):
        for f in (scale(4), skip_chain):
            for x, y in ((2**40 + 12345, 0b1011011), (987654321, 2**33 + 77)):
                self.assertEqual(times_f(x, y, f), left_fold(x, y, f))

    def test_closed_forms(self):
        # +_f is XOR under scale(0) and OR under scale(1) (background.md),
        # so the fold is the carry-less product and the OR of the shifts.
        for x in range(SQUARE + 1):
            for y in range(SQUARE + 1):
                self.assertEqual(times_f(x, y, scale(0)), carryless(x, y))
                self.assertEqual(times_f(x, y, scale(1)), ored(x, y))

    def test_examples(self):
        self.assertEqual(times_f(6, 7, scale(2)), 42)
        self.assertEqual(times_f(3, 3, scale(0)), 5)
        self.assertEqual(times_f(3, 3, skip_chain), plus_f(3, 6, skip_chain))
        self.assertEqual(times_f(3, 3, skip_chain), 37)
        self.assertEqual(times_f(2**64 - 1, 2**64 + 1, scale(2)), 2**128 - 1)


class TestArguments(unittest.TestCase):
    def test_negative_operands_rejected(self):
        for x, y in ((-1, 1), (1, -1), (-1, 0), (0, -1)):
            with self.subTest(x=x, y=y):
                with self.assertRaises(ValueError):
                    times_f(x, y, scale(2))

    def test_non_integers_rejected(self):
        for x, y in ((1.0, 1), (1, "1"), (True, 1), (1, False)):
            with self.subTest(x=x, y=y):
                with self.assertRaises(TypeError):
                    times_f(x, y, scale(2))

    def test_unsettled_rule_stops(self):
        # 1 *_f 3 needs 1 +_f 2, and f(z) = 1 never lets that settle.
        with self.assertRaises(RuntimeError):
            times_f(1, 3, lambda z: 1)
        with self.assertRaises(RuntimeError):
            times_f(1, 3, lambda z: 1, limit=5)

    def test_limit_passed_to_each_sum(self):
        # 15 *_f 3 = 15 +_f 30, which needs exactly 3 ripple cycles.
        self.assertEqual(times_f(15, 3, scale(2), limit=3), 45)
        with self.assertRaises(RuntimeError):
            times_f(15, 3, scale(2), limit=2)
        self.assertEqual(times_f(15, 3, scale(2), limit=math.inf), 45)


if __name__ == "__main__":
    unittest.main()
