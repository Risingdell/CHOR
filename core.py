"""Shared configuration and capture/analysis primitives.

Kept separate from app.py so the CLI, the region-selection tool, and the
setup checker can all load configuration and talk to Tesseract/Groq/Telegram
the same way.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import pytesseract
import requests
from dotenv import load_dotenv
from PIL import Image

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
TELEGRAM_URL = "https://api.telegram.org/bot{token}/{method}"


@dataclass(frozen=True)
class Config:
    groq_api_key: str
    groq_backup_keys: tuple[str, ...]
    groq_model: str
    region: dict[str, int]
    hotkey_capture: str
    hotkey_clipboard: str
    telegram_token: str | None
    telegram_chat_id: str | None


def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"{name} is required. Add it to your .env file.")
    return value


def collect_backup_keys() -> tuple[str, ...]:
    """GROQ_API_KEY_BACKUP, then GROQ_API_KEY_BACKUP_2, _3, ... as far as they're set."""
    keys = []
    first = os.getenv("GROQ_API_KEY_BACKUP", "").strip()
    if first:
        keys.append(first)
    n = 2
    while True:
        value = os.getenv(f"GROQ_API_KEY_BACKUP_{n}", "").strip()
        if not value:
            break
        keys.append(value)
        n += 1
    return tuple(keys)


def apply_tesseract_cmd() -> None:
    """Point pytesseract at an explicit binary if TESSERACT_CMD is set."""
    cmd = os.getenv("TESSERACT_CMD", "").strip()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd


def load_config(require_region: bool = True, require_api_key: bool = True) -> Config:
    """Load and validate .env settings.

    require_region=False skips CAPTURE_* validation for flows (like
    --check-setup or clipboard-only mode) that don't need a capture area.
    require_api_key=False skips the Groq key check for --dry-run, which
    never calls the API.
    """
    load_dotenv()
    apply_tesseract_cmd()

    region_names = ("CAPTURE_LEFT", "CAPTURE_TOP", "CAPTURE_WIDTH", "CAPTURE_HEIGHT")
    region = {"left": 0, "top": 0, "width": 0, "height": 0}
    if require_region:
        values = {name: int(required(name)) for name in region_names}
        if values["CAPTURE_WIDTH"] <= 0 or values["CAPTURE_HEIGHT"] <= 0:
            raise ValueError("CAPTURE_WIDTH and CAPTURE_HEIGHT must be positive.")
        region = {"left": values["CAPTURE_LEFT"], "top": values["CAPTURE_TOP"],
                  "width": values["CAPTURE_WIDTH"], "height": values["CAPTURE_HEIGHT"]}
    elif all(os.getenv(name, "").strip() for name in region_names):
        # Region wasn't required, but read it anyway if it's fully set, so
        # callers like the two-hotkey app can enable capture opportunistically.
        try:
            values = {name: int(os.getenv(name, "").strip()) for name in region_names}
            if values["CAPTURE_WIDTH"] > 0 and values["CAPTURE_HEIGHT"] > 0:
                region = {"left": values["CAPTURE_LEFT"], "top": values["CAPTURE_TOP"],
                          "width": values["CAPTURE_WIDTH"], "height": values["CAPTURE_HEIGHT"]}
        except ValueError:
            pass

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip() or None
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip() or None
    if bool(token) != bool(chat_id):
        raise ValueError("Set both Telegram variables, or leave both blank.")

    api_key = required("GROQ_API_KEY") if require_api_key else os.getenv("GROQ_API_KEY", "").strip()
    return Config(
        groq_api_key=api_key,
        groq_backup_keys=collect_backup_keys(),
        groq_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip(),
        region=region,
        hotkey_capture=os.getenv("HOTKEY_CAPTURE", "tab+o").strip(),
        hotkey_clipboard=os.getenv("HOTKEY_CLIPBOARD", "tab+l").strip(),
        telegram_token=token,
        telegram_chat_id=chat_id,
    )


def grab_region(region: dict[str, int]) -> Image.Image:
    """Capture only the given region and return it as an in-memory image."""
    import mss

    with mss.mss() as sct:
        shot = sct.grab(region)
        return Image.frombytes("RGB", shot.size, shot.rgb)


def capture_text(region: dict[str, int]) -> str:
    """Capture only the configured region and OCR it in memory."""
    return pytesseract.image_to_string(grab_region(region)).strip()


def _post_groq(api_key: str, model: str, prompt: str) -> str:
    response = requests.post(
        GROQ_CHAT_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 400,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=120,
    )
    response.raise_for_status()
    body: dict[str, Any] = response.json()
    choices = body.get("choices") or []
    if not choices:
        return ""
    return (choices[0].get("message", {}).get("content") or "").strip()


def _call_groq(config: Config, prompt: str) -> str:
    """Try the primary key, then each backup key in order, on request failure."""
    keys = (config.groq_api_key, *config.groq_backup_keys)
    for index, key in enumerate(keys):
        try:
            return _post_groq(key, config.groq_model, prompt)
        except requests.RequestException as error:
            is_last = index == len(keys) - 1
            if is_last:
                raise
            which = "Primary" if index == 0 else f"Backup key #{index}"
            next_which = "backup key #1" if index == 0 else f"backup key #{index + 1}"
            print(f"{which} Groq key failed ({error}); retrying with {next_which}…")
    return ""  # unreachable: the loop always returns or raises


def ask_model(config: Config, text: str) -> str:
    prompt = (
        "You are helping a tester answer a question shown on a web page. The OCR text "
        "may contain noise from navigation bars, sidebars, headers, footers, account "
        "menus, advertisements, timers, page labels, and repeated site text. Ignore that "
        "noise. Identify only the actual question/problem and its answer options. Then give "
        "a concise direct answer, naming the selected option and a short reason when useful. "
        "Do not invent missing question text or options. If no clear question is present, "
        "say so briefly.\n\nOCR text:\n" + text
    )
    return _call_groq(config, prompt)


def ask_model_question(config: Config, question: str) -> str:
    """Used for clipboard-triggered capture: the copied text is a question, not a screen region."""
    prompt = (
        "You are helping a tester who just copied the following text (likely a question) from "
        "a web page they are testing. Give a concise, direct answer. Do not invent information "
        "that is not present in the text.\n\nCopied text:\n" + question
    )
    return _call_groq(config, prompt)


def notify_telegram(config: Config, answer: str) -> None:
    if not config.telegram_token or not config.telegram_chat_id:
        return
    response = requests.post(
        TELEGRAM_URL.format(token=config.telegram_token, method="sendMessage"),
        json={"chat_id": config.telegram_chat_id, "text": answer[:4096]},
        timeout=20,
    )
    response.raise_for_status()
