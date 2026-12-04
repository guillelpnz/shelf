import json
import os
from dataclasses import fields
from datetime import datetime
from pathlib import Path
from unittest import mock

from shelf.models import SCHEMA_VERSION, Book
from shelf.store import (
    MIGRATIONS,
    BookNotFound,
    ShelfError,
    Store,
    UnsupportedVersion,
    default_path,
)
from tests.support import ShelfTestCase

V1_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "shelf-v1.json"
V2_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "shelf-v2.json"

# The fields of one stored book, per schema version. A new version adds an
# entry here; changing Book without one makes StoredFieldsTest fail.
STORED_FIELDS = {
    1: {"id", "title", "author", "status", "added_at", "finished_at"},
    2: {"id", "title", "author", "status", "added_at", "finished_at"},
    3: {"id", "title", "author", "status", "added_at", "finished_at", "tags"},
}


class StoreTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.store = Store(self.shelf_path)

    def test_a_missing_file_is_an_empty_shelf(self):
        self.assertEqual(self.store.load(), [])

    def test_add_assigns_increasing_ids_and_persists(self):
        self.store.add("Dune", "Frank Herbert")
        self.store.add("Kindred", "Octavia E. Butler", "reading")

        books = Store(self.shelf_path).load()

        self.assertEqual([(b.id, b.title, b.status) for b in books], [
            (1, "Dune", "to-read"),
            (2, "Kindred", "reading"),
        ])

    def test_a_save_writes_the_current_version_with_its_books(self):
        self.store.add("Dune", "Frank Herbert")

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))

        self.assertEqual(set(data), {"version", "books"})
        self.assertEqual(data["version"], SCHEMA_VERSION)
        self.assertEqual(data["version"], 3)
        self.assertEqual(set(data["books"][0]), STORED_FIELDS[SCHEMA_VERSION])

    def test_a_version_1_file_loads_and_the_next_save_writes_the_current_version(self):
        self.shelf_path.write_bytes(V1_FIXTURE.read_bytes())
        # Through version 2 to version 3: the same books, with no tags.
        expected = [
            {**record, "tags": []}
            for record in json.loads(V1_FIXTURE.read_text(encoding="utf-8"))
        ]

        books = self.store.load()
        self.store.save(books)

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], SCHEMA_VERSION)
        self.assertEqual(data["books"], expected)

    def test_the_version_1_fixture_is_what_version_1_wrote(self):
        records = json.loads(V1_FIXTURE.read_text(encoding="utf-8"))

        self.assertIsInstance(records, list)
        self.assertEqual(V1_FIXTURE.read_text(encoding="utf-8"),
                         json.dumps(records, indent=2) + "\n")
        for record in records:
            self.assertEqual(set(record), STORED_FIELDS[1])

    def test_a_version_2_file_loads_and_the_next_save_writes_version_3(self):
        self.shelf_path.write_bytes(V2_FIXTURE.read_bytes())
        version_2 = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))

        self.store.save(self.store.load())

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 3)
        self.assertEqual(data["books"], [{**book, "tags": []} for book in version_2["books"]])

    def test_the_version_2_fixture_is_what_version_2_wrote(self):
        data = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))

        self.assertEqual(set(data), {"version", "books"})
        self.assertEqual(data["version"], 2)
        self.assertEqual(V2_FIXTURE.read_text(encoding="utf-8"),
                         json.dumps(data, indent=2) + "\n")
        for record in data["books"]:
            self.assertEqual(set(record), STORED_FIELDS[2])

    def test_an_unknown_version_is_an_error(self):
        self.shelf_path.write_text('{"version": 99, "books": []}\n', encoding="utf-8")

        with self.assertRaises(UnsupportedVersion) as raised:
            self.store.load()

        self.assertIsInstance(raised.exception, ShelfError)
        self.assertEqual(str(raised.exception), "unsupported shelf file version 99")

    def test_add_stores_normalized_tags(self):
        self.store.add("Dune", "Frank Herbert", tags=["Sci-Fi", " sci-fi ", "Classics"])

        books = Store(self.shelf_path).load()

        self.assertEqual(books[0].tags, ["sci-fi", "classics"])

    def test_add_rejects_a_blank_tag_and_saves_nothing(self):
        for blank in ("", "   "):
            with self.subTest(tag=blank):
                with self.assertRaises(ValueError):
                    self.store.add("Dune", "Frank Herbert", tags=["sci-fi", blank])

                self.assertEqual(Store(self.shelf_path).load(), [])

    def test_the_v2_to_v3_migration_gives_untagged_books_no_tags(self):
        records = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))["books"]

        migrated = MIGRATIONS[2](records)

        self.assertEqual(len(migrated), len(records))
        for record in migrated:
            self.assertEqual(record["tags"], [])

    def test_the_v2_to_v3_migration_keeps_tags_a_record_already_has(self):
        record = {
            "id": 1, "title": "Dune", "author": "Frank Herbert", "status": "to-read",
            "added_at": "2026-11-01T10:00:00+00:00", "finished_at": None,
            "tags": ["sci-fi"],
        }

        self.assertEqual(MIGRATIONS[2]([record])[0]["tags"], ["sci-fi"])

    def test_a_version_1_file_with_tags_keeps_them(self):
        self.shelf_path.write_text(json.dumps([{
            "id": 1, "title": "Dune", "author": "Frank Herbert", "status": "to-read",
            "added_at": "2026-11-01T10:00:00+00:00", "finished_at": None,
            "tags": ["sci-fi", "classics"],
        }]), encoding="utf-8")

        books = self.store.load()

        self.assertEqual(books[0].tags, ["sci-fi", "classics"])

    def test_a_shelf_written_before_tags_loads_with_no_tags(self):
        self.shelf_path.write_text(json.dumps([{
            "id": 1, "title": "Dune", "author": "Frank Herbert", "status": "to-read",
            "added_at": "2026-11-01T10:00:00+00:00", "finished_at": None,
        }]), encoding="utf-8")

        books = self.store.load()

        self.assertEqual(books[0].tags, [])

    def test_finishing_a_book_records_when(self):
        book = self.store.add("Dune", "Frank Herbert")
        self.assertIsNone(book.finished_at)

        finished = self.store.move(book.id, "done")

        self.assertEqual(finished.status, "done")
        datetime.fromisoformat(finished.finished_at)  # raises if not a timestamp

    def test_moving_an_unknown_book_fails(self):
        with self.assertRaises(BookNotFound):
            self.store.move(42, "reading")

    def test_path_comes_from_shelf_path_or_defaults_to_home(self):
        with mock.patch.dict(os.environ, {"SHELF_PATH": str(self.shelf_path)}):
            self.assertEqual(default_path(), self.shelf_path)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            os.environ.pop("SHELF_PATH", None)
            self.assertEqual(default_path(), self.home / ".shelf.json")


class StoredFieldsTest(ShelfTestCase):
    """Changing the fields of ``Book`` must come with a new schema version."""

    def test_every_version_up_to_the_current_one_pins_its_fields(self):
        self.assertEqual(set(STORED_FIELDS), set(range(1, SCHEMA_VERSION + 1)))

    def test_the_current_version_stores_exactly_the_book_fields(self):
        stored = set(Book(id=1, title="Dune", author="Frank Herbert").to_dict())

        self.assertEqual(stored, STORED_FIELDS[SCHEMA_VERSION])
        self.assertEqual({f.name for f in fields(Book)}, STORED_FIELDS[SCHEMA_VERSION])


class FileVersionCommandTest(ShelfTestCase):
    def test_reading_a_version_1_file_does_not_rewrite_it(self):
        self.shelf_path.write_bytes(V1_FIXTURE.read_bytes())

        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dune", result.stdout)
        self.assertEqual(self.shelf_path.read_bytes(), V1_FIXTURE.read_bytes())

    def test_reading_a_version_2_file_does_not_rewrite_it(self):
        self.shelf_path.write_bytes(V2_FIXTURE.read_bytes())

        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("#1 [to-read] Dune by Frank Herbert\n", result.stdout)
        self.assertEqual(self.shelf_path.read_bytes(), V2_FIXTURE.read_bytes())

    def test_a_command_that_saves_upgrades_a_version_2_file_to_version_3(self):
        self.shelf_path.write_bytes(V2_FIXTURE.read_bytes())

        result = self.shelf("add", "Piranesi", "Susanna Clarke", "--tag", "fantasy")

        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 3)
        self.assertEqual([(b["title"], b["tags"]) for b in data["books"]], [
            ("Dune", []), ("Kindred", []), ("The Dispossessed", []), ("Piranesi", ["fantasy"]),
        ])

    def test_a_command_that_saves_upgrades_a_version_1_file(self):
        self.shelf_path.write_bytes(V1_FIXTURE.read_bytes())

        result = self.shelf("add", "Piranesi", "Susanna Clarke")

        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], SCHEMA_VERSION)
        self.assertEqual([b["title"] for b in data["books"]],
                         ["Dune", "Kindred", "The Dispossessed", "Piranesi"])

    def test_every_command_rejects_an_unknown_version_without_touching_the_file(self):
        original = '{"version": 99, "books": []}\n'
        self.shelf_path.write_text(original, encoding="utf-8")

        commands = (["list"], ["add", "Dune", "Frank Herbert"], ["start", "1"],
                    ["finish", "1"], ["stats"])
        for args in commands:
            with self.subTest(command=args[0]):
                result = self.shelf(*args)

                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr,
                                 "shelf: error: unsupported shelf file version 99\n")
                self.assertEqual(self.shelf_path.read_text(encoding="utf-8"), original)
