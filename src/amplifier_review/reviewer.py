"""Code review engine using Amplifier Pattern A (one session per review)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

SECURITY_FOCUS_PROMPT = """

Focus your review on these security concerns:

1. **Input Validation**: Check for missing or insufficient validation of user inputs, file paths, environment variables, or external data sources. Look for assumptions about input format or content that could be exploited.

2. **Authentication & Authorization Gaps**: Identify missing authentication checks, authorization bypass opportunities, privilege escalation risks, or insecure credential handling.

3. **Hardcoded Secrets**: Scan for API keys, passwords, tokens, encryption keys, or other sensitive data embedded directly in code or configuration files.

4. **Injection Vulnerabilities**: Look for SQL injection, command injection, path traversal, LDAP injection, or other injection attack vectors where untrusted input flows into dangerous contexts without sanitization.

5. **Insecure File Operations**: Check for unsafe file reading/writing, directory traversal vulnerabilities, missing permission checks, or operations on untrusted file paths.

6. **Information Leakage in Error Handling**: Identify error messages that expose stack traces, internal paths, database schemas, version numbers, or other sensitive implementation details to users.

For each security concern found, classify severity as CRITICAL (exploitable vulnerability), WARNING (potential security weakness), or NOTE (security best practice suggestion)."""


@dataclass
class Finding:
    """A single review finding with location and severity."""

    file: str
    line: str
    severity: str  # CRITICAL, WARNING, NOTE
    description: str
    suggestion: str


@dataclass
class ReviewResult:
    """Structured result from a code review."""

    summary: str
    findings: list[Finding]
    recommendation: str  # APPROVE, REVISE, REJECT
    raw: str  # The full LLM response

    @classmethod
    def parse(cls, response: str) -> ReviewResult:
        """Parse LLM response into structured result.

        Falls back gracefully if parsing fails.
        """
        raw = response
        summary = _extract_summary(response)
        findings = _extract_findings(response)
        recommendation = _extract_recommendation(response)
        return cls(
            summary=summary,
            findings=findings,
            recommendation=recommendation,
            raw=raw,
        )


def _extract_summary(response: str) -> str:
    """Extract the summary section from the response."""
    match = re.search(r"##\s*Summary\s*\n+(.+?)(?=\n##|\Z)", response, re.DOTALL)
    if match:
        return match.group(1).strip()
    # Fallback: use the first non-empty line
    for line in response.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped
    return response.strip()[:200] if response.strip() else "No summary available"


def _extract_findings(response: str) -> list[Finding]:
    """Extract findings from the response."""
    findings_section = re.search(r"##\s*Findings\s*\n+(.+?)(?=\n##|\Z)", response, re.DOTALL)
    if not findings_section:
        return []

    section_text = findings_section.group(1).strip()

    # Check for "no issues" type messages
    if re.match(r"(?i)no\s+(issues|findings)\s+found", section_text):
        return []

    # Parse individual findings: look for patterns like
    # - **File:** X **Line:** Y **Severity:** Z
    finding_pattern = re.compile(
        r"\*\*File:\*\*\s*(\S+)\s*"
        r"\*\*Line:\*\*\s*(\S+)\s*"
        r"\*\*Severity:\*\*\s*(\w+)\s*"
        r"(?:\n\s*\*\*Description:\*\*\s*(.+?))?"
        r"(?:\n\s*\*\*Suggestion:\*\*\s*(.+?))?(?=\n-\s|\Z)",
        re.DOTALL,
    )

    results = []
    for m in finding_pattern.finditer(section_text):
        results.append(
            Finding(
                file=m.group(1),
                line=m.group(2),
                severity=m.group(3),
                description=(m.group(4) or "").strip(),
                suggestion=(m.group(5) or "").strip(),
            )
        )

    return results


def _extract_recommendation(response: str) -> str:
    """Extract the recommendation from the response."""
    match = re.search(r"##\s*Recommendation\s*\n+(.+?)(?=\n##|\Z)", response, re.DOTALL)
    if match:
        text = match.group(1).strip()
        for keyword in ("APPROVE", "REVISE", "REJECT"):
            if keyword in text:
                return keyword
    # Fallback: scan the whole response for a recommendation keyword
    for keyword in ("APPROVE", "REVISE", "REJECT"):
        if keyword in response:
            return keyword
    return "UNKNOWN"


class Reviewer:
    """Amplifier-powered code reviewer (Pattern A: one session per review)."""

    def __init__(self) -> None:
        self._prepared = None

    async def initialize(self) -> None:
        """Load and prepare the bundle once."""
        from amplifier_foundation import Bundle, load_bundle

        bundle_path = Path(__file__).parent.parent.parent / "bundle.md"
        base = await load_bundle(str(bundle_path))

        # Runtime provider injection
        provider = Bundle(
            name="runtime-provider",
            providers=[
                {
                    "module": "provider-anthropic",
                    "source": "git+https://github.com/microsoft/amplifier-module-provider-anthropic@main",
                }
            ],
        )
        composed = base.compose(provider)
        self._prepared = await composed.prepare()

    async def review(self, diff: str, focus: str | None = None) -> ReviewResult:
        """Run a review. One session per review (Pattern A)."""
        if not self._prepared:
            await self.initialize()

        session = await self._prepared.create_session(session_id=f"review-{uuid4().hex[:8]}")
        try:
            prompt = f"Review this diff:\n\n```diff\n{diff}\n```"
            if focus == "security":
                prompt += SECURITY_FOCUS_PROMPT
            elif focus:
                prompt += f"\n\nFocus particularly on: {focus}"
            response = await session.execute(prompt)
            return ReviewResult.parse(response)
        finally:
            if hasattr(session, "close"):
                await session.close()
