import copy
import json

from tests.support import ShelfTestCase

EMPTY_MESSAGE = "Nothing to read next. Add a book with: shelf add TITLE AUTHOR\n"

# A copy of the reader's shelf from issue #23, in the version 1 format she has
# on disk (a bare list). Books #5 to #9 share one added_at; #5 and #8 are
# rereads of #3 and #4 on purpose.
READER_SHELF = [
    {"id": 1, "title": "Dune", "author": "Frank Herbert", "status": "done",
     "added_at": "2026-05-04T18:12:40+00:00", "finished_at": "2026-05-30T21:03:11+00:00"},
    {"id": 2, "title": "Kindred", "author": "Octavia E. Butler", "status": "reading",
     "added_at": "2026-05-04T18:13:05+00:00", "finished_at": None},
    {"id": 3, "title": "A Wizard of Earthsea", "author": "Ursula K. Le Guin", "status": "done",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": "2026-07-19T09:15:02+00:00"},
    {"id": 4, "title": "Piranesi", "author": "Susanna Clarke", "status": "done",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": "2026-09-02T22:41:37+00:00"},
    {"id": 5, "title": "A Wizard of Earthsea", "author": "Ursula K. Le Guin", "status": "to-read",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
    {"id": 6, "title": "I, Robot", "author": "Isaac Asimov", "status": "to-read",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
    {"id": 7, "title": "A Psalm for the Wild-Built", "author": "Becky Chambers", "status": "to-read",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
    {"id": 8, "title": "Piranesi", "author": "Susanna Clarke", "status": "to-read",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
    {"id": 9, "title": "The Fifth Season", "author": "N. K. Jemisin", "status": "to-read",
     "added_at": "2026-05-11T19:40:26+00:00", "finished_at": None},
    {"id": 10, "title": "Project Hail Mary", "author": "Andy Weir", "status": "to-read",
     "added_at": "2026-08-23T10:05:48+00:00", "finished_at": None},
    {"id": 11, "title": "Station Eleven", "author": "Emily St. John Mandel", "status": "done",
     "added_at": "2026-10-17T20:31:09+00:00", "finished_at": "2026-10-17T20:31:09+00:00"},
    {"id": 12, "title": "Babel", "author": "R. F. Kuang", "status": "to-read",
     "added_at": "2026-11-28T08:47:55+00:00", "finished_at": None},
]


def book(id, status="to-read", added_at="2026-01-01T00:00:00+00:00", tags=None):
    return {
        "id": id, "title": f"Book {id}", "author": "Author", "status": status,
        "added_at": added_at, "finished_at": None, "tags": tags or [],
    }


class NextCommandTest(ShelfTestCase):
    def write_v1(self, records):
        self.shelf_path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")

    def write_v3(self, records):
        data = {"version": 3, "books": records}
        self.shelf_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def reader_shelf_with_done(self, *ids):
        records = copy.deepcopy(READER_SHELF)
        for record in records:
            if record["id"] in ids:
                record["status"] = "done"
                record["finished_at"] = "2026-12-01T00:00:00+00:00"
        return records

    def next_book(self):
        result = self.shelf("next")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def test_the_reader_shelf_in_three_steps(self):
        steps = [
            ((), "#2 [reading] Kindred by Octavia E. Butler\n"),
            ((2,), "#9 [to-read] The Fifth Season by N. K. Jemisin\n"),
            ((2, 9), "#8 [to-read] Piranesi by Susanna Clarke\n"),
        ]
        for done, expected in steps:
            with self.subTest(done=done):
                self.write_v1(self.reader_shelf_with_done(*done))
                self.assertEqual(self.next_book(), expected)

    def test_a_tie_on_added_at_goes_to_the_highest_id(self):
        self.write_v3([book(1), book(2), book(3)])

        self.assertEqual(self.next_book(), "#3 [to-read] Book 3 by Author\n")

    def test_an_earlier_added_at_beats_a_higher_id(self):
        self.write_v3([
            book(1, added_at="2026-03-01T00:00:00+00:00"),
            book(2, added_at="2026-02-01T00:00:00+00:00"),
            book(3, added_at="2026-03-01T00:00:00+00:00"),
        ])

        self.assertEqual(self.next_book(), "#2 [to-read] Book 2 by Author\n")

    def test_several_books_in_reading_use_the_same_order(self):
        self.write_v3([
            book(1, "reading", "2026-03-01T00:00:00+00:00"),
            book(2, "reading", "2026-02-01T00:00:00+00:00"),
            book(3, "reading", "2026-02-01T00:00:00+00:00"),
        ])

        self.assertEqual(self.next_book(), "#3 [reading] Book 3 by Author\n")

    def test_a_book_in_reading_beats_an_older_to_read_book(self):
        self.write_v3([
            book(1, "to-read", "2026-01-01T00:00:00+00:00"),
            book(2, "reading", "2026-06-01T00:00:00+00:00"),
        ])

        self.assertEqual(self.next_book(), "#2 [reading] Book 2 by Author\n")

    def test_done_books_are_never_picked(self):
        self.write_v3([
            book(1, "done", "2026-01-01T00:00:00+00:00"),
            book(2, "to-read", "2026-06-01T00:00:00+00:00"),
        ])

        self.assertEqual(self.next_book(), "#2 [to-read] Book 2 by Author\n")

    def test_an_empty_shelf_says_how_to_add_a_book(self):
        self.assertEqual(self.next_book(), EMPTY_MESSAGE)

    def test_a_shelf_of_done_books_says_how_to_add_a_book(self):
        self.write_v3([book(1, "done"), book(2, "done")])

        self.assertEqual(self.next_book(), EMPTY_MESSAGE)

    def test_next_does_not_change_the_shelf_file(self):
        self.write_v1(READER_SHELF)
        before = self.shelf_path.read_bytes()

        self.next_book()

        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_the_tags_are_shown_like_in_list(self):
        self.write_v3([book(1, tags=["sci-fi", "classics"])])

        self.assertEqual(self.next_book(), "#1 [to-read] Book 1 by Author (sci-fi, classics)\n")
