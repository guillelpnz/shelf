"""Tests for .githooks/commit-msg (agreement section 4: AI trailer)."""

from __future__ import annotations

import os
import subprocess
import sys

from tests.support import PROJECT_ROOT, ShelfTestCase

HOOK = PROJECT_ROOT / ".githooks" / "commit-msg"
TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"


class CommitMsgHookTests(ShelfTestCase):
    def run_hook(self, message: str, agent: bool) -> subprocess.CompletedProcess[str]:
        message_file = self.home / "COMMIT_EDITMSG"
        message_file.write_text(message, encoding="utf-8")
        env = {
            k: v
            for k, v in os.environ.items()
            if k != "CLAUDECODE" and not k.startswith("GIT_")
        }
        env["HOME"] = str(self.home)
        if agent:
            env["CLAUDECODE"] = "1"
        return subprocess.run(
            [sys.executable, str(HOOK), str(message_file)],
            cwd=self.home,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_agent_commit_without_trailer_is_rejected(self) -> None:
        result = self.run_hook("Add search\n\nSearch by title.\n", agent=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Co-Authored-By", result.stderr)

    def test_agent_commit_with_trailer_passes(self) -> None:
        result = self.run_hook(f"Add search\n\nSearch by title.\n\n{TRAILER}\n", agent=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_trailer_in_the_body_does_not_count(self) -> None:
        message = f"Add search\n\n{TRAILER}\nwas forgotten last time, so this\nexplains it.\n"
        result = self.run_hook(message, agent=True)
        self.assertEqual(result.returncode, 1)

    def test_empty_trailer_is_rejected(self) -> None:
        result = self.run_hook("Add search\n\nCo-Authored-By:\n", agent=True)
        self.assertEqual(result.returncode, 1)

    def test_trailer_only_in_a_comment_line_does_not_count(self) -> None:
        result = self.run_hook(f"Add search\n\n# {TRAILER}\n", agent=True)
        self.assertEqual(result.returncode, 1)

    def test_lowercase_trailer_key_passes(self) -> None:
        result = self.run_hook(f"Add search\n\n{TRAILER.lower()}\n", agent=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_commit_outside_an_agent_session_is_not_checked(self) -> None:
        result = self.run_hook("Fix typo\n", agent=False)
        self.assertEqual(result.returncode, 0, result.stderr)
