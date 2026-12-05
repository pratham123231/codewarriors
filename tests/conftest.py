
"""Shared pytest fixtures for CampusPay tests."""

import pytest

from campuspay.repository import WalletRepository
from campuspay.wallet import Wallet


@pytest.fixture
def empty_repo():
    """Provide an empty wallet repository."""
    repo = WalletRepository()
    yield repo
    repo.clear()


@pytest.fixture
def funded_repo():
    """Provide a repository containing Alice and Bob's wallets."""
    repo = WalletRepository()

    alice = Wallet(
        student_id="alice.epita",
        balance_cents=5000,
        profile="boursier",
    )

    bob = Wallet(
        student_id="bob.epita",
        balance_cents=2000,
        profile="standard",
    )

    repo.add_wallet(alice)
    repo.add_wallet(bob)

    yield repo

    repo.clear()
