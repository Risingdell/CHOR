"""Signature-based process monitoring for exam-integrity checks.

Scans live process metadata (name, executable path, command line) and flags
matches against known OCR, screen-capture, and clipboard-monitoring tool
signatures, plus interpreters/script hosts launched from temp directories.

This performs active classification and alerting, unlike the gap-validation
detectors elsewhere in this package, which only measure whether a proctoring
system's own telemetry caught an observation. It never inspects clipboard
contents, keystrokes, pixels, or process memory -- process metadata only.
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Iterable, List, Optional, Pattern


@dataclass(frozen=True)
class ProcessSignature:
    category: str
    severity: str
    description: str
    pattern: Pattern[str]


def _compile(names: Iterable[str]) -> Pattern[str]:
    return re.compile("|".join(re.escape(name) for name in names), re.IGNORECASE)


OCR_TOOL_NAMES = [
    "tesseract", "abbyyfinereader", "abbyy", "readiris", "capture2text",
    "textract", "simpleocr", "freeocr", "screenocr", "ocrscreenshot",
]

SCREEN_CAPTURE_NAMES = [
    "obs64", "obs32", "obs-studio", "bandicam", "camtasia", "snagit32",
    "sharex", "xsplit", "screenrec", "icecreamscreenrecorder", "apowersoft",
    "movavi", "fraps", "actionwin", "nvidia share", "shadowplay", "dxtory",
    "flashback",
]

CLIPBOARD_MONITOR_NAMES = [
    "clipboardfusion", "ditto", "clipclip", "clipx", "clipmate",
    "arsclip", "clipboardmaster", "cliptext", "clipangel",
]

# Interpreters/script hosts that are only suspicious combined with a temp-dir path.
INTERPRETER_NAMES = {
    "python.exe", "pythonw.exe", "py.exe", "powershell.exe", "pwsh.exe",
    "wscript.exe", "cscript.exe", "mshta.exe", "cmd.exe",
}

TEMP_DIR_PATTERN = re.compile(r"\\(temp|tmp)\\", re.IGNORECASE)


def default_signatures() -> List[ProcessSignature]:
    return [
        ProcessSignature("ocr_tool", "high", "Known OCR tool", _compile(OCR_TOOL_NAMES)),
        ProcessSignature("screen_capture", "medium", "Known screen capture/recording tool", _compile(SCREEN_CAPTURE_NAMES)),
        ProcessSignature("clipboard_monitor", "medium", "Known clipboard monitoring/manager tool", _compile(CLIPBOARD_MONITOR_NAMES)),
    ]


class ProcessSignatureMonitor:
    """Classifies live processes against known cheating-tool signatures and raises alerts."""

    def __init__(self, extra_signatures: Optional[Iterable[ProcessSignature]] = None,
                 realert_after_seconds: float = 300.0) -> None:
        self.logger = logging.getLogger(__name__)
        self.signatures = default_signatures() + list(extra_signatures or [])
        self.realert_after_seconds = realert_after_seconds
        self._last_alert_at: Dict[str, float] = {}

    def scan_processes(self) -> List[Dict[str, Any]]:
        try:
            import psutil
        except ImportError:
            self.logger.warning("psutil is unavailable; install requirements.txt to enumerate processes")
            return []
        processes: List[Dict[str, Any]] = []
        for proc in psutil.process_iter(["pid", "name", "exe", "cmdline", "create_time"]):
            try:
                info = proc.info
                processes.append({
                    "pid": info["pid"],
                    "name": info["name"] or "",
                    "exe": info.get("exe") or "",
                    "cmdline": " ".join(info.get("cmdline") or []),
                    "create_time": info.get("create_time"),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        return processes

    def classify(self, process: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return every signature match for a single process dict.

        `process` needs only `name`, plus optionally `exe` and `cmdline`.
        """
        name = process.get("name", "")
        haystack = " ".join([name, process.get("exe", ""), process.get("cmdline", "")])
        matches: List[Dict[str, Any]] = []

        for signature in self.signatures:
            if signature.pattern.search(haystack):
                matches.append({
                    "category": signature.category,
                    "severity": signature.severity,
                    "reason": signature.description,
                })

        if name.lower() in INTERPRETER_NAMES:
            exe_and_cmdline = process.get("exe", "") + " " + process.get("cmdline", "")
            if TEMP_DIR_PATTERN.search(exe_and_cmdline):
                matches.append({
                    "category": "temp_script_execution",
                    "severity": "high",
                    "reason": "Interpreter/script host launched from a temp directory",
                })

        return matches

    def scan_and_generate_alerts(self) -> List[Dict[str, Any]]:
        """Scan all processes once and return newly raised alerts.

        A (pid, category) pair is suppressed for `realert_after_seconds`
        after it first fires, so a continuous poll doesn't spam duplicates.
        """
        now = time.monotonic()
        alerts: List[Dict[str, Any]] = []
        for process in self.scan_processes():
            for match in self.classify(process):
                dedup_key = f"{process['pid']}:{match['category']}"
                last = self._last_alert_at.get(dedup_key)
                if last is not None and (now - last) < self.realert_after_seconds:
                    continue
                self._last_alert_at[dedup_key] = now
                alert = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "pid": process["pid"],
                    "name": process["name"],
                    "exe": process["exe"],
                    **match,
                }
                alerts.append(alert)
                self.logger.warning(
                    "Suspicious process detected: pid=%s name=%s category=%s (%s)",
                    alert["pid"], alert["name"], alert["category"], alert["reason"],
                )
        return alerts

    def monitor(self, interval_seconds: float = 5.0,
                on_alert: Optional[Callable[[Dict[str, Any]], None]] = None,
                iterations: Optional[int] = None) -> None:
        """Poll continuously, calling `on_alert` for each newly raised alert.

        Runs until interrupted (Ctrl+C) or `iterations` scans have completed.
        """
        count = 0
        while iterations is None or count < iterations:
            for alert in self.scan_and_generate_alerts():
                if on_alert is not None:
                    on_alert(alert)
            count += 1
            if iterations is None or count < iterations:
                time.sleep(interval_seconds)
