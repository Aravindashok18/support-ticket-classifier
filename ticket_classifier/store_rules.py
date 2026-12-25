"""Rules for an online store's support inbox.

The default rules suit a software product, so they miss everyday shop messages
such as "Where is my order?" or "I want to exchange it for size L". This set
covers those, plus a few common Hinglish phrases, and reuses the default rules
that still apply.

    from ticket_classifier import TicketClassifier, STORE_RULES

    classifier = TicketClassifier(rules=STORE_RULES)
"""

from __future__ import annotations

from .rules import DEFAULT_RULES, Rule

_default = {rule.category: rule for rule in DEFAULT_RULES}


def _extend(name: str, category: str, keywords: dict[str, float],
            patterns: tuple[str, ...] = (), urgency: tuple[str, ...] = ()) -> Rule:
    """Copy a default rule under a new name and add store-specific signals."""
    base = _default[name]
    return Rule(
        category=category,
        keywords={**base.keywords, **keywords},
        patterns=[*base.patterns, *patterns],
        urgency_keywords=base.urgency_keywords | set(urgency),
    )


# When two categories score the same, the one listed first wins.
STORE_RULES: list[Rule] = [
    Rule(
        category="Order Cancellation",
        keywords={
            "cancel": 2.0, "cancellation": 1.5, "ordered by mistake": 2.5,
            "cancel karna": 1.5, "cancel kar do": 1.5,
        },
        patterns=[r"cancel\s+(my\s+|this\s+|the\s+)?order"],
    ),
    Rule(
        category="Returns & Exchanges",
        keywords={
            "return": 2.0, "exchange": 2.5, "replace": 2.0, "wrong size": 2.5,
            "wrong item": 2.5, "wrong product": 2.5, "too small": 2.0,
            "too big": 2.0, "too tight": 2.0, "too loose": 2.0,
            "doesn't fit": 2.0, "does not fit": 2.0, "didn't fit": 2.0,
            "different from the photo": 2.0, "not as shown": 2.0,
            "damaged": 2.0, "defective": 2.0, "torn": 2.0, "stain": 1.5,
            "faded": 2.5, "chota hai": 2.0, "chhota hai": 2.0, "bada hai": 2.0,
            "kharab": 1.5,
        },
        patterns=[r"(damaged|defective|torn|wrong).{0,60}(refund|replace|exchange|return)"],
        urgency_keywords={"damaged", "defective", "torn", "wrong item", "wrong product"},
    ),
    _extend(
        "Shipping & Delivery", "Order Status & Delivery",
        keywords={
            "where is my": 2.5, "order status": 2.5, "not received": 2.0,
            "haven't received": 2.0, "have not received": 2.0,
            "not delivered": 2.0, "hasn't arrived": 2.0, "dispatch": 1.5,
            "missing": 2.0, "parcel": 1.5, "still waiting": 1.5,
            "no update": 1.5, "change my address": 2.5, "do you ship": 2.5,
            "kab aayega": 2.5, "kab ayega": 2.5, "kab milega": 2.0,
            "kahan hai": 2.0, "kaha hai": 2.0,
        },
        patterns=(r"\blate\b",),
    ),
    _extend(
        "Billing", "Payment & Refund",
        keywords={
            "paid twice": 2.5, "charged twice": 2.5, "money back": 2.5,
            "deducted": 2.0, "coupon": 2.0, "upi": 1.5,
            "paise wapas": 2.5, "paisa wapas": 2.5,
        },
        patterns=(r"(₹|\brs\.?)\s*\d+",),
        urgency=("paid twice", "charged twice", "deducted"),
    ),
    Rule(
        category="Product Question",
        keywords={
            "do you have": 2.0, "in stock": 2.0, "out of stock": 2.0,
            "available": 1.5, "size chart": 2.5, "fabric": 1.5,
            "colour": 1.0, "color": 1.0, "cash on delivery": 2.5, "wash": 1.0,
        },
        patterns=[r"\bcod\b"],
    ),
    _extend(
        "Complaint", "Complaint",
        keywords={
            "manager": 2.5, "escalate": 2.5, "consumer court": 3.0,
            "no reply": 1.5,
        },
        urgency=("manager", "escalate", "consumer court"),
    ),
    _default["Account Access"],
    _default["General Inquiry"],
]
