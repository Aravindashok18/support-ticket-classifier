"""Core classification engine.

Scores incoming ticket text against each Rule's keywords and regex
patterns, then returns the highest-scoring category along with a
confidence score and an urgency flag.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .rules import Rule, DEFAULT_RULES

FALLBACK_CATEGORY = "General Inquiry"


@dataclass
class ClassificationResult:
    category: str
    confidence: float
    is_urgent: bool
    matched_keywords: list[str] = field(default_factory=list)
    scores: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "category": self.category,
            "confidence": round(self.confidence, 3),
            "is_urgent": self.is_urgent,
            "matched_keywords": self.matched_keywords,
            "scores": {k: round(v, 2) for k, v in self.scores.items()},
        }


class TicketClassifier:
    def __init__(self, rules: list[Rule] | None = None):
        self.rules = rules if rules is not None else DEFAULT_RULES

    def classify(self, text: str) -> ClassificationResult:
        text_lower = text.lower()
        scores: dict[str, float] = {}
        matched_by_category: dict[str, list[str]] = {}
        urgent = False

        for rule in self.rules:
            score = 0.0
            matches: list[str] = []

            for keyword, weight in rule.keywords.items():
                if keyword in text_lower:
                    score += weight
                    matches.append(keyword)
                    if keyword in rule.urgency_keywords:
                        urgent = True

            for pattern in rule.compiled_patterns():
                if pattern.search(text):
                    score += 1.5
                    matches.append(f"pattern:{pattern.pattern}")

            if score > 0:
                scores[rule.category] = score
                matched_by_category[rule.category] = matches

        if not scores:
            return ClassificationResult(
                category=FALLBACK_CATEGORY,
                confidence=0.0,
                is_urgent=False,
                matched_keywords=[],
                scores={},
            )

        best_category = max(scores, key=scores.get)
        total = sum(scores.values())
        confidence = scores[best_category] / total if total else 0.0

        return ClassificationResult(
            category=best_category,
            confidence=confidence,
            is_urgent=urgent,
            matched_keywords=matched_by_category.get(best_category, []),
            scores=scores,
        )

    def classify_batch(self, texts: list[str]) -> list[ClassificationResult]:
        return [self.classify(text) for text in texts]
