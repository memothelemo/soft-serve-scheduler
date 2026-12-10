import sys

from PySide6.QtWidgets import QApplication

from .app import SchedulerApp


def main() -> None:
    app = QApplication(sys.argv)
    window = SchedulerApp()
    window.show()
    sys.exit(app.exec())
