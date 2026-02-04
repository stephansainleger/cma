"""Configuration and constants for the CMA simulator"""

from dataclasses import dataclass
from enum import Enum
from typing import Final


class CorrectionFormula(Enum):
    """Correction rate C calculation formulas"""

    CONVERGENT = "convergent"
    LINEAR = "linear"
    PROPORTIONAL = "proportional"
    STEPPED = "stepped"
    LOGARITHMIC = "logarithmic"


FORMULA_LABELS: dict[CorrectionFormula, str] = {
    CorrectionFormula.CONVERGENT: "Convergent (recommended)",
    CorrectionFormula.LINEAR: "Simple linear",
    CorrectionFormula.PROPORTIONAL: "Proportional (K factor)",
    CorrectionFormula.STEPPED: "Stepped",
    CorrectionFormula.LOGARITHMIC: "Logarithmic",
}

FORMULA_DESCRIPTIONS: dict[CorrectionFormula, dict] = {
    CorrectionFormula.CONVERGENT: {
        "formula": "C = min(M, (R - B) / R)",
        "description": "Corrects proportionally to the relative gap between R and B.",
        "advantages": [
            "Smooth convergence toward B",
            "Self-regulating (correction decreases as R approaches B)",
            "Good balance between speed and stability",
        ],
        "disadvantages": [
            "Can be slow if M is small",
            "Often hits the M ceiling early on",
        ],
    },
    CorrectionFormula.LINEAR: {
        "formula": "C = min(M, R - B)",
        "description": "Corrects by the absolute gap between R and B.",
        "advantages": [
            "Very easy to understand",
            "Predictable behavior",
            "Very stable",
        ],
        "disadvantages": [
            "Slow correction when the gap is small",
            "Does not account for relative magnitude",
            "Potentially long convergence",
        ],
    },
    CorrectionFormula.PROPORTIONAL: {
        "formula": "C = min(M, K × (R - B))",
        "description": "Amplifies the correction by a configurable factor K.",
        "advantages": [
            "More aggressive correction",
            "Faster convergence",
            "Adjustable to specific needs",
        ],
        "disadvantages": [
            "Requires calibrating K",
            "May oscillate if K is too large",
            "One extra parameter to manage",
        ],
    },
    CorrectionFormula.STEPPED: {
        "formula": "C = M×α based on R/B (α = 1, 0.75, 0.5, 0.25)",
        "description": "Applies correction tiers based on imbalance severity.",
        "advantages": [
            "Very predictable behavior",
            "Easy to explain",
            "Response adapted to severity",
        ],
        "disadvantages": [
            "Abrupt transitions between tiers",
            "Less mathematically smooth",
            "Arbitrary thresholds",
        ],
    },
    CorrectionFormula.LOGARITHMIC: {
        "formula": "C = min(M, M × ln(R/B) / ln(2))",
        "description": "Soft logarithmic correction, reaches M when R = 2×B.",
        "advantages": [
            "Very smooth progression",
            "Avoids abrupt corrections",
            "Stable over the long term",
        ],
        "disadvantages": [
            "More complex to understand",
            "Slower convergence",
            "May never reach B exactly",
        ],
    },
}


# Default simulation variable values
DEFAULT_PARTICULARS_COUNT: Final[int] = 300
DEFAULT_COMMISSIONED_STRUCTURES_COUNT: Final[int] = 50
DEFAULT_NON_COMMISSIONED_STRUCTURES_COUNT: Final[int] = 50
DEFAULT_BONUS_RATE: Final[float] = 0.02  # 2%
DEFAULT_MAX_CORRECTION_RATE: Final[float] = 0.025  # 2.5%
DEFAULT_SEQUENCE_COUNT: Final[int] = 1000
DEFAULT_CORRECTION_FORMULA: Final[CorrectionFormula] = CorrectionFormula.CONVERGENT
DEFAULT_PROPORTIONAL_K: Final[float] = 3.0  # K factor for proportional formula

# Loading amount limits
MIN_LOADING_AMOUNT: Final[int] = 10
MAX_LOADING_AMOUNT: Final[int] = 200

# Application name
APP_NAME: Final[str] = "CMA Simulator"
APP_TITLE: Final[str] = "Mutual Credit Association Simulator"


@dataclass
class SimulationConfig:
    """Configuration for a simulation"""

    particulars_count: int = DEFAULT_PARTICULARS_COUNT
    commissioned_structures_count: int = DEFAULT_COMMISSIONED_STRUCTURES_COUNT
    non_commissioned_structures_count: int = DEFAULT_NON_COMMISSIONED_STRUCTURES_COUNT
    bonus_rate: float = DEFAULT_BONUS_RATE
    max_correction_rate: float = DEFAULT_MAX_CORRECTION_RATE
    sequence_count: int = DEFAULT_SEQUENCE_COUNT
    correction_formula: CorrectionFormula = DEFAULT_CORRECTION_FORMULA
    proportional_k: float = DEFAULT_PROPORTIONAL_K

    @property
    def total_user_wallets(self) -> int:
        """Total number of user wallets"""
        return (
            self.particulars_count
            + self.commissioned_structures_count
            + self.non_commissioned_structures_count
        )

    @property
    def total_structure_wallets(self) -> int:
        """Total number of structure wallets"""
        return (
            self.commissioned_structures_count + self.non_commissioned_structures_count
        )

    def validate(self) -> list[str]:
        """Validates the configuration and returns a list of errors"""
        errors = []

        if self.particulars_count < 0:
            errors.append("Number of particulars must be positive")
        if self.commissioned_structures_count < 0:
            errors.append("Number of commissioned structures must be positive")
        if self.non_commissioned_structures_count < 0:
            errors.append("Number of non-commissioned structures must be positive")
        if not (0 < self.bonus_rate < 1):
            errors.append("Bonus rate must be between 0 and 100%")
        if not (0 < self.max_correction_rate < 1):
            errors.append("Max correction rate must be between 0 and 100%")
        if self.sequence_count < 1:
            errors.append("Number of sequences must be at least 1")
        if self.total_user_wallets < 1:
            errors.append("At least one user wallet is required")
        if self.correction_formula == CorrectionFormula.PROPORTIONAL:
            if self.proportional_k <= 0:
                errors.append("K factor must be positive")

        return errors
