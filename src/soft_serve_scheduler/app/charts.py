import customtkinter as tk

BAR_COLORS = ["#7837D4", "#2A9D8F", "#E76F51", "#E9C46A", "#457B9D"]


class GanttChart(tk.CTkFrame):

    def __init__(self, master, timeline: list[tuple[str, int, int]], **kwargs):
        kwargs.setdefault("fg_color", "transparent")
        super().__init__(master, **kwargs)
        self.timeline = timeline

        self.canvas = tk.CTkCanvas(
            self,
            height=120,
            highlightthickness=0,
            # canvas can't be transparent. we need to match whatever the chart sits in
            bg=self._apply_appearance_mode(self._detect_color_of_master()),
        )
        self.canvas.pack(fill="x", expand=True, padx=16)
        self.canvas.bind("<Configure>", lambda _: self.draw())

    def draw(self) -> None:
        c = self.canvas
        c.delete("all")
        if not self.timeline:
            return

        text_color = self._apply_appearance_mode(
            tk.ThemeManager.theme["CTkLabel"]["text_color"])

        pad, top, bar_h = 10, 10, 60
        end = self.timeline[-1][2]
        scale = (c.winfo_width() - 2 * pad) / end

        # same process -> same color across its segments
        names = sorted({name for name, _, _ in self.timeline})
        colors = {
            n: BAR_COLORS[i % len(BAR_COLORS)]
            for i, n in enumerate(names)
        }

        for name, start, stop in self.timeline:
            x0, x1 = pad + start * scale, pad + stop * scale
            c.create_rectangle(x0,
                               top,
                               x1,
                               top + bar_h,
                               fill=colors[name],
                               outline="")

            c.create_text((x0 + x1) / 2,
                          top + bar_h / 2,
                          text=name,
                          fill="white",
                          font=("Roboto", 12, "bold"))

            c.create_text(x0,
                          top + bar_h + 14,
                          text=str(start),
                          fill=text_color,
                          font=("Roboto", 10, "normal"))

        c.create_text(pad + end * scale,
                      top + bar_h + 14,
                      text=str(end),
                      fill=text_color,
                      font=("Roboto", 10, "normal"))
