import csv
import io
import json

from shelf.models import Book
from tests.support import ShelfTestCase

HEADER = ["id", "title", "author", "status", "added_at", "finished_at"]
MARKDOWN_HEADER = "| ID | Title | Author | Status |"
MARKDOWN_SEPARATOR = "| --- | --- | --- | --- |"


def book(id, title, author, status="to-read", finished_at=None):
    return Book(
        id=id,
        title=title,
        author=author,
        status=status,
        added_at=f"2000-01-0{id}T00:00:00+00:00",
        finished_at=finished_at,
    )


class ExportTestCase(ShelfTestCase):
    def write_shelf(self, books):
        self.shelf_path.write_text(
            json.dumps([b.to_dict() for b in books], indent=2) + "\n", encoding="utf-8"
        )

    def export(self, format):
        result = self.shelf("export", "--format", format)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def read_csv(self, text):
        return list(csv.reader(io.StringIO(text, newline="")))


class CsvExportTest(ExportTestCase):
    def test_header_then_one_row_per_book_in_id_order(self):
        # Stored out of order on purpose: the export sorts by id.
        self.write_shelf([
            book(2, "Dune", "Frank Herbert", "done", "2000-02-01T10:00:00+00:00"),
            book(1, "Emma", "Jane Austen"),
        ])

        rows = self.read_csv(self.export("csv"))

        self.assertEqual(rows, [
            HEADER,
            ["1", "Emma", "Jane Austen", "to-read", "2000-01-01T00:00:00+00:00", ""],
            ["2", "Dune", "Frank Herbert", "done", "2000-01-02T00:00:00+00:00",
             "2000-02-01T10:00:00+00:00"],
        ])

    def test_commas_quotes_and_line_breaks_survive(self):
        title = 'Eats, Shoots "and"\nLeaves'
        author = 'Truss, "Lynne"'
        self.write_shelf([book(1, title, author)])

        rows = self.read_csv(self.export("csv"))

        self.assertEqual(rows[1][1:3], [title, author])
        self.assertEqual(len(rows), 2)

    def test_an_empty_shelf_prints_only_the_header(self):
        self.assertEqual(self.read_csv(self.export("csv")), [HEADER])

    def test_a_missing_shelf_file_prints_only_the_header(self):
        self.assertFalse(self.shelf_path.exists())
        self.assertEqual(self.read_csv(self.export("csv")), [HEADER])


class MarkdownExportTest(ExportTestCase):
    def test_a_table_with_four_columns_in_id_order(self):
        self.write_shelf([
            book(2, "Dune", "Frank Herbert", "reading"),
            book(1, "Emma", "Jane Austen"),
        ])

        self.assertEqual(self.export("markdown").splitlines(), [
            MARKDOWN_HEADER,
            MARKDOWN_SEPARATOR,
            "| 1 | Emma | Jane Austen | to-read |",
            "| 2 | Dune | Frank Herbert | reading |",
        ])

    def test_a_pipe_in_title_or_author_is_escaped(self):
        self.write_shelf([book(1, "Either|Or", "Kierkegaard | Hong")])

        lines = self.export("markdown").splitlines()

        self.assertEqual(lines[2], "| 1 | Either\\|Or | Kierkegaard \\| Hong | to-read |")

    def test_an_empty_shelf_prints_only_header_and_separator(self):
        self.assertEqual(
            self.export("markdown").splitlines(), [MARKDOWN_HEADER, MARKDOWN_SEPARATOR]
        )


class ExportUsageTest(ExportTestCase):
    def test_format_is_required(self):
        result = self.shelf("export")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--format", result.stderr)

    def test_an_unknown_format_exits_with_2(self):
        for format in ("json", "CSV", "md", ""):
            with self.subTest(format=format):
                result = self.shelf("export", "--format", format)
                self.assertEqual(result.returncode, 2)
                self.assertIn("argument --format: invalid choice", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_export_does_not_modify_the_shelf_file(self):
        self.write_shelf([book(1, "Emma", "Jane Austen")])
        before = self.shelf_path.read_bytes()
        mtime = self.shelf_path.stat().st_mtime_ns

        for format in ("csv", "markdown"):
            self.export(format)

        self.assertEqual(self.shelf_path.read_bytes(), before)
        self.assertEqual(self.shelf_path.stat().st_mtime_ns, mtime)
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), ["shelf.json"])
