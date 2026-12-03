"""shelf list [--status STATUS] [--tag TAG]"""

from __future__ import annotations

import argparse

from shelf.models import STATUSES, normalize_tag
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("list", help="show the books on your shelf")
    parser.add_argument(
        "--status", choices=STATUSES, help="only show books with this status"
    )
    parser.add_argument("--tag", help="only show books with this tag (ignoring case)")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    tag = normalize_tag(args.tag) if args.tag is not None else None
    if args.status is not None:
        books = [book for book in books if book.status == args.status]
    if tag is not None:
        books = [book for book in books if tag in book.tags]
    if not books and (args.status is not None or tag is not None):
        print(f"No books with {describe_filter(args.status, tag)}.")
        return 0
    if not books:
        print("Your shelf is empty. Add a book with: shelf add TITLE AUTHOR")
        return 0
    for book in books:
        print(book)
    return 0


def describe_filter(status: str | None, tag: str | None) -> str:
    """``status S``, ``tag X`` or ``status S and tag X``."""
    parts = []
    if status is not None:
        parts.append(f"status {status}")
    if tag is not None:
        parts.append(f"tag {tag}")
    return " and ".join(parts)
