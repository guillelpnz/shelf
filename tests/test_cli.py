import json

from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())

    def test_an_empty_title_is_a_usage_error(self):
        result = self.shelf("add", "", "Frank Herbert")

        self.assertRejectedWithUsage(result, "shelf add: error: title must not be empty")

    def test_a_whitespace_only_title_is_a_usage_error(self):
        result = self.shelf("add", "  \t ", "Frank Herbert")

        self.assertRejectedWithUsage(result, "shelf add: error: title must not be empty")

    def test_an_unknown_status_is_a_usage_error(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--status", "finished")

        self.assertRejectedWithUsage(
            result,
            "shelf add: error: unknown status 'finished' (use to-read, reading or done)",
        )

    def test_add_stores_repeated_tags(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "classics")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.stored_books()[0]["tags"], ["sci-fi", "classics"])

    def test_tags_are_trimmed_lowercased_and_deduplicated_in_first_order(self):
        self.shelf(
            "add", "Dune", "Frank Herbert",
            "--tag", "Sci-Fi", "--tag", " CLASSICS ", "--tag", " sci-fi ",
        )

        self.assertEqual(self.stored_books()[0]["tags"], ["sci-fi", "classics"])

    def test_a_book_added_without_tags_stores_an_empty_list(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(self.stored_books()[0]["tags"], [])

    def test_add_prints_the_tags_after_the_author(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "classics")

        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert (sci-fi, classics)\n")

    def test_an_empty_tag_is_a_usage_error(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "")

        self.assertRejectedWithUsage(result, "shelf add: error: tag must not be empty")

    def test_a_whitespace_only_tag_is_a_usage_error(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "  ")

        self.assertRejectedWithUsage(result, "shelf add: error: tag must not be empty")

    def stored_books(self):
        return json.loads(self.shelf_path.read_text(encoding="utf-8"))["books"]

    def assertRejectedWithUsage(self, result, error_line):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertEqual(result.stderr.splitlines()[-1], error_line, result.stderr)
        self.assertEqual(result.stderr.count("error:"), 1, result.stderr)
        self.assertTrue(result.stderr.endswith("\n"), repr(result.stderr))
        self.assertFalse(self.shelf_path.exists())


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])

    def test_status_filters_the_list(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Piranesi", "Susanna Clarke", "--status", "reading")

        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#2 [reading] Kindred by Octavia E. Butler",
            "#3 [reading] Piranesi by Susanna Clarke",
        ])

    def test_no_matches_prints_a_message(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("list", "--status", "done")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done.\n")

    def test_status_on_an_empty_shelf_prints_the_filter_message(self):
        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status reading.\n")

    def test_an_invalid_status_is_a_usage_error(self):
        result = self.shelf("list", "--status", "paused")

        self.assertEqual(result.returncode, 2)
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)


class ListByTagTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "classics")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading", "--tag", "sci-fi")
        self.shelf("add", "Piranesi", "Susanna Clarke", "--status", "reading")

    def test_list_shows_tags_after_the_author_and_untagged_books_as_before(self):
        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert (sci-fi, classics)",
            "#2 [reading] Kindred by Octavia E. Butler (sci-fi)",
            "#3 [reading] Piranesi by Susanna Clarke",
        ])

    def test_tag_filters_the_list(self):
        result = self.shelf("list", "--tag", "classics")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert (sci-fi, classics)",
        ])

    def test_tag_filter_ignores_case_and_surrounding_spaces(self):
        result = self.shelf("list", "--tag", " SCI-FI ")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert (sci-fi, classics)",
            "#2 [reading] Kindred by Octavia E. Butler (sci-fi)",
        ])

    def test_status_and_tag_filters_combine(self):
        result = self.shelf("list", "--status", "reading", "--tag", "sci-fi")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#2 [reading] Kindred by Octavia E. Butler (sci-fi)",
        ])

    def test_no_tag_matches_prints_a_message(self):
        result = self.shelf("list", "--tag", "work")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with tag work.\n")

    def test_no_status_and_tag_matches_prints_a_message(self):
        result = self.shelf("list", "--status", "done", "--tag", "sci-fi")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done and tag sci-fi.\n")

    def test_an_empty_or_blank_tag_is_a_usage_error(self):
        for tag in ("", "  "):
            with self.subTest(tag=tag):
                result = self.shelf("list", "--tag", tag)

                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("usage: shelf list", result.stderr)
                self.assertEqual(
                    result.stderr.splitlines()[-1], "shelf list: error: tag must not be empty"
                )
                self.assertEqual(result.stdout, "")

    def test_start_and_finish_show_the_tags(self):
        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert (sci-fi, classics)\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert (sci-fi, classics)\n")


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
