from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QGridLayout, QHBoxLayout, QLabel,
                               QMainWindow, QMessageBox, QPushButton, QWidget)

from ..simulation import SimulatingProcess
from .state import ALGORITHMS, Mode, state, timeline
from .theme import stylesheet
from .widgets import Card, GanttChart, ProcessEditor, Table

PROCESS_COLUMNS = ["Process", "Arrival", "Burst"]
RESULT_COLUMNS = [
    "Process", "Arrival", "Burst", "Completion", "Turnaround", "Waiting"
]

# How long each step stays on screen when Run Algorithm time-lapses.
# 0 skips the time-lapse and jumps straight to the end; e.g. 100 animates it.
PLAYBACK_INTERVAL_MS = 0


class SchedulerApp(QMainWindow):
    """
    The main window. It only shows the global `state` and forwards clicks to
    it; every decision (what runs, what is locked) is made there.
    """
    def __init__(self) -> None:
        super().__init__()
        state.set_playback_interval(PLAYBACK_INTERVAL_MS)

        self.setWindowTitle("CPU Scheduling Simulator")
        self.resize(1200, 800)
        self.setMinimumSize(800, 600)
        self.setStyleSheet(stylesheet())

        central = QWidget()
        self.setCentralWidget(central)

        grid = QGridLayout(central)
        grid.setContentsMargins(10, 10, 10, 10)
        grid.setSpacing(10)
        # controls/processes : chart/results = 2 : 7,
        # the bottom row (processes, results) takes the leftover height
        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 7)
        grid.setRowStretch(1, 1)

        grid.addWidget(self._controls(), 0, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self._gantt_chart(), 0, 1)
        grid.addWidget(self._processes(), 1, 0)
        grid.addWidget(self._results(), 1, 1)

        state.processes_changed.connect(self._show_processes)
        state.mode_changed.connect(self._sync_controls)
        state.step_changed.connect(self._show_step)
        state.failed.connect(self._show_error)

        self._show_processes()
        self._show_step()

    def _controls(self) -> Card:
        card = Card("Controls")

        self.algorithm_picker = QComboBox()
        for name, algorithm in ALGORITHMS.items():
            self.algorithm_picker.addItem(name, algorithm)
        self.algorithm_picker.setCurrentIndex(
            list(ALGORITHMS.values()).index(state.algorithm))
        self.algorithm_picker.currentIndexChanged.connect(
            lambda: state.set_algorithm(self.algorithm_picker.currentData()))
        card.content.addWidget(self.algorithm_picker)

        self.edit_button = QPushButton("Edit Processes")
        self.edit_button.clicked.connect(self._edit_processes)
        card.content.addWidget(self.edit_button)

        self.run_button = QPushButton("Run Algorithm")
        self.run_button.clicked.connect(state.run)
        card.content.addWidget(self.run_button)

        self.debug_button = QPushButton("Debug Algorithm")
        self.debug_button.clicked.connect(self._toggle_debugging)
        card.content.addWidget(self.debug_button)

        self.previous_button = QPushButton("Previous")
        self.previous_button.clicked.connect(state.previous_step)
        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(state.next_step)
        stepping = QHBoxLayout()
        stepping.addWidget(self.previous_button)
        stepping.addWidget(self.next_button)
        card.content.addLayout(stepping)

        return card

    def _gantt_chart(self) -> Card:
        card = Card("Gantt Chart")
        self.gantt_chart = GanttChart()
        card.content.addWidget(self.gantt_chart)
        self.status = QLabel()
        card.content.addWidget(self.status)
        # this card grows to the Controls card's height; keep the extra
        # space at the bottom so the title lines up with "Controls"
        card.content.addStretch()
        return card

    def _processes(self) -> Card:
        card = Card("Processes")
        self.process_table = Table(PROCESS_COLUMNS)
        card.content.addWidget(self.process_table)
        return card

    def _results(self) -> Card:
        card = Card("Results")
        self.result_table = Table(RESULT_COLUMNS)
        card.content.addWidget(self.result_table)
        return card

    def _edit_processes(self) -> None:
        # modal: the main window takes no clicks while the editor is open,
        # so nothing can start running in the middle of an edit
        editor = ProcessEditor(state.processes, self)
        if editor.exec():
            state.set_processes(editor.processes())

    def _toggle_debugging(self) -> None:
        if state.mode == Mode.DEBUGGING:
            state.stop()
        else:
            state.debug()

    def _sync_controls(self) -> None:
        """Enables only the controls that make sense in the current mode;
        while calculating, that is none of them."""
        idle = state.mode == Mode.IDLE
        debugging = state.mode == Mode.DEBUGGING

        self.algorithm_picker.setEnabled(idle)
        self.edit_button.setEnabled(idle)
        self.run_button.setEnabled(idle or debugging)
        self.debug_button.setEnabled(idle or debugging)
        self.debug_button.setText(
            "Stop Debugging" if debugging else "Debug Algorithm")
        self.previous_button.setEnabled(debugging and state.step_index > 0)
        self.next_button.setEnabled(
            debugging and state.step_index < len(state.steps) - 1)

        if state.mode == Mode.CALCULATING:
            self.status.setText("Calculating…")

    def _show_processes(self) -> None:
        self.process_table.set_rows([(f"P{i + 1}", p["arrival"], p["burst"])
                                     for i, p in enumerate(state.processes)])

    def _show_step(self) -> None:
        self._sync_controls()

        step = state.step
        if step is None:
            self.gantt_chart.set_timeline([], 0)
            self.result_table.set_rows([])
            self.status.setText("")
            return

        # scale to the final time, so the chart fills up step by step
        self.gantt_chart.set_timeline(
            timeline(state.steps[:state.step_index + 1]), state.steps[-1].time)
        self.result_table.set_rows(_result_rows(step.processes))

        if step.current_process >= 0:
            self.result_table.selectRow(step.current_process)
            running = f"P{step.current_process + 1} running"
        else:
            self.result_table.clearSelection()
            running = "idle"
        if state.step_index == len(state.steps) - 1:
            running = "finished"

        self.status.setText(
            f"Step {state.step_index + 1} of "
            f"{len(state.steps)},  current time: {step.time},  "
            f"{running}")

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Simulation failed", message)


def _result_rows(processes: list[SimulatingProcess]) -> list[tuple]:
    """Result rows per process, plus an Avg row once every one finished."""
    rows: list[tuple] = [(f"P{i + 1}", p["arrival"], p["burst"],
                          p["completion"], p["turn_around"], p["waiting"])
                         for i, p in enumerate(processes)]

    turnarounds = [t for p in processes if (t := p["turn_around"]) is not None]
    waits = [w for p in processes if (w := p["waiting"]) is not None]
    if processes and len(turnarounds) == len(waits) == len(processes):
        rows.append(("Avg", None, None, None,
                     round(sum(turnarounds) / len(processes),
                           2), round(sum(waits) / len(processes), 2)))
    return rows
