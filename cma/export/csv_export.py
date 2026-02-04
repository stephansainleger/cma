"""CSV export of simulation data"""

import csv
from pathlib import Path
from typing import Union

from ..engine.simulator import SimulationResult


def export_to_csv(result: SimulationResult, filepath: Union[str, Path]) -> None:
    """
    Exports simulation data to CSV format.

    Args:
        result: Simulation result to export
        filepath: Output file path
    """
    filepath = Path(filepath)

    headers = [
        "Sequence",
        "CF_Balance",
        "BCM_Balance",
        "Ratio_R",
        "Loadings",
        "Transactions",
        "Commissioned_Reconversions",
        "Non_Commissioned_Reconversions",
        "Avg_Correction_Rate",
        "Correction_Rates",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")

        writer.writerow(["# CMA Simulation"])
        writer.writerow([f"# Particulars: {result.config.particulars_count}"])
        writer.writerow(
            [
                f"# Commissioned_Structures: {result.config.commissioned_structures_count}"
            ]
        )
        writer.writerow(
            [
                f"# Non_Commissioned_Structures: {result.config.non_commissioned_structures_count}"
            ]
        )
        writer.writerow([f"# Bonus_Rate_B: {result.config.bonus_rate}"])
        writer.writerow(
            [f"# Max_Correction_Rate_M: {result.config.max_correction_rate}"]
        )
        writer.writerow([f"# Sequence_Count: {result.config.sequence_count}"])
        writer.writerow([f"# Duration_Seconds: {result.duration_seconds:.2f}"])
        writer.writerow([])

        writer.writerow(headers)

        for seq in result.sequences:
            correction_rates_str = ",".join(f"{c:.6f}" for c in seq.correction_rates)

            row = [
                seq.sequence_id,
                f"{seq.cf_balance:.2f}",
                f"{seq.bcm_balance:.2f}",
                f"{seq.ratio_r:.6f}",
                seq.loading_count,
                seq.transaction_count,
                seq.commissioned_reconversion_count,
                seq.non_commissioned_reconversion_count,
                f"{seq.avg_correction_rate:.6f}",
                correction_rates_str,
            ]
            writer.writerow(row)

        writer.writerow([])
        writer.writerow(["# Totals"])
        writer.writerow(
            [
                "TOTAL",
                f"{result.final_cf_balance:.2f}",
                f"{result.final_bcm_balance:.2f}",
                f"{result.final_ratio:.6f}",
                result.total_loadings,
                result.total_transactions,
                result.total_commissioned_reconversions,
                result.total_non_commissioned_reconversions,
                "-",
                "-",
            ]
        )
