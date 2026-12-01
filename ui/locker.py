"""File Locker page: pick/drop a file, enter a password, lock or unlock."""
import os
from tkinter import filedialog

import customtkinter as ctk

from core.config import ALGORITHM_NAME, LOCKED_EXT, MIN_PASSWORD_LENGTH
from core.crypto import CryptoError, WrongPasswordError, lock_file, unlock_file
from core.utils import human_size, password_strength
from ui import theme


class LockerPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.path = None
        self.failed_attempts = 0
        self.grid_columnconfigure(0, weight=1)

        theme.heading(self, "File Locker", "Encrypt or decrypt any file with AES-256 and a password"
                      ).grid(row=0, column=0, sticky="w", pady=(0, 16))

        # ---- drop zone ------------------------------------------------------
        zone = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=16,
                            border_width=2, border_color=theme.PURPLE_DARK)
        zone.grid(row=1, column=0, sticky="ew")
        ctk.CTkLabel(zone, text="Drag & drop a file anywhere in this window",
                     font=theme.font(17, "bold"), text_color=theme.TEXT).pack(pady=(22, 2))
        ctk.CTkLabel(zone, text="PDF, image, document - any file type works",
                     font=theme.font(12), text_color=theme.MUTED).pack()
        ctk.CTkButton(zone, text="Browse files", width=150, height=36, fg_color=theme.PURPLE,
                      hover_color=theme.PURPLE_DARK, command=self.browse).pack(pady=(12, 8))
        self.file_label = ctk.CTkLabel(zone, text="No file selected", font=theme.font(13),
                                       text_color=theme.MUTED)
        self.file_label.pack(pady=(0, 18))

        # ---- password card --------------------------------------------------
        card = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=16,
                            border_width=1, border_color=theme.BORDER)
        card.grid(row=2, column=0, sticky="ew", pady=16)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text="Password", font=theme.font(13, "bold"), text_color=theme.TEXT
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 4))
        self.pw = ctk.CTkEntry(card, show="•", height=38, placeholder_text="Enter password",
                               fg_color=theme.CARD_ALT, border_color=theme.BORDER)
        self.pw.grid(row=1, column=0, sticky="ew", padx=20)
        self.pw.bind("<KeyRelease>", self._on_password_typed)

        self.strength_bar = ctk.CTkProgressBar(card, height=6, progress_color=theme.DANGER)
        self.strength_bar.set(0)
        self.strength_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=(8, 0))
        self.strength_label = ctk.CTkLabel(card, text="", font=theme.font(11), text_color=theme.MUTED)
        self.strength_label.grid(row=3, column=0, sticky="w", padx=20)

        ctk.CTkLabel(card, text="Confirm password (needed when locking)", font=theme.font(13, "bold"),
                     text_color=theme.TEXT).grid(row=4, column=0, sticky="w", padx=20, pady=(10, 4))
        self.pw2 = ctk.CTkEntry(card, show="•", height=38, placeholder_text="Re-enter password",
                                fg_color=theme.CARD_ALT, border_color=theme.BORDER)
        self.pw2.grid(row=5, column=0, sticky="ew", padx=20)

        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(card, text="Show password", variable=self.show_var, command=self._toggle_show,
                        fg_color=theme.PURPLE, hover_color=theme.PURPLE_DARK
                        ).grid(row=6, column=0, sticky="w", padx=20, pady=10)

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.grid(row=7, column=0, sticky="ew", padx=20, pady=(0, 6))
        buttons.grid_columnconfigure((0, 1), weight=1)
        self.lock_btn = ctk.CTkButton(buttons, text="🔒  Lock file", height=44, font=theme.font(14, "bold"),
                                      fg_color=theme.PURPLE, hover_color=theme.PURPLE_DARK,
                                      command=lambda: self.start("lock"))
        self.lock_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.unlock_btn = ctk.CTkButton(buttons, text="🔓  Unlock file", height=44, font=theme.font(14, "bold"),
                                        fg_color=theme.BLUE, hover_color=theme.BLUE_DARK,
                                        command=lambda: self.start("unlock"))
        self.unlock_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        self.progress = ctk.CTkProgressBar(card, mode="indeterminate", height=5, progress_color=theme.PURPLE)
        self.progress.grid(row=8, column=0, sticky="ew", padx=20, pady=(8, 0))
        self.progress.grid_remove()
        self.status = ctk.CTkLabel(card, text="", font=theme.font(13), wraplength=850, justify="left")
        self.status.grid(row=9, column=0, sticky="w", padx=20, pady=(8, 16))

    # --------------------------------------------------------------- selecting
    def browse(self):
        path = filedialog.askopenfilename(title="Choose a file")
        if path:
            self.set_file(path)

    def set_file(self, path):
        if not os.path.isfile(path):
            self._say("That is not a file.", theme.DANGER)
            return
        self.path = path
        self.file_label.configure(
            text=f"📄  {os.path.basename(path)}   ({human_size(os.path.getsize(path))})",
            text_color=theme.TEXT)
        if path.endswith(LOCKED_EXT):
            self._say("Locked file detected - enter the password and press Unlock.", theme.BLUE)
        else:
            self._say("Ready. Choose a strong password and press Lock.", theme.MUTED)

    # ---------------------------------------------------------------- password
    def _toggle_show(self):
        char = "" if self.show_var.get() else "•"
        self.pw.configure(show=char)
        self.pw2.configure(show=char)

    def _on_password_typed(self, _event=None):
        score, label, kind = password_strength(self.pw.get())
        color = {"weak": theme.DANGER, "ok": theme.WARNING, "strong": theme.SUCCESS}[kind]
        self.strength_bar.configure(progress_color=color)
        self.strength_bar.set(score)
        self.strength_label.configure(text=label, text_color=color)

    # ------------------------------------------------------------------ action
    def _say(self, text, color):
        self.status.configure(text=text, text_color=color)

    def start(self, mode):
        if not self.path:
            return self._say("Please choose a file first.", theme.WARNING)
        password = self.pw.get()
        if mode == "lock":
            if len(password) < MIN_PASSWORD_LENGTH:
                return self._say(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.", theme.WARNING)
            if password != self.pw2.get():
                return self._say("Passwords do not match.", theme.WARNING)
            if self.path.endswith(LOCKED_EXT):
                return self._say("This file is already locked.", theme.WARNING)
        elif not password:
            return self._say("Enter the password to unlock.", theme.WARNING)

        path, db = self.path, self.app.db
        name = os.path.basename(path)
        op = mode.upper()
        size = os.path.getsize(path)

        def work():                      # runs in a background thread
            try:
                out = lock_file(path, password) if mode == "lock" else unlock_file(path, password)
                db.log_operation(name, op, ALGORITHM_NAME, size, "SUCCESS", f"Saved as {os.path.basename(out)}")
                db.log_security(f"{op}_SUCCESS", "INFO", f"{name} was {mode}ed successfully")
                self.failed_attempts = 0
                return ("ok", out)
            except WrongPasswordError as exc:
                self.failed_attempts += 1
                db.log_operation(name, op, ALGORITHM_NAME, size, "FAILED", "Wrong password / tampered")
                db.log_security("FAILED_UNLOCK", "WARNING", f"Wrong password for {name}")
                if self.failed_attempts >= 3:
                    db.log_security("BRUTE_FORCE_SUSPECTED", "CRITICAL",
                                    f"{self.failed_attempts} failed unlock attempts in a row")
                return ("fail", str(exc))
            except CryptoError as exc:
                db.log_operation(name, op, ALGORITHM_NAME, size, "FAILED", str(exc))
                db.log_security("INVALID_FILE", "WARNING", f"{name}: {exc}")
                return ("fail", str(exc))
            except Exception as exc:     # noqa: BLE001 - never crash the UI
                db.log_operation(name, op, ALGORITHM_NAME, size, "FAILED", "Unexpected error")
                return ("fail", f"Unexpected error: {exc}")

        self._busy(True)
        self.app.run_async(work, lambda ok, res: self._done(mode, ok, res))

    def _busy(self, busy):
        state = "disabled" if busy else "normal"
        self.lock_btn.configure(state=state)
        self.unlock_btn.configure(state=state)
        if busy:
            self.progress.grid()
            self.progress.start()
            self._say("Working... deriving key (this takes a moment on purpose).", theme.MUTED)
        else:
            self.progress.stop()
            self.progress.grid_remove()

    def _done(self, mode, ok, result):
        self._busy(False)
        status, value = result if ok else ("fail", str(result))
        if status == "ok":
            verb = "Locked" if mode == "lock" else "Unlocked"
            self._say(f"✔ {verb}! Saved to:\n{value}", theme.SUCCESS)
            self.pw.delete(0, "end")
            self.pw2.delete(0, "end")
            self._on_password_typed()
        else:
            self._say(f"✖ {value}", theme.DANGER)
        self.app.refresh_data()
