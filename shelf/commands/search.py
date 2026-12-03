"""shelf search TEXT"""

from __future__ import annotations

import argparse

from shelf.models import Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("search", help="find books by title or author")
    parser.add_argument("text", metavar="TEXT", help="text to look for, ignoring case")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    # Same order as `shelf list`: the order the store keeps the books in.
    books = [book for book in store.load() if matches(book, args.text)]
    if not books:
        print(f'No books match "{args.text}".')
        return 0
    for book in books:
        print(book)
    return 0


def matches(book: Book, text: str) -> bool:
    """True if the title or author contains ``text``, ignoring case.

    Only those two fields: other parts of the book line (such as the
    status) are not searched. Accents are not ignored.
    """
    needle = text.casefold()
    return needle in book.title.casefold() or needle in book.author.casefold()
