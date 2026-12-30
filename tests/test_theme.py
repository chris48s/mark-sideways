import io
import unittest
from unittest.mock import mock_open, patch

from rich.console import Console
from rich.syntax import Syntax

from mark_sideways.cli import mark, parse_args


class ThemeTests(unittest.TestCase):
    def render(self, direction, *options):
        source = "# Heading\n\nBody\n\n```python\nprint(42)\n```\n"
        with (
            patch("sys.argv", ["mark", direction, "example.md", *options]),
            patch("mark_sideways.cli.open", mock_open(read_data=source)),
            patch.dict("os.environ", COLUMNS="100"),
            patch("mark_sideways.cli.Console") as console,
        ):
            mark()
        output = console.return_value.print.call_args.args[0]
        return list(Console(width=100).render(output))

    def test_default_is_monokai(self):
        for mode in ("down", "up", "sideways"):
            with self.subTest(mode=mode):
                self.assertEqual(
                    self.render(mode), self.render(mode, "--theme", "monokai")
                )

    def test_theme_applies_to_source_and_code_blocks(self):
        background = Syntax.get_theme("perldoc").get_background_style().bgcolor
        for mode in ("down", "up", "sideways"):
            with self.subTest(mode=mode):
                segments = self.render(mode, "--theme", "perldoc")
                code = [s for s in segments if "42" in s.text]
                self.assertEqual(len(code), 2 if mode == "sideways" else 1)
                for segment in code:
                    self.assertEqual(segment.style.bgcolor, background)

    def test_sideways_table_uses_theme_background(self):
        border = self.render("sideways", "--theme", "perldoc")[0]
        self.assertEqual(
            border.style.bgcolor,
            Syntax.get_theme("perldoc").get_background_style().bgcolor,
        )

    def test_unknown_theme_is_rejected(self):
        with patch("sys.stderr", io.StringIO()), self.assertRaises(SystemExit):
            parse_args(["down", "example.md", "--theme", "no-such-theme"])
