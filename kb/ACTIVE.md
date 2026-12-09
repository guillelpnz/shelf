# Active work

State as of 2026-12-09, checked against GitHub.

## Current objective

Get shelf ready for book clubs (S7). The file format is versioned and books
have tags (file format version 3, C2 then C1).

## Next step

Prepare S7 (#12): post the questions and options as a comment and get a
human decision before splitting it into issues.

## Active tracks

One row per track from [`tracks.md`](tracks.md), highest priority first.

Every planned track has merged.

Outside the tracks, approved by the maintainer on 2026-12-09:

- Lab 9: team working agreement for coding agents
  (`docs/agentic-working-agreement.md`) plus one deterministic check for one
  of its rules. Branch `lab-9-working-agreement`, no issue.
- Comment-filter guard: a PreToolUse hook that blocks reading issue and PR
  comments except through `scripts/read_comments.py`, which keeps only
  trusted authors (closes an OPEN line in the agreement, section 3). Branch
  `comment-filter-guard`, stacked on Lab 9, no issue.

## Done

| Work | Issue | PR | Merged |
| --- | --- | --- | --- |
| S1: filter `list` by status | #1 | #3 | 2026-12-02 |
| S3: reading stats | #4 | #6 | 2026-12-02 |
| S6: validate `add` + Stop hook | #11 (closed with a link to #7; #5 closed as duplicate) | #7 | 2026-12-02 |
| Lab 4: agent contract and knowledge base | none | #8 | 2026-12-02 |
| S4: export as CSV or Markdown | #9 | #15 | 2026-12-03 |
| S5: remove a book | #10 | #16 | 2026-12-03 |
| S2: search by title or author | #2 | #17 | 2026-12-03 |
| C2: versioned file format (version 2) | #14 | #19 | 2026-12-03 |
| C1: tags, file format version 3 (reviewed in two rounds, ledger on the PR) | #13 | #18 | 2026-12-04 |

## Not ready

- S7 (#12), book clubs: needs a comment with questions and options, and a
  human decision, before it becomes issues.

## Blockers

None.

## Follow-ups

- Export includes tags (S4 x C1): C1 has merged, issue not opened yet.
- [#20](https://github.com/guillelpnz/shelf/issues/20): follow-ups deferred
  from the review of #18 (tag characters, hand-edited tags, `lower` vs
  `casefold`, the version type check, `from_dict` requiring every field, the
  duplicated blank-tag rule).
- Malformed shelf files (no `version` or `books`, invalid JSON, `books` not a
  list, an object with `"version": 1`) fail with a `ShelfError`: from #19,
  issue not opened yet.
- Export and search edge cases (line breaks in Markdown, a backslash before a
  pipe, `shelf search ""`): from #15 and #17, issue not opened yet.

## Links

- Tracks and priorities: [`tracks.md`](tracks.md)
- Decisions: [`kb/decisions/`](decisions/) ([D-0001](decisions/D-0001-storage-change-order.md): C2 before C1)
- Agent contract: [`AGENTS.md`](../AGENTS.md)
- Issues: https://github.com/guillelpnz/shelf/issues
- Pull requests: https://github.com/guillelpnz/shelf/pulls
