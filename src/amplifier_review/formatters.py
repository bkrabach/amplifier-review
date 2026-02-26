"""Output formatters for review results."""

from __future__ import annotations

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


def get_formatter(name: str) -> TextFormatter | MarkdownFormatter:
    """Return the formatter for the given name."""
    formatters: dict[str, type[TextFormatter | MarkdownFormatter]] = {
        "text": TextFormatter,
        "markdown": MarkdownFormatter,
    }
    return formatters[name]()
