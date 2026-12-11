
"""In-memory wallet repository with atomic transfers."""

from typing import Dict

from campuspay.wallet import Wallet
from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)


class WalletRepository:
    """Manage student wallets in memory."""

    def __init__(self) -> None:
        self._wallets: Dict[str, Wallet] = {}

    def add_wallet(self, wallet: Wallet) -> None:
        """Add a wallet to the repository."""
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

    def count(self) -> int:
        """Return the number of wallets."""
        return len(self._wallets)

    def clear(self) -> None:
        """Remove all wallets."""
        self._wallets.clear()

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount_cents: int,
    ) -> None:
        """Transfer money atomically between wallets."""

        if amount_cents <= 0:
            raise ValueError("Transfer amount must be positive")

        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")

        sender = self.get_wallet(from_id)
        receiver = self.get_wallet(to_id)

        if sender.balance_cents < amount_cents:
            raise InsufficientFundsError(
                "Insufficient funds for transfer"
            )

        # Change balances only after all validations succeed.
        sender.balance_cents -= amount_cents
        receiver.balance_cents += amount_cents
