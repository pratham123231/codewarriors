
"""Wallet data models and student discount logic."""

from dataclasses import dataclass

from campuspay.exceptions import (
    InvalidProfileError,
    NegativeBalanceError,
)

VALID_PROFILES = ("standard", "boursier")


@dataclass
class Wallet:
    """Represents a student CampusPay wallet account."""

    student_id: str
    balance_cents: int
    profile: str = "standard"

    def __post_init__(self) -> None:
        # Validate wallet balance
        if self.balance_cents < 0:
            raise NegativeBalanceError(
                "Balance cannot be negative"
            )

        # Validate student profile
        if self.profile not in VALID_PROFILES:
            raise InvalidProfileError(
                "Invalid student profile"
            )


def calculate_discount(amount_cents: int, profile: str) -> int:
    """Calculate student discount in cents."""

    # Reject negative amounts
    if amount_cents < 0:
        raise ValueError("Amount cannot be negative")

    # Reject invalid profiles
    if profile not in VALID_PROFILES:
        raise InvalidProfileError(
            "Invalid student profile"
        )

    # Apply 20% discount for scholarship students
    if profile == "boursier":
        return int(round(amount_cents * 0.20))

    # Standard students receive no discount
    return 0
