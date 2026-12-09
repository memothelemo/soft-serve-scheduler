from pathlib import Path

import customtkinter as tk

from .app import SchedulerApp
from .algorithms import sjf_non_preemptive, sjf_preemptive
from .simulation import run_simulation, Process


def main() -> None:
    CUSTOM_THEME_FILE = Path(__file__).parent / "theme.json"

    # These lines configure the appearance for the GUI
    tk.set_appearance_mode("System")
    tk.set_default_color_theme(str(CUSTOM_THEME_FILE))

    app = SchedulerApp()
    app.mainloop()
