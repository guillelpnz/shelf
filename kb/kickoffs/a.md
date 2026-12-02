# Kickoff: Track A (S4 #9, then S5 #10, then S2 #2)

## Goal

Ship three small commands, one after the other, in one worktree:
`shelf export` (S4, #9), `shelf remove` (S5, #10) and `shelf search` (S2, #2).
One branch and one pull request per issue, each closing its issue. Two other
sessions run at the same time: Track B (C1 tags, #13) and Track C (C2 file
version, #14).

## What I already checked (don't re-derive)

Checked on `main` at `e947972`, 2026-12-02.

- Commands are discovered automatically: `shelf/commands/__init__.py:18-21`
  imports every module in the package and calls its `register(subparsers)`. A
  new command is a new file. Nothing else needs to change to add it.
- A command's handler gets `(args, store)` and returns the exit code.
  `shelf/cli.py:31-36` turns a `ShelfError` into `shelf: error: …` on stderr
  and exit code 1. argparse usage errors exit with 2.
- `Store` lives in `shelf/store.py:34-66`: `load` (38-42), `save` (44-50),
  `add` (52-59), `move` (61-66). `find(books, book_id)` (69-73) raises
  `BookNotFound` (23-25), whose message is exactly `no book with id 42`.
- The book line is `Book.__str__` in `shelf/models.py:37-38`:
  `#3 [to-read] Dune by Frank Herbert`. `Book.to_dict` is `asdict` (30-31).
  `STATUSES` is at `shelf/models.py:8`.
- `shelf list` prints `str(book)` in id order (`shelf/commands/list_books.py:29-30`).
- Tests subclass `ShelfTestCase` (`tests/support.py:15-43`). `self.shelf(...)`
  runs the real CLI with a temporary `SHELF_PATH` and `HOME` (30-35). To set
  up a shelf with chosen data, write the file directly, as
  `tests/test_stats.py:85-88` does.
- The issues are fully specified for this work: #9, #10 and #2 have no open
  questions that block implementation (see the exceptions below).

## Do this first: prove the premise

Before writing code for each issue:

1. `gh issue view <N>`: the issue is open and its criteria match this prompt.
2. The command doesn't exist yet: `python3 -m shelf export --format csv` (and
   later `remove 1`, `search x`) exits with 2, `invalid choice`.
3. For S5: `grep -n "def remove" shelf/store.py` finds nothing.

If any of these is false, stop and report.

## Decisions already made (don't re-open them)

- Order: S4, then S5, then S2. Each branch starts from `origin/main`, not from
  the previous branch.
- S4 writes a fixed list of columns. It doesn't build rows from
  `Book.to_dict()`, so a new `Book` field (C1 adds `tags`) neither adds a
  column nor makes `csv.DictWriter` fail. Tags in export are a later
  follow-up issue; don't add them.
- S5 adds `Store.remove(book_id)` to `shelf/store.py`, placed directly after
  `move` (after line 66), not between `add` and `move`. It is Track A's only
  change to `shelf/store.py`. It uses `find`, so an unknown id raises
  `BookNotFound`. Track A doesn't touch `shelf/models.py`.
- S2 matches on the `title` and `author` fields, never on `str(book)`, so tags
  don't become searchable after C1. Matching ignores case (`str.casefold`).
  It doesn't ignore accents: `GARCIA` doesn't have to find `García`.
- One issue, one branch, one PR. Don't combine or split issues.

## Scope, and "report, don't fix"

Only the acceptance criteria of #9, #10 and #2. If you see a bug or a gap
outside them (in other commands, the store, the tests or `kb/`), write it in
your report. Don't fix it, and don't open issues.

## Repo rules that will fail the build

- `python3 -m unittest` must pass. A Stop hook (`.claude/settings.json`,
  `scripts/stop_gate.py`) runs it when you try to finish and blocks you while
  it fails. Fix the code, never skip, delete or weaken a test.
- Python 3.10+ and the standard library only. No dependencies.
- A new command is a new module in `shelf/commands/`. Don't edit
  `shelf/commands/__init__.py` or another command's module.
- Tests subclass `ShelfTestCase`. No test touches the real `~/.shelf.json`.
- Every new behavior has a test that fails when the change is reverted.

## Environment notes

- Worktree: `/Users/guille/code/shelf-a`. Create it with
  `git -C /Users/guille/code/shelf fetch origin` and
  `git -C /Users/guille/code/shelf worktree add ../shelf-a -b s4-export origin/main`.
  For the next issues, in the same worktree:
  `git switch -c s5-remove origin/main`, then `git switch -c s2-search origin/main`.
- Branches: `s4-export`, `s5-remove`, `s2-search`.
- Manual runs use your own shelf file. Shell variables don't persist between
  commands, so prefix each one:
  `SHELF_PATH="$TMPDIR/shelf-a.json" python3 -m shelf list`.
  Never run `shelf` without `SHELF_PATH`.
- Don't edit `kb/`; the maintainer owns it.

## Coordination with the other tracks

- Track C (C2, #14) rewrites `Store.load` and `Store.save` and the file
  format. Your code only calls `load` and `save`, so it keeps working.
- Track B (C1, #13) changes `Store.add`, `Book` and `Book.__str__`. S5 must
  merge before C1, because both change `shelf/store.py` near `add`. S4 and S2
  can merge at any time.
- After C1, `str(book)` may show tags. Your tests use books without tags, so
  they don't depend on that.

## If you find yourself making design decisions, stop and report

For example: a message or exit code the issue doesn't give, a Markdown rule
for line breaks in a title (S4 only defines `|`), Unicode normalization for
S2, or any change outside the files listed here. Stop, describe the options
with your recommendation, and wait.

## Done when (each issue)

- Every acceptance criterion has a test, and each new test fails when the
  change is reverted (check it: revert the source change, run the tests, restore).
- `python3 -m unittest` passes and the Stop hook passes.
- The branch is pushed and a PR is open whose body says `Closes #N`.
  Don't merge it.

## Report back

For each PR: its URL, each acceptance criterion with the test that covers
it, the result of the revert check, every file changed, and anything you
reported instead of fixing. Then move to the next issue.
