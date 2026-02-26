"""Tests for CLI argument parsing and entry point."""

import pytest

from amplifier_review.main import build_parser


class TestArgumentParsing:
    """Test argparse configuration."""

    def test_default_format_is_text(self):
        parser = build_parser()
        args = parser.parse_args([])
        assert args.format == "text"

    def test_format_markdown(self):
        parser = build_parser()
        args = parser.parse_args(["--format", "markdown"])
        assert args.format == "markdown"

    def test_format_text_explicit(self):
        parser = build_parser()
        args = parser.parse_args(["--format", "text"])
        assert args.format == "text"

    def test_unknown_format_raises(self):
        parser = build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--format", "html"])

    def test_file_argument(self, tmp_path):
        parser = build_parser()
        path = str(tmp_path / "test.patch")
        args = parser.parse_args(["--file", path])
        assert args.file == path

    def test_no_file_defaults_to_none(self):
        parser = build_parser()
        args = parser.parse_args([])
        assert args.file is None

    def test_focus_security(self):
        parser = build_parser()
        args = parser.parse_args(["--focus", "security"])
        assert args.focus == "security"

    def test_focus_performance(self):
        parser = build_parser()
        args = parser.parse_args(["--focus", "performance"])
        assert args.focus == "performance"

    def test_focus_amplifier_conventions(self):
        parser = build_parser()
        args = parser.parse_args(["--focus", "amplifier-conventions"])
        assert args.focus == "amplifier-conventions"

    def test_no_focus_defaults_to_none(self):
        parser = build_parser()
        args = parser.parse_args([])
        assert args.focus is None

    def test_unknown_focus_raises(self):
        parser = build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--focus", "style"])

    def test_all_args_combined(self, tmp_path):
        parser = build_parser()
        path = str(tmp_path / "test.patch")
        args = parser.parse_args(["--file", path, "--format", "markdown", "--focus", "security"])
        assert args.file == path
        assert args.format == "markdown"
        assert args.focus == "security"
