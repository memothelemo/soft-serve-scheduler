from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class Card(QFrame):
    """
    A custom widget that has a rounded panel with a title on top.

    Add content below the title with `card.content.addWidget(...)`.
    """
    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        # object names are what the theme's stylesheet targets
        self.setObjectName("card")

        # kept as a typed attribute: `self.layout()` may return None to Pylance
        self.content = QVBoxLayout(self)
        self.content.setContentsMargins(14, 12, 14, 14)

        header = QLabel(title)
        header.setObjectName("cardTitle")
        self.content.addWidget(header)
