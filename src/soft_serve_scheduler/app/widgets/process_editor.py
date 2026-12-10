from PySide6.QtCore import QModelIndex, QPersistentModelIndex, Qt
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QDialogButtonBox,
                               QHBoxLayout, QPushButton, QSpinBox,
                               QStyledItemDelegate, QStyleOptionViewItem,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from ...simulation import Process
from .table import Table

NAME, ARRIVAL, BURST = 0, 1, 2  # column indices


class ProcessEditor(QDialog):
    """
    A window to add, remove and change processes.

    Nothing is changed until the user presses OK; read the edited list with
    `processes()` once `exec()` returns a truthy value.
    """
    def __init__(self,
                 processes: list[Process],
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Process Editor")
        self.resize(420, 420)

        self.table = Table(["Process", "Arrival", "Burst"])
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked
            | QAbstractItemView.EditTrigger.EditKeyPressed)
        # a process can arrive at 0, but needs at least 1 tick of CPU time
        self.table.setItemDelegateForColumn(ARRIVAL,
                                            _SpinBoxDelegate(0, self.table))
        self.table.setItemDelegateForColumn(BURST,
                                            _SpinBoxDelegate(1, self.table))

        for process in processes:
            self._add_row(process["arrival"], process["burst"])

        add = QPushButton("Add")
        add.clicked.connect(self._add_process)
        remove = QPushButton("Remove")
        remove.clicked.connect(self._remove_selected)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        row = QHBoxLayout()
        row.addWidget(add)
        row.addWidget(remove)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addLayout(row)
        layout.addWidget(buttons)

    def processes(self) -> list[Process]:
        """The processes as currently shown in the editor."""
        return [{
            "arrival": self._value(row, ARRIVAL),
            "burst": self._value(row, BURST),
        } for row in range(self.table.rowCount())]

    def _value(self, row: int, column: int) -> int:
        item = self.table.item(row, column)
        assert item is not None, f"empty cell at ({row}, {column})"
        return int(item.data(Qt.ItemDataRole.EditRole))

    def _add_row(self, arrival: int, burst: int) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)

        name = QTableWidgetItem()
        name.setFlags(name.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.table.setItem(row, NAME, name)

        for column, value in ((ARRIVAL, arrival), (BURST, burst)):
            item = QTableWidgetItem()
            # an int (not text) is what makes the delegate's spin box work
            item.setData(Qt.ItemDataRole.EditRole, value)
            self.table.setItem(row, column, item)

        self._rename()

    def _add_process(self) -> None:
        # arrive right after the latest process, so arrival times stay unique
        latest = max((self._value(row, ARRIVAL)
                      for row in range(self.table.rowCount())),
                     default=-1)
        self._add_row(latest + 1, 1)
        self.table.selectRow(self.table.rowCount() - 1)

    def _remove_selected(self) -> None:
        rows = {item.row() for item in self.table.selectedItems()}
        # bottom-up, so removing a row doesn't shift the ones still to remove
        for row in sorted(rows, reverse=True):
            self.table.removeRow(row)
        self._rename()

    def _rename(self) -> None:
        """Numbers the processes P1, P2, ... in row order."""
        for row in range(self.table.rowCount()):
            item = self.table.item(row, NAME)
            assert item is not None, f"no name cell in row {row}"
            item.setText(f"P{row + 1}")


class _SpinBoxDelegate(QStyledItemDelegate):
    """Edits a cell with a spin box that can't go below `minimum`."""
    def __init__(self, minimum: int, parent: QWidget) -> None:
        super().__init__(parent)
        self.minimum = minimum

    def createEditor(
            self, parent: QWidget, option: QStyleOptionViewItem,
            index: QModelIndex | QPersistentModelIndex) -> QWidget:
        editor = QSpinBox(parent)
        editor.setRange(self.minimum, 9999)
        editor.setFrame(False)
        return editor
