# Test Page OCR Helper

A visible, user-triggered helper for testing a web page you control. It has two explicit hotkeys:

- **`HOTKEY_CAPTURE`** (default `tab+o`) — OCRs the configured screen region.
- **`HOTKEY_CLIPBOARD`** (defd:\bot\README.md
I want to build a process monitoring module that detects:
- OCR tools running during exams
- Python scripts executing from temp directories
- Screen capture software
- Clipboard monitoring tools

Can you help me write code that:
1. Scans running processes
2. Identifies suspicious process names
3. Flags processes with known cheating tool signatures
4. Generates alerts for suspicious activity
Bash
IN
ls -la d:/bot/detectors/ 2>/dev/null; echo "---"; ls -la d:/bot/ | head -30

OUT
total 45
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:01 .
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:24 ..
-rw-r--r-- 1 Dell 197121  704 Aug 21 19:02 __init__.py
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:08 __pycache__
-rw-r--r-- 1 Dell 197121 1971 Aug 21 19:08 _support.py
-rw-r--r-- 1 Dell 197121 1134 Aug 21 18:50 clipboard_detector.py
-rw-r--r-- 1 Dell 197121 1496 Aug 21 18:50 filesystem_detector.py
-rw-r--r-- 1 Dell 197121 1107 Aug 21 18:50 input_detector.py
-rw-r--r-- 1 Dell 197121 1611 Aug 21 18:50 network_detector.py
-rw-r--r-- 1 Dell 197121 1360 Aug 21 19:01 process_detector.py
-rw-r--r-- 1 Dell 197121 1145 Aug 21 18:50 screen_detector.py
-rw-r--r-- 1 Dell 197121 1676 Aug 21 18:50 window_detector.py
---
total 175
drwxr-xr-x 1 Dell 197121     0 Aug 21 19:24 .
drwxr-xr-x 1 Dell 197121     0 Aug 19 14:14 ..
-rw-r--r-- 1 Dell 197121   950 Aug 19 07:57 .env
-rw-r--r-- 1 Dell 197121  1049 Aug 19 07:59 .env.example
drwxr-xr-x 1 Dell 197121     0 Aug 21 19:58 .git
-rw-r--r-- 1 Dell 197121    42 Aug 18 21:06 .gitignore
drwxr-xr-x 1 Dell 197121     0 Aug 18 21:11 .venv
-rw-r--r-- 1 Dell 197121 10094 Aug 21 10:52 BROWSER_ANSWER_DESIGN.md
-rw-r--r-- 1 Dell 197121  2465 Aug 19 20:29 DEPLOYMENT.md
-rw-r--r-- 1 Dell 197121  4002 Aug 20 23:05 README.md
-rw-r--r-- 1 Dell 197121  4961 Aug 18 21:24 ROADMAP.md
-rw-r--r-- 1 Dell 197121 21722 Aug 20 23:06 TestPageOCRHelper-personal.zip
-rw-r--r-- 1 Dell 197121 20153 Aug 19 20:01 TestPageOCRHelper-source.zip
drwxr-xr-x 1 Dell 197121     0 Aug 21 19:08 __pycache__
-rw-r--r-- 1 Dell 197121  7716 Aug 19 01:18 app.py
-rw-r--r-- 1 Dell 197121   739 Aug 21 19:11 approved_audit_events.json
-rw-r--r-- 1 Dell 197121   455 Aug 19 00:50 clipboard.py
-rw-r--r-- 1 Dell 197121     0 Aug 19 00:43 clipboard_test.log
-rw-r--r-- 1 Dell 197121  7466 Aug 20 23:05 core.py
-rw-r--r-- 1 Dell 197121   815 Aug 18 22:35 desktop_notify.py
drwxr-xr-x 1 Dell 197121     0 Aug 21 19:01 detectors
-rw-r--r-- 1 Dell 197121  5179 Aug 20 23:06 install.ps1
-rw-r--r-- 1 Dell 197121  1618 Aug 19 20:30 package-release.ps1
-rw-r--r-- 1 Dell 197121  5016 Aug 18 21:47 region_selector.py
drwxr-xr-x 1 Dell 197121     0 Aug 21 19:24 reports
-rw-r--r-- 1 Dell 197121   148 Aug 21 18:50 requirements.txt
-rw-r--r-- 1 Dell 197121  1407 Aug 19 00:50 response_window.py
-rw-r--r-- 1 Dell 197121  3531 Aug 21 19:11 run_validation.py
-rw-r--r-- 1 Dell 197121  4835 Aug 19 07:59 setup_check.py
Read d:\bot\README.md
Read d:\bot\detectors\process_detector.py
Read d:\bot\detectors\__init__.py
Read d:\bot\detectors\_support.py
Read d:\bot\requirements.txt
Read d:\bot\detectors\filesystem_detector.py
Read d:\bot\detectors\clipboard_detector.py
Read d:\bot\validation_framework.py
Read d:\bot\desktop_notify.py
Bash
IN
ls -la d:/bot/tests/ 2>/dev/null; echo "---reports---"; ls -la d:/bot/reports/ 2>/dev/null

OUT
total 8
drwxr-xr-x 1 Dell 197121    0 Aug 21 18:50 .
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:24 ..
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:08 __pycache__
-rw-r--r-- 1 Dell 197121 1915 Aug 21 19:08 test_detectors.py
---reports---
total 49
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:24 .
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:24 ..
-rw-r--r-- 1 Dell 197121   45 Aug 21 19:01 __init__.py
drwxr-xr-x 1 Dell 197121    0 Aug 21 19:08 __pycache__
-rw-r--r-- 1 Dell 197121 7514 Aug 21 19:08 validation_report.py
-rw-r--r-- 1 Dell 197121 2709 Aug 21 19:02 validation_report_20260821_190212.md
-rw-r--r-- 1 Dell 197121 2709 Aug 21 19:02 validation_report_20260821_190229.md
-rw-r--r-- 1 Dell 197121 4336 Aug 21 19:08 validation_report_20260821_190839.md
-rw-r--r-- 1 Dell 197121 4153 Aug 21 19:11 validation_report_20260821_191135.md
-rw-r--r-- 1 Dell 197121 2709 Aug 21 19:24 validation_report_20260821_192435.md
-rw-r--r-- 1 Dell 197121 3959 Aug 21 19:24 validation_report_20260821_192443.md
Read d:\bot\detectors\window_detector.py
Read d:\bot\tests\test_detectors.py
Read d:\bot\run_validation.py
Remote Control disabled.

This repo already has a "detection-gap validation" framework (detectors/) that checks whether a proctoring system's own telemetry catches things — it doesn't actually classify processes. What you're asking for is different: an active classifier that flags known cheat-tool signatures and raises alerts. I'll add it as a new module following the existing conventions.

Write d:\bot\detectors\process_monitor.py
172 lines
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
Now let me add a runnable entry point (matching run_validation.py's style) and wire it into __init__.py and tests.

Edit d:\bot\detectors\__init__.py
Added 1 line
Write d:\bot\run_process_monitor.py
46 lines
"""Run the process signature monitor and report alerts.

One-shot by default; pass --watch to poll continuously until Ctrl+C.
"""

import argparse
import json
import logging

from detectors.process_monitor import ProcessSignatureMonitor


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan running processes for known cheating-tool signatures.")
    parser.add_argument("--watch", action="store_true", help="Poll continuously instead of scanning once.")
    parser.add_argument("--interval", type=float, default=5.0, help="Seconds between scans in --watch mode.")
    parser.add_argument("--json", action="store_true", help="Print alerts as JSON lines instead of text.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    monitor = ProcessSignatureMonitor()

    def report(alert: dict) -> None:
        if args.json:
            print(json.dumps(alert))
        else:
            print(f"[{alert['severity'].upper()}] {alert['category']}: pid={alert['pid']} "
                  f"name={alert['name']!r} — {alert['reason']}")

    if args.watch:
        try:
            monitor.monitor(interval_seconds=args.interval, on_alert=report)
        except KeyboardInterrupt:
            pass
    else:
        alerts = monitor.scan_and_generate_alerts()
        for alert in alerts:
            report(alert)
        if not alerts:
            print("No suspicious processes detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
Now a test, matching the existing unittest style — testing classify() directly avoids depending on real OS processes:

Write d:\bot\tests\test_process_monitor.py
52 lines
import unittest

from detectors.process_monitor import ProcessSignatureMonitor


class ProcessSignatureMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = ProcessSignatureMonitor()

    def test_flags_known_ocr_tool_by_name(self):
        matches = self.monitor.classify({"pid": 1, "name": "tesseract.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "ocr_tool" for match in matches))

    def test_flags_known_screen_capture_tool(self):
        matches = self.monitor.classify({"pid": 2, "name": "obs64.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "screen_capture" for match in matches))

    def test_flags_known_clipboard_monitor(self):
        matches = self.monitor.classify({"pid": 3, "name": "ditto.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "clipboard_monitor" for match in matches))

    def test_flags_python_launched_from_temp_directory(self):
        matches = self.monitor.classify({
            "pid": 4, "name": "python.exe", "exe": r"C:\Python312\python.exe",
            "cmdline": r"python.exe C:\Users\test\AppData\Local\Temp\payload.py",
        })
        self.assertTrue(any(match["category"] == "temp_script_execution" for match in matches))

    def test_ignores_python_outside_temp_directory(self):
        matches = self.monitor.classify({
            "pid": 5, "name": "python.exe", "exe": r"C:\Python312\python.exe",
            "cmdline": r"python.exe C:\projects\bot\run_validation.py",
        })
        self.assertFalse(any(match["category"] == "temp_script_execution" for match in matches))

    def test_benign_process_produces_no_matches(self):
        matches = self.monitor.classify({"pid": 6, "name": "explorer.exe", "exe": "", "cmdline": ""})
        self.assertEqual(matches, [])

    def test_scan_and_generate_alerts_deduplicates_within_ttl(self):
        self.monitor.scan_processes = lambda: [
            {"pid": 7, "name": "tesseract.exe", "exe": "", "cmdline": "", "create_time": 0}
        ]
        first = self.monitor.scan_and_generate_alerts()
        second = self.monitor.scan_and_generate_alerts()
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])


if __name__ == "__main__":
    unittest.main()
Bash
IN
cd d:/bot && python -m unittest tests.test_process_monitor -v 2>&1 | tail -30

OUT
test_benign_process_produces_no_matches (tests.test_process_monitor.ProcessSignatureMonitorTests.test_benign_process_produces_no_matches) ... ok
test_flags_known_clipboard_monitor (tests.test_process_monitor.ProcessSignatureMonitorTests.test_flags_known_clipboard_monitor) ... ok
test_flags_known_ocr_tool_by_name (tests.test_process_monitor.ProcessSignatureMonitorTests.test_flags_known_ocr_tool_by_name) ... ok
test_flags_known_screen_capture_tool (tests.test_process_monitor.ProcessSignatureMonitorTests.test_flags_known_screen_capture_tool) ... ok
test_flags_python_launched_from_temp_directory (tests.test_process_monitor.ProcessSignatureMonitorTests.test_flags_python_launched_from_temp_directory) ... ok
test_ignores_python_outside_temp_directory (tests.test_process_monitor.ProcessSignatureMonitorTests.test_ignores_python_outside_temp_directory) ... ok
test_scan_and_generate_alerts_deduplicates_within_ttl (tests.test_process_monitor.ProcessSignatureMonitorTests.test_scan_and_generate_alerts_deduplicates_within_ttl) ... Suspicious process detected: pid=7 name=tesseract.exe category=ocr_tool (Known OCR tool)
ok

----------------------------------------------------------------------
Ran 7 tests in 0.004s

OK
All 7 tests pass. Quick live sanity check against real processes on this machine:

Bash
IN
cd d:/bot && python run_process_monitor.py 2>&1 | tail -20

OUT
No suspicious processes detected.
Works cleanly. Here's what I built:

detectors/process_monitor.py — ProcessSignatureMonitor:

scan_processes() — enumerates running processes via psutil (pid, name, exe, cmdline).
classify(process) — matches name/exe/cmdline against signature sets for OCR tools (tesseract, ABBYY, Capture2Text, …), screen-capture software (OBS, Bandicam, Camtasia, ShareX, …), and clipboard managers (Ditto, ClipboardFusion, …); separately flags interpreters/script hosts (python.exe, powershell.exe, wscript.exe, …) whose exe or cmdline path runs from a temp directory.
scan_and_generate_alerts() — runs a full sweep, dedupes repeat alerts per (pid, category) for 5 minutes so continuous polling doesn't spam, logs via logging.
monitor(interval_seconds, on_alert, iterations) — optional continuous-poll loop with a callback.
run_process_monitor.py — CLI: one-shot scan by default, --watch for continuous polling, --json for machine-readable output.

tests/test_process_monitor.py — 7 unit tests covering each signature category, the temp-dir heuristic (positive and negative), benign processes, and alert dedup.

I wired it into detectors/__init__.py alongside the existing detectors. Note this is a different kind of module from the rest of detectors/ — those (ProcessVisibilityValidator, etc.) check whether your proctoring system's own telemetry caught an observation; this one actively classifies live processes and raises alerts itself, which is what you asked for.

Caveats worth knowing: it's signature/name-based, so renaming an exe (e.g. tesseract.exe → svchost2.exe) bypasses it — this catches unsophisticated cheating, not a determined adversary. On Windows, cmdline/exe for other users' processes may be empty without elevated privileges.ault `tab+l`) — sends whatever text you most recently copied (Ctrl+C).

Either way, the text goes to Groq's free API, and the response is printed in the terminal, shown in a local popup window (with a "Copy to clipboard" button), and fired as a Windows notification — plus optionally sent to Telegram.

It does not run hidden, save screenshots, capture arbitrary active windows, or send anything until you press one of the two hotkeys.

## Setup

1. Install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) and make sure `tesseract --version` works in a new terminal. On Windows, either add its install directory (commonly `C:\Program Files\Tesseract-OCR\`) to `PATH`, or set `TESSERACT_CMD` in `.env` to the full path of `tesseract.exe`. (Only needed for the screen-capture hotkey — the clipboard hotkey doesn't use OCR.)
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Get a free API key at [console.groq.com](https://console.groq.com) (no billing required) and set `GROQ_API_KEY`. Keep the capture region free of personal data and credentials.
4. Choose your capture region visually (only needed for the screen-capture hotkey):

   ```powershell
   python app.py --select-region
   ```

   Drag a rectangle over your test page, review the preview screenshot, and save it to `.env` (or retry).
5. Confirm everything is working before your first real capture:

   ```powershell
   python app.py --check-setup
   ```

   This checks Tesseract, the Groq API key, Telegram (if configured), and whether a capture region is set — without capturing anything.
6. Run `python app.py`. The terminal remains visible throughout.
   - Press `tab+o` (or your `HOTKEY_CAPTURE`) to OCR the configured region.
   - Press `tab+l` (or your `HOTKEY_CLIPBOARD`) to send the most recently copied text.

   To test either hotkey without calling the AI or Telegram, use:

   ```powershell
   python app.py --dry-run
   ```

## What each hotkey does

- `HOTKEY_CAPTURE`: grabs only the configured region and OCRs it in memory (no screenshot files), then sends the text to the AI (Groq).
- For screen captures, the AI is instructed to ignore OCR noise from navigation, sidebars, headers, footers, ads, and account controls, and focus on the question/problem plus its answer options.
- `HOTKEY_CLIPBOARD`: reads whatever is currently on the clipboard (via `pyperclip`, so it works regardless of what copied it) and sends that text to the AI as a question. Works even if no capture region is configured.
- Either way, in normal mode: prints the response in the terminal, opens a local window with the response and a "Copy to clipboard" button, fires a Windows notification with the response, and (if configured) sends it to Telegram.
- In `--dry-run` mode: shows the captured/copied text in the terminal, the local window, and a Windows notification; nothing is sent externally.

## Telegram (optional)

Create a Telegram bot, send it a message, then set both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in `.env`. If either is blank, no phone notification is sent. `--check-setup` verifies the bot token but does not send a message, so it will not confirm the chat ID is correct.

## Notes

- `--select-region` covers the primary monitor.
- Using `tab` as part of a hotkey combo intercepts that combo system-wide while the app runs (e.g. `tab+o` won't reach other apps while held with `o`); change `HOTKEY_CAPTURE`/`HOTKEY_CLIPBOARD` in `.env` if that conflicts with something you use.
- `keyboard` may need accessibility permissions or elevated privileges on some systems.
- Do not commit `.env`; it is already ignored.
# CHOR
