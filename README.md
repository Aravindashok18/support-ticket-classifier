# Support Ticket Auto-Classifier

A lightweight Python tool that automatically tags incoming support tickets by
issue category using keyword and rule-based logic — no ML training or
external services required. Built to cut down manual ticket sorting time for
support teams.

## What it does

Given raw ticket text, the classifier scores it against a set of rules (one
per category) and returns:

- **category** — the best-matching issue category
- **confidence** — how dominant that category's score was relative to others
- **is_urgent** — whether the ticket contains urgency signals (e.g. "locked
  out", "data breach", "double charged")
- **matched_keywords** — which signals drove the decision, for auditability

Out of the box it recognizes eight categories: `Billing`,
`Technical Issue`, `Account Access`, `Shipping & Delivery`,
`Feature Request`, `Complaint`, `Security`, and a `General Inquiry`
fallback for anything that doesn't match.

## Quick start

```bash
pip install -r requirements.txt

# Classify a single message
python -m ticket_classifier.cli --text "I can't log into my account, it's locked."

# Classify a CSV of tickets (expects a column with the ticket text)
python -m ticket_classifier.cli --input examples/sample_tickets.csv --output examples/classified_output.csv --column text
```

Or use it as a library:

```python
from ticket_classifier import TicketClassifier

classifier = TicketClassifier()
result = classifier.classify("My invoice was double charged, please refund.")

print(result.category)      # "Billing"
print(result.confidence)    # 1.0
print(result.is_urgent)     # True
```

## Project layout

```
ticket_classifier/
  rules.py        Category definitions: keywords, regex patterns, urgency signals
  classifier.py    Scoring engine that turns rules + text into a ClassificationResult
  cli.py           Command-line interface (single text or CSV batch mode)
tests/
  test_classifier.py
examples/
  sample_tickets.csv
  classified_output.csv
docs/
  SETUP.md         Step-by-step setup and extension guide
```

## Running tests

```bash
python -m pytest tests/ -v
```

## Extending the tool

See [docs/SETUP.md](docs/SETUP.md) for a full walkthrough of how to add new
categories, tune keyword weights, and wire the classifier into a ticketing
pipeline.

## License

MIT
