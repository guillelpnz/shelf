"""shelf next"""

from __future__ import annotations

import argparse
from datetime import datetime

from shelf.models import Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="show the book to read next")
    parser.set_defaults(handler=run, parser=parser)


def run(args: argparse.Namespace, store: Store) -> int:
    # Only reads the shelf: never saves, so the file stays exactly as it was.
    book = pick_next(store.load())
    if book is None:
        print("Nothing to read next. Add a book with: shelf add TITLE AUTHOR")
        return 0
    print(book)
    return 0


def pick_next(books: list[Book]) -> Book | None:
    """The book in ``reading``, or else the ``to-read`` book, waiting longest.

    Waiting longest means the earliest ``added_at``. Books added at the same
    moment go to the highest id: the reader adds batches newest first, so the
    last one added has waited longest. Repeated titles count like any other.
    """
    reading = [book for book in books if book.status == "reading"]
    candidates = reading or [book for book in books if book.status == "to-read"]
    if not candidates:
        return None
    # Compare the dates as moments in time, not as text, so two ways of
    # writing the same time still order correctly.
    return min(candidates, key=lambda book: (datetime.fromisoformat(book.added_at), -book.id))
