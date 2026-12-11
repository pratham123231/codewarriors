
"""In-memory wallet repository with atomic transfer operations."""

from typing import Dict

from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)
from campuspay.wallet import Wallet


class WalletRepository:
    """In-memory repository managing student wallets and transactions."""

    def __init__(self) -> None:
        self._wallets: Dict[str, Wallet] = {}

    def add_wallet(self, wallet: Wallet) -> None:
        """Store a new wallet."""
        if wallet.student_id in self._wallets:
            raise DuplicateAccountError(
                f"Wallet already exists: {wallet.student_id}"
            )

        self._wallets[wallet.student_id] = wallet

    def get_wallet(self, student_id: str) -> Wallet:
        """Retrieve a wallet by student ID."""
        if student_id not in self._wallets:
            raise AccountNotFoundError(
                f"Wallet not found: {student_id}"
            )

        return self._wallets[student_id]

    def clear(self) -> None:
        """Remove all wallets."""
        self._wallets.clear()

    def count(self) -> int:
        """Return the number of registered wallets."""
        return len(self._wallets)

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount_cents: int,
    ) -> None:
        """Transfer money atomically between two wallets."""

        if amount_cents <= 0:
            raise ValueError("Transfer amount must be positive")
