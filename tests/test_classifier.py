import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ticket_classifier import TicketClassifier


classifier = TicketClassifier()


def test_billing_ticket():
    result = classifier.classify("I was double charged on my last invoice, please refund me.")
    assert result.category == "Billing"
    assert result.confidence > 0


def test_technical_issue_ticket():
    result = classifier.classify("The app keeps crashing with error 500 every time I open it.")
    assert result.category == "Technical Issue"


def test_account_access_ticket():
    result = classifier.classify("I'm locked out of my account and forgot my password.")
    assert result.category == "Account Access"
    assert result.is_urgent is True


def test_shipping_ticket():
    result = classifier.classify("My package tracking #ABC123456 shows it's delayed by a week.")
    assert result.category == "Shipping & Delivery"


def test_feature_request_ticket():
    result = classifier.classify("Can you add dark mode? It would be a great enhancement.")
    assert result.category == "Feature Request"


def test_security_ticket():
    result = classifier.classify("I think my account was hacked, there's a data breach concern.")
    assert result.category == "Security"
    assert result.is_urgent is True


def test_general_inquiry_fallback():
    result = classifier.classify("hello there")
    assert result.category == "General Inquiry"


def test_empty_text_falls_back():
    result = classifier.classify("")
    assert result.category == "General Inquiry"
    assert result.confidence == 0.0


def test_batch_classification():
    results = classifier.classify_batch([
        "My invoice was overcharged",
        "App crashes on startup with an error",
    ])
    assert len(results) == 2
    assert results[0].category == "Billing"
    assert results[1].category == "Technical Issue"


def test_result_to_dict():
    result = classifier.classify("I can't log in, password reset isn't working")
    data = result.to_dict()
    assert "category" in data
    assert "confidence" in data
    assert "is_urgent" in data
