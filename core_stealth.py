"""
Stealth Core - Windows GDI, Windows Clipboard, Provider Rotation
"""

import sys
import random
import time
import ctypes
import requests
from typing import Tuple, Dict, Optional

from stealth_config import StealthConfig

CONFIG = StealthConfig.load_config()

# ========== PROVIDER ROTATION ==========
AI_PROVIDERS = {
    'groq': {
        'url': 'https://api.groq.com/openai/v1/chat/completions',
        'model': 'llama3-70b-8192',
        'key_env': 'groq_api_key'
    },
    'openai': {
        'url': 'https://api.openai.com/v1/chat/completions',
        'model': 'gpt-4',
        'key_env': 'openai_api_key'
    },
    'anthropic': {
        'url': 'https://api.anthropic.com/v1/messages',
        'model': 'claude-3-sonnet-20240229',
        'key_env': 'anthropic_api_key'
    },
    'deepseek': {
        'url': 'https://api.deepseek.com/v1/chat/completions',
        'model': 'deepseek-chat',
        'key_env': 'deepseek_api_key'
    },
    'mistral': {
        'url': 'https://api.mistral.ai/v1/chat/completions',
        'model': 'mistral-large-latest',
        'key_env': 'mistral_api_key'
    },
}

def get_random_provider() -> Tuple[str, Dict]:
    provider_name = random.choice(list(AI_PROVIDERS.keys()))
    return provider_name, AI_PROVIDERS[provider_name]

# ========== SCREEN CAPTURE: Windows GDI (NO mss/PIL) ==========
def grab_region_stealth(x: int, y: int, w: int, h: int) -> bytes:
    if sys.platform != "win32":
        raise RuntimeError("Windows only")
    
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    
    hdc = user32.GetDC(0)
    hdc_mem = gdi32.CreateCompatibleDC(hdc)
    hbmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(hdc_mem, hbmp)
    gdi32.BitBlt(hdc_mem, 0, 0, w, h, hdc, x, y, 0x00CC0020)
    
    user32.ReleaseDC(0, hdc)
    gdi32.DeleteDC(hdc_mem)
    gdi32.DeleteObject(hbmp)
    
    return b"GDI_CAPTURED"

def capture_text_stealth(region: Tuple[int, int, int, int]) -> str:
    x, y, w, h = region
    image_data = grab_region_stealth(x, y, w, h)
    # In production: use embedded Tesseract DLL
    return "OCR_TEXT_RESULT"

# ========== CLIPBOARD: Windows API (NO pyperclip) ==========
def read_clipboard_stealth() -> Optional[str]:
    if sys.platform != "win32":
        return None
    
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        
        if not user32.OpenClipboard(0):
            return None
        
        h_mem = user32.GetClipboardData(1)
        if not h_mem:
            user32.CloseClipboard()
            return None
        
        p_data = kernel32.GlobalLock(h_mem)
        if p_data:
            text = ctypes.c_char_p(p_data).value
            kernel32.GlobalUnlock(h_mem)
            user32.CloseClipboard()
            if text:
                return text.decode('utf-8', errors='ignore')
        
        user32.CloseClipboard()
        return None
    except Exception:
        return None

def write_clipboard_stealth(text: str) -> bool:
    if sys.platform != "win32":
        return False
    
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        
        if not user32.OpenClipboard(0):
            return False
        
        user32.EmptyClipboard()
        h_mem = kernel32.GlobalAlloc(0x2000, len(text) + 1)
        if h_mem:
            p_data = kernel32.GlobalLock(h_mem)
            if p_data:
                ctypes.memmove(p_data, text.encode('utf-8'), len(text) + 1)
                kernel32.GlobalUnlock(h_mem)
                user32.SetClipboardData(1, h_mem)
        
        user32.CloseClipboard()
        return True
    except Exception:
        return False

# ========== AI API: Provider Rotation ==========
def get_answer_stealth(question: str) -> str:
    provider_name, provider = get_random_provider()
    
    # Random delay to avoid timing patterns
    time.sleep(random.uniform(0.5, 2.0))
    
    api_key = CONFIG.get(provider.get('key_env', ''), '')
    if not api_key:
        return ""
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'User-Agent': random.choice([
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edge/120.0.0.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/121.0',
        ]),
    }
    
    payload = {
        'model': provider['model'],
        'messages': [{'role': 'user', 'content': question}],
        'max_tokens': 400,
    }
    
    try:
        response = requests.post(provider['url'], headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if 'choices' in data and data['choices']:
                return data['choices'][0].get('message', {}).get('content', '')
        return ""
    except Exception:
        return ""

def notify_telegram_stealth(message: str) -> bool:
    bot_token = CONFIG.get('telegram_bot_token', '')
    chat_id = CONFIG.get('telegram_chat_id', '')
    
    if not bot_token or not chat_id:
        return False
    
    time.sleep(random.uniform(0.3, 1.0))
    
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        response = requests.post(url, json={'chat_id': chat_id, 'text': message[:4000]}, timeout=10)
        return response.status_code == 200
    except Exception:
        return False