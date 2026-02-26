"""Output formatters for review results."""

from __future__ import annotations

import json

from amplifier_review.reviewer import ReviewResult


class TextFormatter:
    """Plain text output formatter."""

    def format(self, result: ReviewResult) -> str:
        lines = []
        lines.append(f"Summary: {result.summary}")
        lines.append("")

        if result.findings:
            lines.append(f"Findings ({len(result.findings)}):")
            lines.append("")
            for i, f in enumerate(result.findings, 1):
                lines.append(f"  {i}. [{f.severity}] {f.file}:{f.line}")
                lines.append(f"     {f.description}")
                if f.suggestion:
                    lines.append(f"     Suggestion: {f.suggestion}")
                lines.append("")
        else:
            lines.append("No findings.")
            lines.append("")

        lines.append(f"Recommendation: {result.recommendation}")
        return "\n".join(lines)


class MarkdownFormatter:
    """Markdown output formatter."""

    def format(self, result: ReviewResult) -> str:
        lines = []
        lines.append("## Summary")
        lines.append("")
        lines.append(result.summary)
        lines.append("")

        lines.append("## Findings")
        lines.append("")
        if result.findings:
            for f in result.findings:
                lines.append(f"- **[{f.severity}]** `{f.file}:{f.line}`")
                lines.append(f"  {f.description}")
                if f.suggestion:
                    lines.append(f"  > {f.suggestion}")
                lines.append("")
        else:
            lines.append("No findings.")
            lines.append("")

        lines.append("## Recommendation")
        lines.append("")
        lines.append(f"**{result.recommendation}**")
        return "\n".join(lines)


class JsonFormatter:
    """Format review results as JSON."""

    def format(self, result: ReviewResult) -> str:
        data = {}
        return json.dumps(data, indent=2)


def get_formatter(name: str) -> TextFormatter | MarkdownFormatter | JsonFormatter:
    """Get a formatter by name."""
    formatters = {
        "text": TextFormatter,
        "markdown": MarkdownFormatter,
        "json": JsonFormatter,
    }
    if name not in formatters:
        raise ValueError(f"Unknown format: {name}")
    return formatters[name]()
