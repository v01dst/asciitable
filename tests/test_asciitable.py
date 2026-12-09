import unittest

from asciitable import render_table, table_from_csv


ROWS = [{"name": "Ali", "age": 30}, {"name": "Mona", "age": 25}]


class TestAsciiTable(unittest.TestCase):
    def test_ascii_exact(self):
        expected = "\n".join([
            "+------+-----+",
            "| name | age |",
            "+------+-----+",
            "| Ali  |  30 |",
            "| Mona |  25 |",
            "+------+-----+",
        ])
        self.assertEqual(render_table(ROWS), expected)

    def test_markdown(self):
        out = render_table(ROWS, style="markdown")
        lines = out.splitlines()
        self.assertEqual(lines[0], "| name | age |")
        self.assertEqual(lines[1], "|:---|---:|")  # age is numeric -> right aligned
        self.assertEqual(lines[2], "| Ali  |  30 |")

    def test_unicode(self):
        out = render_table(ROWS, style="unicode")
        self.assertTrue(out.splitlines()[0].startswith("┌"))
        self.assertIn("│", out)
        self.assertTrue(out.splitlines()[-1].startswith("└"))

    def test_numeric_right_align(self):
        out = render_table([{"n": "x", "v": 5}, {"n": "yy", "v": 100}])
        self.assertIn("|   5 |", out)
        self.assertIn("| 100 |", out)

    def test_explicit_align(self):
        out = render_table(ROWS, align=["c", "l"])
        self.assertIn("| Ali  | 30  |", out)  # name centered in width 4 same, age left
        out2 = render_table([{"a": "x"}], align={"a": "r"})
        self.assertIn("| a |", out2)

    def test_truncation(self):
        out = render_table([{"desc": "a very long description here"}], max_width=8, style="unicode")
        self.assertIn("…", out)
        self.assertNotIn("description here", out)

    def test_list_rows_with_headers(self):
        out = render_table([["Ali", "30"]], headers=["name", "age"])
        self.assertIn("| Ali  |  30 |", out)

    def test_csv_helper(self):
        out = table_from_csv("name,age\nAli,30\nMona,25\n")
        self.assertEqual(out, render_table(ROWS))

    def test_empty_with_headers(self):
        out = render_table([], headers=["a", "b"])
        self.assertIn("| a | b |", out)

    def test_none_cells(self):
        out = render_table([{"a": None, "b": 1}])
        self.assertIn("|   | 1 |", out)

    def test_sort_by(self):
        rows = [{"name": "Ali", "age": 30}, {"name": "Mona", "age": 25}, {"name": "Omar", "age": 40}]
        out = render_table(rows, sort_by="age")
        lines = out.splitlines()
        self.assertLess(lines.index("| Mona |  25 |"), lines.index("| Ali  |  30 |"))
        self.assertLess(lines.index("| Ali  |  30 |"), lines.index("| Omar |  40 |"))
        out_desc = render_table(rows, sort_by="age", reverse=True)
        self.assertIn("Omar", out_desc.splitlines()[3])
        with self.assertRaises(ValueError):
            render_table(rows, sort_by="nope")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            render_table(ROWS, style="fancy")
        with self.assertRaises(ValueError):
            render_table([])
        with self.assertRaises(ValueError):
            render_table(ROWS, max_width=2)
        with self.assertRaises(ValueError):
            render_table(ROWS, align=["sideways"])


if __name__ == "__main__":
    unittest.main()
