"""The data model: a book on your reading list."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

STATUSES = ("to-read", "reading", "done")

# The version of the shelf file format that this program writes. Bump it, and
# add a migration step in ``shelf/store.py``, whenever the stored fields of
# ``Book`` change (D-0001).
SCHEMA_VERSION = 3


def normalize_tag(tag: str) -> str:
    """A tag as it is stored: without surrounding spaces, in lowercase."""
    return tag.strip().lower()


def normalize_tags(tags: list[str]) -> list[str]:
    """Normalized tags without duplicates, in the order first given.

    Raises ``ValueError`` for an empty or blank tag, the same rule the
    command line applies.
    """
    normalized = [normalize_tag(tag) for tag in tags]
    if "" in normalized:
        raise ValueError("tag must not be empty")
    return list(dict.fromkeys(normalized))


def now() -> str:
    """The current time as an ISO 8601 timestamp in UTC, to the second."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Book:
    id: int
    title: str
    author: str
    status: str = "to-read"
    added_at: str = field(default_factory=now)
    finished_at: str | None = None
    tags: list[str] = field(default_factory=list)

    def move_to(self, status: str) -> None:
        """Change the status and record when the book was finished."""
        self.status = status
        self.finished_at = now() if status == "done" else None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> Book:
        return cls(**data)

    def __str__(self) -> str:
        line = f"#{self.id} [{self.status}] {self.title} by {self.author}"
        if self.tags:
            line += f" ({', '.join(self.tags)})"
        return line
