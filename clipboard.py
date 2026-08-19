"""On-demand clipboard read, used by the clipboard hotkey.

Uses pyperclip (direct OS clipboard calls) instead of Tkinter's clipboard so
it works from any thread, including the hotkey-callback thread, and doesn't
depend on a live Tk event loop to serve the read.
"""

from __future__ import annotations

import pyperclip


def read_clipboard_text() -> str:
    try:
        return (pyperclip.paste() or "").strip()
    except Exception:
        return ""
