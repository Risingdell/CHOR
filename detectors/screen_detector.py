"""Screen-protection validation using explicitly supplied test markers."""

import logging
from typing import Any, Dict, Iterable, List, Optional

from ._support import DetectionChecker, detection_summary


class ScreenContentProtectionValidator:
    """Checks detection of approved screen test markers without capturing screens."""

    def __init__(self, test_markers: Optional[Iterable[Dict[str, Any]]] = None,
                 detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.test_markers = list(test_markers or [])
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_protected_content(), self.detection_checker)
        self.logger.info("Screen-marker validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_protected_content(self) -> List[Dict[str, Any]]:
        """Return configured marker metadata, never pixels or OCR text."""
        return [dict(marker) for marker in self.test_markers]
