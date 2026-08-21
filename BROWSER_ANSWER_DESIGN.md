# Existing Answer-Finding Tool: Detection Analysis

## Purpose

This document analyzes the already-built Windows tool from the perspective of a website conducting a test. It explains:

- What operation the tool performs.
- What outputs the tool produces.
- What the test website can observe.
- What the test website cannot observe with browser code alone.
- What additional authorized controls would be required for stronger detection.

This is an analysis of the current implementation, not a proposal for building a browser version.

## Existing System Operation

The tool runs as a visible Windows Python process. It does not automatically analyze a page when it starts. The operation begins only after the tester presses one of the configured hotkeys.

```text
Visible Python process starts
          |
          +--> HOTKEY_CAPTURE
          |       |
          |       +--> Capture fixed screen region
          |       +--> OCR with Tesseract
          |       +--> Send OCR text to Groq
          |
          +--> HOTKEY_CLIPBOARD
                  |
                  +--> Read current clipboard text
                  +--> Send copied text to Groq

                    Groq returns answer
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
       Terminal       Tkinter popup     Windows toast
                                           |
                                           v
                                  Optional Telegram message
```

## Operation-by-Operation Analysis

### 1. Tool startup

`app.py` creates a visible Tkinter root window and registers global keyboard hotkeys. The terminal remains visible and prints that the helper is running.

Potential observable indicators on the device:

- A Python process is running.
- A terminal window is open.
- The application registers global keyboard hooks.
- The tool may have a Tkinter process/window even when no answer is being processed.

A normal website cannot inspect these process-level details.

### 2. Screen-capture operation

When `HOTKEY_CAPTURE` is pressed, the tool calls `capture_text()` in `core.py`.

The operation is:

1. Capture only the configured rectangle from the screen using `mss`.
2. Keep the image in memory.
3. Run Tesseract OCR through `pytesseract`.
4. Discard the in-memory image after OCR processing.
5. Send the recognized text to the Groq API.

The current code does not save a screenshot file. The capture region is configured through `CAPTURE_LEFT`, `CAPTURE_TOP`, `CAPTURE_WIDTH`, and `CAPTURE_HEIGHT` in `.env`.

### 3. Clipboard operation

When `HOTKEY_CLIPBOARD` is pressed, the tool calls `read_clipboard_text()` in `clipboard.py`.

The operation is:

1. Read the current operating-system clipboard through `pyperclip`.
2. Strip surrounding whitespace.
3. Send the text to `ask_model_question()` in `core.py`.

The clipboard operation does not require screen capture or Tesseract. Reading the clipboard is initiated by the hotkey callback; it is not continuously monitored by the current code.

### 4. AI request

The tool sends an HTTPS `POST` request to Groq's OpenAI-compatible chat-completions endpoint.

The request contains:

- The configured Groq model.
- The API key in an Authorization header.
- A prompt containing either OCR text or clipboard text.
- A maximum response length of 400 tokens.
- A 120-second request timeout.

The configured AI provider is Groq. The source code and roadmap should be described as Groq-based; the roadmap's older reference to Claude is no longer accurate.

The test website cannot see this external request unless the website itself is the destination, controls the network, or the device is managed with separate monitoring software. The request goes from the desktop tool to Groq, not from the test page's JavaScript.

### 5. Answer output

After Groq returns text, `app.py` produces several outputs:

- Prints the answer in the terminal.
- Places the answer in a queue for the Tkinter UI.
- Calls `notify_desktop()` for a Windows notification.
- Calls `notify_telegram()` when Telegram credentials are configured.

The queue is polled every 200 milliseconds. `show_text_window()` then creates a Tkinter popup containing the answer and a copy button.

The Windows notification contains a shortened answer, limited to 200 characters. The optional Telegram message contains up to 4,096 characters.

## What the Test Website Can Detect

A normal website can detect only activity that occurs within its own browser page or through requests made to its own backend.

It may observe:

- The test page losing focus or becoming hidden.
- The browser window being minimized or another page becoming active, through browser visibility and focus events.
- Copy, cut, paste, and drag-and-drop actions inside the test page.
- Text entered into answer fields and the timing of edits.
- Reloads, navigation away from the test route, and unusual submission timing.
- Requests sent to the test website's own endpoints.
- A pasted answer whose wording or timing differs from expected test behavior.

These are indicators only. A focus change or paste can have legitimate causes, including accessibility software, accidental input, or an ordinary reference document.

## What the Test Website Cannot Detect by Itself

Browser security prevents ordinary page JavaScript from reliably detecting the current tool's internal operations. Without a separately installed and authorized control, the website cannot reliably:

- Detect that `app.py` is running.
- Detect the `tab+o` or `tab+l` hotkey registration.
- Inspect the configured screen-capture rectangle.
- Know that `mss` captured a screen region.
- Know that Tesseract processed OCR text.
- Read the desktop tool's terminal output.
- Inspect the Tkinter response window.
- Read Windows notification-center toasts.
- Read a Telegram message sent to a phone or another Telegram client.
- Read another application's clipboard contents.
- List other desktop applications or processes.
- Inspect the Groq request made by the separate Python process.
- Prove that an answer came from this tool rather than another source.

Therefore, a test website alone cannot provide definitive detection of this tool's operation.

## Observable Output Summary

| Tool operation | Output produced | Visible to test website? |
|---|---|---|
| Application startup | Terminal and Python process | No, not with page code alone |
| Capture hotkey | Screen region read and OCR text | No |
| Clipboard hotkey | Clipboard text read | No |
| Groq request | External HTTPS request | No, unless network/device monitoring exists |
| Terminal answer | Printed answer | No |
| Tkinter response window | Local popup with full answer | No |
| Windows toast | Desktop notification, truncated answer | No |
| Telegram delivery | Optional external message | No |
| Pasting answer into test page | Text inserted in page field | Yes, page-level paste/input events |
| Leaving test page | Focus or visibility event | Usually yes, as an indicator |

## Additional Controls Required for Stronger Detection

If the project manager requires detection beyond page-level indicators, the organization must explicitly deploy a separate control. Each option has different coverage and privacy obligations.

### Managed browser or browser extension

An authorized extension can provide additional browser-level telemetry, such as navigation to approved or blocked domains and clipboard events involving the test page. It still cannot reliably inspect every desktop process or prove the reason for a participant's action.

### Managed desktop agent

An organization-managed desktop agent can inspect approved process, window, and device states. It could report whether the known Python tool is running, subject to operating-system permissions and organizational policy.

This is not functionality present in the current project. It would be a separate component requiring visible installation, authentication, consent, access control, encryption, retention limits, and security review.

### Network monitoring

Managed network controls could identify connections to known AI-provider endpoints. This does not prove that the current tool made the request, because other applications may use the same provider and encrypted traffic hides request content unless additional authorized inspection is used.

## Detection of the Tool's Own Outputs

The strongest detection point is not the popup or notification. It is the moment an answer is later entered into the test website.

The website can log:

- The test session ID.
- The question ID.
- The time the answer field changed.
- Whether the input came through a paste event.
- The time between question display and answer submission.
- The final submitted answer.

This data can identify unusual behavior for human review, but it cannot identify the exact application that produced the answer.

## Recommended Manager Conclusion

The current tool operates outside the browser. It obtains input from a fixed screen region or the operating-system clipboard, sends the input directly to Groq, and produces answers in the terminal, a Tkinter popup, a Windows toast, and optionally Telegram.

A test website can detect only indirect effects, such as page focus changes, paste events, answer timing, and the final submitted text. It cannot directly detect the current tool's hotkeys, OCR, screen capture, popup, Windows notification, Telegram message, or separate Groq request using browser code alone.

Definitive process-level detection would require an additional authorized managed-browser, extension, desktop-agent, or network-monitoring control. Even with those controls, detection signals should be reviewed as evidence and should not automatically be treated as proof of misconduct.
