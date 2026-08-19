"""A local, visible window for showing captured/response text with a copy button.

Runs entirely on the Tk main-loop thread. Callers on other threads should
hand text over via a queue.Queue and a poller (see app.py) rather than
calling into Tkinter directly.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import scrolledtext

import pyperclip


def show_text_window(root: tk.Tk, title: str, body: str) -> None:
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("640x420")

    text_area = scrolledtext.ScrolledText(window, wrap=tk.WORD)
    text_area.insert("1.0", body or "(empty)")
    text_area.configure(state="disabled")
    text_area.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    status = tk.StringVar(value="")
    status_label = tk.Label(window, textvariable=status, fg="gray")
    status_label.pack(anchor="w", padx=8)

    def copy_to_clipboard() -> None:
        pyperclip.copy(body)
        status.set("Copied to clipboard.")

    button_bar = tk.Frame(window)
    button_bar.pack(fill=tk.X, padx=8, pady=(0, 8))
    tk.Button(button_bar, text="Copy to clipboard", command=copy_to_clipboard).pack(side=tk.LEFT)
    tk.Button(button_bar, text="Close", command=window.destroy).pack(side=tk.LEFT, padx=(8, 0))

    window.lift()
    window.attributes("-topmost", True)
    window.after(200, lambda: window.attributes("-topmost", False))
