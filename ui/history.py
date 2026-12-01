"""Encryption History page (reads file_operations from the database)."""
import customtkinter as ctk

from core.utils import fmt_time, human_size
from ui import theme
from ui.widgets import DataTable


class HistoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.rows = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        theme.heading(self, "Encryption History", "Every lock, unlock and comparison (metadata only)"
                      ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.filter = ctk.CTkSegmentedButton(
            bar, values=["All", "LOCK", "UNLOCK", "COMPARE", "FAILED"], command=lambda _v: self._render(),
            selected_color=theme.PURPLE, selected_hover_color=theme.PURPLE_DARK, fg_color=theme.CARD_ALT)
        self.filter.set("All")
        self.filter.pack(side="left")
        ctk.CTkButton(bar, text="Refresh", width=90, fg_color=theme.CARD_ALT, hover_color=theme.BORDER,
                      command=self.refresh).pack(side="right")

        self.table = DataTable(self, [("Time", 165), ("File", 230), ("Operation", 85), ("Algorithm", 140),
                                      ("Size", 75), ("Status", 80), ("Details", 200)], color_column=5)
        self.table.grid(row=2, column=0, sticky="nsew")

    def refresh(self):
        self.app.run_async(lambda: self.app.db.get_operations(200), self._loaded)

    def _loaded(self, ok, rows):
        self.rows = rows if ok else []
        self._render()

    def _render(self):
        choice = self.filter.get()
        data = self.rows
        if choice == "FAILED":
            data = [r for r in data if r["status"] == "FAILED"]
        elif choice != "All":
            data = [r for r in data if r["operation"] == choice]
        self.table.set_rows([(fmt_time(r["created_at"]), r["file_name"], r["operation"], r["algorithm"],
                              human_size(r["file_size"]), r["status"], r.get("details") or "-") for r in data])
