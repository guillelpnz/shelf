# Active work

State as of 2026-12-02, checked against GitHub.

## Current objective

Get shelf ready for book clubs (S7). Start by versioning the file format (C2),
then add tags (C1). Meanwhile, learn the parallel-agents flow.

## Next step

Start tracks A, B and C in parallel, each in its own worktree. See
[`tracks.md`](tracks.md).

## Active tracks

One row per track from [`tracks.md`](tracks.md), highest priority first.

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| C: versioned file format (priority 4.0) | C2 #14 | none | Not started | Start. Merges first ([D-0001](decisions/D-0001-storage-change-order.md)) |
| B: tags, file format version 3 (priority 3.0) | C1 #13 | none | Not started | Start in parallel with C. Before merge: C2 and S5 merged, then merge `origin/main`, adapt to v2, become v3 with migration ([D-0001](decisions/D-0001-storage-change-order.md)) |
| A: export, remove, search (priority 2.3) | S4 #9, then S5 #10, then S2 #2 | none | Not started | Start S4. One branch and PR per issue; S4 and S2 merge any time, S5 before C1 |

## Done

| Work | Issue | PR | Merged |
| --- | --- | --- | --- |
| S1: filter `list` by status | #1 | #3 | 2026-12-02 |
| S3: reading stats | #4 | #6 | 2026-12-02 |
| S6: validate `add` + Stop hook | #11 (closed with a link to #7; #5 closed as duplicate) | #7 | 2026-12-02 |
| Lab 4: agent contract and knowledge base | none | #8 | 2026-12-02 |

## Not ready

- S7 (#12), book clubs: needs a comment with questions and options, and a
  human decision, before it becomes issues.

## Blockers

- C1 (#13) can't merge until C2 (#14) is merged
  ([D-0001](decisions/D-0001-storage-change-order.md)) and S5 (#10) is merged
  (both change `shelf/store.py` near `add`).

## Follow-ups

- Export includes tags (S4 x C1): open the issue after C1 merges.

## Links

- Tracks and priorities: [`tracks.md`](tracks.md)
- Decisions: [`kb/decisions/`](decisions/) ([D-0001](decisions/D-0001-storage-change-order.md): C2 before C1)
- Agent contract: [`AGENTS.md`](../AGENTS.md)
- Issues: https://github.com/guillelpnz/shelf/issues
- Pull requests: https://github.com/guillelpnz/shelf/pulls
