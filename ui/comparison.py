"""ECB vs CBC comparison page."""
import os
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image

from core.ecb_demo import compare_modes, make_sample_image
from ui import theme

PANEL_SIZE = (270, 210)


class ComparisonPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.source = make_sample_image()
        self.source_name = "sample_logo.png"
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="panels")

        theme.heading(self, "ECB vs CBC Comparison",
                      "Encrypt the same image with both modes and compare the results"
                      ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 14))
        ctk.CTkButton(bar, text="Choose image", width=140, fg_color=theme.CARD_ALT, hover_color=theme.BORDER,
                      command=self.choose_image).pack(side="left", padx=(0, 8))
        ctk.CTkButton(bar, text="Use sample image", width=150, fg_color=theme.CARD_ALT, hover_color=theme.BORDER,
                      command=self.use_sample).pack(side="left", padx=(0, 8))
        self.run_btn = ctk.CTkButton(bar, text="▶  Run comparison", width=170, fg_color=theme.PURPLE,
                                     hover_color=theme.PURPLE_DARK, command=self.run)
        self.run_btn.pack(side="left")
        self.src_label = ctk.CTkLabel(bar, text=self.source_name, text_color=theme.MUTED)
        self.src_label.pack(side="left", padx=14)

        self.panels = []
        titles = [("Original image", theme.TEXT, "The unencrypted picture."),
                  ("AES-256 ECB", theme.DANGER, "Insecure: patterns & outlines still visible."),
                  ("AES-256 CBC", theme.SUCCESS, "Secure: looks like random noise.")]
        for col, (title, color, caption) in enumerate(titles):
            box = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=14,
                               border_width=1, border_color=theme.BORDER)
            box.grid(row=2, column=col, sticky="nsew", padx=6)
            ctk.CTkLabel(box, text=title, font=theme.font(15, "bold"), text_color=color).pack(pady=(12, 6))
            img_label = ctk.CTkLabel(box, text="Press 'Run comparison'", text_color=theme.MUTED,
                                     width=PANEL_SIZE[0], height=PANEL_SIZE[1])
            img_label.pack(padx=12)
            ctk.CTkLabel(box, text=caption, font=theme.font(11), text_color=theme.MUTED,
                         wraplength=250).pack(pady=(6, 12))
            self.panels.append(img_label)

        note = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=14,
                            border_width=1, border_color=theme.BORDER)
        note.grid(row=3, column=0, columnspan=3, sticky="ew", pady=14, padx=6)
        ctk.CTkLabel(
            note, justify="left", anchor="w", wraplength=880, font=theme.font(12), text_color=theme.MUTED,
            text=("Why does ECB leak? ECB encrypts every 16-byte block on its own, so identical pixel blocks become "
                  "identical ciphertext blocks and the image's structure survives.\n"
                  "CBC XORs each block with the previous ciphertext block (starting from a random IV), so equal "
                  "plaintext blocks no longer give equal ciphertext - the picture disappears into noise.")
        ).pack(padx=18, pady=14, anchor="w")

    # ----------------------------------------------------------------- inputs
    def choose_image(self):
        path = filedialog.askopenfilename(
            title="Choose an image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.source = Image.open(path)
            self.source.load()
        except Exception:                       # noqa: BLE001
            self.src_label.configure(text="Could not open that image.", text_color=theme.DANGER)
            return
        self.source_name = os.path.basename(path)
        self.src_label.configure(text=self.source_name, text_color=theme.MUTED)

    def use_sample(self):
        self.source = make_sample_image()
        self.source_name = "sample_logo.png"
        self.src_label.configure(text=self.source_name, text_color=theme.MUTED)

    # ------------------------------------------------------------------ action
    def run(self):
        source, name, db = self.source, self.source_name, self.app.db
        self.run_btn.configure(state="disabled", text="Encrypting...")

        def work():
            results = compare_modes(source)
            db.log_operation(name, "COMPARE", "AES-256 ECB vs CBC", 0, "SUCCESS", "Image comparison demo")
            db.log_security("COMPARISON_RUN", "INFO", f"ECB vs CBC demo run on {name}")
            return results

        self.app.run_async(work, self._show)

    def _show(self, ok, result):
        self.run_btn.configure(state="normal", text="▶  Run comparison")
        if not ok:
            self.panels[0].configure(text=f"Error: {result}", image=None)
            return
        self._images = []                       # keep references so Tk doesn't drop them
        for label, img in zip(self.panels, result):
            shown = img.copy()
            shown.thumbnail(PANEL_SIZE)
            ctk_img = ctk.CTkImage(light_image=shown, dark_image=shown, size=shown.size)
            self._images.append(ctk_img)
            label.configure(image=ctk_img, text="")
        self.app.refresh_data()
