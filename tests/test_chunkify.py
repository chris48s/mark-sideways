from unittest import TestCase

from mark_sideways.cli import chunkify


class ChunkifyTests(TestCase):
    def assert_chunks(self, *expected):
        lines = "".join(expected).splitlines(keepends=True)
        self.assertEqual(chunkify(lines), list(expected))

    def test_setext_headings_start_at_title(self):
        self.assert_chunks(
            "Introduction\n\n",
            "Title\n=====\n\nParagraph\n\n",
            "Another\ntitle\n---\nText",
        )

    def test_horizontal_rules_are_separate_chunks(self):
        for rule in ["---", "***", "___", "  * * *", "- - - -"]:
            with self.subTest(rule=rule):
                self.assert_chunks("Before\n\n", rule + "\n", "After\n")

    def test_fence_keeps_heading_and_rule_lookalikes(self):
        self.assert_chunks(
            "# Example\n",
            "````md\nTitle\n---\n***\n```\n# Inside\n````\n",
            "## Next\n",
            "~~~\ncontent\n~~~",
        )

    def test_no_split_inside_nested_blocks(self):
        self.assert_chunks("> Title\n> ===\n> ***\n\n- Item\n  ***\n")

    def test_no_heading_required(self):
        self.assert_chunks("Plain text")
        self.assert_chunks()

    def test_adjacent_breaks_and_end_of_file(self):
        self.assert_chunks("***\n", "___\n", "# Heading")
