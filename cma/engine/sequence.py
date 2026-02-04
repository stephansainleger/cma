"""Simulation sequence execution logic"""

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ..config import MIN_LOADING_AMOUNT, MAX_LOADING_AMOUNT, CorrectionFormula
from ..models.wallet import (
    UserWallet,
    ParticularWallet,
    CommissionedStructureWallet,
    NonCommissionedStructureWallet,
    CoffreFortWallet,
    BalanceCreditMutuelWallet,
)
from ..models.operation import Loading, Transaction, Reconversion
from ..models.database import SequenceData
from .calculations import calculate_ratio, calculate_correction_rate


@dataclass
class SequenceRunner:
    """
    Executes a simulation sequence.

    During each sequence:
    - Random number of loadings (max 1 per user wallet)
    - Random number of transactions (max 1 sent per wallet)
    - Random number of reconversions (max 1 per structure)
    """

    # Wallets
    particulars: list[ParticularWallet] = field(default_factory=list)
    commissioned_structures: list[CommissionedStructureWallet] = field(
        default_factory=list
    )
    non_commissioned_structures: list[NonCommissionedStructureWallet] = field(
        default_factory=list
    )
    coffre_fort: CoffreFortWallet = field(default_factory=CoffreFortWallet)
    bcm: BalanceCreditMutuelWallet = field(default_factory=BalanceCreditMutuelWallet)

    # Configuration
    bonus_rate: float = 0.02
    max_correction_rate: float = 0.025
    correction_formula: CorrectionFormula = CorrectionFormula.CONVERGENT
    proportional_k: float = 3.0

    @property
    def all_user_wallets(self) -> list[UserWallet]:
        """All user wallets"""
        return (
            self.particulars
            + self.commissioned_structures
            + self.non_commissioned_structures
        )

    @property
    def all_structures(self) -> list[UserWallet]:
        """All structure wallets"""
        return self.commissioned_structures + self.non_commissioned_structures

    def run_sequence(self, sequence_id: int) -> SequenceData:
        """
        Executes a complete sequence.

        Args:
            sequence_id: Sequence identifier

        Returns:
            Data collected from the sequence
        """
        # Execute operations
        loadings = self._execute_loadings()
        transactions = self._execute_transactions()
        commissioned_reconversions, non_commissioned_reconversions, correction_rates = (
            self._execute_reconversions()
        )

        # Calculate ratio R
        ratio_r = calculate_ratio(self.bcm.balance, self.coffre_fort.balance)

        # Build sequence data
        return SequenceData(
            sequence_id=sequence_id,
            cf_balance=self.coffre_fort.balance,
            bcm_balance=self.bcm.balance,
            ratio_r=ratio_r,
            loading_count=loadings,
            transaction_count=transactions,
            commissioned_reconversion_count=commissioned_reconversions,
            non_commissioned_reconversion_count=non_commissioned_reconversions,
            correction_rates=correction_rates,
        )

    def _execute_loadings(self) -> int:
        """
        Executes loadings for the sequence.

        Returns:
            Number of loadings performed
        """
        count = 0

        # Randomly select wallets to load
        wallets_to_load = random.sample(
            self.all_user_wallets, random.randint(0, len(self.all_user_wallets))
        )

        for wallet in wallets_to_load:
            # Random amount between MIN and MAX
            amount = random.randint(MIN_LOADING_AMOUNT, MAX_LOADING_AMOUNT)

            loading = Loading(
                amount=amount,
                target_wallet=wallet,
                coffre_fort=self.coffre_fort,
                bcm=self.bcm,
                bonus_rate=self.bonus_rate,
            )

            if loading.execute():
                count += 1

        return count

    def _execute_transactions(self) -> int:
        """
        Executes transactions for the sequence.

        Returns:
            Number of transactions performed
        """
        count = 0

        # Wallets with positive balance that can send
        eligible_senders = [w for w in self.all_user_wallets if w.balance > 0]

        if len(eligible_senders) < 2:
            return 0

        # Randomly select senders
        senders = random.sample(
            eligible_senders, random.randint(0, len(eligible_senders))
        )

        for sender in senders:
            # Exclude sender from possible receivers
            possible_receivers = [w for w in self.all_user_wallets if w != sender]

            if not possible_receivers or sender.balance <= 0:
                continue

            receiver = random.choice(possible_receivers)

            # Random amount not exceeding balance
            max_amount = int(sender.balance)
            if max_amount <= 0:
                continue

            amount = random.randint(1, max_amount)

            transaction = Transaction(
                amount=amount,
                source_wallet=sender,
                target_wallet=receiver,
            )

            if transaction.execute():
                count += 1

        return count

    def _execute_reconversions(self) -> tuple[int, int, list[float]]:
        """
        Executes reconversions for the sequence.

        Returns:
            Tuple (commissioned_count, non_commissioned_count, correction_rates)
        """
        commissioned_count = 0
        non_commissioned_count = 0
        correction_rates: list[float] = []

        # Structures with positive balance
        eligible_structures = [s for s in self.all_structures if s.balance > 0]

        if not eligible_structures:
            return 0, 0, []

        # Randomly select structures that will reconvert
        structures_to_reconvert = random.sample(
            eligible_structures, random.randint(0, len(eligible_structures))
        )

        for structure in structures_to_reconvert:
            if structure.balance <= 0:
                continue

            # Random amount not exceeding balance
            max_amount = int(structure.balance)
            if max_amount <= 0:
                continue

            amount = random.randint(1, max_amount)

            # Calculate correction rate for commissioned structures
            correction_rate = 0.0
            is_commissioned = isinstance(structure, CommissionedStructureWallet)

            if is_commissioned:
                correction_rate = calculate_correction_rate(
                    self.bcm.balance,
                    self.coffre_fort.balance,
                    self.bonus_rate,
                    self.max_correction_rate,
                    self.correction_formula,
                    self.proportional_k,
                )

            reconversion = Reconversion(
                amount=amount,
                source_wallet=structure,
                coffre_fort=self.coffre_fort,
                bcm=self.bcm,
                correction_rate=correction_rate,
            )

            if reconversion.execute():
                if is_commissioned:
                    commissioned_count += 1
                    correction_rates.append(correction_rate)
                else:
                    non_commissioned_count += 1

        return commissioned_count, non_commissioned_count, correction_rates
