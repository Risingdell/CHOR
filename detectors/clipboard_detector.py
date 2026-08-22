"""Clipboard-monitoring validation using supplied, non-content test events."""

import logging
from typing import Any, Dict, Iterable, List, Optional

from ._support import DetectionChecker, detection_summary


class ClipboardAccessValidator:
    """Validates handling of audit events; it never reads the system clipboard."""

    def __init__(self, test_events: Optional[Iterable[Dict[str, Any]]] = None,
                 detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.test_events = list(test_events or [])
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_clipboard_events(), self.detection_checker)
        self.logger.info("Clipboard validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_clipboard_events(self) -> List[Dict[str, Any]]:
        """Use event metadata such as action, timestamp, and test-case ID only."""
        return [dict(event) for event in self.test_events]
