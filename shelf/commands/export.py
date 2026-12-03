"""shelf export"""

from __future__ import annotations

import argparse
import csv
import sys

from shelf.models import Book
from shelf.store import Store

# A fixed list, not Book.to_dict(): a new Book field adds no column by itself.
CSV_COLUMNS = ("id", "title", "author", "status", "added_at", "finished_at")
MARKDOWN_HEADERS = ("ID", "Title", "Author", "Status")


def register(subparsers) -> None:
    parser = subparsers.add_parser("export", help="print your shelf as CSV or Markdown")
    parser.add_argument(
        "--format", required=True, choices=("csv", "markdown"), help="the output format"
    )
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = sorted(store.load(), key=lambda book: book.id)
    if args.format == "csv":
        write_csv(books)
    else:
        write_markdown(books)
    return 0


def write_csv(books: list[Book]) -> None:
    writer = csv.writer(sys.stdout)
    writer.writerow(CSV_COLUMNS)
    for book in books:
        writer.writerow([
            book.id,
            book.title,
            book.author,
            book.status,
            book.added_at,
            book.finished_at if book.finished_at is not None else "",
        ])


def write_markdown(books: list[Book]) -> None:
    print(markdown_row(MARKDOWN_HEADERS))
    print(markdown_row(["---"] * len(MARKDOWN_HEADERS)))
    for book in books:
        print(markdown_row([str(book.id), book.title, book.author, book.status]))


def markdown_row(cells) -> str:
    return "| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |"
