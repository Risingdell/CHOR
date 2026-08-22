"""
Screen capture detector for identifying screen recording/OCR software during exams.

Detects:
- Screen recording software (OBS, Bandicam, Camtasia, Snagit, ShareX, Fraps, ShadowPlay)
- OCR software (Tesseract, ABBYY, Capture2Text, SimpleOCR)
- Capture-library process signatures (mss, PIL, pyautogui, cv2, dxcam, ...)
- Suspicious window titles

Never captures or inspects screen pixels -- process/window metadata only.
"""

from __future__ import annotations

import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Iterable, List, Optional, Pattern


# Known screen capture software
SCREEN_CAPTURE_NAMES = [
    "obs64", "obs32", "obs-studio", "bandicam", "camtasia", "snagit32",
    "snagit", "sharex", "xsplit", "screenrec", "icecreamscreenrecorder",
    "apowersoft", "movavi", "fraps", "actionwin", "nvidia share",
    "shadowplay", "dxtory", "flashback", "screenflow",
]

# Known OCR software
OCR_NAMES = [
    "tesseract", "abbyy", "readiris", "capture2text", "textract",
    "simpleocr", "freeocr", "screenocr", "ocrscreenshot", "easyocr",
]

# Known capture libraries (detected via process name/exe/cmdline text).
# These tokens are short and generic, so matching requires word boundaries
# (see _compile_word_patterns) to avoid false positives like "PIL" inside
# "compile.exe".
CAPTURE_LIBRARIES = [
    "mss", "PIL", "Pillow", "pyautogui", "cv2", "opencv",
    "win32gui", "win32api", "dxcam", "pygetwindow",
]

# Suspicious window titles for capture tools
CAPTURE_WINDOW_TITLES = [
    "obs", "bandicam", "camtasia", "snagit", "sharex", "screen recorder",
    "screen capture", "screenshot", "ocr", "tesseract",
]


@dataclass(frozen=True)
class CaptureSignature:
    category: str
    severity: str
    description: str
    pattern: Pattern[str]


def _compile_patterns(names: Iterable[str]) -> Pattern[str]:
    """Compile name patterns for matching"""
    escaped = [re.escape(name) for name in names]
    return re.compile("|".join(escaped), re.IGNORECASE)


def _compile_word_patterns(names: Iterable[str]) -> Pattern[str]:
    """Compile name patterns with word boundaries, for short/generic tokens."""
    escaped = [re.escape(name) for name in names]
    return re.compile(r"\b(?:" + "|".join(escaped) + r")\b", re.IGNORECASE)


class ScreenCaptureDetector:
    """
    Detects screen capture software, OCR tools, and capture APIs.

    Scans running processes and windows to identify screen capture activity.
    Never captures or inspects screen pixels.
    """

    def __init__(self,
                 extra_processes: Optional[Iterable[str]] = None,
                 extra_libraries: Optional[Iterable[str]] = None,
                 realert_after_seconds: float = 300.0) -> None:
        self.logger = logging.getLogger(__name__)

        self.capture_names = list(SCREEN_CAPTURE_NAMES) + list(extra_processes or [])
        self.ocr_names = list(OCR_NAMES)
        self.library_names = list(CAPTURE_LIBRARIES) + list(extra_libraries or [])

        self.capture_pattern = _compile_patterns(self.capture_names)
        self.ocr_pattern = _compile_patterns(self.ocr_names)
        self.library_pattern = _compile_word_patterns(self.library_names)
        self.window_pattern = _compile_patterns(CAPTURE_WINDOW_TITLES)

        self.realert_after_seconds = realert_after_seconds
        self._last_alert_at: Dict[str, float] = {}

    def scan_processes(self) -> List[Dict[str, Any]]:
        """Enumerate running processes"""
        try:
            import psutil
        except ImportError:
            self.logger.warning("psutil unavailable; install requirements.txt")
            return []

        processes: List[Dict[str, Any]] = []
        for proc in psutil.process_iter(["pid", "name", "exe", "cmdline"]):
            try:
                info = proc.info
                processes.append({
                    "pid": info["pid"],
                    "name": info["name"] or "",
                    "exe": info.get("exe") or "",
                    "cmdline": " ".join(info.get("cmdline") or []),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return processes

    def scan_windows(self) -> List[Dict[str, Any]]:
        """Enumerate visible windows (Windows only)."""
        if os.name != "nt":
            self.logger.info("Window enumeration is only available on Windows")
            return []

        import ctypes

        windows: List[Dict[str, Any]] = []
        user32 = ctypes.windll.user32
        callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def callback(hwnd: int, _lparam: int) -> bool:
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buffer, length + 1)
                    if buffer.value:
                        windows.append({"hwnd": int(hwnd), "title": buffer.value})
            return True

        user32.EnumWindows(callback_type(callback), 0)
        return windows

    def classify_process(self, process: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Classify a process against known signatures"""
        matches: List[Dict[str, Any]] = []
        name = process.get("name", "")
        exe = process.get("exe", "")
        cmdline = process.get("cmdline", "")
        haystack = " ".join([name, exe, cmdline])

        if self.capture_pattern.search(haystack):
            matches.append({
                "category": "screen_capture_software",
                "severity": "medium",
                "reason": f"Screen capture software detected: {name}",
                "process_name": name,
                "pid": process.get("pid"),
            })

        if self.ocr_pattern.search(haystack):
            matches.append({
                "category": "ocr_software",
                "severity": "high",
                "reason": f"OCR software detected: {name}",
                "process_name": name,
                "pid": process.get("pid"),
            })

        if self.library_pattern.search(haystack):
            matches.append({
                "category": "capture_library",
                "severity": "medium",
                "reason": f"Screen capture library detected: {name}",
                "process_name": name,
                "pid": process.get("pid"),
            })

        return matches

    def classify_window(self, window: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Classify a window against known signatures"""
        matches: List[Dict[str, Any]] = []
        title = window.get("title", "")

        if self.window_pattern.search(title):
            matches.append({
                "category": "suspicious_window",
                "severity": "medium",
                "reason": f"Suspicious window title: {title}",
                "window_title": title,
                "hwnd": window.get("hwnd"),
            })

        return matches

    def scan_and_generate_alerts(self) -> List[Dict[str, Any]]:
        """Scan processes and windows, generate alerts"""
        now = time.monotonic()
        alerts: List[Dict[str, Any]] = []

        for process in self.scan_processes():
            for match in self.classify_process(process):
                dedup_key = f"{process.get('pid')}:{match['category']}"
                last = self._last_alert_at.get(dedup_key)

                if last is not None and (now - last) < self.realert_after_seconds:
                    continue

                self._last_alert_at[dedup_key] = now
                alert = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "pid": process.get("pid"),
                    "process_name": process.get("name"),
                    **match,
                }
                alerts.append(alert)
                self.logger.warning(
                    "Suspicious process: %s (pid=%s) - %s",
                    process.get("name"), process.get("pid"), match["reason"]
                )

        for window in self.scan_windows():
            for match in self.classify_window(window):
                dedup_key = f"window:{window.get('hwnd')}:{match['category']}"
                last = self._last_alert_at.get(dedup_key)

                if last is not None and (now - last) < self.realert_after_seconds:
                    continue

                self._last_alert_at[dedup_key] = now
                alert = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    **match,
                }
                alerts.append(alert)
                self.logger.warning(
                    "Suspicious window: %s - %s",
                    window.get("title"), match["reason"]
                )

        return alerts

    def monitor(self,
                interval_seconds: float = 10.0,
                on_alert: Optional[Callable[[Dict[str, Any]], None]] = None,
                iterations: Optional[int] = None) -> None:
        """Continuous monitoring loop"""
        count = 0
        while iterations is None or count < iterations:
            for alert in self.scan_and_generate_alerts():
                if on_alert is not None:
                    on_alert(alert)
            count += 1
            if iterations is None or count < iterations:
                time.sleep(interval_seconds)
