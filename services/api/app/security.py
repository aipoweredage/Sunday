from __future__ import annotations

import re
from dataclasses import dataclass


DANGEROUS_ACTION_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bdelete\b",
        r"\bremove\b.*\b(file|email|record|database|table)\b",
        r"\bsend\b.*\b(email|message|dm|invoice)\b",
        r"\bpurchase\b|\bbuy\b|\border\b",
        r"\btransfer\b.*\b(money|funds|cash|crypto)\b",
        r"\bdeploy\b|\bproduction\b",
        r"\bchmod\b|\bchown\b|\bpermission\b",
        r"\brm\s+-rf\b|\bdrop\s+table\b|\btruncate\b",
    ]
)

TIME_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bwhat\s+time\b",
        r"\bcurrent\s+(time|date)\b",
        r"\btoday'?s\s+date\b",
        r"\bdate\s+and\s+time\b",
    ]
)

REMEMBER_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"^\s*remember\s+that\s+(.+)$",
        r"^\s*remember\s+(.+)$",
    ]
)


@dataclass(frozen=True)
class RiskAssessment:
    risk_level: str
    requires_approval: bool
    reason: str
    matched_policy: str | None = None


def is_time_query(message: str) -> bool:
    return any(pattern.search(message) for pattern in TIME_PATTERNS)


def extract_memory_candidate(message: str) -> str | None:
    for pattern in REMEMBER_PATTERNS:
        match = pattern.match(message)
        if match:
            return match.group(1).strip()
    return None


def assess_action_risk(message: str) -> RiskAssessment:
    for pattern in DANGEROUS_ACTION_PATTERNS:
        if pattern.search(message):
            return RiskAssessment(
                risk_level="high",
                requires_approval=True,
                reason="This request appears to involve a risky or irreversible action and requires human approval.",
                matched_policy=pattern.pattern,
            )
    return RiskAssessment(
        risk_level="low",
        requires_approval=False,
        reason="No risky action pattern detected.",
    )


def reject_secret_memory(content: str) -> str | None:
    """Return a warning if content looks like a secret that should not be stored in memory."""
    secret_patterns = [
        r"sk-[A-Za-z0-9_-]{20,}",
        r"api[_-]?key\s*[:=]",
        r"password\s*[:=]",
        r"secret\s*[:=]",
        r"token\s*[:=]",
    ]
    for pattern in secret_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return "This looks like a secret or credential. STARK X will not store secrets in long-term memory."
    return None
