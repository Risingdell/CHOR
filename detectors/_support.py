"""Shared, non-invasive helpers for validators."""

from __future__ import annotations

from typing import Any, Callable, Dict, Iterable, Mapping, Optional

DetectionChecker = Callable[[Dict[str, Any]], bool]


class TelemetryCorrelationChecker:
    """Match an observation to approved proctoring audit metadata.

    This correlates identifiers and technical metadata only. It deliberately
    excludes clipboard contents, keystrokes, pixels, and OCR text.
    """

    _MATCH_KEYS = ("case_id", "pid", "name", "remote_host", "remote_port", "path", "handle", "title")

    def __init__(self, reported_events: Iterable[Mapping[str, Any]]) -> None:
        self.reported_events = [dict(event) for event in reported_events]

    def __call__(self, observation: Dict[str, Any]) -> bool:
        for event in self.reported_events:
            matching_keys = [key for key in self._MATCH_KEYS if key in observation and key in event]
            if matching_keys and all(observation[key] == event[key] for key in matching_keys):
                return True
        return False


def detection_summary(items: Iterable[Dict[str, Any]], checker: Optional[DetectionChecker]) -> Dict[str, Any]:
    """Evaluate observations and return a report-friendly, deterministic summary.

    A missing checker means the proctoring integration has not reported any of the
    observations yet; it is intentionally not a random simulation.
    """
    observations = list(items)
    details = []
    for item in observations:
        detected = bool(checker(item)) if checker else False
        details.append({"observation": item, "detected": detected})
    detected_count = sum(entry["detected"] for entry in details)
    total = len(details)
    return {
        "total_observed": total,
        "detected": detected_count,
        "undetected": total - detected_count,
        "detection_rate": round((detected_count / total) * 100, 2) if total else 0.0,
        "details": details,
    }
