from typing import Any

import customtkinter as tk

from .charts import GanttChart
from .table import Table

# Sample timeline: (process, start, end). Not wired to the simulation yet.
SAMPLE_TIMELINE: list[tuple[str, int, int]] = [
    ("P1", 0, 1),
    ("P2", 1, 5),
    ("P4", 5, 10),
    ("P1", 10, 17),
    ("P3", 17, 26),
]

# Sample results matching SAMPLE_TIMELINE. Not wired to the simulation yet.
SAMPLE_RESULT_COLUMNS = [
    "Process", "Arrival", "Burst", "Completion", "Turnaround", "Waiting"
]
SAMPLE_RESULT_ROWS = [
    ("P1", 0, 8, 17, 17, 9),
    ("P2", 1, 4, 5, 4, 0),
    ("P3", 2, 9, 26, 24, 15),
    ("P4", 3, 5, 10, 7, 2),
    ("Avg", None, None, None, 13.0, 6.5),
]


class SchedulerApp(tk.CTk):

    def __init__(self):
        super().__init__()

        self.title("CPU Scheduling Simulator")
        self.geometry("1200x800")
        self.minsize(800, 600)

        frame = tk.CTkFrame(self, fg_color="transparent")
        # uniform makes the weights a true 3:7 split, not just a share of leftover space
        frame.grid_columnconfigure(0, weight=3, uniform="cols")
        frame.grid_columnconfigure(1, weight=7, uniform="cols")
        # row 0 (chart) keeps its natural height, row 1 (results) takes the rest
        frame.grid_rowconfigure(1, weight=1)
        frame.pack(fill="both", expand=True, pady="10")

        controls = tk.CTkFrame(frame)
        controls.pack(fill="both")
        controls.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(10, 5))

        title_label = tk.CTkLabel(controls,
                                  text="Controls",
                                  font=("Roboto", 20, "bold"))

        title_label.pack(anchor="center", fill="x", pady=12)

        tk.CTkButton(controls, text="Add Process",
                     font=("Roboto", 14)).pack(fill="x", padx=10, pady=(0, 3))

        tk.CTkButton(controls, text="Run Algorithm",
                     font=("Roboto", 14)).pack(fill="x", padx=10, pady=(3, 3))

        tk.CTkButton(controls, text="Debug Algorithm",
                     font=("Roboto", 14)).pack(fill="x", padx=10, pady=(3, 0))

        gantt_chart = self._add_gantt_chart_frame(frame)
        gantt_chart.grid(row=0, column=1, sticky="new", padx=(5, 10))

        results = self._add_results_frame(frame)
        results.grid(row=1, column=1, sticky="new", padx=(5, 10), pady=(10, 0))

    def _add_results_frame(self, master: Any) -> tk.CTkFrame:
        frame = tk.CTkFrame(master)

        tk.CTkLabel(frame, text="Results",
                    font=("Roboto", 20, "bold")).pack(anchor="center",
                                                      fill="x",
                                                      pady=12)

        table = Table(frame,
                      SAMPLE_RESULT_COLUMNS,
                      SAMPLE_RESULT_ROWS,
                      fg_color="transparent")

        table.highlight_row(1)
        table.pack(fill="x", padx=10, pady=(0, 10))

        return frame

    def _add_gantt_chart_frame(self, master: Any) -> tk.CTkFrame:
        frame = tk.CTkFrame(master)

        title_label = tk.CTkLabel(frame,
                                  text="Gantt Chart",
                                  font=("Roboto", 20, "bold"))

        title_label.pack(anchor="center", fill="x", pady=12)

        GanttChart(frame, SAMPLE_TIMELINE).pack(fill="x")
        return frame
