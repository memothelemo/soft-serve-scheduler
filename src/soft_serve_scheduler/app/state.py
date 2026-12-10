from collections.abc import Sequence
from enum import Enum, auto

from PySide6.QtCore import QObject, QTimer, Signal

from ..algorithms import (first_come_first_serve, sjf_non_preemptive,
                          sjf_preemptive)
from ..simulation import Algorithm, Process
from .widgets import Segment
from .worker import SimulationThread, Step

# Choices in the algorithm picker, in display order.
ALGORITHMS: dict[str, Algorithm] = {
    "First Come, First Serve": first_come_first_serve,
    "SJF (non-preemptive)": sjf_non_preemptive,
    "SJF (preemptive)": sjf_preemptive,
}

# Processes the app starts with.
SAMPLE_PROCESSES: list[Process] = [
    {"arrival": 0, "burst": 8},
    {"arrival": 1, "burst": 4},
    {"arrival": 2, "burst": 9},
    {"arrival": 3, "burst": 5},
]


class Mode(Enum):
    IDLE = auto()  # free to edit processes and pick an algorithm
    CALCULATING = auto()  # the simulation thread is working; everything waits
    DEBUGGING = auto()  # stepping back and forth through the steps by hand
    PLAYING = auto()  # time-lapsing through the remaining steps


class AppState(QObject):
    """
    The app's single source of truth: widgets read it and listen to its
    signals instead of keeping their own copies.

    Use the shared instance, `state`, at the bottom of this module.
    """
    processes_changed = Signal()
    algorithm_changed = Signal()
    mode_changed = Signal()
    step_changed = Signal()  # `steps` or `step_index` changed
    failed = Signal(str)  # a simulation raised; carries the message

    def __init__(self) -> None:
        super().__init__()
        self.processes = [p.copy() for p in SAMPLE_PROCESSES]
        self.algorithm: Algorithm = first_come_first_serve
        self.mode = Mode.IDLE
        self.steps: list[Step] = []  # every iteration of the last simulation
        self.step_index = -1  # the step on screen; -1 when there are none

        self._thread: SimulationThread | None = None
        self._then = Mode.IDLE  # the mode to enter once calculating is done
        self._error: str | None = None

        # interval 0 (the default) means "no time-lapse"; see `_play`
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_playback)

    @property
    def locked(self) -> bool:
        """Processes and the algorithm can't change while one is ongoing."""
        return self.mode != Mode.IDLE

    @property
    def step(self) -> Step | None:
        """The step on screen, if any."""
        return self.steps[self.step_index] if self.step_index >= 0 else None

    def set_processes(self, processes: list[Process]) -> None:
        self._check_unlocked()
        self.processes = processes
        self._clear_steps()
        self.processes_changed.emit()

    def set_algorithm(self, algorithm: Algorithm) -> None:
        self._check_unlocked()
        self.algorithm = algorithm
        self._clear_steps()
        self.algorithm_changed.emit()

    def set_playback_interval(self, milliseconds: int) -> None:
        """How long each step stays on screen when Run time-lapses;
        0 skips the time-lapse and jumps straight to the last step."""
        self._timer.setInterval(milliseconds)

    def run(self) -> None:
        """Time-lapses to the last step.

        Continues from the current step while debugging; otherwise calculates
        from scratch first.
        """
        if self.mode == Mode.DEBUGGING:
            self._play()
        elif self.mode == Mode.IDLE:
            self._calculate(then=Mode.PLAYING)

    def debug(self) -> None:
        """Calculates from scratch, then waits on the first step."""
        if self.mode == Mode.IDLE:
            self._calculate(then=Mode.DEBUGGING)

    def stop(self) -> None:
        """Ends debugging or a time-lapse, keeping the current step shown."""
        if self.mode in (Mode.DEBUGGING, Mode.PLAYING):
            self._timer.stop()
            self._set_mode(Mode.IDLE)

    def next_step(self) -> None:
        if self.mode == Mode.DEBUGGING and self.step_index < len(
                self.steps) - 1:
            self.step_index += 1
            self.step_changed.emit()

    def previous_step(self) -> None:
        if self.mode == Mode.DEBUGGING and self.step_index > 0:
            self.step_index -= 1
            self.step_changed.emit()

    def _calculate(self, then: Mode) -> None:
        self._clear_steps()
        self._then = then
        self._error = None
        self._set_mode(Mode.CALCULATING)

        thread = SimulationThread(list(self.processes), self.algorithm, self)
        # the receivers are methods of this QObject, which lives in the UI
        # thread, so Qt queues every message over to it
        thread.step.connect(self._on_step)
        thread.failed.connect(self._on_failed)
        thread.finished.connect(self._on_finished)
        self._thread = thread
        thread.start()

    def _on_step(self, step: Step) -> None:
        self.steps.append(step)

    def _on_failed(self, message: str) -> None:
        self._error = message

    def _on_finished(self) -> None:
        if self._thread is not None:
            # `finished` is sent just before the thread exits; wait it out
            # so the thread object can be deleted safely
            self._thread.wait()
            self._thread.deleteLater()
            self._thread = None

        if self._error is not None:
            self._clear_steps()
            self._set_mode(Mode.IDLE)
            self.failed.emit(self._error)
            return

        self.step_index = 0
        self.step_changed.emit()
        if self._then == Mode.PLAYING:
            self._play()
        else:
            self._set_mode(Mode.DEBUGGING)

    def _play(self) -> None:
        if self._timer.interval() == 0:
            # no time-lapse: one redraw of the final step, not one per step
            self.step_index = len(self.steps) - 1
            self.step_changed.emit()
            self._set_mode(Mode.IDLE)
            return

        self._set_mode(Mode.PLAYING)
        self._timer.start()

    def _advance_playback(self) -> None:
        if self.step_index < len(self.steps) - 1:
            self.step_index += 1
            self.step_changed.emit()
        if self.step_index >= len(self.steps) - 1:
            self._timer.stop()
            self._set_mode(Mode.IDLE)

    def _set_mode(self, mode: Mode) -> None:
        self.mode = mode
        self.mode_changed.emit()

    def _clear_steps(self) -> None:
        self.steps = []
        self.step_index = -1
        self.step_changed.emit()

    def _check_unlocked(self) -> None:
        if self.locked:
            raise RuntimeError(
                f"can't change processes or the algorithm while {self.mode.name.lower()}"
            )


def timeline(steps: Sequence[Step]) -> list[Segment]:
    """Merges consecutive ticks of one process into (process, start, end)
    segments. Idle ticks are left out, so they show as gaps."""
    segments: list[Segment] = []
    previous_time = 0
    for step in steps:
        ran = step.current_process
        if step.time > previous_time and ran >= 0:
            if segments and segments[-1][0] == ran and segments[-1][
                    2] == previous_time:
                segments[-1] = (ran, segments[-1][1], step.time)
            else:
                segments.append((ran, previous_time, step.time))
        previous_time = step.time
    return segments


state = AppState()
