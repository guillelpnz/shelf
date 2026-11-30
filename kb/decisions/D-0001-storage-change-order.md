---
id: D-0001
title: Version the file format (C2) before adding tags (C1)
status: accepted
decided_on: 2026-11-30
---

# D-0001: Version the file format (C2) before adding tags (C1)

## Context

Both C1 (tags) and C2 (versioned file format) change what shelf writes to
disk. The code has no way to tell one format from another:

- The file is a bare JSON list of book objects with no version field
  (`shelf/store.py:4`, read at `shelf/store.py:41-42`).
- `tests/test_store.py:29-36` pins that shape exactly: the top level must be
  a list (line 34) and each book must have exactly the fields `id`, `title`,
  `author`, `status`, `added_at` and `finished_at` (line 36). C1 adds a
  field and C2 changes the top level, so both issues must change this test.
- `Book.from_dict` builds a book with `cls(**data)` (`shelf/models.py:35`),
  so a file with a field the code doesn't know raises `TypeError`. A format
  change without a version and a migration breaks existing shelves.

## Options considered

1. **C1 first, then C2.** Tags ship on an unversioned file. C2 would then
   have to recognise two unversioned formats by guessing from their shape.
2. **C1 and C2 together, in one change.** One test change instead of two,
   but a bigger review, and C1 and C2 can't run as separate tracks.
3. **C2 first, then C1.** C2 gives the file a version and a migration from
   the current unversioned format. C1 then becomes version 3 with its own
   migration from version 2.

## Decision

Option 3: C2 merges first, then C1. The file must have a version before its
format changes, so no format change ships without a migration.

## Consequences

- This fixes the merge order, not the work order. C1 and C2 run as parallel
  tracks; C2 merges first.
- Once C2 is merged, C1 merges `origin/main` into its branch, adapts to
  version 2 and becomes version 3 with a migration from 2. Only then does
  C1 merge.
- The current unversioned file is version 1, C2 writes version 2, and C1
  writes version 3.
- Both PRs change `tests/test_store.py:29-36`, so C1 expects a conflict
  there when it merges `origin/main`. Each PR adds a test that loads a file
  in the previous format.
- From now on every format change bumps the version and ships a migration
  (rule in `AGENTS.md`).
