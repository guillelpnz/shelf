"""shelf remove ID"""

from __future__ import annotations

import argparse
import sys

from shelf.store import Store, find


def register(subparsers) -> None:
    parser = subparsers.add_parser("remove", help="remove a book from your shelf")
    parser.add_argument("id", type=int, help="the book id shown by 'shelf list'")
    parser.add_argument(
        "--yes", action="store_true", help="confirm the removal (without it, nothing changes)"
    )
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    if not args.yes:
        # Only look the book up: an unknown id raises BookNotFound here too.
        book = find(store.load(), args.id)
        print(f"Would remove {book}. Run again with --yes to confirm.", file=sys.stderr)
        return 1
    book = store.remove(args.id)
    print(f"Removed {book}")
    return 0
