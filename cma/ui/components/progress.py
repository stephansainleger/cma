"""Simulation progress modal"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

from ..theme import ThemeColors


class ProgressModal(tk.Toplevel):
    """Modal displaying simulation progress"""

    def __init__(
        self,
        parent: tk.Widget,
        theme: ThemeColors,
        total_sequences: int,
    ):
        super().__init__(parent)

        self.theme = theme
        self.total_sequences = total_sequences

        self.title("Simulation in progress...")
        self.transient(parent)
        self.grab_set()

        width = 400
        height = 150

        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2

        self.geometry(f"{width}x{height}+{x}+{y}")
        self.resizable(False, False)

        self.protocol("WM_DELETE_WINDOW", lambda: None)

        self._create_widgets()

    def _create_widgets(self) -> None:
        container = ttk.Frame(self, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            container,
            text="Simulation in progress...",
            font=("Helvetica", 14, "bold"),
        )
        title_label.pack(pady=(0, 15))

        self.progress_label = ttk.Label(
            container,
            text="Preparing...",
            font=("Helvetica", 11),
        )
        self.progress_label.pack(pady=(0, 10))

        self.progress_bar = ttk.Progressbar(
            container,
            length=350,
            mode="determinate",
            maximum=self.total_sequences,
        )
        self.progress_bar.pack(pady=(0, 10))

        self.percent_label = ttk.Label(
            container,
            text="0%",
            font=("Helvetica", 10),
        )
        self.percent_label.pack()

    def update_progress(self, current: int, total: int) -> None:
        self.progress_bar["value"] = current
        self.progress_bar["maximum"] = total

        percent = int((current / total) * 100) if total > 0 else 0

        self.progress_label.config(text=f"Sequence {current} / {total}")
        self.percent_label.config(text=f"{percent}%")

        self.update()

    def close(self) -> None:
        self.grab_release()
        self.destroy()
