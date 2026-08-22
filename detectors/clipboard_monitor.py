"""
Clipboard monitor for detecting clipboard monitoring tools and suspicious access.

Detects:
- Clipboard monitoring/manager tools (Ditto, ClipboardFusion, ClipMate, etc.)

Never reads clipboard contents -- only process metadata.
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Iterable, List, Optional, Pattern

# Known clipboard monitoring/manager tools
CLIPBOARD_MONITOR_NAMES = [
    "ditto", "clipboardfusion", "clipclip", "clipx", "clipmate",
    "arsclip", "clipboardmaster", "cliptext", "clipangel",
    "copyq", "paragon clipboard", "clipboard manager",
]


@dataclass(frozen=True)
class ClipboardSignature:
    category: str
    severity: str
    description: str
    pattern: Pattern[str]


def _compile_patterns(names: Iterable[str]) -> Pattern[str]:
    escaped = [re.escape(name) for name in names]
    return re.compile("|".join(escaped), re.IGNORECASE)


class ClipboardMonitor:
    """
    Detects clipboard monitoring tools by process signature.
    Never reads clipboard contents - only scans process metadata.
    """

    def __init__(self,
                 extra_tools: Optional[Iterable[str]] = None,
                 realert_after_seconds: float = 300.0) -> None:
        self.logger = logging.getLogger(__name__)

        self.tool_names = list(CLIPBOARD_MONITOR_NAMES) + list(extra_tools or [])
        self.tool_pattern = _compile_patterns(self.tool_names)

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

    def classify_process(self, process: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Classify a process against known clipboard tool signatures"""
        matches: List[Dict[str, Any]] = []
        name = process.get("name", "")
        exe = process.get("exe", "")
        cmdline = process.get("cmdline", "")
        haystack = " ".join([name, exe, cmdline])

        if self.tool_pattern.search(haystack):
            matches.append({
                "category": "clipboard_monitor_tool",
                "severity": "medium",
                "reason": f"Clipboard monitoring tool detected: {name}",
                "process_name": name,
                "pid": process.get("pid"),
            })

        return matches

    def scan_and_generate_alerts(self) -> List[Dict[str, Any]]:
        """Scan processes and generate alerts"""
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
                    "Suspicious clipboard tool: %s (pid=%s) - %s",
                    process.get("name"), process.get("pid"), match["reason"]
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
