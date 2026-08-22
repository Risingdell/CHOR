"""Input-pattern validation using synthetic test telemetry."""

import logging
from typing import Any, Dict, Iterable, List, Optional

from ._support import DetectionChecker, detection_summary


class InputPatternValidator:
    """Evaluates supplied aggregate input events; no keyboard hook is installed."""

    def __init__(self, test_events: Optional[Iterable[Dict[str, Any]]] = None,
                 detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.test_events = list(test_events or [])
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_input_patterns(), self.detection_checker)
        self.logger.info("Input validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_input_patterns(self) -> List[Dict[str, Any]]:
        """Events should contain aggregates, e.g. interval_ms and event_count."""
        return [dict(event) for event in self.test_events]
