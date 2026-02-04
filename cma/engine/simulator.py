"""Main CMA simulation orchestrator"""

import time
from dataclasses import dataclass, field
from typing import Callable, Optional

from ..config import SimulationConfig
from ..models.wallet import (
    create_user_wallets,
    create_technical_wallets,
    ParticularWallet,
    CommissionedStructureWallet,
    NonCommissionedStructureWallet,
    CoffreFortWallet,
    BalanceCreditMutuelWallet,
)
from ..models.database import SimulationDatabase, SequenceData
from .sequence import SequenceRunner


@dataclass
class SimulationResult:
    """Result of a simulation"""

    config: SimulationConfig
    database: SimulationDatabase
    duration_seconds: float
    sequences: list[SequenceData] = field(default_factory=list)

    @property
    def total_loadings(self) -> int:
        """Total number of loadings"""
        return sum(s.loading_count for s in self.sequences)

    @property
    def total_transactions(self) -> int:
        """Total number of transactions"""
        return sum(s.transaction_count for s in self.sequences)

    @property
    def total_reconversions(self) -> int:
        """Total number of reconversions"""
        return sum(s.total_reconversions for s in self.sequences)

    @property
    def total_commissioned_reconversions(self) -> int:
        """Total number of commissioned reconversions"""
        return sum(s.commissioned_reconversion_count for s in self.sequences)

    @property
    def total_non_commissioned_reconversions(self) -> int:
        """Total number of non-commissioned reconversions"""
        return sum(s.non_commissioned_reconversion_count for s in self.sequences)

    @property
    def final_ratio(self) -> float:
        """Final ratio R"""
        if not self.sequences:
            return 0.0
        return self.sequences[-1].ratio_r

    @property
    def final_cf_balance(self) -> float:
        """Final CF balance"""
        if not self.sequences:
            return 0.0
        return self.sequences[-1].cf_balance

    @property
    def final_bcm_balance(self) -> float:
        """Final BCM balance"""
        if not self.sequences:
            return 0.0
        return self.sequences[-1].bcm_balance


class Simulator:
    """
    Simulation orchestrator.

    Manages the full lifecycle of a simulation:
    - Wallet initialization
    - Sequence execution
    - Data collection
    """

    def __init__(self, config: SimulationConfig):
        """
        Initializes the simulator.

        Args:
            config: Simulation configuration
        """
        self.config = config

        # Wallets
        self.particulars: list[ParticularWallet] = []
        self.commissioned_structures: list[CommissionedStructureWallet] = []
        self.non_commissioned_structures: list[NonCommissionedStructureWallet] = []
        self.coffre_fort: Optional[CoffreFortWallet] = None
        self.bcm: Optional[BalanceCreditMutuelWallet] = None

        # Database
        self.database: Optional[SimulationDatabase] = None

        # Progress callback
        self._progress_callback: Optional[Callable[[int, int], None]] = None

        # Cancellation flag
        self._cancelled = False

    def set_progress_callback(self, callback: Callable[[int, int], None]) -> None:
        """
        Sets the progress callback.

        Args:
            callback: Function (current_sequence, total_sequences)
        """
        self._progress_callback = callback

    def cancel(self) -> None:
        """Cancels the running simulation"""
        self._cancelled = True

    def _init_wallets(self) -> None:
        """Initializes wallets for the simulation"""
        # Create user wallets
        (
            self.particulars,
            self.commissioned_structures,
            self.non_commissioned_structures,
        ) = create_user_wallets(
            self.config.particulars_count,
            self.config.commissioned_structures_count,
            self.config.non_commissioned_structures_count,
        )

        # Create technical wallets
        self.coffre_fort, self.bcm = create_technical_wallets()

    def _init_database(self) -> None:
        """Initializes the database"""
        self.database = SimulationDatabase()

    def run(self) -> SimulationResult:
        """
        Runs the complete simulation.

        Returns:
            The simulation results
        """
        self._cancelled = False
        start_time = time.time()

        # Initialization
        self._init_wallets()
        self._init_database()

        # Create sequence runner
        runner = SequenceRunner(
            particulars=self.particulars,
            commissioned_structures=self.commissioned_structures,
            non_commissioned_structures=self.non_commissioned_structures,
            coffre_fort=self.coffre_fort,
            bcm=self.bcm,
            bonus_rate=self.config.bonus_rate,
            max_correction_rate=self.config.max_correction_rate,
            correction_formula=self.config.correction_formula,
            proportional_k=self.config.proportional_k,
        )

        sequences: list[SequenceData] = []

        # Execute sequences
        for i in range(self.config.sequence_count):
            if self._cancelled:
                break

            # Notify progress
            if self._progress_callback:
                self._progress_callback(i + 1, self.config.sequence_count)

            # Execute sequence
            sequence_data = runner.run_sequence(i + 1)

            # Save to database
            self.database.insert_sequence(sequence_data)
            sequences.append(sequence_data)

        # Calculate duration
        duration = time.time() - start_time

        return SimulationResult(
            config=self.config,
            database=self.database,
            duration_seconds=duration,
            sequences=sequences,
        )
