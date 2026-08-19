"""Startup dependency check and the --check-setup diagnostic.

Reports whether Tesseract, the Groq API key, and Telegram (if configured)
are actually working, without performing a screen capture.
"""

from __future__ import annotations

import os

import pytesseract
import requests

from core import GROQ_CHAT_URL, TELEGRAM_URL, apply_tesseract_cmd, collect_backup_keys

WINDOWS_TESSERACT_HINT = (
    "Tesseract was not found.\n"
    "  1. Install it from https://github.com/UB-Mannheim/tesseract/wiki (Windows build).\n"
    "  2. Either add its install folder (commonly "
    r"C:\Program Files\Tesseract-OCR" "\\) to your PATH and open a new terminal,\n"
    "     or set TESSERACT_CMD in your .env to the full path of tesseract.exe, e.g.\n"
    r"     TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def check_tesseract() -> tuple[bool, str]:
    apply_tesseract_cmd()
    try:
        version = pytesseract.get_tesseract_version()
        return True, f"Tesseract OK (version {version})."
    except pytesseract.TesseractNotFoundError:
        return False, WINDOWS_TESSERACT_HINT
    except Exception as error:  # pragma: no cover - defensive
        return False, f"Tesseract check failed: {error}"


def check_groq(api_key: str, model: str, *, required: bool = True) -> tuple[bool, str]:
    if not api_key:
        if required:
            return False, "GROQ_API_KEY is not set."
        return True, "No backup key set (optional)."
    try:
        response = requests.post(
            GROQ_CHAT_URL,
            headers={"Authorization": f"Bearer {api_key}", "content-type": "application/json"},
            json={"model": model, "max_tokens": 1, "messages": [{"role": "user", "content": "ping"}]},
            timeout=20,
        )
        if response.status_code == 200:
            return True, f"Groq API OK (model {model})."
        if response.status_code == 401:
            return False, "Groq API rejected the key (401 Unauthorized)."
        return False, f"Groq API returned HTTP {response.status_code}: {response.text[:200]}"
    except requests.RequestException as error:
        return False, f"Could not reach the Groq API: {error}"


def check_telegram(token: str | None, chat_id: str | None) -> tuple[bool, str]:
    if not token and not chat_id:
        return True, "Telegram not configured (optional)."
    if bool(token) != bool(chat_id):
        return False, "Only one of TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID is set; set both or neither."
    try:
        response = requests.get(TELEGRAM_URL.format(token=token, method="getMe"), timeout=15)
        if response.status_code == 200 and response.json().get("ok"):
            bot_name = response.json().get("result", {}).get("username", "unknown")
            return True, f"Telegram bot token OK (@{bot_name}). Chat ID is not verified until a message is sent."
        return False, f"Telegram token check failed (HTTP {response.status_code})."
    except requests.RequestException as error:
        return False, f"Could not reach Telegram: {error}"


def run_setup_check() -> int:
    """Print a plain-language status report. Returns a process exit code."""
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    backup_keys = collect_backup_keys()
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip() or None
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip() or None

    checks = [
        ("Tesseract OCR", check_tesseract()),
        ("Groq API (primary)", check_groq(api_key, model)),
        ("Telegram", check_telegram(token, chat_id)),
    ]

    print("Setup check")
    print("-----------")
    all_ok = True
    for label, (ok, message) in checks:
        status = "OK" if ok else "FAIL"
        print(f"[{status}] {label}: {message}")
        all_ok = all_ok and ok

    for index, backup_key in enumerate(backup_keys, start=1):
        backup_ok, backup_message = check_groq(backup_key, model)
        status = "OK" if backup_ok else "WARN"
        print(f"[{status}] Groq API (backup #{index}): {backup_message}")
        # A broken backup key doesn't fail the overall check - it's insurance,
        # not a requirement - but it's worth flagging so it's fixed before it's needed.

    region_vars = ("CAPTURE_LEFT", "CAPTURE_TOP", "CAPTURE_WIDTH", "CAPTURE_HEIGHT")
    if all(os.getenv(name, "").strip() for name in region_vars):
        print("[OK] Capture region: configured. Run --select-region to review or change it.")
    else:
        print("[FAIL] Capture region: not fully configured. Run --select-region to set it.")
        all_ok = False

    print()
    print("All checks passed." if all_ok else "Some checks failed; see messages above.")
    return 0 if all_ok else 1
