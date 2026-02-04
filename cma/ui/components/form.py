"""Simulation configuration form"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional

from ...config import (
    SimulationConfig,
    CorrectionFormula,
    FORMULA_LABELS,
    FORMULA_DESCRIPTIONS,
    DEFAULT_PARTICULARS_COUNT,
    DEFAULT_COMMISSIONED_STRUCTURES_COUNT,
    DEFAULT_NON_COMMISSIONED_STRUCTURES_COUNT,
    DEFAULT_BONUS_RATE,
    DEFAULT_MAX_CORRECTION_RATE,
    DEFAULT_SEQUENCE_COUNT,
    DEFAULT_CORRECTION_FORMULA,
    DEFAULT_PROPORTIONAL_K,
    APP_TITLE,
)
from ..theme import ThemeColors


class FormulaHelpDialog(tk.Toplevel):
    """Dialog showing help for a formula"""

    def __init__(
        self, parent: tk.Widget, theme: ThemeColors, formula: CorrectionFormula
    ):
        super().__init__(parent)

        self.theme = theme
        info = FORMULA_DESCRIPTIONS[formula]

        self.title(f"Help - {FORMULA_LABELS[formula]}")
        self.transient(parent)
        self.grab_set()

        width, height = 500, 400
        x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.resizable(False, False)
        self.configure(bg=theme.bg_primary)

        self._create_content(info)

    def _create_content(self, info: dict) -> None:
        container = ttk.Frame(self, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        formula_frame = ttk.LabelFrame(container, text="Formula", padding=10)
        formula_frame.pack(fill=tk.X, pady=(0, 15))

        formula_label = ttk.Label(
            formula_frame,
            text=info["formula"],
            font=("Courier", 14, "bold"),
        )
        formula_label.pack()

        desc_label = ttk.Label(
            container,
            text=info["description"],
            wraplength=450,
            font=("Helvetica", 11),
        )
        desc_label.pack(pady=(0, 15))

        adv_frame = ttk.LabelFrame(container, text="Advantages", padding=10)
        adv_frame.pack(fill=tk.X, pady=(0, 10))

        for adv in info["advantages"]:
            lbl = ttk.Label(adv_frame, text=f"  + {adv}", foreground="#22c55e")
            lbl.pack(anchor=tk.W)

        disadv_frame = ttk.LabelFrame(container, text="Disadvantages", padding=10)
        disadv_frame.pack(fill=tk.X, pady=(0, 15))

        for disadv in info["disadvantages"]:
            lbl = ttk.Label(disadv_frame, text=f"  - {disadv}", foreground="#ef4444")
            lbl.pack(anchor=tk.W)

        close_btn = ttk.Button(container, text="Close", command=self.destroy)
        close_btn.pack()


class ConfigurationForm(ttk.Frame):
    """Simulation configuration form"""

    def __init__(
        self,
        parent: tk.Widget,
        theme: ThemeColors,
        on_start: Callable[[SimulationConfig], None],
    ):
        super().__init__(parent)

        self.theme = theme
        self.on_start = on_start

        self.var_particulars = tk.StringVar(value=str(DEFAULT_PARTICULARS_COUNT))
        self.var_commissioned = tk.StringVar(
            value=str(DEFAULT_COMMISSIONED_STRUCTURES_COUNT)
        )
        self.var_non_commissioned = tk.StringVar(
            value=str(DEFAULT_NON_COMMISSIONED_STRUCTURES_COUNT)
        )
        self.var_bonus_rate = tk.StringVar(value=str(DEFAULT_BONUS_RATE * 100))
        self.var_max_correction = tk.StringVar(
            value=str(DEFAULT_MAX_CORRECTION_RATE * 100)
        )
        self.var_sequences = tk.StringVar(value=str(DEFAULT_SEQUENCE_COUNT))
        self.var_formula = tk.StringVar(value=DEFAULT_CORRECTION_FORMULA.value)
        self.var_proportional_k = tk.StringVar(value=str(DEFAULT_PROPORTIONAL_K))

        self.k_frame: Optional[ttk.Frame] = None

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

        def _on_mousewheel_linux(event):
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")

        canvas.bind_all("<Button-4>", _on_mousewheel_linux)
        canvas.bind_all("<Button-5>", _on_mousewheel_linux)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        center_frame = ttk.Frame(scrollable_frame)
        center_frame.pack(expand=True, pady=20)

        main_container = ttk.Frame(center_frame, padding=40)
        main_container.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_container,
            text=APP_TITLE,
            font=("Helvetica", 24, "bold"),
        )
        title_label.pack(pady=(0, 30))

        subtitle_label = ttk.Label(
            main_container,
            text="Configure the simulation parameters",
            font=("Helvetica", 12),
        )
        subtitle_label.pack(pady=(0, 30))

        fields_frame = ttk.Frame(main_container)
        fields_frame.pack(fill=tk.X)

        # Wallets section
        wallets_frame = ttk.LabelFrame(fields_frame, text="Wallets", padding=15)
        wallets_frame.pack(fill=tk.X, pady=(0, 20))

        self._create_field(wallets_frame, "Particulars", self.var_particulars, 0)
        self._create_field(
            wallets_frame, "Commissioned Structures", self.var_commissioned, 1
        )
        self._create_field(
            wallets_frame, "Non-Commissioned Structures", self.var_non_commissioned, 2
        )

        # Parameters section
        params_frame = ttk.LabelFrame(fields_frame, text="Parameters", padding=15)
        params_frame.pack(fill=tk.X, pady=(0, 20))

        self._create_field(params_frame, "Bonus Rate B (%)", self.var_bonus_rate, 0)
        self._create_field(
            params_frame, "Max Correction Rate M (%)", self.var_max_correction, 1
        )
        self._create_field(params_frame, "Number of Sequences", self.var_sequences, 2)

        # Correction formula section
        formula_frame = ttk.LabelFrame(
            fields_frame, text="Correction / Commission Rate Formula", padding=15
        )
        formula_frame.pack(fill=tk.X, pady=(0, 20))

        formula_row = ttk.Frame(formula_frame)
        formula_row.pack(fill=tk.X, pady=5)

        formula_label = ttk.Label(formula_row, text="Formula")
        formula_label.pack(side=tk.LEFT)

        help_btn = ttk.Button(
            formula_row,
            text="?",
            width=3,
            command=self._show_formula_help,
        )
        help_btn.pack(side=tk.RIGHT, padx=(5, 0))

        formula_values = [FORMULA_LABELS[f] for f in CorrectionFormula]
        self.formula_combo = ttk.Combobox(
            formula_row,
            values=formula_values,
            state="readonly",
            width=30,
        )
        self.formula_combo.pack(side=tk.RIGHT)
        self.formula_combo.set(FORMULA_LABELS[DEFAULT_CORRECTION_FORMULA])
        self.formula_combo.bind("<<ComboboxSelected>>", self._on_formula_changed)

        self.k_frame = ttk.Frame(formula_frame)

        k_label = ttk.Label(self.k_frame, text="K Factor")
        k_label.pack(side=tk.LEFT)

        k_entry = ttk.Entry(
            self.k_frame,
            textvariable=self.var_proportional_k,
            width=10,
            justify=tk.RIGHT,
        )
        k_entry.pack(side=tk.RIGHT)

        self._update_k_visibility()

        start_button = ttk.Button(
            main_container,
            text="Start Simulation",
            command=self._on_start_click,
            style="Accent.TButton",
        )
        start_button.pack(pady=30)

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas.find_withtag("all")[0], width=event.width)

        canvas.bind("<Configure>", _on_canvas_configure)

    def _create_field(
        self,
        parent: tk.Widget,
        label: str,
        variable: tk.StringVar,
        row: int,
    ) -> None:
        lbl = ttk.Label(parent, text=label)
        lbl.grid(row=row, column=0, sticky=tk.W, pady=5, padx=(0, 20))

        entry = ttk.Entry(parent, textvariable=variable, width=20, justify=tk.RIGHT)
        entry.grid(row=row, column=1, sticky=tk.E, pady=5)

        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=0)

    def _get_selected_formula(self) -> CorrectionFormula:
        selected_label = self.formula_combo.get()
        for formula, label in FORMULA_LABELS.items():
            if label == selected_label:
                return formula
        return DEFAULT_CORRECTION_FORMULA

    def _on_formula_changed(self, event=None) -> None:
        self._update_k_visibility()

    def _update_k_visibility(self) -> None:
        formula = self._get_selected_formula()
        if formula == CorrectionFormula.PROPORTIONAL:
            self.k_frame.pack(fill=tk.X, pady=(10, 0))
        else:
            self.k_frame.pack_forget()

    def _show_formula_help(self) -> None:
        formula = self._get_selected_formula()
        FormulaHelpDialog(self.winfo_toplevel(), self.theme, formula)

    def _on_start_click(self) -> None:
        config = self._validate_and_get_config()
        if config:
            self.on_start(config)

    def _validate_and_get_config(self) -> Optional[SimulationConfig]:
        try:
            particulars = int(self.var_particulars.get())
            commissioned = int(self.var_commissioned.get())
            non_commissioned = int(self.var_non_commissioned.get())
            bonus_rate = float(self.var_bonus_rate.get()) / 100
            max_correction = float(self.var_max_correction.get()) / 100
            sequences = int(self.var_sequences.get())
            formula = self._get_selected_formula()
            proportional_k = float(self.var_proportional_k.get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values.")
            return None

        config = SimulationConfig(
            particulars_count=particulars,
            commissioned_structures_count=commissioned,
            non_commissioned_structures_count=non_commissioned,
            bonus_rate=bonus_rate,
            max_correction_rate=max_correction,
            sequence_count=sequences,
            correction_formula=formula,
            proportional_k=proportional_k,
        )

        errors = config.validate()
        if errors:
            messagebox.showerror("Configuration Error", "\n".join(errors))
            return None

        return config

    def set_config(self, config: SimulationConfig) -> None:
        self.var_particulars.set(str(config.particulars_count))
        self.var_commissioned.set(str(config.commissioned_structures_count))
        self.var_non_commissioned.set(str(config.non_commissioned_structures_count))
        self.var_bonus_rate.set(str(config.bonus_rate * 100))
        self.var_max_correction.set(str(config.max_correction_rate * 100))
        self.var_sequences.set(str(config.sequence_count))
        self.formula_combo.set(FORMULA_LABELS[config.correction_formula])
        self.var_proportional_k.set(str(config.proportional_k))
        self._update_k_visibility()
