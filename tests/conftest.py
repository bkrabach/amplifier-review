"""Shared test fixtures for amplifier-review."""

import pytest

from amplifier_review.reviewer import Finding, ReviewResult


@pytest.fixture
def sample_finding() -> Finding:
    return Finding(
        file="src/auth.py",
        line="42-45",
        severity="WARNING",
        description="Password comparison uses == instead of constant-time compare",
        suggestion="Use hmac.compare_digest() to prevent timing attacks",
    )


@pytest.fixture
def sample_review(sample_finding: Finding) -> ReviewResult:
    return ReviewResult(
        summary="Generally good but has a security concern in auth module",
        findings=[sample_finding],
        recommendation="REVISE",
        raw="raw llm response text",
    )


@pytest.fixture
def empty_review() -> ReviewResult:
    return ReviewResult(
        summary="Clean change, no issues found",
        findings=[],
        recommendation="APPROVE",
        raw="raw llm response text",
    )


@pytest.fixture
def multi_finding_review() -> ReviewResult:
    return ReviewResult(
        summary="Multiple issues found across several files",
        findings=[
            Finding(
                file="src/auth.py",
                line="42-45",
                severity="CRITICAL",
                description="SQL injection vulnerability in query builder",
                suggestion="Use parameterized queries instead of string formatting",
            ),
            Finding(
                file="src/utils.py",
                line="10",
                severity="WARNING",
                description="Unused import of os module",
                suggestion="Remove the unused import",
            ),
            Finding(
                file="src/config.py",
                line="88-90",
                severity="NOTE",
                description="Magic number 3600 should be a named constant",
                suggestion="Define CACHE_TTL_SECONDS = 3600",
            ),
        ],
        recommendation="REVISE",
        raw="raw llm response text",
    )


@pytest.fixture
def sample_diff() -> str:
    return """\
diff --git a/src/auth.py b/src/auth.py
index 1234567..abcdefg 100644
--- a/src/auth.py
+++ b/src/auth.py
@@ -40,3 +40,5 @@ def check_password(stored, provided):
-    return stored == provided
+    if stored == provided:
+        return True
+    return False
"""
