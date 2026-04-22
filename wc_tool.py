#!/usr/bin/env python3
"""Simple command-line word counter, inspired by Unix wc."""

import argparse
import sys
from pathlib import Path


def count_file(path: Path) -> dict:
    """Count lines, words, and characters in a file."""
    content = path.read_text(encoding="utf-8")
    line_count = len(content.splitlines())
    word_count = len(content.split())
    char_count = len(content)
    return {"lines": line_count, "words": word_count, "chars": char_count}


def main():
    parser = argparse.ArgumentParser(description="Count lines, words, and characters in a file.")
    parser.add_argument("--file", required=True, help="Path to the input file")
    parser.add_argument("--lines", action="store_true", help="Show line count only")
    parser.add_argument("--words", action="store_true", help="Show word count only")
    parser.add_argument("--chars", action="store_true", help="Show character count only")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.exists():
        print(f"Error: file '{args.file}' does not exist.", file=sys.stderr)
        sys.exit(1)
    if not filepath.is_file():
        print(f"Error: '{args.file}' is not a regular file.", file=sys.stderr)
        sys.exit(1)

    counts = count_file(filepath)
    flags = (args.lines, args.words, args.chars)

    if sum(flags) == 0:
        # Default: show all three
        print(f"{counts['lines']}\t{counts['words']}\t{counts['chars']}\t{filepath}")
    else:
        labels = []
        values = []
        if args.lines:
            labels.append("Lines")
            values.append(counts["lines"])
        if args.words:
            labels.append("Words")
            values.append(counts["words"])
        if args.chars:
            labels.append("Chars")
            values.append(counts["chars"])
        print(", ".join(f"{l}: {v}" for l, v in zip(labels, values)))


if __name__ == "__main__":
    main()
