"""Tests for the reviewer module."""

from unittest.mock import AsyncMock

import pytest

from amplifier_review.reviewer import Finding, ReviewResult, Reviewer


class TestReviewResultParse:
    """Test parsing of LLM response into structured result."""

    def test_parse_well_formed_response(self):
        response = """\
## Summary
Clean implementation with one minor issue.

## Findings
- **File:** src/main.py **Line:** 15 **Severity:** WARNING
  **Description:** Variable name `x` is not descriptive.
  **Suggestion:** Rename to `user_count` for clarity.

## Recommendation
APPROVE — minor naming issue does not block merge."""

        result = ReviewResult.parse(response)
        assert "Clean implementation" in result.summary
        assert result.recommendation == "APPROVE"
        assert len(result.findings) >= 1
        assert result.findings[0].severity == "WARNING"
        assert result.raw == response

    def test_parse_malformed_response_falls_back(self):
        response = "This is just a plain text response with no structure at all."
        result = ReviewResult.parse(response)
        assert result.raw == response
        assert result.summary != ""
        assert result.recommendation in ("APPROVE", "REVISE", "REJECT", "UNKNOWN")

    def test_parse_empty_findings(self):
        response = """\
## Summary
No issues found. Clean change.

## Findings
No issues found.

## Recommendation
APPROVE"""

        result = ReviewResult.parse(response)
        assert result.recommendation == "APPROVE"
        assert len(result.findings) == 0

    def test_parse_multiple_findings(self):
        response = """\
## Summary
Several issues detected.

## Findings
- **File:** src/a.py **Line:** 10 **Severity:** CRITICAL
  **Description:** SQL injection risk.
  **Suggestion:** Use parameterized queries.
- **File:** src/b.py **Line:** 20 **Severity:** NOTE
  **Description:** Unused variable.
  **Suggestion:** Remove it.

## Recommendation
REVISE"""

        result = ReviewResult.parse(response)
        assert len(result.findings) == 2
        assert result.findings[0].severity == "CRITICAL"
        assert result.findings[1].severity == "NOTE"
        assert result.recommendation == "REVISE"


class TestFinding:
    """Test Finding dataclass."""

    def test_finding_attributes(self):
        f = Finding(
            file="test.py",
            line="1-5",
            severity="CRITICAL",
            description="desc",
            suggestion="fix it",
        )
        assert f.file == "test.py"
        assert f.line == "1-5"
        assert f.severity == "CRITICAL"
        assert f.description == "desc"
        assert f.suggestion == "fix it"


class TestReviewer:
    """Test the Reviewer class (mocking Amplifier session boundary)."""

    @pytest.fixture
    def mock_session(self):
        session = AsyncMock()
        session.execute = AsyncMock(
            return_value="""\
## Summary
Looks good.

## Findings
No issues found.

## Recommendation
APPROVE"""
        )
        return session

    @pytest.fixture
    def reviewer_with_mock(self, mock_session):
        """Create a Reviewer with mocked _prepared so it doesn't call Amplifier."""
        reviewer = Reviewer()
        prepared = AsyncMock()
        prepared.create_session = AsyncMock(return_value=mock_session)
        reviewer._prepared = prepared
        return reviewer

    async def test_review_creates_session(self, reviewer_with_mock, mock_session):
        await reviewer_with_mock.review("some diff")
        reviewer_with_mock._prepared.create_session.assert_called_once()
        mock_session.execute.assert_called_once()

    async def test_review_returns_review_result(self, reviewer_with_mock):
        result = await reviewer_with_mock.review("some diff")
        assert isinstance(result, ReviewResult)
        assert result.recommendation == "APPROVE"

    async def test_review_includes_diff_in_prompt(self, reviewer_with_mock, mock_session):
        await reviewer_with_mock.review("diff content here")
        call_args = mock_session.execute.call_args[0][0]
        assert "diff content here" in call_args

    async def test_review_with_focus_adds_to_prompt(self, reviewer_with_mock, mock_session):
        await reviewer_with_mock.review("some diff", focus="performance")
        call_args = mock_session.execute.call_args[0][0]
        assert "performance" in call_args
        assert "Focus particularly on" in call_args

    async def test_review_without_focus_no_focus_text(self, reviewer_with_mock, mock_session):
        await reviewer_with_mock.review("some diff")
        call_args = mock_session.execute.call_args[0][0]
        assert "Focus particularly on" not in call_args

    async def test_security_focus_prompt_constant_exists(self):
        """Verify SECURITY_FOCUS_PROMPT constant is defined."""
        from amplifier_review.reviewer import SECURITY_FOCUS_PROMPT
        assert isinstance(SECURITY_FOCUS_PROMPT, str)
        assert len(SECURITY_FOCUS_PROMPT) > 0
        # Check for key security terms
        assert "Input validation" in SECURITY_FOCUS_PROMPT
        assert "authentication" in SECURITY_FOCUS_PROMPT.lower()
        assert "SQL injection" in SECURITY_FOCUS_PROMPT

    async def test_security_focus_adds_security_prompt(self, reviewer_with_mock, mock_session):
        """When focus='security', the security-specific prompt should be added."""
        await reviewer_with_mock.review("some diff", focus="security")
        call_args = mock_session.execute.call_args[0][0]
        
        # Security prompt should be present
        from amplifier_review.reviewer import SECURITY_FOCUS_PROMPT
        assert SECURITY_FOCUS_PROMPT in call_args
        
        # Generic focus text should NOT be present
        assert "Focus particularly on: security" not in call_args

    async def test_non_security_focus_unchanged(self, reviewer_with_mock, mock_session):
        """When focus is not 'security', generic focus text should still work."""
        await reviewer_with_mock.review("some diff", focus="performance")
        call_args = mock_session.execute.call_args[0][0]
        
        # Generic focus text should be present
        assert "Focus particularly on: performance" in call_args
        
        # Security prompt should NOT be present
        from amplifier_review.reviewer import SECURITY_FOCUS_PROMPT
        assert SECURITY_FOCUS_PROMPT not in call_args
