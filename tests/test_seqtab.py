import itertools
import sys
import unittest

from seqtab import (
    DOWNWARDS,
    UPWARDS,
    CycleError,
    Sequence,
    Table,
    flat_index,
    pair_at,
    sequence,
    table,
)


class SequenceTest(unittest.TestCase):
    def test_origin_zero(self):
        squares = Sequence(lambda n: n * n)
        self.assertEqual(squares.origin, 0)
        self.assertEqual(squares(0), 0)
        self.assertEqual(squares[3], 9)
        self.assertEqual(squares.first(5), [0, 1, 4, 9, 16])
        self.assertEqual(squares[2:5], [4, 9, 16])

    def test_origin_one(self):
        squares = Sequence(lambda n: n * n, origin=1)
        self.assertEqual(squares(1), 1)
        self.assertEqual(squares.first(4), [1, 4, 9, 16])
        self.assertEqual(squares[:4], [1, 4, 9])
        self.assertEqual(list(itertools.islice(squares, 3)), [1, 4, 9])
        with self.assertRaises(IndexError):
            squares(0)

    def test_index_below_origin_is_an_error(self):
        a = Sequence(lambda n: n)
        for bad in (-1, -5):
            with self.assertRaises(IndexError):
                a(bad)
            with self.assertRaises(IndexError):
                a[bad]
        with self.assertRaises(IndexError):
            a[-3:2]

    def test_bad_arguments(self):
        a = Sequence(lambda n: n)
        with self.assertRaises(TypeError):
            a(1.5)
        with self.assertRaises(ValueError):
            a[3:]
        with self.assertRaises(TypeError):
            5 in a
        with self.assertRaises(ValueError):
            Sequence(lambda n: n, origin=2)
        with self.assertRaises(TypeError):
            Sequence(lambda n: n / 2)(1)

    def test_iteration_has_no_end(self):
        a = Sequence(lambda n: 2 * n, origin=1)
        it = iter(a)
        self.assertEqual([next(it) for _ in range(1000)][-1], 2000)

    def test_recurrence(self):
        @sequence
        def fib(n):
            return n if n < 2 else fib(n - 1) + fib(n - 2)

        self.assertEqual(fib.first(10), [0, 1, 1, 2, 3, 5, 8, 13, 21, 34])
        self.assertEqual(fib[50], 12586269025)

    def test_no_term_computed_twice(self):
        calls = []

        @sequence(origin=1)
        def a(n):
            value = 1 if n <= 2 else a(n - 1) + a(n - 2)
            calls.append(n)
            return value

        a(60)
        a(60)
        a[1:61]
        self.assertEqual(sorted(calls), list(range(1, 61)))

    def test_deep_index(self):
        @sequence
        def a(n):
            return 0 if n == 0 else a(n - 1) + 1

        deep = 20 * sys.getrecursionlimit() + 7
        self.assertEqual(a(deep), deep)

    def test_deep_index_through_helper_functions(self):
        # Each reference to the previous term passes through several helpers,
        # so one term costs many Python frames.
        def h1(n):
            return h2(n)

        def h2(n):
            return h3(n)

        def h3(n):
            return h4(n)

        def h4(n):
            return h5(n)

        def h5(n):
            return g(n - 1)

        @sequence
        def g(n):
            return 0 if n == 0 else h1(n) + 1

        deep = 5 * sys.getrecursionlimit()
        self.assertEqual(g(deep), deep)

    def test_deep_index_from_a_deep_caller(self):
        @sequence
        def a(n):
            return 0 if n == 0 else a(n - 1) + 1

        def ask_from_depth(levels):
            if levels:
                return ask_from_depth(levels - 1)
            return a(3 * sys.getrecursionlimit())

        # Leave the term evaluation only a quarter of the recursion limit.
        # (Within some 50 frames of the limit, Python before 3.12 may abort
        # outright on a second overflow; nothing in a library can catch that.)
        frames = 0
        f = sys._getframe()
        while f is not None:
            frames += 1
            f = f.f_back
        levels = sys.getrecursionlimit() - frames - sys.getrecursionlimit() // 4
        self.assertEqual(ask_from_depth(levels), 3 * sys.getrecursionlimit())

    def test_deep_index_in_two_sequences(self):
        # b refers to a, a refers to b, far back.
        @sequence
        def a(n):
            return 1 if n == 0 else b(n - 1) + 1

        @sequence
        def b(n):
            return 1 if n == 0 else a(n - 1) * 1 + 1

        self.assertEqual(a(30000), 30001)

    def test_reference_by_halving(self):
        @sequence(origin=1)
        def binary_length(n):
            return 1 if n == 1 else binary_length(n // 2) + 1

        self.assertEqual(binary_length(2 ** 400), 401)

    def test_cycle_is_reported(self):
        @sequence
        def a(n):
            return a(n + 1) if n < 5 else a(0)

        with self.assertRaises(CycleError):
            a(0)
        # Evaluation recovers after an error.
        self.assertEqual(Sequence(lambda n: n + 1)(4), 5)

    def test_deep_cycle_is_reported(self):
        @sequence
        def a(n):
            return a(n + 1) if n < 1000 else a(0)

        with self.assertRaises(CycleError):
            a(0)

    def test_error_in_function_propagates(self):
        def f(n):
            if n == 3:
                raise ArithmeticError("no")
            return n

        a = Sequence(f)
        with self.assertRaises(ArithmeticError):
            a.first(5)
        self.assertEqual(a(2), 2)


class TableTest(unittest.TestCase):
    def test_origin_zero(self):
        t = Table(lambda n, k: 10 * n + k)
        self.assertEqual(t(0, 0), 0)
        self.assertEqual(t[2, 3], 23)
        self.assertEqual(t[2, 0:3], [20, 21, 22])
        self.assertEqual(t[0:3, 1], [1, 11, 21])
        self.assertEqual(t[0:2, 0:2], [[0, 1], [10, 11]])
        self.assertEqual(t.row(4).first(3), [40, 41, 42])
        self.assertEqual(t.column(4).first(3), [4, 14, 24])

    def test_origin_one(self):
        t = Table(lambda n, k: 10 * n + k, origin=1)
        self.assertEqual(t(1, 1), 11)
        self.assertEqual(t.row(2).first(2), [21, 22])
        for bad in ((0, 1), (1, 0), (-1, 2)):
            with self.assertRaises(IndexError):
                t(*bad)
        with self.assertRaises(TypeError):
            t[1]

    def test_recurrence(self):
        @table(origin=1)
        def delannoy(n, k):
            if n == 1 or k == 1:
                return 1
            return delannoy(n - 1, k) + delannoy(n, k - 1) + delannoy(n - 1, k - 1)

        self.assertEqual(delannoy.row(3).first(4), [1, 5, 13, 25])

    def test_deep_recurrence(self):
        @table
        def paths(n, k):
            if n == 0 or k == 0:
                return 1
            return paths(n - 1, k) + paths(n, k - 1)

        # paths(n, k) is binomial(n + k, n).
        from math import comb

        self.assertEqual(paths(300, 400), comb(700, 300))

    def test_flatten_upwards_origin_one(self):
        t = Table(lambda n, k: 10 * n + k, origin=1)
        flat = t.flatten()
        self.assertEqual(flat.origin, 1)
        self.assertEqual(flat.first(6), [11, 21, 12, 31, 22, 13])

    def test_flatten_downwards_origin_one(self):
        t = Table(lambda n, k: 10 * n + k, origin=1)
        flat = t.flatten(DOWNWARDS)
        self.assertEqual(flat.origin, 1)
        self.assertEqual(flat.first(6), [11, 12, 21, 13, 22, 31])

    def test_flatten_origin_zero(self):
        t = Table(lambda n, k: 10 * n + k)
        self.assertEqual(t.flatten().first(6), [0, 10, 1, 20, 11, 2])
        self.assertEqual(t.flatten(DOWNWARDS).first(6), [0, 1, 10, 2, 11, 20])
        self.assertEqual(t.flatten().origin, 0)
        self.assertEqual(list(itertools.islice(t, 3)), [0, 10, 1])

    def test_inverse_both_directions(self):
        for origin in (0, 1):
            for direction in (UPWARDS, DOWNWARDS):
                seen = set()
                for m in range(origin, origin + 5000):
                    n, k = pair_at(m, origin, direction)
                    self.assertGreaterEqual(min(n, k), origin)
                    self.assertEqual(flat_index(n, k, origin, direction), m)
                    seen.add((n, k))
                self.assertEqual(len(seen), 5000)
        # A large index.
        m = 10 ** 30 + 12345
        self.assertEqual(flat_index(*pair_at(m, 1), origin=1), m)

    def test_inverse_matches_flatten(self):
        t = Table(lambda n, k: 1000 * n + k, origin=1)
        for direction in (UPWARDS, DOWNWARDS):
            flat = t.flatten(direction)
            for m in range(1, 200):
                n, k = t.pair_at(m, direction)
                self.assertEqual(flat(m), t(n, k))
                self.assertEqual(t.flat_index(n, k, direction), m)

    def test_pair_at_listing(self):
        self.assertEqual(
            [pair_at(m, 1) for m in range(1, 7)],
            [(1, 1), (2, 1), (1, 2), (3, 1), (2, 2), (1, 3)],
        )
        self.assertEqual(
            [pair_at(m, 1, DOWNWARDS) for m in range(1, 4)],
            [(1, 1), (1, 2), (2, 1)],
        )
        with self.assertRaises(IndexError):
            pair_at(0, 1)
        with self.assertRaises(ValueError):
            pair_at(1, 1, "sideways")


class OEISTest(unittest.TestCase):
    def test_a003992(self):
        # The opening terms of OEIS A003992, https://oeis.org/A003992,
        # T(n, k) = n^k read by antidiagonals upwards. Content from the OEIS
        # is copyright the OEIS Foundation, Inc. and is made available under
        # CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/
        a003992 = [1, 1, 0, 1, 1, 0, 1, 2, 1, 0, 1, 3, 4, 1, 0]
        power = Table(lambda n, k: n ** k)  # Python has 0 ** 0 == 1
        self.assertEqual(power.flatten().first(15), a003992)


if __name__ == "__main__":
    unittest.main()
