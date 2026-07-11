# Setup & Extension Guide

This is a knowledge-base style walkthrough for teammates who need to run,
integrate, or extend the Support Ticket Auto-Classifier.

## 1. Requirements

- Python 3.9 or later
- No external services or API keys — everything runs locally

## 2. Installing

Clone the repo and install dependencies (only `pytest`, for running tests):

```bash
git clone <repo-url>
cd support-ticket-classifier
pip install -r requirements.txt
```

Optionally install it as an editable package so `ticket_classifier` can be
imported from anywhere on your machine:

```bash
pip install -e .
```

## 3. Running the classifier

### Single ticket (ad hoc / debugging)

```bash
python -m ticket_classifier.cli --text "The app crashed and I lost my work, this is urgent."
```

Output is JSON:

```json
{
  "category": "Technical Issue",
  "confidence": 1.0,
  "is_urgent": true,
  "matched_keywords": ["crash", "crashed"],
  "scores": {"Technical Issue": 4.0}
}
```

### Batch mode (CSV in, CSV out)

Your input CSV needs a column containing the raw ticket text (default column
name is `text`; override with `--column`):

```bash
python -m ticket_classifier.cli \
  --input path/to/tickets.csv \
  --output path/to/classified.csv \
  --column text
```

The output CSV is the input CSV with three columns appended: `category`,
`confidence`, `is_urgent`.

### As a library

```python
from ticket_classifier import TicketClassifier

classifier = TicketClassifier()
results = classifier.classify_batch([
    "I was overcharged on my invoice",
    "Can't log in, password reset link isn't working",
])
for r in results:
    print(r.category, r.confidence, r.is_urgent)
```

## 4. How classification works

Each category is defined as a `Rule` in [`ticket_classifier/rules.py`](../ticket_classifier/rules.py)
with three kinds of signals:

1. **Keywords** — a dict of phrase → weight. Longer, more specific phrases
   ("data breach") should carry higher weight than generic ones ("help").
2. **Patterns** — regex for structured signals, like order numbers
   (`order\s*#?\d+`) or dollar amounts (`\$\d+`).
3. **Urgency keywords** — a subset of keywords that, if matched, flag the
   ticket as `is_urgent = True` regardless of which category wins.

`TicketClassifier.classify()` lowercases the input, checks every rule for
keyword/pattern hits, sums the weighted score per category, and returns the
highest-scoring category. `confidence` is that category's score divided by
the total score across all categories — a ticket that only matches one
category's signals gets confidence `1.0`; an ambiguous ticket that partially
matches two categories gets a lower score reflecting the overlap. If nothing
matches, it falls back to `General Inquiry` with confidence `0.0`.

## 5. Adding a new category

Open `ticket_classifier/rules.py` and append a new `Rule` to `DEFAULT_RULES`:

```python
Rule(
    category="Data Export",
    keywords={
        "export data": 2.0,
        "csv export": 2.0,
        "download my data": 2.0,
        "data export": 2.5,
    },
    patterns=[r"export\s+(my\s+)?data"],
    urgency_keywords=set(),
),
```

Then add a test in `tests/test_classifier.py` asserting a representative
sentence lands in that category. Run `python -m pytest tests/ -v` to confirm
it doesn't collide with existing categories — if a ticket now scores evenly
across two categories, tighten weights or add a more specific keyword.

## 6. Tuning weights

If you notice misclassifications in production:

1. Find the ticket text that was misclassified.
2. Run it through `--text` mode and inspect the `scores` dict to see which
   categories were competing.
3. Either raise the weight of the correct category's matching keyword, or
   add a new, more specific keyword/pattern for that category.
4. Add a regression test for that exact ticket so it doesn't regress later.

## 7. Integrating with a real ticketing pipeline

The classifier has no I/O dependencies beyond what you feed it, so it drops
into most pipelines as a pure function:

- **Webhook/queue consumer**: call `classifier.classify(ticket.body)` when a
  new ticket event arrives and write `result.category` back to your
  ticketing system's category field.
- **Nightly batch job**: export unclassified tickets to CSV, run CLI batch
  mode, re-import the `category`/`is_urgent` columns.
- **Pre-triage filter**: use `is_urgent` to route tickets into a
  high-priority queue before category-based routing.

## 8. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Everything falls back to `General Inquiry` | Ticket text doesn't contain any defined keywords | Add category-specific keywords/patterns for your domain |
| Two categories always tie | Overlapping generic keywords (e.g. "help") | Lower the weight of generic keywords, raise weight of specific ones |
| `Column '<name>' not found` error in CLI | `--column` doesn't match your CSV header | Check the CSV header row and pass the exact column name |
