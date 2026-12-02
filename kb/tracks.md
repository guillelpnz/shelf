# Tracks

State as of 2026-12-02, from the open issues on GitHub. A track is work one
session does in one worktree. One branch and one PR per issue. Merge order
follows [D-0001](decisions/D-0001-storage-change-order.md).

## Merge order

An arrow means "merges before". S4 and S2 can merge at any time.

```mermaid
flowchart LR
  subgraph A["Track A"]
    S4["S4 #9 export"]
    S5["S5 #10 remove"]
    S2["S2 #2 search"]
  end
  C2["Track C: C2 #14 version 2"] --> C1["Track B: C1 #13 tags, version 3"]
  S5 --> C1
```

## Tracks

Priority = (value + time criticality + risk reduction) / effort, each 1 to 5.

| Track | Issues | Value | Time | Risk | Effort | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| C | C2 #14 | 2 | 5 | 5 | 3 | **4.0** |
| B | C1 #13 | 4 | 3 | 2 | 3 | **3.0** |
| A | S4 #9, S5 #10, S2 #2 | 3 | 2 | 2 | 3 | **2.3** |

**Track C: C2 (#14).** Owns `shelf/store.py` (`load`, `save`, migration from
version 1), `shelf/models.py` (`SCHEMA_VERSION`), `tests/test_store.py` and a
version 1 fixture. Merges first.
- Value 2: people see no new command, only safer files.
- Time 5: C1 and S7 wait on it, and it is the next step in D-0001.
- Risk 5: every later format change depends on having a version and a migration.
- Effort 3: a medium change to load and save, with fixtures and per-version tests.

**Track B: C1 (#13).** Owns `shelf/models.py` (`tags`, `Book.__str__`),
`shelf/store.py` (`add`, migration from version 2), `shelf/commands/add.py`,
`shelf/commands/list_books.py`, `tests/test_store.py`, `tests/test_cli.py`
and a version 2 fixture. Merges after C2 and after S5: merge `origin/main`,
adapt to version 2, become version 3 with a migration from version 2.
- Value 4: tags are the first visible step toward book clubs.
- Time 3: on the objective's path, but it can't merge before C2.
- Risk 2: it adds a format change, and its migration tests keep old shelves loading.
- Effort 3: a new field across the model, two commands and a migration.

**Track A: S4, S5, S2.** One after the other, in that order, in one worktree.
Owns `shelf/commands/export.py`, `remove.py` and `search.py`, and
`tests/test_export.py`, `test_remove.py` and `test_search.py`. Its only change
to `shelf/store.py` is S5's `Store.remove`, and it doesn't touch
`shelf/models.py`. S4 and S2 merge at any time. S5 merges before C1, because
both change `shelf/store.py` near `add`. The CSV export uses a fixed list of
columns, so C1's `tags` field doesn't break it.
- Value 3: three everyday conveniences: export, remove a mistake, find a book.
- Time 2: nothing waits on them, except that S5 should land before C1.
- Risk 2: removing lets people fix bad data. Export and search only read.
- Effort 3: three small, independent commands.

## Notes

- **Accepted overlap:** B and C both edit `shelf/store.py`, `shelf/models.py`
  and `tests/test_store.py`, the one exception to "no editing files another
  track owns". D-0001 governs it: C2 merges first, then C1 resolves it.
- **Follow-ups:** export includes tags (S4 x C1): open after C1 merges.
- **Not a track:** S7 (#12) needs options and a human decision first.
