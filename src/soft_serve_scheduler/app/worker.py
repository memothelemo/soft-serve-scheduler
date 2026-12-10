from dataclasses import dataclass

from PySide6.QtCore import QObject, QThread, Signal

from ..simulation import Algorithm, Process, SimulatingProcess, iterate


@dataclass(frozen=True)
class Step:
    """One iteration of a simulation, as yielded by `simulation.iterate`."""
    time: int
    current_process: int  # index into `processes`; -1 when nothing runs
    processes: list[SimulatingProcess]


class SimulationThread(QThread):
    """
    Runs a simulation off the UI thread and sends every step back.

    Signals emitted from `run()` are queued into the receiver's thread, so
    they behave like the sending half of a channel (`mpsc` in Rust): the
    receiver gets each `step` in order, then at most one `failed`, and
    QThread's own `finished` always arrives last.
    """
    step = Signal(object)  # Step
    failed = Signal(str)  # error message

    def __init__(self,
                 processes: list[Process],
                 algorithm: Algorithm,
                 parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.processes = processes
        self.algorithm = algorithm

    def run(self) -> None:
        try:
            for time, current, processes in iterate(self.processes,
                                                    self.algorithm):
                self.step.emit(Step(time, current, processes))
        except Exception as error:
            # report it: an uncaught error would leave the UI waiting forever
            self.failed.emit(f"{type(error).__name__}: {error}")
