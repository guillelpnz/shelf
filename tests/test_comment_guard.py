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
    "gh issue view 20 -c",
    "gh pr view 21 -c",
    "gh pr view 21 -wc",
    "GH_PAGER=cat gh issue view 20 --comments",
    "env gh api repos/o/r/issues/20/comments",
    "NO_COLOR=1 env gh pr view 21 --comments",
    "/opt/homebrew/bin/gh pr view 21 --comments",
    "gh api graphql -f query='{repository{issue(number:20){timelineItems(first:9){nodes{... on IssueComment{body}}}}}}'",
    "curl -s https://API.GitHub.com/repos/o/r/issues/20/comments",
    "timeout 60 gh pr view 21 --comments",
    "gtimeout 60 gh issue view 20 --comments",
    "nice -n 5 gh issue view 20 --comments",
    "xargs -I{} gh issue view {} --comments <<< 20",
    "bash -c 'gh issue view 20 --comments'",
    'sh -c "gh api repos/o/r/issues/20/comments"',
    "gh api graphql -f query='{repository{pullRequest(number:1){latestOpinionatedReviews(first:9){nodes{body}}}}}'",
    "gh api graphql -f query=@comments.graphql",
    "gh api --method GET repos/o/r/issues/20/comments -f per_page=100",
    'echo "$(gh api repos/o/r/issues/20/comments)"',
    "curl -s https://github.com/o/r/%69ssues/1",
    "curl -s https://github.com/o/r/discussions/5",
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
    "gh pr comment 21 --body 'fixed the comments' && gh pr view 21",
    "gh pr checks 21",
    "gh issue view 20 -R guillelpnz/shelf",
    "gh api -X POST repos/o/r/issues/21/comments -f body=Done",
    "gh api repos/o/r/pulls/21/comments/99/replies -f body=Fixed",
    "gh api -X POST repos/o/r/pulls/21/reviews -f event=COMMENT",
    'git commit -m "Address review comments" && git push && gh pr checks 21',
    'gh pr create --body "Fixes it; handles review comments" && gh pr view --json url',
    "gh pr view 21 --json url,isDraft",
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
        for url in (
            "https://github.com/o/r/issues/20",
            "https://github.com/o/r/pull/21#issuecomment-1",
            "https://GitHub.com/o/r/issues/20",
            "https://github.com/o/r/%69ssues/1",
            "https://github.com/o/r/discussions/5",
        ):
            with self.subTest(url=url):
                result = self.run_guard("WebFetch", {"url": url, "prompt": "summarise"})
                self.assertEqual(result.returncode, 2)

    def test_fetching_other_pages_is_allowed(self) -> None:
        result = self.run_guard("WebFetch", {"url": "https://docs.python.org/3/", "prompt": "x"})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_github_mcp_reads_are_blocked(self) -> None:
        calls = [
            ("mcp__github__get_issue_comments", {"owner": "o", "repo": "r", "issue_number": 20}),
            ("mcp__github__get_pull_request_reviews", {"pullNumber": 21}),
            ("mcp__claude_ai_Github_MCP_temporal__issue_read", {"method": "get_comments", "issue_number": 20}),
            ("mcp__github__pull_request_read", {"method": "get_review_comments", "pullNumber": 21}),
        ]
        for tool, tool_input in calls:
            with self.subTest(tool=tool):
                result = self.run_guard(tool, tool_input)
                self.assertEqual(result.returncode, 2)

    def test_github_mcp_writes_and_other_servers_are_allowed(self) -> None:
        calls = [
            ("mcp__github__add_issue_comment", {"issue_number": 20, "body": "see comments"}),
            ("mcp__github__create_pull_request_review", {"pullNumber": 21, "body": "reviews"}),
            ("mcp__github__get_issue", {"issue_number": 20}),
            ("mcp__github__pull_request_review_write", {"body": "Addressed all review comments"}),
            ("mcp__github__issue_write", {"body": "see comments"}),
            ("mcp__github__search_issues", {"query": "repo:o/r comments:>3"}),
            ("mcp__claude_ai_Claude_Docs__read_comments", {"id": "x"}),
        ]
        for tool, tool_input in calls:
            with self.subTest(tool=tool):
                result = self.run_guard(tool, tool_input)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_malformed_event_fails_closed(self) -> None:
        result = subprocess.run(
            [sys.executable, str(GUARD)], input="not json", capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 2)

    def test_other_tools_are_ignored(self) -> None:
        result = self.run_guard("Read", {"file_path": "/x/issues/20/comments"})
        self.assertEqual(result.returncode, 0, result.stderr)
