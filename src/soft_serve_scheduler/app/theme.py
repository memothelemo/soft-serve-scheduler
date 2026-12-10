from pathlib import Path
from string import Template

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

STYLESHEET_FILE = Path(__file__).with_name("theme.qss")

# Legend: (light theme, dark theme)
COLORS = {
    "window": ("#EBEBEB", "#242424"),  # gray92 / gray14
    "card": ("#DBDBDB", "#2B2B2B"),  # gray86 / gray17
    "card_inner": ("#CFCFCF", "#333333"),  # gray81 / gray20
    "text": ("#1A1A1A", "#DCE4EE"),  # gray10 / #DCE4EE
    "accent": ("#7837D4", "#561CA8"),
    "accent_hover": ("#6133A2", "#3A1272"),
    "accent_pressed": ("#4A257F", "#331F50"),
    "accent_text": ("#DCE4EE", "#DCE4EE"),
    "highlight": ("#3B8ED0", "#1F6AA5"),
    "disabled_text": ("#858585", "#9E9E9E"),  # gray52 / gray62
}


def stylesheet() -> str:
    """The app's stylesheet in the light or dark colors, following the system."""
    dark = QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
    template = Template(STYLESHEET_FILE.read_text(encoding="utf-8"))
    return template.substitute({
        name: pair[dark]
        for name, pair in COLORS.items()
    })
