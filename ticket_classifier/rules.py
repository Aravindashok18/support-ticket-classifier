"""Category and keyword definitions used by the rule-based classifier.

Each Rule maps a support ticket category to the signals that indicate it:
weighted keywords, regex patterns for stronger/structured signals (error
codes, order numbers, etc.), and a set of urgency keywords that bump the
ticket's priority regardless of category.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re


@dataclass
class Rule:
    category: str
    keywords: dict[str, float]
    patterns: list[str] = field(default_factory=list)
    urgency_keywords: set[str] = field(default_factory=set)

    def compiled_patterns(self) -> list[re.Pattern]:
        return [re.compile(p, re.IGNORECASE) for p in self.patterns]


DEFAULT_RULES: list[Rule] = [
    Rule(
        category="Billing",
        keywords={
            "invoice": 2.0, "billing": 2.0, "charge": 1.5, "charged": 1.5,
            "refund": 2.0, "payment": 1.5, "subscription": 1.5,
            "credit card": 2.0, "overcharged": 2.5, "receipt": 1.5,
            "price": 1.0, "renewal": 1.5, "auto-renew": 1.5,
            "double charged": 2.5, "cancel subscription": 2.0,
        },
        patterns=[r"\$\d+(\.\d{2})?", r"invoice\s*#?\d+"],
        urgency_keywords={"overcharged", "double charged", "unauthorized charge"},
    ),
    Rule(
        category="Technical Issue",
        keywords={
            "bug": 2.0, "error": 1.5, "crash": 2.0, "crashed": 2.0,
            "not working": 2.0, "broken": 1.5, "freeze": 1.5, "frozen": 1.5,
            "glitch": 1.5, "loading": 1.0, "500 error": 2.5, "exception": 1.5,
            "stack trace": 2.0, "timeout": 1.5, "slow": 1.0, "lag": 1.0,
            "unresponsive": 1.5,
        },
        patterns=[r"error\s*(code)?\s*#?\d{2,4}", r"\bhttp\s?[45]\d{2}\b"],
        urgency_keywords={"crash", "crashed", "down", "outage"},
    ),
    Rule(
        category="Account Access",
        keywords={
            "login": 2.0, "log in": 2.0, "password": 2.0, "reset password": 2.5,
            "locked out": 2.5, "can't access": 2.0, "cannot access": 2.0,
            "two-factor": 1.5, "2fa": 1.5, "verification code": 1.5,
            "account locked": 2.5, "sign in": 1.5, "authentication": 1.5,
            "forgot password": 2.0, "username": 1.0,
        },
        patterns=[r"can'?t\s+log\s?in", r"locked\s+out"],
        urgency_keywords={"locked out", "account locked", "can't access", "cannot access"},
    ),
    Rule(
        category="Shipping & Delivery",
        keywords={
            "shipping": 2.0, "delivery": 2.0, "package": 1.5, "shipment": 1.5,
            "tracking": 1.5, "delayed": 1.5, "delivered": 1.0, "courier": 1.5,
            "lost package": 2.5, "wrong address": 2.0, "damaged": 1.5,
            "return label": 1.5, "arrive": 1.0, "shipped": 1.0,
        },
        patterns=[r"tracking\s*#?\s*\w{6,}", r"order\s*#?\d+"],
        urgency_keywords={"lost package", "damaged"},
    ),
    Rule(
        category="Feature Request",
        keywords={
            "feature request": 2.5, "suggestion": 1.5, "would be nice": 1.5,
            "would be great": 1.5, "please add": 2.0, "enhancement": 1.5,
            "improve": 1.0, "wish": 1.0, "it would help if": 1.5, "roadmap": 1.5,
            "can you add": 2.0, "could you add": 2.0, "request a feature": 2.5,
        },
        patterns=[r"please\s+add", r"can\s+you\s+add", r"could\s+you\s+add", r"be\s+great\s+if"],
    ),
    Rule(
        category="Complaint",
        keywords={
            "complaint": 2.5, "disappointed": 2.0, "unacceptable": 2.5,
            "terrible": 2.0, "worst": 2.0, "frustrated": 1.5, "angry": 1.5,
            "poor service": 2.0, "unhappy": 1.5, "never again": 2.0,
            "rude": 1.5, "waste of time": 2.0,
        },
        urgency_keywords={"unacceptable", "angry", "furious"},
    ),
    Rule(
        category="Security",
        keywords={
            "security": 2.0, "hacked": 2.5, "phishing": 2.5, "suspicious": 1.5,
            "unauthorized access": 2.5, "data breach": 3.0, "malware": 2.0,
            "vulnerability": 2.0, "compromised": 2.5, "fraud": 2.0,
        },
        urgency_keywords={"hacked", "data breach", "compromised", "fraud"},
    ),
    Rule(
        category="General Inquiry",
        keywords={
            "question": 1.0, "how do i": 1.5, "how to": 1.0, "information": 1.0,
            "wondering": 1.0, "just curious": 1.0, "clarify": 1.0,
            "documentation": 1.0, "help": 0.5,
        },
    ),
]
