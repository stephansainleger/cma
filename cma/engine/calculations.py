"""Calculation functions for the CMA simulator"""

import math
from ..config import CorrectionFormula


def calculate_ratio(bcm_balance: float, cf_balance: float) -> float:
    """
    Calculates the ratio R = |BCM| / |CF|
    """
    if cf_balance == 0:
        return 0.0
    return abs(bcm_balance) / abs(cf_balance)


def calculate_correction_rate(
    bcm_balance: float,
    cf_balance: float,
    bonus_rate: float,
    max_correction_rate: float,
    formula: CorrectionFormula = CorrectionFormula.CONVERGENT,
    proportional_k: float = 3.0,
) -> float:
    """
    Calculates the correction rate C according to the chosen formula.
    """
    R = calculate_ratio(bcm_balance, cf_balance)
    B = bonus_rate
    M = max_correction_rate

    if R <= B:
        return 0.0

    if formula == CorrectionFormula.CONVERGENT:
        C = _formula_convergent(R, B)
    elif formula == CorrectionFormula.LINEAR:
        C = _formula_linear(R, B)
    elif formula == CorrectionFormula.PROPORTIONAL:
        C = _formula_proportional(R, B, proportional_k)
    elif formula == CorrectionFormula.STEPPED:
        C = _formula_stepped(R, B, M)
    elif formula == CorrectionFormula.LOGARITHMIC:
        C = _formula_logarithmic(R, B, M)
    else:
        C = _formula_convergent(R, B)

    return min(C, M)


def _formula_convergent(R: float, B: float) -> float:
    """
    Convergent formula: C = (R - B) / R
    Corrects proportionally to the relative gap.
    """
    return (R - B) / R


def _formula_linear(R: float, B: float) -> float:
    """
    Linear formula: C = R - B
    Corrects by the absolute gap.
    """
    return R - B


def _formula_proportional(R: float, B: float, K: float) -> float:
    """
    Proportional formula: C = K × (R - B)
    Amplifies the correction by a factor K.
    """
    return K * (R - B)


def _formula_stepped(R: float, B: float, M: float) -> float:
    """
    Stepped formula based on R/B.
    """
    ratio = R / B

    if ratio > 2.0:
        return M
    elif ratio > 1.5:
        return M * 0.75
    elif ratio > 1.2:
        return M * 0.50
    else:
        return M * 0.25


def _formula_logarithmic(R: float, B: float, M: float) -> float:
    """
    Logarithmic formula: C = M × ln(R/B) / ln(2)
    Reaches M when R = 2×B.
    """
    if R <= B:
        return 0.0
    return M * math.log(R / B) / math.log(2)


def calculate_loading_amounts(
    total_amount: float, bonus_rate: float
) -> tuple[float, float]:
    """
    Calculates the amounts to debit from CF and BCM for a loading.
    """
    amount_from_cf = total_amount / (1 + bonus_rate)
    amount_from_bcm = amount_from_cf * bonus_rate
    return amount_from_cf, amount_from_bcm


def calculate_reconversion_amounts(
    amount: float, correction_rate: float, is_commissioned: bool
) -> tuple[float, float]:
    """
    Calculates the amounts to credit to CF and BCM for a reconversion.
    """
    if is_commissioned:
        amount_to_bcm = correction_rate * amount
        amount_to_cf = (1 - correction_rate) * amount
    else:
        amount_to_cf = amount
        amount_to_bcm = 0.0
    return amount_to_cf, amount_to_bcm
