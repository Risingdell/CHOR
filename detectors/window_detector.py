"""Visible-window validation for authorized Windows test workstations."""

import ctypes
import logging
import os
from typing import Any, Dict, List, Optional

from ._support import DetectionChecker, detection_summary


class WindowUIElementValidator:
    """Validates detection of visible top-level windows, not their contents."""

    def __init__(self, detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_windows(), self.detection_checker)
        self.logger.info("Window validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_windows(self) -> List[Dict[str, Any]]:
        if os.name != "nt":
            self.logger.info("Window enumeration is only available on Windows")
            return []
        windows: List[Dict[str, Any]] = []
        user32 = ctypes.windll.user32
        callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def collect(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, len(buffer))
                windows.append({"handle": int(hwnd), "title": buffer.value})
            return True

        user32.EnumWindows(callback_type(collect), 0)
        return windows
