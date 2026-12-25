import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ticket_classifier import DEFAULT_RULES, STORE_RULES, TicketClassifier
from ticket_classifier.cli import main

classifier = TicketClassifier(rules=STORE_RULES)


@pytest.mark.parametrize("message, category", [
    ("Where is my order?", "Order Status & Delivery"),
    ("My order hasn't arrived yet", "Order Status & Delivery"),
    ("One item is missing from my parcel", "Order Status & Delivery"),
    ("Order kab aayega? 5 din ho gaye", "Order Status & Delivery"),
    ("I want to exchange my kurta for size L", "Returns & Exchanges"),
    ("How do I return this dress?", "Returns & Exchanges"),
    ("I received the wrong size", "Returns & Exchanges"),
    ("The kurta reached me damaged. I want a refund.", "Returns & Exchanges"),
    ("Size chota hai, change karna hai", "Returns & Exchanges"),
    ("Please cancel my order", "Order Cancellation"),
    ("Cancel my order and refund me", "Order Cancellation"),
    ("When will I get my refund?", "Payment & Refund"),
    ("I was charged twice, Rs 1499 each time", "Payment & Refund"),
    ("Do you have this in XL?", "Product Question"),
    ("Is COD available in Chennai?", "Product Question"),
    ("The colour faded after one wash", "Returns & Exchanges"),
    ("Payment failed but the money was deducted", "Payment & Refund"),
    ("Can I change my address before it ships?", "Order Status & Delivery"),
    ("Third time I'm writing. This is unacceptable.", "Complaint"),
    ("I want to speak to your manager", "Complaint"),
    ("I can't log in to check my order", "Account Access"),
    ("hello", "General Inquiry"),
])
def test_store_messages(message, category):
    assert classifier.classify(message).category == category


@pytest.mark.parametrize("message", [
    "My kurta came torn at the sleeve",
    "You sent the wrong item",
    "I was charged twice",
    "This is unacceptable",
    "Please escalate this to your manager",
])
def test_urgent_messages_are_flagged(message):
    assert classifier.classify(message).is_urgent is True


def test_routine_message_is_not_urgent():
    assert classifier.classify("Where is my order?").is_urgent is False


def test_default_rules_are_unchanged():
    assert [r.category for r in DEFAULT_RULES] == [
        "Billing", "Technical Issue", "Account Access", "Shipping & Delivery",
        "Feature Request", "Complaint", "Security", "General Inquiry",
    ]
    assert "where is my" not in DEFAULT_RULES[3].keywords


def test_cli_can_use_store_rules(capsys):
    main(["--rules", "store", "--text", "Where is my order?"])
    assert '"category": "Order Status & Delivery"' in capsys.readouterr().out
