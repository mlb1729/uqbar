"""Tests for ripple: generalized ripple-carry addition, x +_f y.

The checks are those of requests/2026-12-13-plus-f.md and
explorations/woven-numbrals/test-plan.md.

The integers in OEIS_DATA are copyright the OEIS Foundation, Inc., and are
used under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).
Each list is the DATA section of that entry as published, read from
oeis.org on 2026-12-13.
"""

import math
import random
import unittest

from ripple import plus_f, scale
from seqtab import DOWNWARDS, UPWARDS, Table

# (name, factor c in f(z) = c * z, OEIS table read by antidiagonals, origin 0)
RULES = (
    ("xor", 0, "A003987"),
    ("ior", 1, "A003986"),
    ("sum", 2, "A003056"),
    ("shift2", 4, "A054240"),
    ("shift3", 8, "A400710"),
)

# Closed forms on the corner n, k from 0 through 5.
CORNER = 6
CLOSED_FORMS = {
    "xor": lambda n, k: n ^ k,
    "ior": lambda n, k: n | k,
    "sum": lambda n, k: n + k,
}

# Copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.
# Lengths: A003987 105, A003986 94, A003056 91, A054240 82, A400710 91.
OEIS_DATA = {
    "A003987": [
        0, 1, 1, 2, 0, 2, 3, 3, 3, 3, 4, 2, 0, 2, 4, 5, 5, 1, 1, 5, 5, 6, 4,
        6, 0, 6, 4, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 6, 4, 6, 0, 6, 4, 6, 8, 9,
        9, 5, 5, 1, 1, 5, 5, 9, 9, 10, 8, 10, 4, 2, 0, 2, 4, 10, 8, 10, 11,
        11, 11, 11, 3, 3, 3, 3, 11, 11, 11, 11, 12, 10, 8, 10, 12, 2, 0, 2,
        12, 10, 8, 10, 12, 13, 13, 9, 9, 13, 13, 1, 1, 13, 13, 9, 9, 13, 13,
    ],
    "A003986": [
        0, 1, 1, 2, 1, 2, 3, 3, 3, 3, 4, 3, 2, 3, 4, 5, 5, 3, 3, 5, 5, 6, 5,
        6, 3, 6, 5, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 7, 6, 7, 4, 7, 6, 7, 8, 9,
        9, 7, 7, 5, 5, 7, 7, 9, 9, 10, 9, 10, 7, 6, 5, 6, 7, 10, 9, 10, 11,
        11, 11, 11, 7, 7, 7, 7, 11, 11, 11, 11, 12, 11, 10, 11, 12, 7, 6, 7,
        12, 11, 10, 11, 12, 13, 13, 11,
    ],
    "A003056": [
        0, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6,
        6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9,
        9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10,
        11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12,
        12, 12, 12, 12, 12, 12, 12, 12,
    ],
    "A054240": [
        0, 1, 1, 2, 4, 2, 3, 3, 3, 3, 4, 6, 8, 6, 4, 5, 5, 9, 9, 5, 5, 6, 16,
        6, 12, 6, 16, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 18, 12, 18, 16, 18, 12,
        18, 8, 9, 9, 13, 13, 17, 17, 13, 13, 9, 9, 10, 12, 10, 24, 18, 20, 18,
        24, 10, 12, 10, 11, 11, 11, 11, 19, 19, 19, 19, 11, 11, 11, 11, 12,
        14, 32, 14,
    ],
    "A400710": [
        0, 1, 1, 2, 8, 2, 3, 3, 3, 3, 4, 10, 16, 10, 4, 5, 5, 17, 17, 5, 5, 6,
        12, 6, 24, 6, 12, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 14, 20, 14, 32, 14,
        20, 14, 8, 9, 9, 21, 21, 33, 33, 21, 21, 9, 9, 10, 64, 10, 28, 34, 40,
        34, 28, 10, 64, 10, 11, 11, 11, 11, 35, 35, 35, 35, 11, 11, 11, 11,
        12, 66, 24, 66, 12, 42, 48, 42, 12, 66, 24, 66, 12,
    ],
}


def addition_table(c):
    """The table T(n, k) = n +_f k with f(z) = c * z, origin 0."""
    f = scale(c)
    return Table(lambda n, k: plus_f(n, k, f))


def antidiagonals(function, count, direction):
    """The first count terms of function(n, k) by antidiagonals, origin 0,
    read directly, without seqtab: upwards has the row descending."""
    terms = []
    d = 0
    while len(terms) < count:
        rows = range(d, -1, -1) if direction == UPWARDS else range(d + 1)
        for n in rows:
            terms.append(function(n, d - n))
        d += 1
    return terms[:count]


class OeisTablesTest(unittest.TestCase):
    def test_prefix_lengths(self):
        self.assertEqual(
            {a: len(data) for a, data in OEIS_DATA.items()},
            {"A003987": 105, "A003986": 94, "A003056": 91, "A054240": 82, "A400710": 91},
        )

    def test_upwards_matches_oeis(self):
        for name, c, a in RULES:
            with self.subTest(rule=name, oeis=a):
                data = OEIS_DATA[a]
                got = addition_table(c).flatten(UPWARDS).first(len(data))
                self.assertEqual(got, data)

    def test_downwards_matches_oeis(self):
        for name, c, a in RULES:
            with self.subTest(rule=name, oeis=a):
                data = OEIS_DATA[a]
                got = addition_table(c).flatten(DOWNWARDS).first(len(data))
                self.assertEqual(got, data)

    def test_upwards_and_downwards_agree(self):
        for name, c, a in RULES:
            with self.subTest(rule=name, oeis=a):
                count = len(OEIS_DATA[a])
                t = addition_table(c)
                self.assertEqual(
                    t.flatten(UPWARDS).first(count), t.flatten(DOWNWARDS).first(count)
                )

    def test_direct_reading_matches_oeis(self):
        # The same comparison without seqtab's flattening.
        for name, c, a in RULES:
            f = scale(c)
            data = OEIS_DATA[a]
            for direction in (UPWARDS, DOWNWARDS):
                with self.subTest(rule=name, oeis=a, direction=direction):
                    got = antidiagonals(
                        lambda n, k: plus_f(n, k, f), len(data), direction
                    )
                    self.assertEqual(got, data)

    def test_corner_matches_closed_forms(self):
        for name, c, _ in RULES:
            if name not in CLOSED_FORMS:
                continue
            closed = CLOSED_FORMS[name]
            t = addition_table(c)
            for n in range(CORNER):
                for k in range(CORNER):
                    with self.subTest(rule=name, n=n, k=k):
                        self.assertEqual(t(n, k), closed(n, k))


class PlusFTest(unittest.TestCase):
    def test_request_example(self):
        self.assertEqual(plus_f(3, 1, lambda z: 4 * z), 6)
        self.assertEqual(plus_f(3, 1, scale(4)), 6)

    def test_zero_operand(self):
        def never(z):
            raise AssertionError("f called")

        self.assertEqual(plus_f(0, 0, never), 0)
        self.assertEqual(plus_f(7, 0, never), 7)
        self.assertEqual(plus_f(0, 7, never), 7)

    def test_f_receives_the_and(self):
        seen = []

        def f(z):
            seen.append(z)
            return 0

        self.assertEqual(plus_f(0b1100, 0b1010, f), 0b0110)
        self.assertEqual(seen, [0b1000])

    def test_closed_forms_on_large_operands(self):
        rng = random.Random(1729)
        for bits in (64, 1000, 20000):
            x, y = rng.getrandbits(bits), rng.getrandbits(bits)
            with self.subTest(bits=bits):
                self.assertEqual(plus_f(x, y, scale(0)), x ^ y)
                self.assertEqual(plus_f(x, y, scale(1)), x | y)
                self.assertEqual(plus_f(x, y, scale(2)), x + y)

    def test_long_carry_chain_within_default_limit(self):
        # Ordinary addition of 2^n - 1 and 1 takes n ripple cycles.
        n = 20000
        self.assertEqual(plus_f(2**n - 1, 1, scale(2)), 2**n)

    def test_negative_operands_rejected(self):
        for x, y in ((-1, 1), (1, -1), (-2, -3)):
            with self.subTest(x=x, y=y):
                with self.assertRaises(ValueError):
                    plus_f(x, y, scale(2))
        with self.assertRaises(ValueError):
            scale(-1)

    def test_non_integers_rejected(self):
        for bad in (1.0, "1", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plus_f(bad, 1, scale(2))
                with self.assertRaises(TypeError):
                    plus_f(1, bad, scale(2))
                with self.assertRaises(TypeError):
                    scale(bad)

    def test_bad_carry_rejected(self):
        with self.assertRaises(ValueError):
            plus_f(1, 1, lambda z: -z)
        with self.assertRaises(TypeError):
            plus_f(1, 1, lambda z: z / 2)

    def test_unsettled_rule_stops(self):
        # f(z) = 1 cycles for ever between (3, 1) and (2, 1).
        with self.assertRaises(RuntimeError):
            plus_f(2, 1, lambda z: 1)
        with self.assertRaises(RuntimeError):
            plus_f(2, 1, lambda z: 1, limit=5)

    def test_limit(self):
        # 15 + 1 needs exactly 4 ripple cycles.
        self.assertEqual(plus_f(15, 1, scale(2), limit=4), 16)
        with self.assertRaises(RuntimeError):
            plus_f(15, 1, scale(2), limit=3)
        self.assertEqual(plus_f(15, 1, scale(2), limit=math.inf), 16)

    def test_scale(self):
        f = scale(4)
        self.assertEqual(f(3), 12)
        self.assertEqual(f.__name__, "scale_4")


if __name__ == "__main__":
    unittest.main()
