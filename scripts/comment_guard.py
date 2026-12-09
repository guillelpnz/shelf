#!/usr/bin/env python3
"""PreToolUse hook: agents read issue and PR comments only through the filter.

Rule: docs/agentic-working-agreement.md, section 3. Blocks Bash commands, web
fetches and GitHub MCP tool calls that would put issue or PR comments,
reviews or timelines in front of the agent unfiltered, and points to
scripts/read_comments.py, which keeps only trusted authors. Posting is not
blocked: gh issue/pr comment and review, gh api with a write method or
fields, and MCP add_/create_/..._write tools.

Issue, PR and discussion pages are blocked on every repository, not just
this one, on purpose: an upstream thread is just as untrusted. MCP tools are
checked only on servers whose name contains "github".

This guards against habit, not against an agent set on getting round it: a
command it doesn't recognise gets through. If the hook event can't be read,
it blocks (fails closed). A hook timeout is not covered: Claude Code may run
the call anyway.

Works as a Claude Code PreToolUse hook for Bash, WebFetch and mcp__ tools.
Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from urllib.parse import unquote

ADVICE = (
    "Blocked by scripts/comment_guard.py: issue and PR comments are read only "
    "through `python3 scripts/read_comments.py NUMBER`, which drops untrusted "
    "authors (docs/agentic-working-agreement.md, section 3). If this command "
    "doesn't read comments, a word in it may have matched: split it up."
)

# Words that mean "this reads comments, reviews or the timeline", also inside
# GraphQL names such as latestOpinionatedReviews or timelineItems.
READS = re.compile(r"(comments|reviews)\b|timeline", re.IGNORECASE)
# gh issue view / gh pr view with the short -c flag, alone or combined (-wc).
VIEW_SHORT_C = re.compile(r"^gh\s+(issue|pr)\s+view\b.*(?<!\S)-[A-Za-z]*c[A-Za-z]*(?!\S)")
# gh subcommands that write rather than read.
WRITES = re.compile(r"^gh\s+(issue|pr)\s+(comment|review|create|edit|close|reopen|ready|merge)\b")
# A GraphQL query read from a file can't be checked.
GRAPHQL_FILE = re.compile(r"^gh\s+api\s+.*\bgraphql\b.*query=@")
# Issue, PR and discussion pages or API paths on GitHub.
GITHUB_THREAD = re.compile(
    r"github\.com/(repos/)?[^/\s]+/[^/\s]+/(issues|pulls?|discussions)(/|\b)", re.IGNORECASE
)
# Commands that download a URL.
FETCHERS = re.compile(r"^(curl|wget|http|https|xh|lynx|w3m)\s")
# sh -c '...': the quoted script is checked too.
SHELL_C = re.compile(r"^(?:ba|z|da)?sh\s+-c\s+(['\"])(.*)\1\s*$", re.DOTALL)
# What can come before the program name: VAR=value, env, timeout 60, xargs ...
PREFIX = re.compile(
    r"^(?:(?:[A-Za-z_][A-Za-z0-9_]*=\S*|env(?:\s+-\S+)*|command|exec|nohup|time"
    r"|nice(?:\s+-n\s*\S+|\s+-\S+)*|stdbuf(?:\s+-\S+)*|g?timeout(?:\s+-\S+)*\s+\S+"
    r"|xargs(?:\s+-\S+(?:\s+\d+)?)*)\s+)*"
)
# MCP tools that write rather than read.
MCP_WRITES = re.compile(r"^(add|create|post|reply|submit|update|delete|resolve|request)|_write$", re.IGNORECASE)
WRITE_METHODS = {"POST", "PATCH", "PUT", "DELETE"}


def split_commands(command: str) -> list[str]:
    """Split a shell command into simple commands, keeping quoted text whole.

    $( and backticks start a new command even inside double quotes.
    """
    parts: list[str] = []
    buf: list[str] = []
    quote = None
    i = 0

    def cut() -> None:
        parts.append("".join(buf))
        buf.clear()

    while i < len(command):
        c = command[i]
        if quote == "'":
            quote = None if c == "'" else quote
            buf.append(c)
            i += 1
        elif quote == '"' and c == "\\":
            buf.append(command[i : i + 2])
            i += 2
        elif quote == '"' and c == '"':
            quote = None
            buf.append(c)
            i += 1
        elif command.startswith("$(", i):
            cut()
            i += 2
        elif c == "`":
            cut()
            i += 1
        elif quote == '"':
            buf.append(c)
            i += 1
        elif c in "'\"":
            quote = c
            buf.append(c)
            i += 1
        elif command.startswith(("&&", "||"), i):
            cut()
            i += 2
        elif c in ";|&\n()":
            cut()
            i += 1
        else:
            buf.append(c)
            i += 1
    cut()
    return [p.strip() for p in parts if p.strip()]


def normalize(part: str) -> str:
    """Drop leading VAR=value, env, timeout and the like, and a path before gh."""
    part = PREFIX.sub("", part.strip())
    return re.sub(r"^\S*/gh(?=\s)", "gh", part)


def gh_writes(part: str) -> bool:
    if WRITES.match(part):
        return True
    if not re.match(r"^gh\s+api\b", part):
        return False
    if re.search(r"\bgraphql\b", part):
        return bool(re.search(r"\bmutation\b", part))
    method = re.search(r"(?:-X|--method)[\s=]*([A-Za-z]+)", part)
    if method:
        return method.group(1).upper() in WRITE_METHODS
    # gh api sends a POST when given fields and no method.
    return bool(re.search(r"(?<!\S)(-f|-F|--field|--raw-field)(?=\s|\S)", part))


def blocked_command(command: str, depth: int = 0) -> bool:
    for raw in split_commands(command):
        part = normalize(raw)
        inner = SHELL_C.match(part)
        if inner and depth < 3 and blocked_command(inner.group(2), depth + 1):
            return True
        if re.match(r"^gh\s", part):
            if gh_writes(part):
                continue
            if VIEW_SHORT_C.match(part) or READS.search(part) or GRAPHQL_FILE.match(part):
                return True
        elif FETCHERS.match(part) and GITHUB_THREAD.search(unquote(part)):
            return True  # curl, wget and friends on an issue or PR
    return False


def blocked_url(url: str) -> bool:
    return bool(GITHUB_THREAD.search(unquote(url)))


def blocked_mcp(tool: str, tool_input: dict) -> bool:
    """GitHub MCP tools that read comments, reviews or the timeline."""
    _, server, name = (tool.split("__", 2) + ["", ""])[:3]
    if "github" not in server.lower() or MCP_WRITES.search(name):
        return False
    # Some servers take the kind of read as a method (issue_read, get_comments).
    method = str(tool_input.get("method", ""))
    return bool(READS.search(name.replace("_", " ")) or READS.search(method.replace("_", " ")))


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
