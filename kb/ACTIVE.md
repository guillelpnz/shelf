# Active work

State as of 2026-12-03, checked against GitHub.

## Current objective

Get shelf ready for book clubs (S7). The file format is versioned (C2,
version 2); tags (C1) are next and become version 3.

## Next step

Review C1 (#18) before merging it (Lab 7), including whether `_v2_to_v3`
should keep tags already present in a record. Then merge it.

## Active tracks

One row per track from [`tracks.md`](tracks.md), highest priority first.

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| B: tags, file format version 3 (priority 3.0) | C1 #13 | #18 | Ready for review; C2 and S5 merged into the branch | Review (Lab 7), then merge |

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

## Not ready

- S7 (#12), book clubs: needs a comment with questions and options, and a
  human decision, before it becomes issues.

## Blockers

None.

## Follow-ups

- Export includes tags (S4 x C1): open the issue after C1 merges.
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
