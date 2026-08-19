"""Visible, user-triggered OCR helper for an explicitly configured test-page region.

It never starts hidden, stores no screenshots, and only captures after an
explicit user action: two hotkeys, each doing one clear thing.

Run modes:
  python app.py                Normal operation:
                                  HOTKEY_CAPTURE   -> OCR the configured region -> Groq -> notification/Telegram
                                  HOTKEY_CLIPBOARD -> send the most recently copied text -> Groq -> notification/Telegram
  python app.py --select-region  Visually choose and preview the capture region.
  python app.py --check-setup    Verify Tesseract, the Groq API, and Telegram, no capture.
  python app.py --dry-run        Skip the AI and Telegram calls; show captured/copied text only.
"""

from __future__ import annotations

import argparse
import queue
import sys
import threading
import tkinter as tk

import keyboard
import pytesseract
import requests

from clipboard import read_clipboard_text
from core import Config, ask_model, ask_model_question, capture_text, load_config, notify_telegram
from desktop_notify import notify_desktop
from region_selector import run_region_selector
from response_window import show_text_window
from setup_check import check_tesseract, run_setup_check


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Test Page OCR Helper")
    parser.add_argument(
        "--select-region", action="store_true",
        help="Visually choose and preview the capture region, then save it to .env.",
    )
    parser.add_argument(
        "--check-setup", action="store_true",
        help="Check Tesseract, the Groq API, and Telegram configuration without capturing anything.",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Capture/read text only; skip the AI and Telegram calls.",
    )
    return parser.parse_args(argv)


def _describe_error(error: Exception) -> str:
    response = getattr(error, "response", None)
    if response is not None:
        return f"HTTP {response.status_code}: {response.text[:300]}"
    return str(error)


def run_app(config: Config, dry_run: bool, capture_enabled: bool) -> int:
    result_queue: "queue.Queue[tuple[str, str]]" = queue.Queue()
    lock = threading.Lock()

    def process_region() -> None:
        if not lock.acquire(blocking=False):
            print("A request is already running.")
            return
        try:
            print("Capturing configured test region…")
            text = capture_text(config.region)
            if not text:
                print("No text was detected in the configured region.")
                return
            print(f"Read {len(text)} characters.")

            if dry_run:
                print("\n--- OCR text (dry run; nothing sent) ---\n" + text
                      + "\n-----------------------------------------")
                result_queue.put(("OCR text (dry run)", text))
                notify_desktop("OCR text (dry run)", text)
                return

            print("Asking the AI…")
            answer = ask_model(config, text) or "No response text returned."
            print("\n--- AI response ---\n" + answer + "\n-----------------------")
            result_queue.put(("AI response", answer))
            notify_desktop("AI response", answer)
            notify_telegram(config, answer)
            if config.telegram_token:
                print("Telegram notification sent.")
        except (requests.RequestException, pytesseract.TesseractNotFoundError) as error:
            message = _describe_error(error)
            print(f"Request failed: {message}", file=sys.stderr)
            result_queue.put(("Request failed", message))
            notify_desktop("Request failed", message)
        finally:
            lock.release()

    def process_clipboard() -> None:
        if not lock.acquire(blocking=False):
            print("A request is already running.")
            return
        try:
            text = read_clipboard_text()
            if not text:
                print("Clipboard is empty or unreadable.")
                return
            print(f"Processing most recently copied text ({len(text)} characters)…")

            if dry_run:
                print("\n--- Copied text (dry run; nothing sent) ---\n" + text
                      + "\n--------------------------------------------")
                result_queue.put(("Copied text (dry run)", text))
                notify_desktop("Copied text (dry run)", text)
                return

            print("Asking the AI…")
            answer = ask_model_question(config, text) or "No response text returned."
            print("\n--- AI answer ---\n" + answer + "\n---------------------")
            result_queue.put(("AI answer", answer))
            notify_desktop("AI answer", answer)
            notify_telegram(config, answer)
            if config.telegram_token:
                print("Telegram notification sent.")
        except requests.RequestException as error:
            message = _describe_error(error)
            print(f"Request failed: {message}", file=sys.stderr)
            result_queue.put(("Request failed", message))
            notify_desktop("Request failed", message)
        finally:
            lock.release()

    root = tk.Tk()
    root.withdraw()

    def poll_queue() -> None:
        try:
            while True:
                title, body = result_queue.get_nowait()
                show_text_window(root, title, body)
        except queue.Empty:
            pass
        root.after(200, poll_queue)

    print("Test Page OCR Helper is running visibly in this terminal.")

    if capture_enabled:
        print(f"Configured capture region: {config.region}")
        print(f"Press {config.hotkey_capture} to OCR-capture it.")
        keyboard.add_hotkey(config.hotkey_capture, process_region)
    else:
        print("Screen-capture hotkey is disabled (no region configured, or Tesseract unavailable).")

    print(f"Press {config.hotkey_clipboard} to process the most recently copied text.")
    keyboard.add_hotkey(config.hotkey_clipboard, process_clipboard)

    mode_note = " Dry run: nothing is sent to the AI or Telegram." if dry_run else ""
    print(f"Results appear here, in a popup window, and as a Windows notification.{mode_note}")
    print("Press Ctrl+C to exit.")

    root.after(200, poll_queue)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.select_region:
        return run_region_selector()

    if args.check_setup:
        return run_setup_check()

    try:
        config = load_config(require_region=False, require_api_key=not args.dry_run)
    except ValueError as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        return 2

    region_configured = config.region["width"] > 0 and config.region["height"] > 0
    capture_enabled = region_configured
    if capture_enabled:
        tesseract_ok, tesseract_message = check_tesseract()
        if not tesseract_ok:
            print(f"Note: {tesseract_message}")
            print("Screen-capture hotkey is disabled for this run; the clipboard hotkey will still work.")
            capture_enabled = False
    else:
        print("Note: no capture region is configured (run --select-region to set one). "
              "Only the clipboard hotkey will be active.")

    return run_app(config, dry_run=args.dry_run, capture_enabled=capture_enabled)


if __name__ == "__main__":
    raise SystemExit(main())
