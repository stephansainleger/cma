"""CMA Simulator main application"""

import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional

from ..config import SimulationConfig, APP_NAME, APP_TITLE
from ..engine.simulator import Simulator, SimulationResult
from ..export.csv_export import export_to_csv
from .theme import ThemeManager, ThemeColors
from .components.form import ConfigurationForm
from .components.progress import ProgressModal
from .components.tabs import ResultsTabs


class CMASimulatorApp:
    """CMA Simulator main application"""

    ICON_SUN = "☀"
    ICON_MOON = "🌙"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)

        self.theme_manager = ThemeManager()
        self.theme = self.theme_manager.theme

        self._apply_theme()

        self.current_config: Optional[SimulationConfig] = None
        self.current_result: Optional[SimulationResult] = None
        self.simulator: Optional[Simulator] = None
        self.progress_modal: Optional[ProgressModal] = None

        self._create_header()

        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self._show_form()

    def _create_header(self) -> None:
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, side=tk.TOP)

        spacer = ttk.Frame(header)
        spacer.pack(side=tk.LEFT, fill=tk.X, expand=True)

        icon = self.ICON_SUN if self.theme_manager.is_dark else self.ICON_MOON
        self.theme_toggle_btn = tk.Button(
            header,
            text=icon,
            font=("Segoe UI Emoji", 14),
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self._on_toggle_theme,
            bg=self.theme.bg_primary,
            fg=self.theme.fg_primary,
            activebackground=self.theme.bg_secondary,
            activeforeground=self.theme.fg_primary,
            highlightthickness=0,
        )
        self.theme_toggle_btn.pack(side=tk.RIGHT, padx=10, pady=5)

    def _apply_theme(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        self.root.configure(bg=self.theme.bg_primary)

        style.configure(
            "TFrame",
            background=self.theme.bg_primary,
        )
        style.configure(
            "TLabel",
            background=self.theme.bg_primary,
            foreground=self.theme.fg_primary,
        )
        style.configure(
            "TLabelframe",
            background=self.theme.bg_primary,
            foreground=self.theme.fg_primary,
        )
        style.configure(
            "TLabelframe.Label",
            background=self.theme.bg_primary,
            foreground=self.theme.fg_primary,
            font=("Helvetica", 11, "bold"),
        )
        style.configure(
            "TEntry",
            fieldbackground=self.theme.bg_input,
            foreground=self.theme.fg_primary,
        )
        style.configure(
            "TButton",
            background=self.theme.bg_secondary,
            foreground=self.theme.fg_primary,
            padding=(10, 5),
        )
        style.configure(
            "Accent.TButton",
            background=self.theme.accent,
            foreground="#ffffff",
            padding=(20, 10),
            font=("Helvetica", 12, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", self.theme.accent_hover)],
        )
        style.configure(
            "TNotebook",
            background=self.theme.bg_primary,
        )
        style.configure(
            "TNotebook.Tab",
            background=self.theme.bg_secondary,
            foreground=self.theme.fg_primary,
            padding=(15, 8),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.theme.bg_primary)],
        )
        style.configure(
            "Treeview",
            background=self.theme.bg_secondary,
            foreground=self.theme.fg_primary,
            fieldbackground=self.theme.bg_secondary,
        )
        style.configure(
            "Treeview.Heading",
            background=self.theme.bg_primary,
            foreground=self.theme.fg_primary,
            font=("Helvetica", 10, "bold"),
        )
        style.configure(
            "TProgressbar",
            background=self.theme.accent,
            troughcolor=self.theme.bg_secondary,
        )

    def _on_toggle_theme(self) -> None:
        self.theme_manager.toggle()
        self.theme = self.theme_manager.theme

        self._apply_theme()
        self._update_theme_toggle_button()

        if self.current_result:
            self._show_results(self.current_result)
        else:
            self._show_form(self.current_config)

    def _update_theme_toggle_button(self) -> None:
        icon = self.ICON_SUN if self.theme_manager.is_dark else self.ICON_MOON
        self.theme_toggle_btn.configure(
            text=icon,
            bg=self.theme.bg_primary,
            fg=self.theme.fg_primary,
            activebackground=self.theme.bg_secondary,
            activeforeground=self.theme.fg_primary,
        )

    def _clear_main_container(self) -> None:
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def _show_form(self, config: Optional[SimulationConfig] = None) -> None:
        self._clear_main_container()

        form = ConfigurationForm(
            self.main_container,
            self.theme,
            self._on_start_simulation,
        )

        if config:
            form.set_config(config)

        form.pack(fill=tk.BOTH, expand=True)

    def _show_results(self, result: SimulationResult) -> None:
        self._clear_main_container()

        tabs = ResultsTabs(
            self.main_container,
            self.theme,
            result,
            on_restart=self._on_restart,
            on_new_simulation=self._on_new_simulation,
            on_export_csv=self._on_export_csv,
        )
        tabs.pack(fill=tk.BOTH, expand=True)

    def _on_start_simulation(self, config: SimulationConfig) -> None:
        self.current_config = config

        self.progress_modal = ProgressModal(
            self.root,
            self.theme,
            config.sequence_count,
        )

        self.simulator = Simulator(config)
        self.simulator.set_progress_callback(self._on_progress)

        thread = threading.Thread(target=self._run_simulation)
        thread.start()

    def _run_simulation(self) -> None:
        try:
            result = self.simulator.run()
            self.current_result = result
            self.root.after(0, self._on_simulation_complete)
        except Exception as e:
            self.root.after(0, lambda: self._on_simulation_error(str(e)))

    def _on_progress(self, current: int, total: int) -> None:
        if self.progress_modal:
            self.root.after(
                0, lambda: self.progress_modal.update_progress(current, total)
            )

    def _on_simulation_complete(self) -> None:
        if self.progress_modal:
            self.progress_modal.close()
            self.progress_modal = None

        if self.current_result:
            self._show_results(self.current_result)

    def _on_simulation_error(self, error: str) -> None:
        if self.progress_modal:
            self.progress_modal.close()
            self.progress_modal = None

        messagebox.showerror(
            "Simulation Error",
            f"An error occurred during simulation:\n{error}",
        )

    def _on_restart(self) -> None:
        if self.current_config:
            self._on_start_simulation(self.current_config)

    def _on_new_simulation(self) -> None:
        self._show_form(self.current_config)

    def _on_export_csv(self) -> None:
        if not self.current_result:
            return

        filepath = filedialog.asksaveasfilename(
            title="Export Data",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            initialfile="simulation_cma.csv",
        )

        if filepath:
            try:
                export_to_csv(self.current_result, filepath)
                messagebox.showinfo(
                    "Export Successful", f"Data exported to:\n{filepath}"
                )
            except Exception as e:
                messagebox.showerror(
                    "Export Error", f"Unable to export data:\n{str(e)}"
                )

    def run(self) -> None:
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"+{x}+{y}")

        self.root.mainloop()
