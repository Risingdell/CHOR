"""Filesystem artifact validation scoped to explicitly configured paths."""

import logging
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ._support import DetectionChecker, detection_summary


class FilesystemArtifactValidator:
    """Checks whether test artifacts inside approved directories are detected."""

    def __init__(self, allowed_directories: Iterable[str], detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.allowed_directories = [Path(directory).resolve() for directory in allowed_directories]
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        results = detection_summary(self.scan_for_artifacts(), self.detection_checker)
        self.logger.info("Filesystem validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_artifacts(self) -> List[Dict[str, Any]]:
        artifacts: List[Dict[str, Any]] = []
        for directory in self.allowed_directories:
            if not directory.is_dir():
                self.logger.warning("Approved artifact directory is unavailable: %s", directory)
                continue
            for path in directory.rglob("*"):
                if path.is_file():
                    artifacts.append({"path": str(path), "suffix": path.suffix.lower(), "size": path.stat().st_size})
        return artifacts
