from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPaintEvent
from PySide6.QtWidgets import QWidget

# one color per process; with more processes than colors, P8 reuses P1's
# fully saturated, and dark enough for the white labels to stay readable
BAR_COLORS = [
    "#7C3AED",  # violet
    "#0D9488",  # teal
    "#EA580C",  # orange
    "#CA8A04",  # amber
    "#2563EB",  # blue
    "#DB2777",  # pink
    "#16A34A",  # green
]

# (process index, start, end); the bar is labelled P<index + 1>
type Segment = tuple[int, int, int]


class GanttChart(QWidget):
    """Draws timeline segments as colored bars on a 0..end time axis."""
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.timeline: list[Segment] = []
        self.end = 0
        self.setFixedHeight(100)

    def set_timeline(self, timeline: list[Segment], end: int) -> None:
        """Shows `timeline`, scaled so that time `end` is the right edge.

        Keeping `end` fixed while `timeline` grows lets a chart fill up
        step by step instead of rescaling every time.
        """
        self.timeline = timeline
        self.end = end
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        if self.end <= 0:
            return

        pad, top, bar_h = 10, 10, 60
        scale = (self.width() - 2 * pad) / self.end

        painter = QPainter(self)
        text_color = self.palette().windowText().color()

        for process, start, stop in self.timeline:
            bar = QRectF(pad + start * scale, top, (stop - start) * scale,
                         bar_h)
            # color by process number, so colors don't shift as bars appear
            painter.fillRect(bar, QColor(BAR_COLORS[process % len(BAR_COLORS)]))
            label = f"P{process + 1}"
            # a label without room around it would run into its neighbours
            label_width = painter.fontMetrics().horizontalAdvance(label)
            if label_width + 8 < bar.width():
                painter.setPen(Qt.GlobalColor.white)
                painter.drawText(bar, label, Qt.AlignmentFlag.AlignCenter)

            painter.setPen(text_color)
            self._draw_tick(painter, bar.left(), top + bar_h, start)
            self._draw_tick(painter, bar.right(), top + bar_h, stop)

    @staticmethod
    def _draw_tick(painter: QPainter, x: float, y: float, time: int) -> None:
        """Draws a time label centered under `x`."""
        painter.drawText(QRectF(x - 20, y, 40, 20), str(time),
                         Qt.AlignmentFlag.AlignCenter)
