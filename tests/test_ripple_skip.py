"""Tests for ripple's skip-chain carry rule: phi, skip_chain and woven.

The checks are those of requests/2026-12-13-skip-chains.md and
explorations/woven-numbrals/test-plan-skip.md. The five scalings
f(z) = c * z are tested in test_ripple.py and are not repeated here.

The integers in A100710 below are copyright the OEIS Foundation, Inc., and
are used under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).
The list is the DATA section of that entry as published, read from oeis.org
on 2026-12-13.
"""

import unittest

from ripple import phi, plus_f, skip_chain
from seqtab import Table

# DATA section of OEIS A100710, offset 1, so A100710[i] is a(i + 1) = phi(i).
# 71 terms. Copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.
A100710 = [
    2, 5, 4, 11, 6, 9, 8, 23, 10, 13, 12, 19, 14, 17, 16, 47, 18, 21, 20,
    27, 22, 25, 24, 39, 26, 29, 28, 35, 30, 33, 32, 95, 34, 37, 36, 43, 38,
    41, 40, 55, 42, 45, 44, 51, 46, 49, 48, 79, 50, 53, 52, 59, 54, 57, 56,
    71, 58, 61, 60, 67, 62, 65, 64, 191, 66, 69, 68, 75, 70, 73, 72,
]

# woven(n, k) = n +_f k with f = skip_chain, for n, k from 0 through 7,
# as given in explorations/woven-numbrals/background.md.
CORNER = [
    [0, 1, 2, 3, 4, 5, 6, 7],
    [1, 4, 3, 6, 5, 16, 7, 18],
    [2, 3, 32, 33, 6, 7, 36, 37],
    [3, 6, 33, 36, 7, 18, 37, 48],
    [4, 5, 6, 7, 16, 17, 18, 19],
    [5, 16, 7, 18, 17, 20, 19, 22],
    [6, 7, 36, 37, 18, 19, 48, 49],
    [7, 18, 37, 48, 19, 22, 49, 52],
]

# The symmetry check runs on a square at least as large as the corner.
SYMMETRY = 32


def woven(n, k):
    return plus_f(n, k, skip_chain)


def trailing_ones(n):
    count = 0
    while n & 1:
        n >>= 1
        count += 1
    return count


class TestChains(unittest.TestCase):
    def test_chains_from_each_anchor(self):
        # Item 1: eight steps of phi from anchor 2^(j-1)-1 land on
        # anchor + t * 2^j. j through 10, more than the plan's 6.
        for j in range(1, 11):
            anchor = 2 ** (j - 1) - 1
            step = 2 ** j
            x = anchor
            for t in range(8):
                self.assertEqual(x, anchor + t * step, (j, t))
                x = phi(x)

    def test_one_wire_per_position_and_anchors_unhit(self):
        limit = 1 << 12
        images = [phi(n) for n in range(limit)]
        self.assertEqual(len(set(images)), limit, "phi collides")
        anchors = {2 ** (j - 1) - 1 for j in range(1, 14)}
        self.assertFalse(anchors & set(images), "phi hits an anchor")
        # Every position below 2^11 that is not an anchor is hit, from
        # a smaller position, since phi(n) > n.
        hit = set(images)
        for p in range(1 << 11):
            self.assertTrue(p in anchors or p in hit, p)
        self.assertTrue(all(phi(n) > n for n in range(limit)))


class TestFormula(unittest.TestCase):
    def test_least_set_bit_formula(self):
        # Item 2: phi(n) = 2*s + (n+1) - 1, s the least set bit of n + 1.
        for n in range(200):
            m = n + 1
            s = m & -m
            self.assertEqual(phi(n), 2 * s + m - 1, n)

    def test_independent_forms(self):
        # The same map written without m AND -m: n lies on the chain whose
        # step is 2^(v+1), v the number of trailing 1s of n; and the
        # recurrence a(2i) = 2a(i)+1, a(2i+1) = 2i+2 of A100710 (offset 1).
        for n in range(4096):
            self.assertEqual(phi(n), n + 2 ** (trailing_ones(n) + 1), n)
        for i in range(1, 2048):
            self.assertEqual(phi(2 * i - 1), 2 * phi(i - 1) + 1, i)
            self.assertEqual(phi(2 * i), 2 * i + 2, i)

    def test_a100710_prefix(self):
        # Item 3: phi(0) .. phi(70) are the 71-term DATA section of A100710.
        self.assertEqual(len(A100710), 71)
        self.assertEqual([phi(n) for n in range(len(A100710))], A100710)

    def test_phi_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            phi(-1)
        for bad in (True, 1.0, "1", None):
            with self.assertRaises(TypeError):
                phi(bad)


class TestScatter(unittest.TestCase):
    def test_scatter_up_to_4095(self):
        # Item 4: the set bits of skip_chain(z) are exactly phi of the set
        # bits of z, built here by a separate walk over the bits.
        self.assertEqual(skip_chain(0), 0)
        for z in range(1 << 12):
            expect = 0
            for n in range(z.bit_length()):
                if z >> n & 1:
                    expect |= 1 << phi(n)
            self.assertEqual(skip_chain(z), expect, z)
            self.assertEqual(bin(skip_chain(z)).count("1"), bin(z).count("1"), z)

    def test_scatter_is_additive_over_disjoint_bits(self):
        z = (1 << 5000) | (1 << 777) | (1 << 3) | 1
        self.assertEqual(
            skip_chain(z),
            (1 << phi(5000)) | (1 << phi(777)) | (1 << phi(3)) | (1 << phi(0)),
        )

    def test_scatter_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            skip_chain(-1)
        for bad in (True, 2.0, "2", None):
            with self.assertRaises(TypeError):
                skip_chain(bad)


class TestWoven(unittest.TestCase):
    def test_corner(self):
        # Item 5: the 8 by 8 corner of background.md, directly and through
        # a seqtab Table as the jam builds it.
        table = Table(lambda n, k: plus_f(n, k, skip_chain), name="woven")
        for n, row in enumerate(CORNER):
            for k, expect in enumerate(row):
                self.assertEqual(woven(n, k), expect, (n, k))
                self.assertEqual(table(n, k), expect, (n, k))

    def test_symmetry(self):
        # Item 5: n +_f k == k +_f n on a square larger than the corner.
        for n in range(SYMMETRY):
            for k in range(n):
                self.assertEqual(woven(n, k), woven(k, n), (n, k))

    def test_edges(self):
        # When an operand is 0 the result is the other one; n +_f n has a
        # zero XOR, so it is the scatter of n.
        for n in range(64):
            self.assertEqual(woven(n, 0), n)
            self.assertEqual(woven(0, n), n)
            self.assertEqual(woven(n, n), skip_chain(n))


if __name__ == "__main__":
    unittest.main()
