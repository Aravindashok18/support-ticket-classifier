"""Command-line interface for classifying tickets from a CSV file.

Usage:
    python -m ticket_classifier.cli --input tickets.csv --output classified.csv
    python -m ticket_classifier.cli --text "I can't log into my account"
    python -m ticket_classifier.cli --rules store --text "Where is my order?"
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from .classifier import TicketClassifier
from .rules import DEFAULT_RULES
from .store_rules import STORE_RULES

RULE_SETS = {"default": DEFAULT_RULES, "store": STORE_RULES}


def classify_csv(input_path: str, output_path: str, text_column: str, rules=None) -> int:
    classifier = TicketClassifier(rules)
    count = 0

    with open(input_path, newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        if text_column not in (reader.fieldnames or []):
            raise SystemExit(
                f"Column '{text_column}' not found. Available columns: {reader.fieldnames}"
            )
        rows = list(reader)
        fieldnames = list(reader.fieldnames) + ["category", "confidence", "is_urgent"]

    with open(output_path, "w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            result = classifier.classify(row[text_column])
            row["category"] = result.category
            row["confidence"] = round(result.confidence, 3)
            row["is_urgent"] = result.is_urgent
            writer.writerow(row)
            count += 1

    return count


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Classify support tickets by category.")
    parser.add_argument("--input", help="Path to input CSV file of tickets")
    parser.add_argument("--output", help="Path to write classified CSV output")
    parser.add_argument(
        "--column", default="text", help="Name of the column containing ticket text (default: text)"
    )
    parser.add_argument("--text", help="Classify a single piece of text instead of a CSV")
    parser.add_argument(
        "--rules", choices=sorted(RULE_SETS), default="default",
        help="Rule set to use: 'default' for a software product, 'store' for an online shop",
    )
    args = parser.parse_args(argv)

    rules = RULE_SETS[args.rules]

    if args.text:
        classifier = TicketClassifier(rules)
        result = classifier.classify(args.text)
        print(json.dumps(result.to_dict(), indent=2))
        return

    if not args.input or not args.output:
        parser.error("--input and --output are required unless --text is used")

    count = classify_csv(args.input, args.output, args.column, rules)
    print(f"Classified {count} tickets. Output written to {args.output}")


if __name__ == "__main__":
    main(sys.argv[1:])
