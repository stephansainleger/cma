"""Tab manager for results display"""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from ...engine.simulator import SimulationResult
from ..theme import ThemeColors
from ..views.summary import SummaryView
from ..views.graph import GraphView
from ..views.table import TableView


class ResultsTabs(ttk.Notebook):
    """Tab manager for simulation results"""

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

        self._create_tabs(on_restart, on_new_simulation, on_export_csv)

    def _create_tabs(
        self,
        on_restart: Callable[[], None],
        on_new_simulation: Callable[[], None],
        on_export_csv: Callable[[], None],
    ) -> None:
        summary_view = SummaryView(
            self,
            self.theme,
            self.result,
            on_restart,
            on_new_simulation,
            on_export_csv,
        )
        self.add(summary_view, text="  Summary  ")

        graph_view = GraphView(self, self.theme, self.result)
        self.add(graph_view, text="  Graphs  ")

        table_view = TableView(self, self.theme, self.result)
        self.add(table_view, text="  Table  ")
