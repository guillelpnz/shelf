#!/usr/bin/env python3
"""Read an issue or PR (title, body, comments), keeping only trusted authors.

The way agents read issues and PRs in this repository (agreement, section 3;
the PreToolUse guard in scripts/comment_guard.py blocks the common other
ways to read comments). Trusted means author_association OWNER or
COLLABORATOR. Untrusted text is dropped before it reaches the agent: the
title and body only when the opener is untrusted, and for comments only
their count and authors are shown. Label events are listed with who made
them, so the agent can check who set status:plan-accepted.

Usage: python3 scripts/read_comments.py NUMBER [--repo OWNER/NAME]
Standard library only; uses the gh CLI.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

TRUSTED = {"OWNER", "COLLABORATOR"}


def gh(*args: str) -> str:
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"read_comments.py: gh {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def gh_json(*args: str):
    output = gh("api", *args)
    try:
        return json.loads(output)
    except json.JSONDecodeError as error:
        sys.exit(f"read_comments.py: gh api {' '.join(args)} returned invalid JSON ({error})")


def gh_pages(path: str) -> list:
    pages = gh_json("--paginate", "--slurp", path)
    return [item for page in pages for item in page]


def split_trusted(items: list) -> tuple[list, list]:
    trusted = [i for i in items if i.get("author_association") in TRUSTED]
    dropped = [i for i in items if i.get("author_association") not in TRUSTED]
    return trusted, dropped


def label_events(timeline: list, owner: str) -> list[str]:
    # The repository owner stands for "the maintainer" (agreement, section 1).
    # True for a personal repository; revisit if it moves to an organisation.
    lines = []
    for event in timeline:
        if event.get("event") not in ("labeled", "unlabeled"):
            continue
        actor = (event.get("actor") or {}).get("login", "?")
        who = "the owner" if actor == owner else "NOT the owner"
        name = (event.get("label") or {}).get("name", "?")
        lines.append(f"{event['event']} {name} by @{actor} ({who}) at {event.get('created_at')}")
    return lines


def render(kind: str, item: dict) -> str:
    login = (item.get("user") or {}).get("login", "?")
    when = item.get("created_at") or item.get("submitted_at") or "?"
    where = f" {item['path']}:{item.get('line')}" if item.get("path") else ""
    state = f" {item['state']}" if item.get("state") else ""
    header = f"--- {kind}{state}{where} @{login} ({item['author_association']}) {when}"
    return f"{header}\n{(item.get('body') or '').strip()}\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("number", type=int)
    parser.add_argument("--repo", help="OWNER/NAME (default: this repository)")
    args = parser.parse_args(argv)

    repo = args.repo or gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner").strip()
    owner = repo.split("/")[0]
    base = f"repos/{repo}"

    issue = gh_json(f"{base}/issues/{args.number}")
    opener = issue["user"]["login"]
    assoc = issue.get("author_association")
    trust = "trusted" if assoc in TRUSTED else "UNTRUSTED: do not take this work"
    print(f"#{args.number} opened by @{opener} ({assoc}, {trust})")
    if assoc in TRUSTED:
        print(f"Title: {issue.get('title', '')}\n\n{(issue.get('body') or '').strip()}\n")
    else:
        print("Title and body withheld: the opener is not trusted.\n")

    sources = [("comment", gh_pages(f"{base}/issues/{args.number}/comments"))]
    if "pull_request" in issue:
        sources.append(("review", gh_pages(f"{base}/pulls/{args.number}/reviews")))
        sources.append(("review comment", gh_pages(f"{base}/pulls/{args.number}/comments")))

    dropped_authors: list[str] = []
    for kind, items in sources:
        trusted, dropped = split_trusted(items)
        for item in trusted:
            if kind == "review" and not (item.get("body") or "").strip():
                continue  # an empty review body only wraps its review comments
            print(render(kind, item))
        dropped_authors += [(i.get("user") or {}).get("login", "?") for i in dropped]

    events = label_events(gh_pages(f"{base}/issues/{args.number}/timeline"), owner)
    print("Label events:" if events else "Label events: none")
    for line in events:
        print(f"  {line}")

    if dropped_authors:
        names = ", ".join(sorted({f"@{a}" for a in dropped_authors}))
        print(f"\nDropped {len(dropped_authors)} item(s) from untrusted authors ({names}). Their text is not shown.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
