"""Tests for output formatters."""

from amplifier_review.formatters import JsonFormatter, MarkdownFormatter, TextFormatter, get_formatter
from amplifier_review.reviewer import ReviewResult


class TestGetFormatter:
    """Test formatter factory."""

    def test_get_text_formatter(self):
        fmt = get_formatter("text")
        assert isinstance(fmt, TextFormatter)

    def test_get_markdown_formatter(self):
        fmt = get_formatter("markdown")
        assert isinstance(fmt, MarkdownFormatter)

    def test_unknown_formatter_raises(self):
        try:
            get_formatter("html")
            assert False, "Should have raised KeyError"
        except KeyError:
            pass

    def test_returns_json_formatter(self) -> None:
        formatter = get_formatter("json")
        assert isinstance(formatter, JsonFormatter)


class TestTextFormatter:
    """Test plain text output."""

    def test_includes_summary(self, sample_review: ReviewResult):
        output = TextFormatter().format(sample_review)
        assert "Generally good but has a security concern" in output

    def test_includes_recommendation(self, sample_review: ReviewResult):
        output = TextFormatter().format(sample_review)
        assert "REVISE" in output

    def test_includes_finding_details(self, sample_review: ReviewResult):
        output = TextFormatter().format(sample_review)
        assert "src/auth.py" in output
        assert "WARNING" in output
        assert "constant-time compare" in output

    def test_empty_findings(self, empty_review: ReviewResult):
        output = TextFormatter().format(empty_review)
        assert "APPROVE" in output
        assert "no issues" in output.lower() or "No findings" in output

    def test_multiple_findings(self, multi_finding_review: ReviewResult):
        output = TextFormatter().format(multi_finding_review)
        assert "CRITICAL" in output
        assert "WARNING" in output
        assert "NOTE" in output
        assert "src/auth.py" in output
        assert "src/utils.py" in output
        assert "src/config.py" in output


class TestMarkdownFormatter:
    """Test markdown output."""

    def test_includes_summary_header(self, sample_review: ReviewResult):
        output = MarkdownFormatter().format(sample_review)
        assert "## Summary" in output or "# Summary" in output

    def test_includes_recommendation(self, sample_review: ReviewResult):
        output = MarkdownFormatter().format(sample_review)
        assert "REVISE" in output

    def test_includes_finding_with_severity(self, sample_review: ReviewResult):
        output = MarkdownFormatter().format(sample_review)
        assert "WARNING" in output
        assert "src/auth.py" in output

    def test_empty_findings(self, empty_review: ReviewResult):
        output = MarkdownFormatter().format(empty_review)
        assert "APPROVE" in output

    def test_multiple_findings(self, multi_finding_review: ReviewResult):
        output = MarkdownFormatter().format(multi_finding_review)
        assert "CRITICAL" in output
        assert "WARNING" in output
        assert "NOTE" in output
