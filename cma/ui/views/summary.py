"""Summary view - Simulation summary"""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from ...config import FORMULA_LABELS, CorrectionFormula
from ...engine.simulator import SimulationResult
from ..theme import ThemeColors


class SummaryView(ttk.Frame):
    """View displaying the simulation summary"""

    def __init__(
        self,
        parent: tk.Widget,
        theme: ThemeColors,
        result: SimulationResult,
        on_restart: Callable[[], None],
        on_new_simulation: Callable[[], None],
        on_export_csv: Callable[[], None],
    ):
        super().__init__(parent)

        self.theme = theme
        self.result = result
        self.on_restart = on_restart
        self.on_new_simulation = on_new_simulation
        self.on_export_csv = on_export_csv

        self._create_widgets()

    def _create_widgets(self) -> None:
        canvas = tk.Canvas(self, highlightthickness=0, bg=self.theme.bg_primary)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview)

        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _on_mousewheel_linux(event):
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel_linux)
        canvas.bind_all("<Button-5>", _on_mousewheel_linux)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        content_frame = ttk.Frame(scrollable_frame, padding=30)
        content_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            content_frame,
            text="Simulation Summary",
            font=("Helvetica", 20, "bold"),
        )
        title_label.pack(pady=(0, 25))

        # Variables section
        variables_items = [
            ("Particulars", str(self.result.config.particulars_count)),
            (
                "Commissioned Structures",
                str(self.result.config.commissioned_structures_count),
            ),
            (
                "Non-Commissioned Structures",
                str(self.result.config.non_commissioned_structures_count),
            ),
            (
                "Bonus Rate B",
                f"{self.result.config.bonus_rate * 100:.2f}%",
            ),
            (
                "Max Correction Rate M",
                f"{self.result.config.max_correction_rate * 100:.2f}%",
            ),
            ("Number of Sequences", str(self.result.config.sequence_count)),
            (
                "Correction Formula",
                FORMULA_LABELS[self.result.config.correction_formula],
            ),
        ]

        if self.result.config.correction_formula == CorrectionFormula.PROPORTIONAL:
            variables_items.append(("K Factor", str(self.result.config.proportional_k)))

        self._create_section(
            content_frame,
            "Simulation Variables",
            variables_items,
        )

        # Results section
        self._create_section(
            content_frame,
            "Results",
            [
                ("Execution Time", f"{self.result.duration_seconds:.2f} seconds"),
                ("Total Loadings", str(self.result.total_loadings)),
                ("Total Transactions", str(self.result.total_transactions)),
                ("Total Reconversions", str(self.result.total_reconversions)),
                (
                    "  - Commissioned",
                    str(self.result.total_commissioned_reconversions),
                ),
                (
                    "  - Non-Commissioned",
                    str(self.result.total_non_commissioned_reconversions),
                ),
            ],
        )

        # Final state section
        self._create_section(
            content_frame,
            "Final State",
            [
                ("CF Balance", f"{self.result.final_cf_balance:,.2f}"),
                ("BCM Balance", f"{self.result.final_bcm_balance:,.2f}"),
                ("Final Ratio R", f"{self.result.final_ratio:.4f}"),
                ("Target Rate B", f"{self.result.config.bonus_rate:.4f}"),
                (
                    "Gap R - B",
                    f"{abs(self.result.final_ratio - self.result.config.bonus_rate):.4f}",
                ),
            ],
        )

        # Buttons
        buttons_frame = ttk.Frame(content_frame)
        buttons_frame.pack(pady=30)

        restart_btn = ttk.Button(
            buttons_frame,
            text="Restart",
            command=self.on_restart,
            width=20,
        )
        restart_btn.pack(side=tk.LEFT, padx=5)

        new_sim_btn = ttk.Button(
            buttons_frame,
            text="New Simulation",
            command=self.on_new_simulation,
            width=20,
        )
        new_sim_btn.pack(side=tk.LEFT, padx=5)

        export_btn = ttk.Button(
            buttons_frame,
            text="Export CSV",
            command=self.on_export_csv,
            width=20,
        )
        export_btn.pack(side=tk.LEFT, padx=5)

    def _create_section(
        self,
        parent: ttk.Frame,
        title: str,
        items: list[tuple[str, str]],
    ) -> None:
        section = ttk.LabelFrame(parent, text=title, padding=15)
        section.pack(fill=tk.X, pady=(0, 20))

        for i, (label, value) in enumerate(items):
            row_frame = ttk.Frame(section)
            row_frame.pack(fill=tk.X, pady=2)

            label_widget = ttk.Label(row_frame, text=label, width=30, anchor=tk.W)
            label_widget.pack(side=tk.LEFT)

            value_widget = ttk.Label(
                row_frame, text=value, font=("Helvetica", 10, "bold")
            )
            value_widget.pack(side=tk.RIGHT)
