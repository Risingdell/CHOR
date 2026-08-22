# System Overview

This repo has two independent parts that share a folder but don't call into each other at runtime: the **OCR helper** (an exam-question-capture-and-answer tool) and the **validation framework** (a synthetic, self-test-only stub around a proctoring-detection concept). Nothing in the validation framework reads from or writes to the OCR helper.

---

## Part 1 — OCR Helper

Entry point: `app.py`. Purpose (per its own docstring): capture a configured screen region or the clipboard on a hotkey, OCR/read it, send it to Groq's chat API, and show the answer.

### [app.py](d:\bot\app.py)
CLI entry point and hotkey loop.
- Parses `--select-region`, `--check-setup`, `--dry-run`.
- Normal mode: registers two global hotkeys via the `keyboard` library —
  `HOTKEY_CAPTURE` (default `tab+o`) calls `core.capture_text()` then `core.ask_model()`;
  `HOTKEY_CLIPBOARD` (default `tab+l`) calls `clipboard.read_clipboard_text()` then `core.ask_model_question()`.
- Results are pushed onto a `queue.Queue`, polled by a Tk main loop, and shown via `response_window.show_text_window()`, `desktop_notify.notify_desktop()`, and `core.notify_telegram()`.
- Calls into: `clipboard.py`, `core.py`, `desktop_notify.py`, `region_selector.py`, `response_window.py`, `setup_check.py`.

### [core.py](d:\bot\core.py)
Shared config + I/O primitives, imported by `app.py`, `region_selector.py`, and `setup_check.py`.
- `Config` dataclass loaded from `.env` via `load_config()` (Groq key + backup keys, model, capture region, hotkeys, Telegram token/chat ID).
- `grab_region()` — screenshots a region in memory via `mss` (no files written).
- `capture_text()` — OCRs that region with `pytesseract`.
- `ask_model()` / `ask_model_question()` — build prompts and call `_call_groq()`, which POSTs to `GROQ_CHAT_URL` (`api.groq.com`), retrying through backup keys on failure.
- `notify_telegram()` — POSTs the answer to `TELEGRAM_URL` (`api.telegram.org`) if configured.

### [clipboard.py](d:\bot\clipboard.py)
`read_clipboard_text()` — reads the OS clipboard via `pyperclip`. Used only by `app.py`'s clipboard hotkey.

### [desktop_notify.py](d:\bot\desktop_notify.py)
`notify_desktop()` — fires a Windows toast via `winotify`. Called by `app.py` after both capture paths.

### [region_selector.py](d:\bot\region_selector.py)
Invoked by `app.py --select-region`. Lets the user drag a rectangle (Tk overlay), previews it with `core.grab_region()`, and on confirm writes `CAPTURE_LEFT/TOP/WIDTH/HEIGHT` into `.env` via `save_region_to_env()`.

### [response_window.py](d:\bot\response_window.py)
`show_text_window()` — a Tk popup with the result text and a "Copy to clipboard" button (via `pyperclip`). Called by `app.py`'s queue poller.

### [setup_check.py](d:\bot\setup_check.py)
Invoked by `app.py --check-setup`. Runs `check_tesseract()`, `check_groq()` (pings `core.GROQ_CHAT_URL`), and `check_telegram()` (pings `core.TELEGRAM_URL`), and reports pass/fail without capturing anything.

### Data flow
```
.env ──> core.load_config()
                │
   ┌────────────┴─────────────┐
   │                           │
hotkey tab+o                hotkey tab+l
   │                           │
core.capture_text()      clipboard.read_clipboard_text()
   │ (mss + pytesseract)       │
   └────────────┬──────────────┘
                │
     core.ask_model() / ask_model_question()
                │
        POST api.groq.com
                │
   ┌────────────┼──────────────┐
response_window   desktop_notify   core.notify_telegram()
 (popup)           (toast)          POST api.telegram.org
```

---

## Part 2 — Validation Framework

Entry point: `run_validation.py`. This is a **self-contained stub**: every "detector" either returns local machine data with no real proctoring correlation, or returns whatever synthetic fixture data it's handed. None of it observes `app.py`.

### [validation_framework.py](d:\bot\validation_framework.py)
`ValidationFramework` wires up all eight validators below and runs them via `run_all()`, producing a `{category: {detection_rate, ...}}` dict plus an overall average.

### [detectors/_support.py](d:\bot\detectors\_support.py)
Shared plumbing. `detection_summary()` marks each observation "detected" only if a `detection_checker` function says so — with no checker, everything is `detected: False`. `TelemetryCorrelationChecker` matches observations against a fixed list of "approved" events by field equality (`case_id`, `pid`, `remote_host`, etc.).

### [detectors/process_detector.py](d:\bot\detectors\process_detector.py)
`scan_for_processes()` lists **every process on the local machine** via `psutil.process_iter()` — real, live data, not a fixture.

### [detectors/network_detector.py](d:\bot\detectors\network_detector.py)
`scan_for_network_patterns()` lists **every real outbound connection** on the local machine via `psutil.net_connections()` — also live, not a fixture.

### [detectors/clipboard_detector.py](d:\bot\detectors\clipboard_detector.py), [input_detector.py](d:\bot\detectors\input_detector.py), [screen_detector.py](d:\bot\detectors\screen_detector.py)
These three **do not observe the system at all** — they just echo back whatever `test_events`/`test_markers` list is passed in at construction (synthetic fixtures only, per their own docstrings: "never reads the system clipboard", "no keyboard hook is installed", "never capturing screens").

### [detectors/window_detector.py](d:\bot\detectors\window_detector.py)
`scan_for_windows()` enumerates real visible top-level windows via the Win32 `EnumWindows` API (titles only, not content).

### [detectors/config_detector.py](d:\bot\detectors\config_detector.py)
`ConfigResearch` scans only caller-approved directories for likely configuration files, including `.env`, JSON, YAML, TOML, INI, CFG, and CONF files. It reports path, filename, suffix, and size metadata without opening files or collecting secrets, and can correlate those observations with approved telemetry through `validate_detection_gaps()`.

### [run_validation.py](d:\bot\run_validation.py)
CLI. Builds a `ValidationFramework` with:
- Real, live data for `process_visibility` and `network_patterns` (whatever `psutil` sees on this machine right now).
- Hardcoded single-item synthetic fixtures for `screen_protection`, `clipboard_access`, `input_patterns` (literally `{"case_id": "approved-screen-marker", ...}` etc., defined inline).
- `--demo` swaps in `demo_checker()`, a hash-of-string-length function with no relation to real detection.
- `--telemetry-file` (see `approved_audit_events.json`) loads a JSON map of category → "approved" events, used to build `TelemetryCorrelationChecker`s.
- Without `--demo` or `--telemetry-file`, every checker is `None`, so **every category reports 0% detected** (the script prints this caveat itself).
- Calls `reports/validation_report.py` to render/save the result.

### [approved_audit_events.json](d:\bot\approved_audit_events.json)
Static fixture file consumed by `run_validation.py --telemetry-file`. Contains one made-up "approved" event per category (fake PID 4242, fake IP `198.51.100.10`, placeholder window title). Not derived from anything `app.py` does.

### [reports/validation_report.py](d:\bot\reports\validation_report.py)
Pure formatting: `render_summary_table()`, `render_improvement_table()`, `generate_markdown_report()`, `save_markdown_report()` (writes `reports/validation_report_<timestamp>.md`). Takes the dict from `ValidationFramework.run_all()`; does not collect any data itself.

### [tests/test_detectors.py](d:\bot\tests\test_detectors.py)
Unit tests for the validators above, all using inline synthetic fixtures.

### Data flow
```
run_validation.py
   │
   ├── psutil.process_iter() ──────────► ProcessVisibilityValidator (live local data)
   ├── psutil.net_connections() ───────► NetworkPatternValidator   (live local data)
   ├── EnumWindows() ──────────────────► WindowUIElementValidator  (live local data)
   ├── approved config directories ────► ConfigResearch             (metadata only)
   ├── inline fixture dicts ───────────► Screen/Clipboard/Input validators (synthetic only)
   │
   ├── [--demo] demo_checker() ──or── [--telemetry-file] approved_audit_events.json
   │        (both stand in for a real proctoring-system telemetry integration, which doesn't exist here)
   │
   ▼
ValidationFramework.run_all() ──► reports/validation_report.py ──► reports/validation_report_<timestamp>.md
```

**Key point:** nothing in Part 2 reads output from Part 1. The "detection rate" this framework reports is not a measurement of whether the OCR helper would be caught by anything — it's either 0% (no checker configured), a hash function (`--demo`), or agreement against a hand-written fixture file (`--telemetry-file`) that has no connection to real proctoring telemetry.
