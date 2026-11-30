# Active work

## Current objective

Get shelf ready for book clubs (S7). Start by versioning the file format (C2),
then add tags (C1). Meanwhile, learn the parallel-agents flow.

## Next step

C2: version the file format. It needs a GitHub issue first, and only the
maintainer creates issues.

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| S1: filter `list` by status | #1 | #3 | Open, waiting for review | Review, then merge |
| S3: reading stats | #4 | #6 | Open, waiting for review | Review, then merge |
| S6: validate `add` + Stop hook | none (#5 closed as duplicate) | #7 | Open, waiting for review | Review, then merge |
| S2: search by title or author | #2 | none | Not started | Decide when to start |
| C2: versioned file format | none yet | none | Next ([D-0001](decisions/D-0001-storage-change-order.md)) | Maintainer opens the issue |
| C1: tags (file format version 3) | none yet | none | Can run in parallel; merges after C2 ([D-0001](decisions/D-0001-storage-change-order.md)) | Issue opened; before merge: C2 merged, then merge `origin/main`, adapt to v2, become v3 with migration |

## Blockers

- S1, S3 and S6 can't merge until the maintainer reviews them.
- C2 and C1 can't start until they have GitHub issues.
- PR #7 closes no issue. Accepted as an exception for now: Lab 5 creates
  the S6 issue and closes it with a link to PR #7.
- The Stop hook only exists on PR #7's branch until that merges.

## Links

- Decisions: [`kb/decisions/`](decisions/) ([D-0001](decisions/D-0001-storage-change-order.md): C2 before C1)
- Agent contract: [`AGENTS.md`](../AGENTS.md)
- Issues: https://github.com/guillelpnz/shelf/issues
- Pull requests: https://github.com/guillelpnz/shelf/pulls
