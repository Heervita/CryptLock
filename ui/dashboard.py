"""Dashboard page: totals, recent activity and a short AES-256 explainer."""
import customtkinter as ctk

from core.utils import fmt_time, human_size
from ui import theme
from ui.widgets import DataTable, StatCard


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="cards")
        self.grid_rowconfigure(3, weight=1)

        theme.heading(self, "Dashboard", "Overview of your encrypted files and activity"
                      ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 16))

        self.cards = {
            "total": StatCard(self, "Total operations", theme.PURPLE),
            "locked": StatCard(self, "Files locked", theme.BLUE),
            "unlocked": StatCard(self, "Files unlocked", theme.SUCCESS),
            "failed": StatCard(self, "Failed attempts", theme.DANGER),
        }
        for i, card in enumerate(self.cards.values()):
            card.grid(row=1, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0 if i == 3 else 8))

        info = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=14,
                            border_width=1, border_color=theme.BORDER)
        info.grid(row=2, column=0, columnspan=4, sticky="ew", pady=16)
        ctk.CTkLabel(info, text="How CRYPTLOCK protects your files", font=theme.font(15, "bold"),
                     text_color=theme.TEXT).pack(anchor="w", padx=18, pady=(14, 4))
        ctk.CTkLabel(
            info, justify="left", anchor="w", wraplength=900, font=theme.font(12), text_color=theme.MUTED,
            text=("1. Your password is stretched into a 256-bit key using PBKDF2-HMAC-SHA256 (600,000 rounds + random salt).\n"
                  "2. The file is encrypted with AES-256-GCM, which also detects wrong passwords and tampering.\n"
                  "3. Only metadata (file name, size, status, time) is saved to the database - never passwords, keys or file contents.")
        ).pack(anchor="w", padx=18, pady=(0, 14))

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.grid(row=3, column=0, columnspan=4, sticky="nsew")
        bottom.grid_columnconfigure(0, weight=1)
        bottom.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(bottom, text="Recent activity", font=theme.font(15, "bold"),
                     text_color=theme.TEXT).grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.table = DataTable(bottom, [("Time", 170), ("File", 280), ("Operation", 100),
                                        ("Size", 90), ("Status", 100)], color_column=4)
        self.table.grid(row=1, column=0, sticky="nsew")

    def refresh(self):
        self.app.run_async(self.app.db.stats, self._show)

    def _show(self, ok, stats):
        if not ok:
            return
        for key, card in self.cards.items():
            card.set(stats[key])
        self.table.set_rows([(fmt_time(o["created_at"]), o["file_name"], o["operation"],
                              human_size(o["file_size"]), o["status"]) for o in stats["recent"]])
