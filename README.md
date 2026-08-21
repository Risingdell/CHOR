# Test Page OCR Helper

A visible, user-triggered helper for testing a web page you control. It has two explicit hotkeys:

- **`HOTKEY_CAPTURE`** (default `tab+o`) — OCRs the configured screen region.
- **`HOTKEY_CLIPBOARD`** (default `tab+l`) — sends whatever text you most recently copied (Ctrl+C).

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
