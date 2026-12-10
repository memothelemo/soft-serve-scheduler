from typing import Any

import customtkinter as tk


class Card(tk.CTkFrame):

    def __init__(self, master: Any, title: str, **kwargs):
        super().__init__(master, **kwargs)

        title_label = tk.CTkLabel(self,
                                  text=title,
                                  font=("Roboto", 18, "bold"))

        title_label.pack(anchor="w", padx=12, pady=7)
