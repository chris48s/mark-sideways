import argparse
import math
import shutil
import sys
from itertools import pairwise

from rich.console import Console
from rich.markdown import Markdown
from rich.style import Style
from rich.syntax import Syntax
from rich.table import Table

from .__version__ import __version__


def up(filename):
    console = Console()
    with open(filename) as f:
        markdown = Markdown(f.read())
    console.print(markdown)


def down(filename):
    console = Console()
    with open(filename) as f:
        syntax = Syntax(
            f.read(), "md", theme="monokai", line_numbers=True, word_wrap=True
        )
    console.print(syntax)


def chunkify(lines):
    """Align top-level headings, rules and fenced code with the source."""
    # Use the renderer's block boundaries: --- can underline a heading or
    # stand alone as a rule, and neither should split a nested block.
    breakpoints = {0, len(lines)}
    for token in Markdown("".join(lines)).parsed:
        if token.level != 0 or token.map is None:
            continue
        start, stop = token.map
        if token.type == "heading_open":
            breakpoints.add(start)
        elif token.type in {"hr", "fence"}:
            breakpoints.update((start, stop))

    return ["".join(lines[a:b]) for a, b in pairwise(sorted(breakpoints))]


def sideways(filename):
    console = Console()
    with open(filename) as f:
        chunks = chunkify(f.readlines())
    table = Table(show_header=False, style=Style(bgcolor="#272822"))
    width, _ = shutil.get_terminal_size((80, 20))
    table.add_column("Syntax", width=math.floor(width / 2))
    table.add_column("Markdown", width=math.floor(width / 2))
    for chunk in chunks:
        syntax = Syntax(
            chunk, "md", theme="monokai", line_numbers=False, word_wrap=True
        )
        markdown = Markdown(chunk)
        table.add_row(syntax, markdown)
    console.print(table)


"""def sideways(filename):
    console = Console()
    with open(filename) as f:
        syntax = Syntax(f.read(), "md", theme="monokai", line_numbers=True, word_wrap=True)
        f.seek(0)
        markdown = Markdown(f.read())
    table = Table(show_header=False)
    width, _ = shutil.get_terminal_size((80, 20))
    table.add_column("Syntax", width=math.floor(width/2))
    table.add_column("Markdown", width=math.floor(width/2))
    table.add_row(syntax, markdown)
    console.print(table)"""


def parse_args(args):
    arg_parser = argparse.ArgumentParser(description="Render markdown in the terminal")
    arg_parser.add_argument(
        "direction",
        choices=["up", "down", "sideways"],
        help="Display the markdown file rendered, with syntax highlighting or both side-by-side",
    )
    arg_parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    arg_parser.add_argument("filename", help="Path to a markdown file to render")
    return arg_parser.parse_args(args)


def mark():
    args = parse_args(sys.argv[1:])
    function = getattr(sys.modules[__name__], args.direction)
    function(args.filename)
