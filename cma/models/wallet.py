"""Wallet models for the CMA simulator"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional
import uuid


class WalletType(Enum):
    """Wallet types"""

    PARTICULAR = auto()  # Individual
    COMMISSIONED = auto()  # Commissioned structure
    NON_COMMISSIONED = auto()  # Non-commissioned structure
    COFFRE_FORT = auto()  # CF - Technical wallet
    BALANCE_CREDIT_MUTUEL = auto()  # BCM - Technical wallet


@dataclass
class Wallet(ABC):
    """Abstract base class for all wallets"""

    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    balance: float = 0.0

    @property
    @abstractmethod
    def wallet_type(self) -> WalletType:
        """Wallet type"""
        pass

    @property
    @abstractmethod
    def can_go_negative(self) -> bool:
        """Whether the balance can go negative"""
        pass

    @property
    def is_technical(self) -> bool:
        """Whether this is a technical wallet"""
        return False

    @property
    def is_structure(self) -> bool:
        """Whether this is a structure wallet"""
        return False

    @property
    def is_commissioned(self) -> bool:
        """Whether this is a commissioned structure"""
        return False

    def credit(self, amount: float) -> None:
        """Credits the wallet with the specified amount"""
        if amount < 0:
            raise ValueError("Credit amount must be positive")
        self.balance += amount

    def debit(self, amount: float) -> bool:
        """
        Debits the wallet by the specified amount.

        Returns:
            True if the operation succeeded, False otherwise
        """
        if amount < 0:
            raise ValueError("Debit amount must be positive")

        if not self.can_go_negative and self.balance < amount:
            return False

        self.balance -= amount
        return True

    def can_debit(self, amount: float) -> bool:
        """Checks whether the wallet can be debited by the specified amount"""
        if self.can_go_negative:
            return True
        return self.balance >= amount

    def __post_init__(self):
        if not self.name:
            self.name = f"{self.wallet_type.name}_{self.id}"


# === User Wallets ===


@dataclass
class UserWallet(Wallet, ABC):
    """Base class for user wallets"""

    @property
    def can_go_negative(self) -> bool:
        return False


@dataclass
class ParticularWallet(UserWallet):
    """Individual person wallet"""

    @property
    def wallet_type(self) -> WalletType:
        return WalletType.PARTICULAR


@dataclass
class CommissionedStructureWallet(UserWallet):
    """Commissioned structure wallet"""

    @property
    def wallet_type(self) -> WalletType:
        return WalletType.COMMISSIONED

    @property
    def is_structure(self) -> bool:
        return True

    @property
    def is_commissioned(self) -> bool:
        return True


@dataclass
class NonCommissionedStructureWallet(UserWallet):
    """Non-commissioned structure wallet"""

    @property
    def wallet_type(self) -> WalletType:
        return WalletType.NON_COMMISSIONED

    @property
    def is_structure(self) -> bool:
        return True


# === Technical Wallets ===


@dataclass
class TechnicalWallet(Wallet, ABC):
    """Base class for technical wallets"""

    @property
    def can_go_negative(self) -> bool:
        return True

    @property
    def is_technical(self) -> bool:
        return True


@dataclass
class CoffreFortWallet(TechnicalWallet):
    """COFFRE-FORT (CF) wallet"""

    name: str = "COFFRE-FORT"

    @property
    def wallet_type(self) -> WalletType:
        return WalletType.COFFRE_FORT


@dataclass
class BalanceCreditMutuelWallet(TechnicalWallet):
    """BALANCE CREDIT MUTUEL (BCM) wallet"""

    name: str = "BALANCE-CREDIT-MUTUEL"

    @property
    def wallet_type(self) -> WalletType:
        return WalletType.BALANCE_CREDIT_MUTUEL


# === Factory ===


def create_user_wallets(
    particulars_count: int, commissioned_count: int, non_commissioned_count: int
) -> tuple[
    list[ParticularWallet],
    list[CommissionedStructureWallet],
    list[NonCommissionedStructureWallet],
]:
    """
    Creates user wallets for a simulation.

    Returns:
        Tuple of (particulars, commissioned structures, non-commissioned structures)
    """
    particulars = [
        ParticularWallet(name=f"Particular_{i + 1}") for i in range(particulars_count)
    ]

    commissioned = [
        CommissionedStructureWallet(name=f"CommStructure_{i + 1}")
        for i in range(commissioned_count)
    ]

    non_commissioned = [
        NonCommissionedStructureWallet(name=f"NonCommStructure_{i + 1}")
        for i in range(non_commissioned_count)
    ]

    return particulars, commissioned, non_commissioned


def create_technical_wallets() -> tuple[CoffreFortWallet, BalanceCreditMutuelWallet]:
    """
    Creates technical wallets for a simulation.

    Returns:
        Tuple of (CF, BCM)
    """
    return CoffreFortWallet(), BalanceCreditMutuelWallet()
