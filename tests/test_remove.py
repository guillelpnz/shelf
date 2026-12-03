import json

from shelf.models import Book
from shelf.store import BookNotFound, Store
from tests.support import ShelfTestCase


def book(id, title, author, status="to-read"):
    return Book(
        id=id, title=title, author=author, status=status,
        added_at="2000-01-01T00:00:00+00:00",
    )


SHELF = [
    book(1, "Emma", "Jane Austen", "done"),
    book(2, "Kindred", "Octavia E. Butler", "reading"),
    book(3, "Dune", "Frank Herbert"),
    book(4, "Beloved", "Toni Morrison"),
]


class RemoveTestCase(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.shelf_path.write_text(
            json.dumps([b.to_dict() for b in SHELF], indent=2) + "\n", encoding="utf-8"
        )
        self.original = self.shelf_path.read_bytes()

    def ids_and_titles(self):
        return [(b.id, b.title) for b in Store(self.shelf_path).load()]

    def assertShelfUnchanged(self):
        self.assertEqual(self.shelf_path.read_bytes(), self.original)


class RemoveCommandTest(RemoveTestCase):
    def test_remove_with_yes_removes_the_book_and_prints_it(self):
        result = self.shelf("remove", "3", "--yes")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Removed #3 [to-read] Dune by Frank Herbert\n")
        self.assertEqual(result.stderr, "")
        self.assertNotIn(3, [id for id, _ in self.ids_and_titles()])

    def test_the_remaining_books_keep_their_ids(self):
        self.shelf("remove", "2", "--yes")

        self.assertEqual(self.ids_and_titles(), [(1, "Emma"), (3, "Dune"), (4, "Beloved")])

    def test_without_yes_nothing_is_removed(self):
        result = self.shelf("remove", "3")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr,
            "Would remove #3 [to-read] Dune by Frank Herbert. Run again with --yes to confirm.\n",
        )
        self.assertIn((3, "Dune"), self.ids_and_titles())
        self.assertShelfUnchanged()

    def test_an_unknown_id_fails_with_or_without_yes(self):
        for args in (("remove", "42"), ("remove", "42", "--yes")):
            with self.subTest(args=args):
                result = self.shelf(*args)

                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")
                self.assertShelfUnchanged()


class StoreRemoveTest(RemoveTestCase):
    def test_remove_returns_the_book_and_saves_the_rest(self):
        removed = Store(self.shelf_path).remove(1)

        self.assertEqual((removed.id, removed.title), (1, "Emma"))
        self.assertEqual(self.ids_and_titles(), [(2, "Kindred"), (3, "Dune"), (4, "Beloved")])

    def test_removing_an_unknown_book_fails_and_saves_nothing(self):
        with self.assertRaises(BookNotFound):
            Store(self.shelf_path).remove(42)
        self.assertShelfUnchanged()
