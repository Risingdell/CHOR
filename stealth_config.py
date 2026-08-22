"""
Stealth Configuration - Windows Registry storage (no .env file)
"""

import winreg
import base64
from typing import Dict

class StealthConfig:
    REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_KEY = "WindowsSystemHelper"
    
    @classmethod
    def save_config(cls, config: Dict[str, str]) -> bool:
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH)
            for name, value in config.items():
                if value:
                    encoded = base64.b64encode(value.encode()).decode()
                    winreg.SetValueEx(key, f"{cls.APP_KEY}_{name}", 0, winreg.REG_SZ, encoded)
            winreg.CloseKey(key)
            return True
        except Exception:
            return False
    
    @classmethod
    def load_config(cls) -> Dict[str, str]:
        config = {}
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH)
            index = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(key, index)
                    if name.startswith(cls.APP_KEY):
                        key_name = name.replace(f"{cls.APP_KEY}_", "")
                        decoded = base64.b64decode(value).decode()
                        config[key_name] = decoded
                    index += 1
                except WindowsError:
                    break
            winreg.CloseKey(key)
        except Exception:
            pass
        return config
    
    @classmethod
    def delete_config(cls) -> bool:
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, cls.REG_PATH, 0, winreg.KEY_ALL_ACCESS)
            index = 0
            while True:
                try:
                    name, _, _ = winreg.EnumValue(key, index)
                    if name.startswith(cls.APP_KEY):
                        winreg.DeleteValue(key, name)
                    else:
                        index += 1
                except WindowsError:
                    break
            winreg.CloseKey(key)
            return True
        except Exception:
            return False