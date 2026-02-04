"""Operation models for the CMA simulator"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Optional
import uuid

from .wallet import (
    Wallet,
    UserWallet,
    CoffreFortWallet,
    BalanceCreditMutuelWallet,
    CommissionedStructureWallet,
    NonCommissionedStructureWallet,
)


class OperationType(Enum):
    """Operation types"""

    LOADING = auto()  # Loading
    TRANSACTION = auto()  # Transaction
    RECONVERSION = auto()  # Reconversion


@dataclass
class Operation(ABC):
    """Abstract base class for all operations"""

    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    amount: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    executed: bool = False

    @property
    @abstractmethod
    def operation_type(self) -> OperationType:
        """Operation type"""
        pass

    @abstractmethod
    def execute(self) -> bool:
        """
        Executes the operation.

        Returns:
            True if the operation succeeded, False otherwise
        """
        pass


@dataclass
class Loading(Operation):
    """
    Loading of a user wallet.

    A loading consists of 2 sub-loadings:
    - From CF to the target wallet
    - From BCM to the target wallet (rate B of the CF amount)
    """

    target_wallet: Optional[UserWallet] = None
    coffre_fort: Optional[CoffreFortWallet] = None
    bcm: Optional[BalanceCreditMutuelWallet] = None
    bonus_rate: float = 0.02  # Bonus rate B

    # Detailed amounts after execution
    amount_from_cf: float = 0.0
    amount_from_bcm: float = 0.0

    @property
    def operation_type(self) -> OperationType:
        return OperationType.LOADING

    def execute(self) -> bool:
        """
        Executes the loading.

        The total amount is split between CF and BCM according to the bonus rate.
        - Amount from CF = total_amount / (1 + B)
        - Amount from BCM = amount_from_CF * B
        """
        if self.executed:
            return False

        if not all([self.target_wallet, self.coffre_fort, self.bcm]):
            return False

        if self.amount <= 0:
            return False

        # Calculate amounts
        self.amount_from_cf = self.amount / (1 + self.bonus_rate)
        self.amount_from_bcm = self.amount_from_cf * self.bonus_rate

        # Debit technical wallets (can go negative)
        self.coffre_fort.debit(self.amount_from_cf)
        self.bcm.debit(self.amount_from_bcm)

        # Credit the user wallet
        self.target_wallet.credit(self.amount)

        self.executed = True
        return True


@dataclass
class Transaction(Operation):
    """
    Transaction between two user wallets.

    Simple transfer of monetary units.
    """

    source_wallet: Optional[UserWallet] = None
    target_wallet: Optional[UserWallet] = None

    @property
    def operation_type(self) -> OperationType:
        return OperationType.TRANSACTION

    def execute(self) -> bool:
        """
        Executes the transaction.

        The amount cannot exceed the sender wallet's balance.
        """
        if self.executed:
            return False

        if not all([self.source_wallet, self.target_wallet]):
            return False

        if self.amount <= 0:
            return False

        if self.source_wallet == self.target_wallet:
            return False

        # Check sufficient balance
        if not self.source_wallet.can_debit(self.amount):
            return False

        # Perform the transfer
        if not self.source_wallet.debit(self.amount):
            return False

        self.target_wallet.credit(self.amount)

        self.executed = True
        return True


@dataclass
class Reconversion(Operation):
    """
    Reconversion of a structure wallet to the technical wallets.

    - Commissioned structure: splits between CF (1-C)*X and BCM C*X
    - Non-commissioned structure: full transfer to CF
    """

    source_wallet: Optional[UserWallet] = None  # Must be a structure
    coffre_fort: Optional[CoffreFortWallet] = None
    bcm: Optional[BalanceCreditMutuelWallet] = None
    correction_rate: float = 0.0  # Correction rate C

    # Detailed amounts after execution
    amount_to_cf: float = 0.0
    amount_to_bcm: float = 0.0

    @property
    def operation_type(self) -> OperationType:
        return OperationType.RECONVERSION

    @property
    def is_commissioned(self) -> bool:
        """Whether the reconversion comes from a commissioned structure"""
        return isinstance(self.source_wallet, CommissionedStructureWallet)

    def execute(self) -> bool:
        """
        Executes the reconversion.

        - If commissioned structure:
          - to CF: (1-C) * amount
          - to BCM: C * amount
        - If non-commissioned structure:
          - to CF: full amount
        """
        if self.executed:
            return False

        if not all([self.source_wallet, self.coffre_fort, self.bcm]):
            return False

        if self.amount <= 0:
            return False

        # Verify it is indeed a structure
        if not self.source_wallet.is_structure:
            return False

        # Check balance
        if not self.source_wallet.can_debit(self.amount):
            return False

        # Debit the structure
        if not self.source_wallet.debit(self.amount):
            return False

        # Split according to structure type
        if self.is_commissioned:
            # Commissioned structure: split between CF / BCM
            self.amount_to_bcm = self.correction_rate * self.amount
            self.amount_to_cf = (1 - self.correction_rate) * self.amount
        else:
            # Non-commissioned structure: everything to CF
            self.amount_to_cf = self.amount
            self.amount_to_bcm = 0.0

        # Credit technical wallets
        self.coffre_fort.credit(self.amount_to_cf)
        self.bcm.credit(self.amount_to_bcm)

        self.executed = True
        return True
