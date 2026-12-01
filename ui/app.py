"""Main window: sidebar navigation + page switching + drag & drop + background tasks."""
import queue
import threading

import customtkinter as ctk

from core.config import APP_NAME, APP_SUBTITLE
from core.db import Database
from ui import theme
from ui.comparison import ComparisonPage
from ui.dashboard import DashboardPage
from ui.history import HistoryPage
from ui.locker import LockerPage
from ui.logs import LogsPage

# Drag & drop is optional: if tkinterdnd2 is missing the app still works (Browse button).
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    HAS_DND = True
    _BASES = (ctk.CTk, TkinterDnD.DnDWrapper)
except ImportError:                                   # pragma: no cover
    HAS_DND = False
    _BASES = (ctk.CTk,)


class App(*_BASES):
    def __init__(self):
        super().__init__()
        if HAS_DND:
            self.TkdndVersion = TkinterDnD._require(self)

        ctk.set_appearance_mode("dark")
        self.title(f"{APP_NAME} - {APP_SUBTITLE}")
        self.geometry("1220x780")
        self.minsize(1100, 700)
        self.configure(fg_color=theme.BG)

        self.db = Database()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=26, pady=22)
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.pages = {
            "dashboard": DashboardPage(self.container, self),
            "locker": LockerPage(self.container, self),
            "comparison": ComparisonPage(self.container, self),
            "history": HistoryPage(self.container, self),
            "logs": LogsPage(self.container, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        if HAS_DND:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)

        self.show("dashboard")
        self.db.log_security("APP_START", "INFO", f"CRYPTLOCK started (storage: {self.db.mode_label})")

    # ---------------------------------------------------------------- sidebar
    def _build_sidebar(self):
        bar = ctk.CTkFrame(self, width=240, fg_color=theme.SIDEBAR, corner_radius=0)
        bar.grid(row=0, column=0, sticky="nsw")
        bar.grid_propagate(False)

        ctk.CTkLabel(bar, text="🔐 " + APP_NAME, font=theme.font(24, "bold"),
                     text_color=theme.PURPLE).pack(anchor="w", padx=22, pady=(28, 0))
        ctk.CTkLabel(bar, text=APP_SUBTITLE, font=theme.font(11), text_color=theme.MUTED
                     ).pack(anchor="w", padx=22, pady=(0, 28))

        self.nav_buttons = {}
        items = [("dashboard", "▦   Dashboard"), ("locker", "🔒  File Locker"),
                 ("comparison", "◫   ECB vs CBC"), ("history", "☰   Encryption History"),
                 ("logs", "⚠   Security Logs")]
        for key, text in items:
            btn = ctk.CTkButton(bar, text=text, anchor="w", height=42, corner_radius=10,
                                font=theme.font(14), fg_color="transparent", text_color=theme.MUTED,
                                hover_color=theme.CARD_ALT, command=lambda k=key: self.show(k))
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[key] = btn

        self.mode_label = ctk.CTkLabel(bar, text=f"●  {self.db.mode_label}", font=theme.font(12, "bold"),
                                       text_color=theme.SUCCESS if self.db.mode == "supabase" else theme.WARNING)
        self.mode_label.pack(side="bottom", anchor="w", padx=22, pady=(0, 22))
        ctk.CTkLabel(bar, text="Database", font=theme.font(11), text_color=theme.MUTED
                     ).pack(side="bottom", anchor="w", padx=22)

    # ------------------------------------------------------------- navigation
    def show(self, key):
        for name, btn in self.nav_buttons.items():
            active = name == key
            btn.configure(fg_color=theme.PURPLE_DARK if active else "transparent",
                          text_color=theme.TEXT if active else theme.MUTED)
        self.pages[key].tkraise()
        if hasattr(self.pages[key], "refresh"):
            self.pages[key].refresh()

    def refresh_data(self):
        """Called after any operation so dashboard/history/logs stay up to date."""
        for key in ("dashboard", "history", "logs"):
            self.pages[key].refresh()

    # -------------------------------------------------------------- drag&drop
    def _on_drop(self, event):
        paths = self.tk.splitlist(event.data)        # handles paths containing spaces
        if paths:
            self.show("locker")
            self.pages["locker"].set_file(paths[0])

    # ------------------------------------------------------- background tasks
    def run_async(self, work, done):
        """Run work() in a thread (keeps the UI smooth); call done(ok, result) on the UI thread."""
        results = queue.Queue()

        def target():
            try:
                results.put((True, work()))
            except Exception as exc:                 # noqa: BLE001
                results.put((False, exc))

        threading.Thread(target=target, daemon=True).start()

        def poll():
            try:
                ok, value = results.get_nowait()
            except queue.Empty:
                self.after(60, poll)
                return
            done(ok, value)

        poll()
