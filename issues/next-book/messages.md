# Messages

_Note: these messages, and plan.md sections 1–3, were drafted by Claude in a separate session and sent by me unchanged. The reader's questions were asked by me._

## 1. Getting started

A reader who uses Shelf every day and doesn't program asked for something in issue #23 (read it with `gh issue view 23`). Her shelf is in issues/next-book/reader-shelf.json — don't modify it.

Before we build anything, I want to understand the problem. Read the issue and whatever code you need to know how Shelf stores and shows books, then look at her shelf. Tell me what her request leaves open: the decisions you can't make from the repo alone and would have to guess. Keep it short.

Don't create or change any files. Stop after that and wait for me.

## 2. Deciding

I asked her. Here's what I decided:

- If she has a book in `reading`, `shelf next` answers that one. She never has two going at once; if the file ever has more than one, pick among them with the same order below.
- Otherwise: the `to-read` book with the earliest `added_at`.
- Ties on `added_at` go to the HIGHEST id. She pastes batches from a notebook where newest is at the top, so the last one in the list has waited longest.
- Rereads count like any other book. #5 and #8 are on purpose, don't skip or dedupe anything.
- Print one book, in the same format as `shelf list`. Change nothing on the shelf.
- If nothing is in `reading` or `to-read`, say so and how to add a book, exit 0.

I rejected breaking ties by lowest id and skipping repeated titles: with her shelf both give the wrong book.

On scope: I'm the maintainer and I approve this as a one-off outside kb/ACTIVE.md. Don't edit kb/.

Give me a short plan. It should only add shelf/commands/next.py and tests/test_next.py. Don't write code yet, wait for me.

## 3. Correcting the plan

Add the third step to test 2's sequence: after Kindred and #9 are done, it must answer #8 [to-read] Piranesi by Susanna Clarke, a reread of #4.

## 4. The order to build

Go ahead and build it.

1. Write tests/test_next.py first and run it. Show me the failing output as it is, not a summary.
2. Then write shelf/commands/next.py.
3. Run the whole suite with `python3 -m unittest` and paste the full output as it is.

If you run the command by hand, set SHELF_PATH to a temporary file, never her file in issues/. Only add those two files, don't commit, and stop when you've reported.
