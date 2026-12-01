"""Reusable UI pieces: stat card and a simple scrolling data table."""
import customtkinter as ctk

from ui import theme


class StatCard(ctk.CTkFrame):
    def __init__(self, parent, title, accent=theme.PURPLE):
        super().__init__(parent, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.BORDER)
        ctk.CTkFrame(self, height=4, fg_color=accent, corner_radius=2).pack(fill="x", padx=18, pady=(14, 0))
        self.value = ctk.CTkLabel(self, text="0", font=theme.font(34, "bold"), text_color=theme.TEXT)
        self.value.pack(anchor="w", padx=18, pady=(8, 0))
        ctk.CTkLabel(self, text=title, font=theme.font(13), text_color=theme.MUTED
                     ).pack(anchor="w", padx=18, pady=(0, 14))

    def set(self, number):
        self.value.configure(text=str(number))


class DataTable(ctk.CTkScrollableFrame):
    """columns = [(title, width_px), ...]. Call set_rows(list_of_tuples)."""

    def __init__(self, parent, columns, color_column=None):
        super().__init__(parent, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.BORDER)
        self.columns = columns
        self.color_column = color_column      # index of a column coloured by status
        self._rows = []
        for i, (title, width) in enumerate(columns):
            ctk.CTkLabel(self, text=title.upper(), width=width, anchor="w",
                         font=theme.font(11, "bold"), text_color=theme.MUTED
                         ).grid(row=0, column=i, padx=8, pady=(6, 8), sticky="w")

    def set_rows(self, rows):
        for widgets in self._rows:
            for w in widgets:
                w.destroy()
        self._rows = []
        if not rows:
            lbl = ctk.CTkLabel(self, text="No records yet.", text_color=theme.MUTED)
            lbl.grid(row=1, column=0, columnspan=len(self.columns), pady=30)
            self._rows.append([lbl])
            return
        for r, row in enumerate(rows, start=1):
            widgets = []
            for c, value in enumerate(row):
                color = theme.TEXT
                if c == self.color_column:
                    color = theme.STATUS_COLORS.get(str(value), theme.TEXT)
                lbl = ctk.CTkLabel(self, text=str(value), width=self.columns[c][1], anchor="w",
                                   justify="left", wraplength=self.columns[c][1],
                                   font=theme.font(12, "bold" if c == self.color_column else "normal"),
                                   text_color=color)
                lbl.grid(row=r, column=c, padx=8, pady=5, sticky="w")
                widgets.append(lbl)
            self._rows.append(widgets)
