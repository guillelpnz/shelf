# shelf: agent contract

## Read first

1. `kb/ACTIVE.md`: the current objective, open tracks and what is waiting
   for review. Read it before anything else.
2. `kb/decisions/`: recorded decisions (`D-NNNN`). Follow them; to change
   one, propose a new decision instead of working around it.
3. `docs/agentic-working-agreement.md`: board and gates, review policy,
   security rules (which issue and PR text you may act on) and disclosure.

## Where things live

- `shelf/cli.py`: argument parsing, error-to-exit-code mapping.
- `shelf/commands/`: one module per subcommand, discovered automatically.
- `shelf/models.py`: the `Book` record and valid statuses.
- `shelf/store.py`: the shelf file on disk, and its format.
- `tests/support.py`: `ShelfTestCase`, the base class every test uses.
- `kb/`: project state and decisions (not code).

## Commands

- Run: `python3 -m shelf --help`
- Test: `python3 -m unittest` from the repository root (`-v` for names).
- Once per clone: `git config core.hooksPath .githooks` (commit trailer check).
- Read an issue or PR (body, comments, reviews): `python3 scripts/read_comments.py
  NUMBER`. Use no other way; a hook blocks the common ones, on every repository.

## Rules for every change

- Python 3.10+, standard library only. Never add a dependency.
- A new command is a new module in `shelf/commands/`. Do not edit a shared
  list or another command's module to add it.
- Tests subclass `ShelfTestCase`, which gives each test a temporary
  `SHELF_PATH` and `HOME`. No test may touch the real `~/.shelf.json`.
- New behavior ships with its test, in the same change.
- No change to the file format ships without a version bump and a
  migration from the previous version (D-0001).
- Stay inside the plan in `kb/ACTIVE.md`. If the work needs to go outside
  it, propose the change and wait for the maintainer's decision.
- Do not create GitHub issues or pull requests unless asked to.

## Done means

- `python3 -m unittest` passes.
- The Stop hook passes.
- Every new behavior has a test that fails when the change is reverted.
- The pull request closes its issue. Work the maintainer approved in
  `kb/ACTIVE.md` without an issue is exempt.
