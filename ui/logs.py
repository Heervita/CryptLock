"""Security Logs page (reads security_logs from the database)."""
import customtkinter as ctk

from core.utils import fmt_time
from ui import theme
from ui.widgets import DataTable


class LogsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.rows = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        theme.heading(self, "Security Logs", "Failed unlock attempts and other security events"
                      ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.filter = ctk.CTkSegmentedButton(
            bar, values=["All", "INFO", "WARNING", "CRITICAL"], command=lambda _v: self._render(),
            selected_color=theme.PURPLE, selected_hover_color=theme.PURPLE_DARK, fg_color=theme.CARD_ALT)
        self.filter.set("All")
        self.filter.pack(side="left")
        ctk.CTkButton(bar, text="Refresh", width=90, fg_color=theme.CARD_ALT, hover_color=theme.BORDER,
                      command=self.refresh).pack(side="right")

        self.table = DataTable(self, [("Time", 165), ("Severity", 90), ("Event", 190), ("Message", 400)],
                               color_column=1)
        self.table.grid(row=2, column=0, sticky="nsew")

    def refresh(self):
        self.app.run_async(lambda: self.app.db.get_security_logs(200), self._loaded)

    def _loaded(self, ok, rows):
        self.rows = rows if ok else []
        self._render()

    def _render(self):
        choice = self.filter.get()
        data = self.rows if choice == "All" else [r for r in self.rows if r["severity"] == choice]
        self.table.set_rows([(fmt_time(r["created_at"]), r["severity"], r["event_type"], r["message"])
                             for r in data])
