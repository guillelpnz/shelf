import json

from shelf.models import Book
from tests.support import ShelfTestCase


def book(id, title, author, status="to-read"):
    return Book(
        id=id, title=title, author=author, status=status,
        added_at="2000-01-01T00:00:00+00:00",
    )


SHELF = [
    book(1, "Dune", "Frank Herbert"),
    book(2, "One Hundred Years of Solitude", "Gabriel García Márquez", "reading"),
    book(3, "Children of Dune", "Frank Herbert", "done"),
    book(4, "Kindred", "Octavia E. Butler"),
]


class SearchCommandTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.shelf_path.write_text(
            json.dumps([b.to_dict() for b in SHELF], indent=2) + "\n", encoding="utf-8"
        )

    def search(self, text):
        result = self.shelf("search", text)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout.splitlines()

    def test_a_match_in_the_title(self):
        self.assertEqual(self.search("Kindred"), ["#4 [to-read] Kindred by Octavia E. Butler"])

    def test_a_match_in_the_author(self):
        self.assertEqual(self.search("Butler"), ["#4 [to-read] Kindred by Octavia E. Butler"])

    def test_every_match_in_the_same_format_and_order_as_list(self):
        listed = self.shelf("list").stdout.splitlines()

        found = self.search("dune")

        self.assertEqual(found, [
            "#1 [to-read] Dune by Frank Herbert",
            "#3 [done] Children of Dune by Frank Herbert",
        ])
        self.assertEqual(found, [line for line in listed if line in found])

    def test_case_is_ignored_including_accented_letters(self):
        expected = [
            "#2 [reading] One Hundred Years of Solitude by Gabriel García Márquez"
        ]
        for text in ("GARCÍA", "garcía", "MÁRQUEZ", "hundred YEARS"):
            with self.subTest(text=text):
                self.assertEqual(self.search(text), expected)

    def test_only_title_and_author_are_searched(self):
        # "reading" is book 2's status and "#4" is part of book 4's line.
        self.assertEqual(self.search("reading"), ['No books match "reading".'])
        self.assertEqual(self.search("#4"), ['No books match "#4".'])

    def test_no_match_says_so_and_exits_with_0(self):
        result = self.shelf("search", "Tolstoy")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'No books match "Tolstoy".\n')

    def test_search_without_text_is_a_usage_error(self):
        result = self.shelf("search")

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf search", result.stderr)
        self.assertIn("TEXT", result.stderr)

    def test_search_does_not_modify_the_shelf_file(self):
        before = self.shelf_path.read_bytes()
        mtime = self.shelf_path.stat().st_mtime_ns

        self.search("Dune")
        self.search("nothing")

        self.assertEqual(self.shelf_path.read_bytes(), before)
        self.assertEqual(self.shelf_path.stat().st_mtime_ns, mtime)
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), ["shelf.json"])
