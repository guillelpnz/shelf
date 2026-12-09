#!/usr/bin/env python3
"""PreToolUse hook: agents read issue and PR comments only through the filter.

Rule: docs/agentic-working-agreement.md, section 3. Blocks Bash commands and
web fetches that would put issue or PR comments, reviews or timelines in
front of the agent unfiltered, and points to scripts/read_comments.py, which
keeps only trusted authors. Posting (gh pr comment, gh pr review, ...) is not
blocked.

This guards against habit, not against an agent set on getting round it: a
command it doesn't recognise gets through.

Works as a Claude Code PreToolUse hook for Bash and WebFetch. Standard
library only.
"""

from __future__ import annotations

import json
import re
import sys

ADVICE = (
    "Blocked by scripts/comment_guard.py: issue and PR comments are read only "
    "through `python3 scripts/read_comments.py NUMBER`, which drops untrusted "
    "authors (docs/agentic-working-agreement.md, section 3)."
)

# Words that mean "this reads comments, reviews or the timeline".
READS = re.compile(r"(--comments\b|\bcomments\b|\breviews\b|\blatestReviews\b|\btimeline\b)")
# gh subcommands that write rather than read.
WRITES = re.compile(r"^gh\s+(issue|pr)\s+(comment|review|create|edit|close|reopen|ready|merge)\b")
# Issue and PR pages or API paths on GitHub.
GITHUB_THREAD = re.compile(r"github\.com/(repos/)?[^/\s]+/[^/\s]+/(issues|pulls?)(/|\b)")
# Commands that download a URL.
FETCHERS = re.compile(r"^(curl|wget|http|https|xh|lynx|w3m)\s")
# Split a shell command into simple commands, roughly.
SEPARATORS = re.compile(r"\|\||&&|[;|&\n()`]|\$\(")


def blocked_command(command: str) -> bool:
    parts = [part.strip() for part in SEPARATORS.split(command)]
    # A gh call that reads, anywhere in the command, plus a read word anywhere:
    # the whole command is checked because quoted queries span separators.
    gh_reads = any(re.match(r"^gh\s", p) and not WRITES.match(p) for p in parts)
    if gh_reads and READS.search(command):
        return True
    # curl, wget and friends on an issue or PR.
    return any(FETCHERS.match(p) and GITHUB_THREAD.search(p) for p in parts)


def blocked_url(url: str) -> bool:
    return bool(GITHUB_THREAD.search(url))


def main() -> int:
    event = json.load(sys.stdin)
    tool = event.get("tool_name")
    tool_input = event.get("tool_input") or {}
    if tool == "Bash" and blocked_command(tool_input.get("command", "")):
        print(ADVICE, file=sys.stderr)
        return 2  # 2 blocks the tool call and shows stderr to the agent
    if tool == "WebFetch" and blocked_url(tool_input.get("url", "")):
        print(ADVICE, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
