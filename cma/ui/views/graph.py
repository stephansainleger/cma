"""Graph view - Interactive simulation charts"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

import matplotlib

matplotlib.use("TkAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from ...engine.simulator import SimulationResult
from ..theme import ThemeColors


class GraphView(ttk.Frame):
    """View displaying simulation charts"""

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
        sequences = [s.sequence_id for s in self.result.sequences]
        cf_balances = [s.cf_balance for s in self.result.sequences]
        bcm_balances = [s.bcm_balance for s in self.result.sequences]
        ratios = [s.ratio_r for s in self.result.sequences]
        bonus_rate = self.result.config.bonus_rate

        fig = Figure(figsize=(12, 8), dpi=100)
        fig.patch.set_facecolor(self.theme.graph_bg)

        # Chart 1: CF and BCM balances
        ax1 = fig.add_subplot(211)
        ax1.set_facecolor(self.theme.graph_bg)

        ax1.plot(
            sequences,
            cf_balances,
            color=self.theme.graph_line_cf,
            label="CF Balance",
            linewidth=1.5,
        )
        ax1.plot(
            sequences,
            bcm_balances,
            color=self.theme.graph_line_bcm,
            label="BCM Balance",
            linewidth=1.5,
        )

        ax1.set_xlabel("Sequence", color=self.theme.fg_primary)
        ax1.set_ylabel("Balance (units)", color=self.theme.fg_primary)
        ax1.set_title(
            "CF and BCM Balance Evolution",
            color=self.theme.fg_primary,
            fontsize=12,
            fontweight="bold",
        )
        ax1.legend(loc="upper right")
        ax1.grid(True, color=self.theme.graph_grid, alpha=0.5)
        ax1.tick_params(colors=self.theme.fg_secondary)

        ax1.axhline(y=0, color=self.theme.fg_muted, linestyle="--", linewidth=0.5)

        # Chart 2: Ratio R vs Rate B
        ax2 = fig.add_subplot(212)
        ax2.set_facecolor(self.theme.graph_bg)

        ax2.plot(
            sequences,
            ratios,
            color=self.theme.graph_line_ratio,
            label=f"Ratio R",
            linewidth=1.5,
        )

        ax2.axhline(
            y=bonus_rate,
            color=self.theme.graph_line_bonus,
            linestyle="--",
            label=f"Target Rate B ({bonus_rate:.2%})",
            linewidth=2,
        )

        ax2.set_xlabel("Sequence", color=self.theme.fg_primary)
        ax2.set_ylabel("Ratio R", color=self.theme.fg_primary)
        ax2.set_title(
            "Ratio R = |BCM| / |CF| Evolution",
            color=self.theme.fg_primary,
            fontsize=12,
            fontweight="bold",
        )
        ax2.legend(loc="upper right")
        ax2.grid(True, color=self.theme.graph_grid, alpha=0.5)
        ax2.tick_params(colors=self.theme.fg_secondary)

        fig.tight_layout(pad=3.0)

        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()

        toolbar_frame = ttk.Frame(self)
        toolbar_frame.pack(side=tk.TOP, fill=tk.X)

        toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
        toolbar.update()

        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
