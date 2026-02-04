"""Table view - Per-sequence data table"""

import tkinter as tk
from tkinter import ttk

from ...engine.simulator import SimulationResult
from ..theme import ThemeColors


class TableView(ttk.Frame):
    """View displaying per-sequence data table"""

    def __init__(
        self,
        parent: tk.Widget,
        theme: ThemeColors,
        result: SimulationResult,
    ):
        super().__init__(parent)

        self.theme = theme
        self.result = result

        self._create_widgets()

    def _create_widgets(self) -> None:
        container = ttk.Frame(self, padding=10)
        container.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            container,
            text="Data per Sequence",
            font=("Helvetica", 14, "bold"),
        )
        title_label.pack(pady=(0, 10))

        tree_frame = ttk.Frame(container)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)

        columns = (
            "sequence",
            "cf_balance",
            "bcm_balance",
            "ratio_r",
            "loadings",
            "transactions",
            "reconversions_comm",
            "reconversions_non_comm",
            "avg_correction",
        )

        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        column_configs = [
            ("sequence", "Sequence", 80, tk.CENTER),
            ("cf_balance", "CF Balance", 120, tk.E),
            ("bcm_balance", "BCM Balance", 120, tk.E),
            ("ratio_r", "Ratio R", 100, tk.E),
            ("loadings", "Loadings", 100, tk.CENTER),
            ("transactions", "Transactions", 100, tk.CENTER),
            ("reconversions_comm", "Comm. Reconv.", 110, tk.CENTER),
            ("reconversions_non_comm", "Non-Comm. Reconv.", 130, tk.CENTER),
            ("avg_correction", "Avg Rate C", 100, tk.E),
        ]

        for col_id, heading, width, anchor in column_configs:
            self.tree.heading(col_id, text=heading, anchor=tk.CENTER)
            self.tree.column(col_id, width=width, anchor=anchor, minwidth=width)

        for seq in self.result.sequences:
            values = (
                seq.sequence_id,
                f"{seq.cf_balance:,.2f}",
                f"{seq.bcm_balance:,.2f}",
                f"{seq.ratio_r:.4f}",
                seq.loading_count,
                seq.transaction_count,
                seq.commissioned_reconversion_count,
                seq.non_commissioned_reconversion_count,
                f"{seq.avg_correction_rate:.4f}" if seq.correction_rates else "-",
            )
            self.tree.insert("", tk.END, values=values)

        self.tree.grid(row=0, column=0, sticky=tk.NSEW)
        vsb.grid(row=0, column=1, sticky=tk.NS)
        hsb.grid(row=1, column=0, sticky=tk.EW)

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        info_label = ttk.Label(
            container,
            text=f"Total: {len(self.result.sequences)} sequences",
            font=("Helvetica", 10),
        )
        info_label.pack(pady=(10, 0))
