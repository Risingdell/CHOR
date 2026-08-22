"""Process visibility validation for authorized test systems."""

import logging
from typing import Any, Dict, List, Optional

from ._support import DetectionChecker, detection_summary


class ProcessVisibilityValidator:
    """Checks whether visible process metadata is present in detector telemetry."""

    def __init__(self, detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_processes(), self.detection_checker)
        self.logger.info("Process validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_processes(self) -> List[Dict[str, Any]]:
        try:
            import psutil
        except ImportError:
            self.logger.warning("psutil is unavailable; install requirements.txt to enumerate processes")
            return []
        processes: List[Dict[str, Any]] = []
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                processes.append({"pid": proc.info["pid"], "name": proc.info["name"] or "unknown"})
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return processes
