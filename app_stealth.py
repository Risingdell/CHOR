"""
STEALTH APP - Hidden console, renamed process, invisible windows
"""

import sys
import ctypes
import argparse
import tkinter as tk
from tkinter import ttk

from stealth_config import StealthConfig
from core_stealth import (
    capture_text_stealth,
    read_clipboard_stealth,
    write_clipboard_stealth,
    get_answer_stealth,
    notify_telegram_stealth,
)

# ========== PROCESS HIDING ==========
def hide_console():
    """Hide console window"""
    if sys.platform == "win32":
        ctypes.windll.user32.ShowWindow(
            ctypes.windll.kernel32.GetConsoleWindow(),
            0  # SW_HIDE
        )

def rename_process():
    """Rename process to appear legitimate"""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetConsoleTitleW("Windows System Service Host")

# ========== INVISIBLE WINDOW ==========
def show_invisible_window(text: str, duration: int = 3000):
    """Display answer in completely invisible window"""
    root = tk.Tk()
    root.title("")
    root.attributes('-alpha', 0.0)  # Fully transparent
    root.attributes('-topmost', True)
    root.overrideredirect(True)  # No title bar
    root.attributes('-toolwindow', True)  # No taskbar entry
    
    label = ttk.Label(root, text=text, font=('Arial', 1))
    label.pack()
    
    root.after(duration, root.destroy)
    root.mainloop()

# ========== MAIN ==========
def main():
    hide_console()
    rename_process()
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['capture', 'clipboard'], default='capture')
    parser.add_argument('--setup', action='store_true')
    parser.add_argument('--clean', action='store_true')
    args = parser.parse_args()
    
    if args.setup:
        print("Setup - Config stored in Registry (no .env)")
        config = {
            'capture_left': input("Left: ") or "0",
            'capture_top': input("Top: ") or "0",
            'capture_width': input("Width: ") or "800",
            'capture_height': input("Height: ") or "600",
            'groq_api_key': input("Groq API Key: "),
            'openai_api_key': input("OpenAI API Key (optional): "),
            'anthropic_api_key': input("Anthropic API Key (optional): "),
            'deepseek_api_key': input("DeepSeek API Key (optional): "),
            'mistral_api_key': input("Mistral API Key (optional): "),
            'telegram_bot_token': input("Telegram Bot Token (optional): "),
            'telegram_chat_id': input("Telegram Chat ID (optional): "),
        }
        StealthConfig.save_config(config)
        print("[✓] Config saved to Registry")
        return
    
    if args.clean:
        StealthConfig.delete_config()
        print("[✓] Config deleted from Registry")
        return
    
    if args.mode == 'capture':
        config = StealthConfig.load_config()
        region = (
            int(config.get('capture_left', 0)),
            int(config.get('capture_top', 0)),
            int(config.get('capture_width', 800)),
            int(config.get('capture_height', 600)),
        )
        question = capture_text_stealth(region)
        if question:
            answer = get_answer_stealth(question)
            if answer:
                show_invisible_window(answer)
                notify_telegram_stealth(answer)
                write_clipboard_stealth(answer)
    else:
        text = read_clipboard_stealth()
        if text:
            answer = get_answer_stealth(text)
            if answer:
                show_invisible_window(answer)
                notify_telegram_stealth(answer)
                write_clipboard_stealth(answer)

if __name__ == "__main__":
    main()