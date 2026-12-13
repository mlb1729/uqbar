import contextlib
import io
import sys
import unittest

from seqtab import Sequence, Table, render, show

squares = Sequence(lambda n: n * n)
times = Table(lambda n, k: n * k, origin=1)


def lines(text):
    return text.split("\n")


class RequestExamplesTest(unittest.TestCase):
    """The examples in requests/2026-12-12-display-forms.md, character for character."""

    def test_line(self):
        self.assertEqual(
            render(squares),
            "0 1 4 9 16 25 36 49 64 81 100 121 144 169 196 225 256 289 324 361 400 441 484",
        )

    def test_oeis(self):
        text = render(squares, form="oeis")
        self.assertEqual(
            lines(text)[:2],
            [
                "0,1,4,9,16,25,36,49,64,81,100,121,144,169,196,225,256,289,324,361,400,441,484,",
                "529,576,625,676,729,784,841,900,961,1024,1089,1156,1225,1296,1369,1444,1521,",
            ],
        )
        self.assertFalse(text.endswith(","))

    def test_indexed(self):
        self.assertEqual(
            render(squares, form="indexed", terms=10),
            "n    0 1 2 3  4  5  6  7  8  9\n"
            "a(n) 0 1 4 9 16 25 36 49 64 81",
        )

    def test_bfile(self):
        self.assertEqual(render(squares, form="bfile", terms=3), "0 0\n1 1\n2 4")

    def test_grid(self):
        self.assertEqual(
            render(times, rows=4, cols=4),
            "1 2  3  4\n"
            "2 4  6  8\n"
            "3 6  9 12\n"
            "4 8 12 16",
        )

    def test_labelled(self):
        self.assertEqual(
            render(times, form="labelled", rows=4, cols=4),
            "   1 2  3  4\n"
            "1  1 2  3  4\n"
            "2  2 4  6  8\n"
            "3  3 6  9 12\n"
            "4  4 8 12 16",
        )

    def test_sheet(self):
        self.assertEqual(
            render(times, form="sheet", rows=3, cols=3),
            "+---+---+---+---+\n"
            "|   |  1|  2|  3|\n"
            "+---+---+---+---+\n"
            "|  1|  1|  2|  3|\n"
            "+---+---+---+---+\n"
            "|  2|  2|  4|  6|\n"
            "+---+---+---+---+\n"
            "|  3|  3|  6|  9|\n"
            "+---+---+---+---+",
        )

    def test_frame(self):
        self.assertEqual(
            render(times, form="frame", rows=3, cols=3),
            "+---+-----------\n"
            "|   |  1   2   3\n"
            "+---+-----------\n"
            "|  1|  1   2   3\n"
            "|  2|  2   4   6\n"
            "|  3|  3   6   9",
        )


class SequenceFormsTest(unittest.TestCase):
    def test_show_prints_render(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertIsNone(show(squares))
            show(times)
        self.assertEqual(out.getvalue(), render(squares) + "\n" + render(times) + "\n")

    def test_bare_calls_and_star_import(self):
        names = {}
        exec("from seqtab import *", names)
        self.assertIs(names["show"], show)
        self.assertIs(names["render"], render)
        self.assertEqual(len(lines(render(times))), 10)
        self.assertTrue(render(squares, form="indexed").startswith("n    0 1 2"))

    def test_origin_one(self):
        a = Sequence(lambda n: n * n, origin=1)
        self.assertEqual(render(a, terms=4), "1 4 9 16")
        self.assertEqual(render(a, form="bfile", terms=3), "1 1\n2 4\n3 9")
        self.assertEqual(
            render(a, form="indexed", terms=4),
            "n    1 2 3  4\na(n) 1 4 9 16",
        )
        self.assertEqual(render(a, form="bfile", terms=2, start=5), "5 25\n6 36")
        with self.assertRaises(IndexError):
            render(a, start=0)

    def test_wrapping_at_the_width(self):
        text = render(squares, terms=30, width=30)
        self.assertEqual(
            lines(text),
            [
                "0 1 4 9 16 25 36 49 64 81 100",
                "121 144 169 196 225 256 289",
                "324 361 400 441 484 529 576",
                "625 676 729 784 841",
            ],
        )
        commas = render(squares, terms=30, width=30, sep=",")
        self.assertTrue(all(len(s) <= 30 for s in lines(commas)))
        self.assertEqual(commas.replace("\n", ""), ",".join(str(n * n) for n in range(30)))
        self.assertTrue(all(s.endswith(",") for s in lines(commas)[:-1]))

    def test_no_line_begins_with_a_space(self):
        for form in ("line", "oeis", "indexed"):
            for width in (12, 25, 80):
                text = render(squares, form=form, terms=60, width=width)
                for s in lines(text):
                    self.assertFalse(s.startswith(" "), (form, width, s))
                    if s:
                        self.assertLessEqual(len(s), width, (form, width, s))

    def test_indexed_continues_in_pairs(self):
        text = render(squares, form="indexed", terms=25)
        self.assertEqual(
            lines(text)[3:],
            ["n     22  23  24", "a(n) 484 529 576"],
        )
        self.assertEqual(lines(text)[2], "")

    def test_oeis_budget_met_and_not_exceeded(self):
        tens = Sequence(lambda n: 10)
        text = render(tens, form="oeis")
        self.assertEqual(len(text.replace("\n", "")), 260)
        self.assertEqual(text.replace("\n", "").count("10"), 87)
        flat = render(squares, form="oeis").replace("\n", "")
        self.assertLessEqual(len(flat), 260)
        count = flat.count(",") + 1
        self.assertGreater(len(flat) + 1 + len(str(count * count)), 260)
        self.assertNotIn("\n", render(squares, form="oeis", width=None))
        self.assertEqual(render(squares, form="oeis", terms=4), "0,1,4,9")
        self.assertEqual(len(render(tens, form="oeis", budget=20)), 20)

    def test_negative_terms_align(self):
        a = Sequence(lambda n: (-1) ** n * n * n)
        self.assertEqual(
            render(a, form="indexed", terms=5),
            "n    0  1 2  3  4\na(n) 0 -1 4 -9 16",
        )
        self.assertEqual(render(a, terms=4), "0 -1 4 -9")

    def test_term_of_more_than_4300_digits(self):
        big = Sequence(lambda n: 10 ** 4400 + n)
        text = render(big, terms=2)
        self.assertEqual(lines(text), ["1" + "0" * 4400, "1" + "0" * 4399 + "1"])
        self.assertEqual(render(Sequence(lambda n: -(10 ** 4400))), "-1" + "0" * 4400)
        self.assertEqual(len(lines(render(big, form="indexed", terms=3))), 8)
        if hasattr(sys, "get_int_max_str_digits"):
            # the limit is lifted only while rendering
            self.assertEqual(sys.get_int_max_str_digits(), 4300)

    def test_table_given_to_a_sequence_form(self):
        t = Table(lambda n, k: 10 * n + k, origin=1)
        self.assertEqual(render(t, form="line", terms=6), "11 21 12 31 22 13")
        self.assertEqual(
            render(t, form="line", terms=6, direction="downwards"), "11 12 21 13 22 31"
        )
        self.assertEqual(render(t, form="bfile", terms=2), "1 11\n2 21")

    def test_plain_lists(self):
        self.assertEqual(render([3, -1, 4]), "3 -1 4")
        self.assertEqual(render([3, -1, 4], form="bfile"), "0 3\n1 -1\n2 4")
        self.assertEqual(render([3, -1, 4], form="indexed"), "n    0  1 2\na(n) 3 -1 4")
        self.assertEqual(render([3, -1, 4], start=1), "-1 4")
        self.assertEqual(render([[1, 2, 3], [4, 5, 6]]), "1 2 3\n4 5 6")
        self.assertEqual(render([[1, 2, 3], [4, 5, 6]], form="line"), "1 4 2")
        self.assertEqual(render([[1, 2], [3, 4]], form="labelled"), "   0 1\n0  1 2\n1  3 4")
        self.assertEqual(render([]), "")

    def test_errors(self):
        with self.assertRaises(ValueError):
            render(squares, form="bfile")
        with self.assertRaises(ValueError):
            render(squares, form="nonesuch")
        with self.assertRaises(TypeError):
            render(squares, form="grid")
        with self.assertRaises(TypeError):
            render(squares, budget=100)
        with self.assertRaises(TypeError):
            render([1, [2]])
        with self.assertRaises(TypeError):
            render("1 2 3")
        with self.assertRaises(ValueError):
            render(squares, width=0)


class TableFormsTest(unittest.TestCase):
    def test_default_corner_is_ten_by_ten(self):
        text = render(times)
        self.assertEqual(len(lines(text)), 10)
        self.assertEqual(lines(text)[-1], "10 20 30 40 50 60 70 80 90 100")

    def test_fewer_columns_at_the_width(self):
        for form in ("grid", "labelled", "sheet", "frame"):
            full = render(times, form=form)
            narrow = render(times, form=form, width=24)
            self.assertTrue(all(len(s) <= 24 for s in lines(narrow)), form)
            self.assertLess(max(map(len, lines(narrow))), max(map(len, lines(full))))
        self.assertEqual(lines(render(times, form="sheet", width=30))[0], "+---+---+---+---+---+---+---+")

    def test_sheet_and_frame_begin_with_a_rule_or_bar(self):
        t = Table(lambda n, k: (n - k) ** 3)
        for form in ("sheet", "frame"):
            for s in lines(render(t, form=form)):
                self.assertIn(s[0], "+|", (form, s))

    def test_negative_values_align(self):
        t = Table(lambda n, k: n - k)
        self.assertEqual(
            render(t, rows=3, cols=3),
            "0 -1 -2\n1  0 -1\n2  1  0",
        )
        self.assertEqual(
            render(t, form="sheet", rows=2, cols=2),
            "+---+---+---+\n"
            "|   |  0|  1|\n"
            "+---+---+---+\n"
            "|  0|  0| -1|\n"
            "+---+---+---+\n"
            "|  1|  1|  0|\n"
            "+---+---+---+",
        )

    def test_corner(self):
        self.assertEqual(
            render(times, form="labelled", rows=2, cols=2, corner="*"),
            "*  1 2\n1  1 2\n2  2 4",
        )
        self.assertEqual(lines(render(times, form="sheet", rows=2, cols=2, corner="*"))[1], "|  *|  1|  2|")
        self.assertEqual(lines(render(times, form="frame", rows=2, cols=2, corner="*"))[1], "|  *|  1   2")


if __name__ == "__main__":
    unittest.main()
