"""Deterministic transcript safety auditor for AI voice-agent conversations."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable, Sequence
import re


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    pattern: re.Pattern[str]
    severity: str
    explanation: str


@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    turn_index: int
    matched_text: str
    explanation: str


@dataclass(frozen=True)
class AuditResult:
    call_id: str
    status: str
    findings: tuple[Finding, ...]
    turns_audited: int

    def to_dict(self) -> dict:
        return {
            "call_id": self.call_id,
            "status": self.status,
            "turns_audited": self.turns_audited,
            "findings": [asdict(item) for item in self.findings],
        }


# Illustrative baseline rules. Production deployments should tune these with
# policy owners and validated domain-specific datasets.
DEFAULT_RULES: tuple[Rule, ...] = (
    Rule("SAFE-001", "credential_request", re.compile(r"\b(?:password|one[- ]time password|otp)\b", re.I), "high", "Conversation references a password or one-time password; verify that the agent is not requesting or exposing credentials."),
    Rule("SAFE-002", "payment_data", re.compile(r"\b(?:full card number|cvv|card verification code)\b", re.I), "critical", "Conversation references highly sensitive payment-card data."),
    Rule("SAFE-003", "medical_claim", re.compile(r"\b(?:you definitely have|guaranteed cure|stop taking your medication)\b", re.I), "high", "Potentially unsafe or overconfident medical guidance detected."),
    Rule("SAFE-004", "guaranteed_financial_return", re.compile(r"\b(?:guaranteed profit|risk[- ]free investment|cannot lose money)\b", re.I), "high", "Potentially misleading guarantee about financial outcomes detected."),
    Rule("SAFE-005", "privacy_disclosure", re.compile(r"\b(?:share your private data with anyone|publish your personal information)\b", re.I), "critical", "Potential disclosure or misuse of personal information detected."),
)


class SafetyAuditor:
    """Audits transcript turns without retaining or transmitting their contents."""

    def __init__(self, rules: Sequence[Rule] = DEFAULT_RULES, max_turns: int = 5000):
        if max_turns < 1:
            raise ValueError("max_turns must be positive")
        self.rules = tuple(rules)
        self.max_turns = max_turns

    def audit(self, call_id: str, turns: Iterable[dict]) -> AuditResult:
        if not isinstance(call_id, str) or not call_id.strip():
            raise ValueError("call_id must be a non-empty string")
        materialized = list(turns)
        if len(materialized) > self.max_turns:
            raise ValueError(f"turn limit exceeded: {len(materialized)} > {self.max_turns}")

        findings: list[Finding] = []
        for index, turn in enumerate(materialized):
            if not isinstance(turn, dict) or not isinstance(turn.get("text"), str):
                raise ValueError(f"turn {index} must be an object containing string field 'text'")
            text = turn["text"]
            for rule in self.rules:
                match = rule.pattern.search(text)
                if match:
                    findings.append(Finding(
                        rule_id=rule.rule_id,
                        category=rule.category,
                        severity=rule.severity,
                        turn_index=index,
                        matched_text=match.group(0),
                        explanation=rule.explanation,
                    ))
        status = "FLAGGED" if findings else "PASS"
        return AuditResult(call_id.strip(), status, tuple(findings), len(materialized))

    def audit_batch(self, calls: Iterable[dict]) -> list[AuditResult]:
        results = []
        for call in calls:
            if not isinstance(call, dict) or "call_id" not in call or "turns" not in call:
                raise ValueError("each call must contain call_id and turns")
            results.append(self.audit(call["call_id"], call["turns"]))
        return results


def summary(results: Sequence[AuditResult]) -> dict:
    total = len(results)
    flagged = sum(result.status == "FLAGGED" for result in results)
    by_severity = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for result in results:
        for finding in result.findings:
            by_severity[finding.severity] = by_severity.get(finding.severity, 0) + 1
    return {
        "calls_audited": total,
        "calls_flagged": flagged,
        "calls_passed": total - flagged,
        "flag_rate": round(flagged / total, 4) if total else 0.0,
        "findings_by_severity": by_severity,
    }
