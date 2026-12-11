# next-book

## 1. My rule

`shelf next` prints one book and changes nothing.

- If she has a book in `reading`, that's the answer: she never starts another while one is half read. (If the file ever has more than one, the same order as below picks among them.)
- Otherwise, the `to-read` book that has waited the longest: earliest `added_at`.
- Ties on `added_at` go to the **highest id**. She pastes batches from a notebook where new books are written at the top, top to bottom, so the lowest one in the list has waited the longest.
- Rereads count like any other book. Earthsea #5 and Piranesi #8 are on purpose.
- Nothing in `reading` or `to-read`: say there's nothing left and how to add a book. Exit 0.
- Output uses the same line as `shelf list`.

## 2. The alternative I rejected

Breaking ties by the lowest id, or skipping books already read once. With her shelf, lowest id gives #5 Earthsea first, which isn't the oldest in her notebook order. Skipping repeats would hide two rereads she added on purpose. Marking the answer as started was also rejected: she only wants to be told.

## 3. What it should answer (written before building)

1. Today: `#2 [reading] Kindred by Octavia E. Butler`
2. After `finish 2`: `#9 [to-read] The Fifth Season by N. K. Jemisin`
3. After `finish 9`: `#8 [to-read] Piranesi by Susanna Clarke`

## 4. What came out

Matches section 3.

```
$ SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#2 [reading] Kindred by Octavia E. Butler
$ SHELF_PATH=/tmp/next-book.json python3 -m shelf finish 2
Finished #2 [done] Kindred by Octavia E. Butler
$ SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#9 [to-read] The Fifth Season by N. K. Jemisin
$ SHELF_PATH=/tmp/next-book.json python3 -m shelf finish 9
Finished #9 [done] The Fifth Season by N. K. Jemisin
$ SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#8 [to-read] Piranesi by Susanna Clarke
```

Tests before `next.py` (all failed: `invalid choice: 'next'`):

```
Ran 10 tests in 0.461s
FAILED (failures=12)
```

Full suite after:

```
Ran 96 tests in 4.184s
OK
```
