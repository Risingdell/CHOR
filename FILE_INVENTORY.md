# Workspace File Inventory

Generated: 2026-08-22. This document describes every **project-managed file**
under `D:\bot` at the time of review. Git internals (`.git`), virtual-environment
packages (`.venv`), and Python bytecode caches (`__pycache__`) are excluded from
the file-by-file list because they are tool-generated implementation copies;
their purpose is described below.

## System layout

| Component | Why it exists | Main entry points |
| --- | --- | --- |
| Visible OCR helper | A user-triggered desktop helper that OCRs an approved screen region or submits user-copied text. | `app.py`, `core.py` |
| Defensive research framework | A separate, auditable framework for measuring detection/telemetry coverage and monitoring selected process/network signals. | `run_research.py`, `run_validation.py` |
| Release and operations | Installs, packages, documents, and verifies the two components. | `install.ps1`, `build.py`, `package-release.ps1`, `verify_research.py` |

## Root configuration, documentation, and artifacts

| File | Why it exists | Functionality / notes |
| --- | --- | --- |
| `.env` | Local runtime configuration for the OCR helper. | Holds machine-specific settings and may hold API credentials. It is intentionally ignored by Git; never publish it. |
| `.env.example` | Safe configuration template. | Documents the required/optional environment variables without real values. |
| `.gitignore` | Source-control hygiene. | Excludes `.env`, virtual environments, bytecode, and logs. |
| `README.md` | Primary OCR-helper guide. | Explains setup, visible hotkey behavior, OCR, AI requests, and optional Telegram notification. **Finding:** this file has unrelated pasted monitor/source transcript appended after its guide; restore or rewrite it before release. |
| `ROADMAP.md` | Product planning record. | Explains the helper’s design principles, completed foundation, and planned work. |
| `SYSTEM_OVERVIEW.md` | Architecture overview. | Documents both the original OCR helper and the defensive validation framework. |
| `BROWSER_ANSWER_DESIGN.md` | Security-analysis design note. | Describes what a test website can and cannot observe about the existing helper. |
| `DEPLOYMENT.md` | OCR-helper deployment guide. | Describes packaging and installation on another Windows device. |
| `DEPLOYMENT_RESEARCH.md` | Research-framework deployment guide. | Covers build, clean-system testing, validation, and release controls. |
| `COMPLETION_REPORT.md` | Completion/status record. | Summarizes framework scope, verification, build, usage, and operating boundaries. |
| `STEALTH_CODE_SECURITY_REVIEW.md` | Security review deliverable. | Records risks in the supplied stealth sample, safe validation plan, checklist, and finding template. |
| `requirements.txt` | Python dependency manifest. | Lists the libraries required by the helper and monitoring modules. Versions are minimum bounds, not a locked/reproducible dependency set. |
| `approved_audit_events.json` | Safe validation fixture. | Contains approved metadata-only events for the eight defensive research categories. |
| `clipboard_test.log` | Placeholder test output. | Currently empty; it appears to exist for clipboard test diagnostics. |
| `TestPageOCRHelper-source.zip` | Portable source-release artifact. | Contains the original helper’s source and template config, excluding `.env`. Suitable as the safer distribution archive after review. |
| `TestPageOCRHelper-personal.zip` | Personal helper archive. | Includes `.env`; it may contain credentials. Treat it as sensitive, revoke/rotate any exposed keys if it has been shared, and replace it with a credential-free archive. |

## OCR helper implementation

| File | Why it exists | Functionality / notes |
| --- | --- | --- |
| `app.py` | Main visible application command. | Parses command-line options; loads configuration; registers visible user-triggered capture/clipboard workflows; invokes OCR/model logic and local presentation. |
| `core.py` | Helper service layer. | Defines `Config`; loads environment settings; captures only the configured region; runs Tesseract OCR; calls Groq; optionally sends Telegram notifications. |
| `clipboard.py` | Clipboard adapter. | Reads clipboard text for the explicit clipboard workflow. |
| `region_selector.py` | Capture-region setup utility. | Lets the user select, preview, confirm, and persist an approved screen rectangle to local configuration. |
| `response_window.py` | Local UI component. | Shows response text in a Tkinter window, including copy-oriented interaction. |
| `desktop_notify.py` | Desktop-notification adapter. | Sends local Windows notifications for helper output. |
| `setup_check.py` | Preflight command. | Checks Tesseract, required model configuration, optional Telegram configuration, and capture-region readiness without performing a capture. |
| `build.py` | Windows build orchestrator. | Builds the defensive research executable/package (despite sharing the repository with the helper); review command-line settings before release. |
| `install.ps1` | Windows installer. | Installs a released source archive for the current user, visibly prompts for local configuration, and avoids shipping credentials by design. |
| `package-release.ps1` | Source-packaging utility. | Creates a portable archive while excluding `.env`, virtual environments, caches, and Git metadata. |

## Defensive research framework

| File | Why it exists | Functionality / notes |
| --- | --- | --- |
| `validation_framework.py` | Validation coordinator. | Runs the approved validation categories, accepts supplied metadata/telemetry checkers, and summarizes detection rates. |
| `run_validation.py` | Validation command-line runner. | Runs all validation modules, can load approved telemetry metadata, writes a Markdown report, and supports a deterministic demo mode. |
| `run_research.py` | Unified research runner. | Selects and runs one or all eight research categories, lists categories, and writes research summaries. |
| `verify_research.py` | Regression/packaging verifier. | Imports all eight modules, runs the unit suite, generates a temporary report, and checks expected report content. |
| `run_process_monitor.py` | Process-monitor CLI. | Performs a one-shot or polling scan via `ProcessSignatureMonitor`; supports JSON-line output. |
| `run_network_monitor.py` | Network-monitor CLI. | Runs the corresponding approved network-signature monitor. |
| `run_clipboard_monitor.py` | Clipboard-monitor CLI. | Runs the process-metadata signature monitor for known clipboard-management tools. It does not read clipboard contents. |
| `run_screen_capture_detector.py` | Screen-capture monitor CLI. | Runs signature checks for known capture/OCR tools and relevant metadata. |
| `validation_test_artifacts\approved-fixture.txt` | Safe filesystem-test fixture. | Deliberately small, approved artifact used to confirm validation code only examines allowed locations. |

## Detector package

| File | Why it exists | Functionality / notes |
| --- | --- | --- |
| `detectors\__init__.py` | Package interface. | Exposes detector classes for callers such as the runners and verifier. |
| `detectors\_support.py` | Shared utilities. | Provides telemetry-correlation and rate-summary helpers used by metadata-focused validators. |
| `detectors\process_detector.py` | Process-visibility validator. | Measures whether supplied/approved process observations are correlated by the configured detection checker. |
| `detectors\network_detector.py` | Network-pattern validator. | Measures coverage for supplied network observation metadata. |
| `detectors\screen_detector.py` | Screen-protection validator. | Validates supplied screen-protection markers; does not capture the real screen. |
| `detectors\clipboard_detector.py` | Clipboard-access validator. | Validates supplied copy/access event metadata; does not read the operating-system clipboard. |
| `detectors\config_detector.py` | Configuration research validator. | Reports configuration-file metadata without reading secret contents. |
| `detectors\filesystem_detector.py` | Filesystem-artifact validator. | Checks only approved artifact directories and summarizes permitted findings. |
| `detectors\input_detector.py` | Input-pattern validator. | Evaluates supplied input timing/count metadata; does not capture keystrokes. |
| `detectors\window_detector.py` | UI-element validator. | Evaluates supplied window/UI metadata for validation purposes. |
| `detectors\process_monitor.py` | Active process-metadata monitor. | Uses `psutil` to classify known OCR, screen-capture, clipboard-tool, and temp-directory interpreter signatures. It is signature-based and may produce false positives/negatives. |
| `detectors\network_monitor.py` | Active connection-metadata monitor. | Uses process/network metadata to flag configured AI-provider endpoints and suspicious connection patterns. |
| `detectors\clipboard_monitor.py` | Active clipboard-tool monitor. | Flags known clipboard-manager/monitor process signatures, without inspecting clipboard data. |
| `detectors\screen_capture_detector.py` | Active capture-tool monitor. | Flags known recording/OCR/capture software and selected suspicious window/process metadata. |

## Tests and reporting

| File | Why it exists | Functionality / notes |
| --- | --- | --- |
| `tests\test_detectors.py` | Unit tests for metadata validators. | Verifies boundaries: approved directories only, no OS clipboard reads, metadata-only correlation, and deterministic supplied-event results. |
| `tests\test_process_monitor.py` | Process-monitor unit tests. | Tests known tool signatures, temporary-directory interpreter heuristic, benign process handling, and alert deduplication. |
| `tests\test_network_monitor.py` | Network-monitor unit tests. | Tests configured AI endpoints, suspicious ports, benign connection behavior, and deduplication. |
| `tests\test_clipboard_monitor.py` | Clipboard-tool monitor tests. | Tests known clipboard-tool signatures, benign processes, and deduplication. |
| `tests\test_screen_capture_detector.py` | Capture-detector tests. | Tests known capture/OCR signatures, window signals, benign behavior, word-boundary false-positive protection, and deduplication. |
| `tests\test_research.py` | Unified-framework tests. | Tests category availability/selection, list behavior, report saving, and JSON-safe summaries. |
| `reports\__init__.py` | Report package marker. | Makes report rendering code importable. |
| `reports\validation_report.py` | Report renderer. | Formats summary, gap analysis, priorities, recommendations, and saves Markdown reports. |
| `reports\validation_report_20260821_190212.md` | Generated historical validation report. | Baseline run output; retained as evidence. |
| `reports\validation_report_20260821_190229.md` | Generated historical validation report. | Baseline run output; retained as evidence. |
| `reports\validation_report_20260821_190839.md` | Generated historical validation report. | Validation output including improvement comparison. |
| `reports\validation_report_20260821_191135.md` | Generated historical validation report. | Validation output including improvement comparison. |
| `reports\validation_report_20260821_192435.md` | Generated historical validation report. | Baseline validation output. |
| `reports\validation_report_20260821_192443.md` | Generated historical validation report. | Validation output including improvement comparison. |
| `reports\validation_report_20260822_112501.md` | Generated historical validation report. | Baseline validation output. |
| `reports\validation_report_20260822_112545.md` | Generated historical validation report. | Validation output including improvement comparison. |
| `reports\research_report_20260822_113529.md` | Generated research-run evidence. | Small historical output from the unified framework. |
| `reports\research_report_20260822_113535.md` | Generated research-run evidence. | Small historical output from the unified framework. |

## Distribution artifacts and generated directories

| Path | Why it exists | Functionality / notes |
| --- | --- | --- |
| `dist\AuthorizedResearchFramework.exe` | Built Windows release artifact. | Executable form of the authorized research framework; validate its source/build provenance and signature before distribution. |
| `dist\AuthorizedResearchFramework-windows.zip` | Portable binary release. | Contains the executable plus deployment/completion documentation. |
| `.git\` | Git repository metadata. | Stores history, branches, and objects; never edit manually. |
| `.venv\` | Local Python virtual environment. | Installed interpreter packages used for this machine; recreate from requirements rather than distributing it. |
| `__pycache__\` directories | Python import cache. | Automatically generated `.pyc` files; safe to regenerate and excluded from source documentation. |

## Review results and maintenance actions

1. `README.md` is contaminated with an unrelated pasted transcript after the intended OCR-helper content. Clean this before treating it as authoritative documentation.
2. `TestPageOCRHelper-personal.zip` includes `.env`; do not distribute it. Create a new archive that excludes secrets and rotate credentials if it has already left the trusted environment.
3. Generated `reports\*.md` and `dist\*` files are evidence/release artifacts. Keep only the reports required by your retention policy and record the source commit/build inputs for binaries.
4. Run `python verify_research.py` after changes to the framework. At this review point, the direct unit suite completed successfully with 41 passing tests.
