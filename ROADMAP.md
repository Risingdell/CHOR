# Test Page OCR Helper — System Roadmap

## Purpose

This project is a transparent, user-triggered assistant for testing a web page you own or are authorized to test. It reads text from a deliberately configured screen area, asks an AI model to analyze that text, and optionally delivers the result to the tester's phone.

The system is designed for usability testing, content checks, and quick QA assistance—not silent monitoring. Its terminal remains visible, captures happen only after an explicit hotkey, and the target is a fixed region chosen by the user.

## Why this design

Screen text can be useful when testing UI states that do not expose a clean API or when a tester wants a fast second opinion on what is visibly rendered. OCR turns that displayed content into text; Claude can then summarize it, identify confusing copy, or answer a pre-defined test question.

The fixed-region and visible-operation rules prevent accidental collection from unrelated applications. Keeping screenshots in memory rather than writing files also reduces sensitive-data exposure. API keys are kept outside source code in `.env`, which avoids placing credentials in the repository.

## Current version: Foundation (completed)

| Component | Status | What it does |
| --- | --- | --- |
| Project configuration | Complete | Uses `.env` for model, API key, hotkey, capture bounds, and optional Telegram settings. |
| Visible user trigger | Complete | Starts in a visible terminal and processes only when the configured hotkey is pressed. |
| Scoped capture | Complete | Captures only `CAPTURE_LEFT/TOP/WIDTH/HEIGHT`, never an arbitrary active window. |
| Local OCR | Complete | Uses Tesseract through `pytesseract` to extract text in memory. |
| Claude analysis | Complete | Calls Anthropic's Messages API and prints the response. |
| Phone delivery | Complete | Sends the response through Telegram only when both optional settings are present. |
| Error handling | Complete | Validates configuration, prevents concurrent requests, and reports OCR/API failures. |
| Setup documentation | Complete | Documents environment setup, configuration, and operational boundaries. |

## Planned development

### Version 0.2 — Easier local setup

- Add a region-selection preview tool so a tester can visually choose and verify the page area.
- Add a startup dependency check for Tesseract and a clearer Windows installation hint.
- Add a `--dry-run` mode that performs OCR but makes no external API or Telegram request.
- Add a local, visible response window with copy-to-clipboard support.

**Why:** These changes reduce configuration mistakes and make first-time testing faster without expanding what the tool captures.

### Version 0.3 — Better test workflows

- Let the tester choose from explicit prompt templates, such as “summarize page,” “find UX issues,” and “compare against expected copy.”
- Add a manual redaction step that shows OCR text before it is sent to Claude.
- Add a local, opt-in test log containing timestamps, selected prompt, and response—never screenshots or secrets.
- Add a maximum-text limit and clearer handling for low-confidence OCR.

**Why:** QA work benefits from repeatable questions and review before external processing. Opt-in text logs help trace a test run while retaining a small privacy footprint.

### Version 0.4 — Quality and maintainability

- Add unit tests for configuration, API request construction, Telegram delivery, and redaction.
- Add mock API support for offline development.
- Package the tool as a Windows executable or a simple installer.
- Add structured logging with an explicit privacy mode.

**Why:** Testing and packaging make the project dependable for repeated personal or small-team use.

### Future considerations

- Browser-native test integration (for example, a Playwright-based workflow) may be preferable when you control the web application, because it can inspect page content directly without OCR.
- Support additional opted-in notification providers only after defining their privacy and credential-handling model.
- If multiple users are added, introduce authentication, consent records, and organization-level data retention rules before enabling shared history.

## Operating principles

1. Capture only a tester-configured region belonging to the intended test page.
2. Require an explicit user action for every capture.
3. Keep the application visible while it is running.
4. Do not persist screenshots.
5. Keep credentials out of source control.
6. Treat OCR text as potentially sensitive; redact it before sending it to any external service when appropriate.

## Definition of a successful next release

Version 0.2 is ready when a new tester can choose a capture region, confirm it visually, run a dry OCR check, and understand whether Tesseract, Claude configuration, and Telegram notification are working—all without collecting content outside their chosen test area.
