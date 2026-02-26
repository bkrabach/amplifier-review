"""CLI entry point for amplifier-review."""

from __future__ import annotations

import argparse
import asyncio
import sys

from amplifier_review.formatters import get_formatter
from amplifier_review.reviewer import Reviewer


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="amplifier-review",
        description="Amplifier-powered code review CLI — pipe in a diff, get a structured review",
    )
    parser.add_argument(
        "--file",
        default=None,
        help="Read diff from file instead of stdin",
    )
    parser.add_argument(
        "--format",
        choices=["text", "markdown"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--focus",
        choices=["security", "performance", "amplifier-conventions"],
        default=None,
        help="Optional focus area for the review",
    )
    return parser


async def run(args: argparse.Namespace) -> None:
    """Run the review with parsed arguments."""
    if args.file:
        with open(args.file) as f:
            diff = f.read()
    else:
        diff = sys.stdin.read()

    if not diff.strip():
        print("Error: empty diff provided", file=sys.stderr)
        sys.exit(1)

    reviewer = Reviewer()
    result = await reviewer.review(diff, focus=args.focus)

    formatter = get_formatter(args.format)
    print(formatter.format(result))


def main() -> None:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
