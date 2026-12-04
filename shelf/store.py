"""Reading and writing the shelf file.

The shelf is one JSON file: ``~/.shelf.json``, or the file named by the
``SHELF_PATH`` environment variable.

Version 3, the current format, is a JSON object
``{"version": 3, "books": [...]}`` with one object per book (see
``Book.to_dict``). Version 2 had the same shape, without each book's
``tags``. Version 1 was a bare JSON list of version 2's book objects.
Loading migrates an older file in memory, one version at a time; it never
rewrites the file. The next save writes the current version.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from shelf.models import SCHEMA_VERSION, Book, normalize_tags

PATH_VARIABLE = "SHELF_PATH"


class ShelfError(Exception):
    """A problem the command line reports to the user without a traceback."""


class BookNotFound(ShelfError):
    def __init__(self, book_id: int) -> None:
        super().__init__(f"no book with id {book_id}")


class UnsupportedVersion(ShelfError):
    def __init__(self, version: object) -> None:
        super().__init__(f"unsupported shelf file version {version}")


def _v1_to_v2(records: list[dict]) -> list[dict]:
    """Version 2 only wraps the list in an object: the books are unchanged."""
    return records


def _v2_to_v3(records: list[dict]) -> list[dict]:
    """Version 3 adds each book's tags: books from version 2 have none.

    A record that already has tags keeps them, so no tags are lost.
    """
    return [{"tags": [], **record} for record in records]


# One step per version: MIGRATIONS[n] turns the book records of a version n
# file into those of version n + 1.
MIGRATIONS = {
    1: _v1_to_v2,
    2: _v2_to_v3,
}


def default_path() -> Path:
    """``$SHELF_PATH`` if it is set, otherwise ``~/.shelf.json``."""
    configured = os.environ.get(PATH_VARIABLE)
    return Path(configured).expanduser() if configured else Path.home() / ".shelf.json"


class Store:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else default_path()

    def load(self) -> list[Book]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            version, records = 1, data
        else:
            version, records = data["version"], data["books"]
        if version not in MIGRATIONS and version != SCHEMA_VERSION:
            raise UnsupportedVersion(version)
        while version < SCHEMA_VERSION:
            records = MIGRATIONS[version](records)
            version += 1
        return [Book.from_dict(record) for record in records]

    def save(self, books: list[Book]) -> None:
        data = {"version": SCHEMA_VERSION, "books": [book.to_dict() for book in books]}
        # Write a temporary file and swap it in, so an interrupted save
        # never leaves a half-written shelf behind.
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)

    def add(
        self,
        title: str,
        author: str,
        status: str = "to-read",
        tags: list[str] | None = None,
    ) -> Book:
        books = self.load()
        next_id = max((book.id for book in books), default=0) + 1
        book = Book(id=next_id, title=title, author=author, tags=normalize_tags(tags or []))
        book.move_to(status)
        books.append(book)
        self.save(books)
        return book

    def move(self, book_id: int, status: str) -> Book:
        books = self.load()
        book = find(books, book_id)
        book.move_to(status)
        self.save(books)
        return book

    def remove(self, book_id: int) -> Book:
        """Remove one book and return it. The other books keep their ids."""
        books = self.load()
        book = find(books, book_id)
        books.remove(book)
        self.save(books)
        return book


def find(books: list[Book], book_id: int) -> Book:
    for book in books:
        if book.id == book_id:
            return book
    raise BookNotFound(book_id)
