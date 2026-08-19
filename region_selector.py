"""Interactive capture-region selection with a visual preview.

Lets a tester drag a rectangle over their test page, then shows a screenshot
of exactly that rectangle so they can confirm it before it is saved to .env.
Covers the primary monitor only.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path

from PIL import ImageTk

from core import grab_region

ENV_PATH = Path(".env")
REGION_KEYS = ("CAPTURE_LEFT", "CAPTURE_TOP", "CAPTURE_WIDTH", "CAPTURE_HEIGHT")


def _select_rectangle() -> dict[str, int] | None:
    overlay = tk.Tk()
    overlay.attributes("-fullscreen", True)
    overlay.attributes("-alpha", 0.3)
    overlay.attributes("-topmost", True)
    overlay.title("Drag to select the test-page region — Esc to cancel")

    canvas = tk.Canvas(overlay, cursor="cross", bg="gray12", highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)

    start: dict[str, int] = {}
    rect_id: dict[str, int | None] = {"id": None}
    result: dict[str, int] = {}

    def on_press(event: tk.Event) -> None:
        start["x"], start["y"] = event.x, event.y
        rect_id["id"] = canvas.create_rectangle(
            event.x, event.y, event.x, event.y, outline="red", width=2
        )

    def on_drag(event: tk.Event) -> None:
        if rect_id["id"] is not None:
            canvas.coords(rect_id["id"], start["x"], start["y"], event.x, event.y)

    def on_release(event: tk.Event) -> None:
        x0, y0 = start.get("x", event.x), start.get("y", event.y)
        x1, y1 = event.x, event.y
        left, top = min(x0, x1), min(y0, y1)
        width, height = abs(x1 - x0), abs(y1 - y0)
        if width > 5 and height > 5:
            result.update(left=left, top=top, width=width, height=height)
        overlay.destroy()

    def on_cancel(_event: tk.Event | None = None) -> None:
        overlay.destroy()

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)
    overlay.bind("<Escape>", on_cancel)

    overlay.mainloop()
    return result or None


def _preview_and_confirm(region: dict[str, int]) -> str:
    """Show the captured region and let the tester Save / Retry / Cancel."""
    image = grab_region(region)
    preview = tk.Tk()
    preview.title(
        f"Preview — {region['width']}x{region['height']} at ({region['left']}, {region['top']})"
    )

    display_image = image.copy()
    display_image.thumbnail((900, 650))
    photo = ImageTk.PhotoImage(display_image, master=preview)

    tk.Label(preview, image=photo).pack(padx=8, pady=8)
    tk.Label(preview, text="Is this the intended test-page region?").pack()

    choice = {"value": "cancel"}

    def pick(value: str) -> None:
        choice["value"] = value
        preview.destroy()

    bar = tk.Frame(preview)
    bar.pack(pady=(0, 8))
    tk.Button(bar, text="Save to .env", command=lambda: pick("save")).pack(side=tk.LEFT, padx=4)
    tk.Button(bar, text="Retry selection", command=lambda: pick("retry")).pack(side=tk.LEFT, padx=4)
    tk.Button(bar, text="Cancel", command=lambda: pick("cancel")).pack(side=tk.LEFT, padx=4)

    preview.mainloop()
    return choice["value"]


def save_region_to_env(region: dict[str, int]) -> None:
    if ENV_PATH.exists():
        lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    else:
        example = Path(".env.example")
        lines = example.read_text(encoding="utf-8").splitlines() if example.exists() else []

    values = {
        "CAPTURE_LEFT": str(region["left"]),
        "CAPTURE_TOP": str(region["top"]),
        "CAPTURE_WIDTH": str(region["width"]),
        "CAPTURE_HEIGHT": str(region["height"]),
    }
    seen: set[str] = set()
    updated: list[str] = []
    for line in lines:
        stripped = line.strip()
        key = stripped.split("=", 1)[0] if "=" in stripped and not stripped.startswith("#") else None
        if key in values:
            updated.append(f"{key}={values[key]}")
            seen.add(key)
        else:
            updated.append(line)
    for key, value in values.items():
        if key not in seen:
            updated.append(f"{key}={value}")

    ENV_PATH.write_text("\n".join(updated) + "\n", encoding="utf-8")


def run_region_selector() -> int:
    print("Drag a rectangle around your test page (primary monitor). Press Esc to cancel.")
    while True:
        region = _select_rectangle()
        if region is None:
            print("Selection cancelled.")
            return 1
        print(f"Selected region: left={region['left']} top={region['top']} "
              f"width={region['width']} height={region['height']}")
        choice = _preview_and_confirm(region)
        if choice == "save":
            save_region_to_env(region)
            print("Saved CAPTURE_LEFT/TOP/WIDTH/HEIGHT to .env.")
            return 0
        if choice == "retry":
            print("Retrying selection…")
            continue
        print("Cancelled; .env was not changed.")
        return 1
