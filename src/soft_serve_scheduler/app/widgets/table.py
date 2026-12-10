from collections.abc import Sequence

from PySide6.QtWidgets import (QAbstractItemView, QHeaderView, QTableWidget,
                               QTableWidgetItem, QWidget)


class Table(QTableWidget):
    """
    A table with whole-row selection, striped rows and no grid lines.

    Read-only by default; call `setEditTriggers(...)` to allow editing.
    """
    def __init__(self,
                 columns: Sequence[str],
                 parent: QWidget | None = None) -> None:
        super().__init__(0, len(columns), parent)
        self.setHorizontalHeaderLabels(columns)
        self.verticalHeader().hide()
        self.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)

    def set_rows(self, rows: Sequence[Sequence[object]]) -> None:
        """Replaces every row; `None` shows as an empty cell."""
        self.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                text = "" if value is None else str(value)
                self.setItem(r, c, QTableWidgetItem(text))
