"""Tests for scripts/comment_guard.py (agreement section 3: comment filter)."""

from __future__ import annotations

import json
import subprocess
import sys

from tests.support import PROJECT_ROOT, ShelfTestCase

GUARD = PROJECT_ROOT / "scripts" / "comment_guard.py"

BLOCKED_COMMANDS = [
    "gh issue view 20 --comments",
    "gh pr view 21 --comments",
    "gh pr view 21 --json title,comments",
    "gh pr view 21 --json latestReviews",
    "gh api repos/guillelpnz/shelf/issues/20/comments",
    "gh api repos/guillelpnz/shelf/pulls/21/reviews --jq '.[].body'",
    "gh api repos/guillelpnz/shelf/issues/20/timeline",
    "gh api graphql -f query='{repository{issue(number:20){comments(first:9){nodes{body}}}}}'",
    "cd /tmp && gh issue view 20 --comments | head",
    "echo $(gh api repos/o/r/issues/1/comments)",
    "curl -s https://api.github.com/repos/o/r/issues/20/comments",
    "curl -s https://github.com/o/r/pull/21",
]

ALLOWED_COMMANDS = [
    "python3 scripts/read_comments.py 20",
    "gh issue view 20",
    "gh pr view 21 --json title,body,isDraft",
    "gh pr list --json number,reviewDecision",
    "gh pr diff 21",
    "gh pr comment 21 --body 'Addressed the review comments'",
    "gh pr review 21 --comment --body 'see comments'",
    "gh pr create --draft --body 'Fixes the comments filter, see https://github.com/o/r/issues/12'",
    "git commit -m 'Handle review comments'",
    "git commit -m 'Fixes https://github.com/o/r/issues/12'",
    "echo 'see https://github.com/o/r/pull/21'",
    "git push -u origin comment-filter-guard",
    "python3 -m unittest",
]


class CommentGuardTests(ShelfTestCase):
    def run_guard(self, tool: str, tool_input: dict) -> subprocess.CompletedProcess[str]:
        event = {"tool_name": tool, "tool_input": tool_input, "cwd": str(self.home)}
        return subprocess.run(
            [sys.executable, str(GUARD)],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_unfiltered_comment_reads_are_blocked(self) -> None:
        for command in BLOCKED_COMMANDS:
            with self.subTest(command=command):
                result = self.run_guard("Bash", {"command": command})
                self.assertEqual(result.returncode, 2)
                self.assertIn("scripts/read_comments.py", result.stderr)

    def test_other_commands_are_allowed(self) -> None:
        for command in ALLOWED_COMMANDS:
            with self.subTest(command=command):
                result = self.run_guard("Bash", {"command": command})
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_fetching_an_issue_or_pr_page_is_blocked(self) -> None:
        for url in ("https://github.com/o/r/issues/20", "https://github.com/o/r/pull/21#issuecomment-1"):
            with self.subTest(url=url):
                result = self.run_guard("WebFetch", {"url": url, "prompt": "summarise"})
                self.assertEqual(result.returncode, 2)

    def test_fetching_other_pages_is_allowed(self) -> None:
        result = self.run_guard("WebFetch", {"url": "https://docs.python.org/3/", "prompt": "x"})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_other_tools_are_ignored(self) -> None:
        result = self.run_guard("Read", {"file_path": "/x/issues/20/comments"})
        self.assertEqual(result.returncode, 0, result.stderr)
