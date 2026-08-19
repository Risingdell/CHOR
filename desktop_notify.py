"""Native Windows toast notifications for capture results.

Fires a real Windows notification-center toast in addition to the local
response window, so an answer is visible even if the window is behind
other apps. Best-effort: a notification failure never breaks a capture.
"""

from __future__ import annotations

MAX_TOAST_LENGTH = 200


def notify_desktop(title: str, body: str) -> None:
    try:
        from winotify import Notification
    except ImportError:
        return

    snippet = body if len(body) <= MAX_TOAST_LENGTH else body[:MAX_TOAST_LENGTH - 1] + "…"
    try:
        toast = Notification(
            app_id="Test Page OCR Helper",
            title=title,
            msg=snippet or "(empty)",
            duration="long",
        )
        toast.show()
    except Exception:
        pass
