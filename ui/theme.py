"""Colours and fonts used across the whole app (dark theme, purple/blue accents)."""
import customtkinter as ctk

BG = "#0d0b1a"
SIDEBAR = "#110e24"
CARD = "#1a1633"
CARD_ALT = "#221d42"
BORDER = "#2e2858"

PURPLE = "#8b5cf6"
PURPLE_DARK = "#6d3fd8"
BLUE = "#3b82f6"
BLUE_DARK = "#2563eb"

TEXT = "#f1f0ff"
MUTED = "#9a97b8"

SUCCESS = "#22c55e"
WARNING = "#f59e0b"
DANGER = "#ef4444"

STATUS_COLORS = {
    "SUCCESS": SUCCESS, "FAILED": DANGER,
    "INFO": BLUE, "WARNING": WARNING, "CRITICAL": DANGER,
}


def font(size=14, weight="normal"):
    return ctk.CTkFont(family="Segoe UI", size=size, weight=weight)


def heading(parent, title, subtitle=""):
    """Page title block used at the top of every page."""
    box = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(box, text=title, font=font(28, "bold"), text_color=TEXT).pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(box, text=subtitle, font=font(13), text_color=MUTED).pack(anchor="w")
    return box
