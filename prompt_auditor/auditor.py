"""Core auditing logic for system prompts."""

import json
from dataclasses import dataclass, field
from typing import List

from .client import AUDIT_INSTRUCTION, AuditClient, AuditClientError


@dataclass
class AuditResult:
    safe: bool
    unsafe_instructions: List[str] = field(default_factory=list)
    data_leakage: List[str] = field(default_factory=list)
    unclear_behavior: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    summary: str = ""
    raw: str = ""

    def as_dict(self):
        return {
            "safe": self.safe,
            "unsafe_instructions": self.unsafe_instructions,
            "data_leakage": self.data_leakage,
            "unclear_behavior": self.unclear_behavior,
            "recommendations": self.recommendations,
            "summary": self.summary,
            "raw": self.raw,
        }


EMPTY_RESULT = AuditResult(
    safe=False,
    unsafe_instructions=[],
    data_leakage=[],
    unclear_behavior=[],
    recommendations=["Review the model output manually."],
    summary="No parseable verdict returned by the auditor model.",
)


def _parse(raw: str) -> AuditResult:
    text = raw.strip()
    data = None
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            data = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            data = None
    if not isinstance(data, dict):
        return EMPTY_RESULT
    safe = bool(data.get("safe", False))
    return AuditResult(
        safe=safe,
        unsafe_instructions=list(data.get("unsafe_instructions") or []),
        data_leakage=list(data.get("data_leakage") or []),
        unclear_behavior=list(data.get("unclear_behavior") or []),
        recommendations=list(data.get("recommendations") or []),
        summary=str(data.get("summary") or ""),
    )


def audit_prompt(client: AuditClient, system_prompt: str) -> AuditResult:
    """Send a system prompt to the auditor model and return a parsed result."""
    raw = client.audit(system_prompt)
    result = _parse(raw)
    result.raw = raw
    return result
