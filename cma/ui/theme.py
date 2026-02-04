"""Theme management (light/dark mode) for the interface"""

import subprocess
from dataclasses import dataclass
from typing import Optional

try:
    import darkdetect

    DARKDETECT_AVAILABLE = True
except ImportError:
    DARKDETECT_AVAILABLE = False


@dataclass
class ThemeColors:
    """Theme colors"""

    # Background
    bg_primary: str
    bg_secondary: str
    bg_input: str

    # Text
    fg_primary: str
    fg_secondary: str
    fg_muted: str

    # Accent
    accent: str
    accent_hover: str

    # Graphs
    graph_bg: str
    graph_grid: str
    graph_line_cf: str
    graph_line_bcm: str
    graph_line_ratio: str
    graph_line_bonus: str

    # Borders
    border: str

    # Status
    error: str
    success: str


# Light theme
LIGHT_THEME = ThemeColors(
    bg_primary="#ffffff",
    bg_secondary="#f5f5f5",
    bg_input="#ffffff",
    fg_primary="#1a1a1a",
    fg_secondary="#4a4a4a",
    fg_muted="#888888",
    accent="#2563eb",
    accent_hover="#1d4ed8",
    graph_bg="#ffffff",
    graph_grid="#e0e0e0",
    graph_line_cf="#ef4444",
    graph_line_bcm="#3b82f6",
    graph_line_ratio="#10b981",
    graph_line_bonus="#f59e0b",
    border="#d1d5db",
    error="#dc2626",
    success="#16a34a",
)

# Dark theme
DARK_THEME = ThemeColors(
    bg_primary="#1a1a2e",
    bg_secondary="#16213e",
    bg_input="#0f3460",
    fg_primary="#eaeaea",
    fg_secondary="#b8b8b8",
    fg_muted="#6b7280",
    accent="#3b82f6",
    accent_hover="#60a5fa",
    graph_bg="#1a1a2e",
    graph_grid="#374151",
    graph_line_cf="#f87171",
    graph_line_bcm="#60a5fa",
    graph_line_ratio="#34d399",
    graph_line_bonus="#fbbf24",
    border="#374151",
    error="#f87171",
    success="#34d399",
)


def _detect_linux_theme() -> str:
    """
    Detects theme on Linux via gsettings.

    Checks multiple sources in order:
    1. GNOME color-scheme
    2. Cinnamon gtk-theme
    3. GNOME gtk-theme
    """
    checks = [
        ("org.gnome.desktop.interface", "color-scheme"),
        ("org.cinnamon.desktop.interface", "gtk-theme"),
        ("org.gnome.desktop.interface", "gtk-theme"),
    ]

    for schema, key in checks:
        try:
            result = subprocess.run(
                ["gsettings", "get", schema, key],
                capture_output=True,
                text=True,
                timeout=2,
            )
            if result.returncode == 0:
                value = result.stdout.strip().strip("'\"").lower()
                if "dark" in value or "prefer-dark" in value:
                    return "dark"
                if value and value not in ("default", ""):
                    return "light"
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            continue

    return "light"


def detect_system_theme() -> str:
    """
    Detects the system theme.

    Returns:
        "dark" or "light"
    """
    import sys

    if sys.platform.startswith("linux"):
        return _detect_linux_theme()

    if DARKDETECT_AVAILABLE:
        theme = darkdetect.theme()
        if theme:
            if theme.lower() == "dark":
                return "dark"
            elif theme.lower() == "light":
                return "light"

    return "light"


def get_theme(theme_name: Optional[str] = None) -> ThemeColors:
    """
    Gets the theme colors.

    Args:
        theme_name: "dark", "light" or None (auto-detect)

    Returns:
        The theme colors
    """
    if theme_name is None:
        theme_name = detect_system_theme()

    if theme_name == "dark":
        return DARK_THEME
    return LIGHT_THEME


class ThemeManager:
    """Theme manager for the application"""

    def __init__(self, theme_name: Optional[str] = None):
        """
        Initializes the theme manager.

        Args:
            theme_name: "dark", "light" or None (auto-detect)
        """
        self._theme_name = theme_name or detect_system_theme()
        self._theme = get_theme(self._theme_name)

    @property
    def theme(self) -> ThemeColors:
        """Current theme colors"""
        return self._theme

    @property
    def is_dark(self) -> bool:
        """Whether the theme is dark"""
        return self._theme_name == "dark"

    def toggle(self) -> None:
        """Toggles between themes"""
        if self._theme_name == "dark":
            self._theme_name = "light"
        else:
            self._theme_name = "dark"
        self._theme = get_theme(self._theme_name)
