
"""Tests for the CampusPay payment service."""

import pytest
import requests

from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)
from campuspay.service import PaymentService


class DummyResponse:
    """Mock HTTP response."""

    def __init__(self, status_code):
        self.status_code = status_code


def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    """Missing API key should raise MissingApiKeyError."""
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)

    service = PaymentService(empty_repo)

    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification(
            "alice.epita", 1000, "Test payment"
        )


def test_notification_success_mocked(monkeypatch, empty_repo):
    """Successful HTTP notification should return True."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    def fake_post(url, headers, json, timeout):
        assert url == PaymentService.DEFAULT_NOTIFICATION_URL
        assert headers["Authorization"] == "Bearer test_secret_123"
        assert json["student_id"] == "alice.epita"
        assert json["amount_cents"] == 1000
        assert json["message"] == "Test payment"
        assert timeout == 5.0
        return DummyResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(empty_repo)

    result = service.send_payment_notification(
        "alice.epita", 1000, "Test payment"
    )

    assert result is True


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    """Network errors should become NotificationFailedError."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Network down")

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError):
        service.send_payment_notification(
            "alice.epita", 1000, "Test payment"
        )


def test_notification_http_500_raises(monkeypatch, empty_repo):
    """An HTTP error response should raise NotificationFailedError."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    def fake_post(*args, **kwargs):
        return DummyResponse(500)

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="500"):
        service.send_payment_notification(
            "alice.epita", 1000, "Test payment"
        )


def test_pay_with_discount_success(monkeypatch, funded_repo):
    """A boursier student should receive a 20% discount."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    notifications = []

    def fake_post(url, headers, json, timeout):
        notifications.append(json)
        return DummyResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(funded_repo)

    final_amount = service.pay_with_discount(
        "alice.epita", 1000, "Lunch"
    )

    assert final_amount == 800
    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200
    assert len(notifications) == 1
    assert notifications[0]["student_id"] == "alice.epita"
    assert notifications[0]["amount_cents"] == 800
    assert notifications[0]["message"] == "Payment for Lunch"


def test_pay_with_discount_insufficient_funds_raises(
    monkeypatch, funded_repo
):
    """A payment above the available balance should be rejected."""
    service = PaymentService(funded_repo)

    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount(
            "bob.epita", 5000, "Expensive item"
        )

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000


def test_pay_with_discount_standard_profile(monkeypatch, funded_repo):
    """A standard student should pay the full amount."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    notifications = []

    def fake_post(url, headers, json, timeout):
        notifications.append(json)
        return DummyResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(funded_repo)

    final_amount = service.pay_with_discount(
        "bob.epita", 1000, "Book"
    )

    assert final_amount == 1000
    assert funded_repo.get_wallet("bob.epita").balance_cents == 1000
    assert notifications[0]["amount_cents"] == 1000


def test_pay_with_discount_unknown_student_raises(funded_repo):
    """An unknown student should produce the repository error."""
    from campuspay.exceptions import AccountNotFoundError

    service = PaymentService(funded_repo)

    with pytest.raises(AccountNotFoundError):
        service.pay_with_discount(
            "unknown.student", 1000, "Lunch"
        )
