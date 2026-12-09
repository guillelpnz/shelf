#!/usr/bin/env python3
"""PreToolUse hook: agents read issue and PR comments only through the filter.

Rule: docs/agentic-working-agreement.md, section 3. Blocks Bash commands, web
fetches and GitHub MCP tool calls that would put issue or PR comments,
reviews or timelines in front of the agent unfiltered, and points to
scripts/read_comments.py, which keeps only trusted authors. Posting (gh pr
comment, gh pr review, MCP add_/create_ tools, ...) is not blocked.

Issue and PR pages are blocked on every repository, not just this one, on
purpose: an upstream issue thread is just as untrusted.

This guards against habit, not against an agent set on getting round it: a
command it doesn't recognise gets through. If the hook event can't be read,
it blocks (fails closed).

Works as a Claude Code PreToolUse hook for Bash, WebFetch and mcp__ tools.
Standard library only.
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
READS = re.compile(
    r"(--comments\b|\bcomments\b|\breviews\b|\blatestReviews\b|\btimeline\w*)",
    re.IGNORECASE,
)
# gh issue view / gh pr view with the short -c flag, alone or combined (-wc).
VIEW_SHORT_C = re.compile(r"^gh\s+(issue|pr)\s+view\b.*(?<!\S)-[A-Za-z]*c[A-Za-z]*(?!\S)")
# gh subcommands that write rather than read.
WRITES = re.compile(r"^gh\s+(issue|pr)\s+(comment|review|create|edit|close|reopen|ready|merge)\b")
# Issue and PR pages or API paths on GitHub.
GITHUB_THREAD = re.compile(
    r"github\.com/(repos/)?[^/\s]+/[^/\s]+/(issues|pulls?)(/|\b)", re.IGNORECASE
)
# Commands that download a URL.
FETCHERS = re.compile(r"^(curl|wget|http|https|xh|lynx|w3m)\s")
# Split a shell command into simple commands, roughly.
SEPARATORS = re.compile(r"\|\||&&|[;|&\n()`]|\$\(")
# What can come before the program name: VAR=value, env, command, exec, ...
PREFIX = re.compile(r"^(?:(?:[A-Za-z_][A-Za-z0-9_]*=\S*|env|command|exec|nohup|time)\s+)*")
# MCP tools that write rather than read.
MCP_WRITES = re.compile(r"^(add|create|post|reply|submit|update|delete|resolve|request)", re.IGNORECASE)


def normalize(part: str) -> str:
    """Drop leading VAR=value, env and the like, and a path before gh."""
    part = PREFIX.sub("", part.strip())
    return re.sub(r"^\S*/gh(?=\s)", "gh", part)


def blocked_command(command: str) -> bool:
    raw_parts = SEPARATORS.split(command)
    parts = [normalize(p) for p in raw_parts]
    if any(VIEW_SHORT_C.match(p) for p in parts):
        return True
    # A gh call that reads, plus a read word anywhere outside the gh calls
    # that write: quoted queries span separators, so look past the part.
    gh_reads = any(re.match(r"^gh\s", p) and not WRITES.match(p) for p in parts)
    if gh_reads:
        text = command
        for raw, part in zip(raw_parts, parts):
            if WRITES.match(part):
                text = text.replace(raw, " ")
        if READS.search(text):
            return True
    # curl, wget and friends on an issue or PR.
    return any(FETCHERS.match(p) and GITHUB_THREAD.search(p) for p in parts)


def blocked_url(url: str) -> bool:
    return bool(GITHUB_THREAD.search(url))


def blocked_mcp(tool: str, tool_input: dict) -> bool:
    """GitHub MCP tools that read comments, reviews or the timeline."""
    _, server, name = (tool.split("__", 2) + ["", ""])[:3]
    if "github" not in server.lower() or MCP_WRITES.match(name):
        return False
    # Some servers take the kind of read as an argument (issue_read, method
    # get_comments), so look at the arguments too.
    return bool(READS.search(name.replace("_", " ")) or READS.search(json.dumps(tool_input).replace("_", " ")))


def main() -> int:
    try:
        event = json.load(sys.stdin)
        tool = event.get("tool_name") or ""
        tool_input = event.get("tool_input") or {}
        if tool == "Bash":
            blocked = blocked_command(tool_input.get("command", ""))
        elif tool == "WebFetch":
            blocked = blocked_url(tool_input.get("url", ""))
        elif tool.startswith("mcp__"):
            blocked = blocked_mcp(tool, tool_input)
        else:
            blocked = False
    except Exception as error:  # fail closed: exit 1 would let the call run
        print(f"comment_guard.py could not read the hook event ({error}); blocking.", file=sys.stderr)
        return 2
    if blocked:
        print(ADVICE, file=sys.stderr)
        return 2  # 2 blocks the tool call and shows stderr to the agent
    return 0


if __name__ == "__main__":
    sys.exit(main())
