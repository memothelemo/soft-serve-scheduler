from typing import TYPE_CHECKING, Any, Sequence

import customtkinter as tk

if TYPE_CHECKING:
    import pandas as pd


class Table(tk.CTkFrame):
    """Read-only table of labels: a bold header row plus striped data rows.

    It only knows about column names and cell values; anything that is not a
    string is shown with ``str()`` and ``None`` is shown as an empty cell.
    """

    def __init__(self,
                 master,
                 columns: Sequence[str],
                 rows: Sequence[Sequence[Any]] = (),
                 highlight_color: str | tuple[str, str] = ("#3B8ED0",
                                                           "#1F6AA5"),
                 highlight_text_color: str | tuple[str, str] = "white",
                 **kwargs):
        super().__init__(master, **kwargs)
        self.columns = list(columns)
        self.highlight_color = highlight_color
        self.highlight_text_color = highlight_text_color
        self._rows: list[list[tk.CTkLabel]] = []
        self._highlighted: int | None = None

        # stripe color is the theme's "frame inside a frame" shade
        self._stripe_color = tk.ThemeManager.theme["CTkFrame"]["top_fg_color"]
        self._text_color = tk.ThemeManager.theme["CTkLabel"]["text_color"]

        for col, name in enumerate(self.columns):
            self.grid_columnconfigure(col, weight=1, uniform="table")
            tk.CTkLabel(self, text=name,
                        font=("Roboto", 13, "bold")).grid(row=0,
                                                          column=col,
                                                          sticky="ew",
                                                          pady=(8, 4))

        self.set_rows(rows)

    @classmethod
    def from_dataframe(cls,
                       master,
                       df: "pd.DataFrame",
                       index: bool = True,
                       **kwargs) -> "Table":
        """Build a table from a pandas DataFrame; NaN/None cells show empty.

        With ``index=True`` the index becomes the first column, headed by
        ``df.columns.name`` (set via ``rename_axis(columns=...)``) or
        ``df.index.name``.
        """
        # object dtype so NaN can become None instead of rendering as "nan"
        df = df.astype(object).where(df.notna(), None)
        columns = [str(c) for c in df.columns]
        if index:
            columns.insert(0, str(df.columns.name or df.index.name or ""))
        rows = list(df.itertuples(index=index, name=None))
        return cls(master, columns, rows, **kwargs)

    def set_rows(self, rows: Sequence[Sequence[Any]]) -> None:
        """Replace every data row. Each row needs one value per column."""
        for row in rows:
            if len(row) != len(self.columns):
                raise ValueError(f"expected {len(self.columns)} values per "
                                 f"row, got {len(row)}: {row!r}")

        for cells in self._rows:
            for cell in cells:
                cell.destroy()
        self._rows = []
        # row positions may mean different things now, so drop the highlight
        self._highlighted = None

        for i, row in enumerate(rows):
            cells = []
            for col, value in enumerate(row):
                cell = tk.CTkLabel(self,
                                   text="" if value is None else str(value),
                                   corner_radius=0,
                                   font=("Roboto", 13))
                # header is grid row 0; no padx so stripes run edge to edge
                cell.grid(row=i + 1, column=col, sticky="ew")
                cells.append(cell)
            self._rows.append(cells)
            self._paint_row(i)

    def highlight_row(self, index: int | None) -> None:
        """Highlight the data row at ``index`` (0-based, header not counted).

        Only one row is highlighted at a time; ``None`` clears it.
        """
        if index is not None and not 0 <= index < len(self._rows):
            raise IndexError(f"row {index} out of range "
                             f"(table has {len(self._rows)} rows)")

        previous, self._highlighted = self._highlighted, index
        if previous is not None:
            self._paint_row(previous)
        if index is not None:
            self._paint_row(index)

    def _paint_row(self, index: int) -> None:
        if index == self._highlighted:
            fg, text = self.highlight_color, self.highlight_text_color
        else:
            fg = self._stripe_color if index % 2 == 1 else "transparent"
            text = self._text_color
        for cell in self._rows[index]:
            cell.configure(fg_color=fg, text_color=text)
