"""Orchestrates authorized proctoring detection-capability validations."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Mapping, Optional

from detectors.clipboard_detector import ClipboardAccessValidator
from detectors.config_detector import ConfigResearch
from detectors.filesystem_detector import FilesystemArtifactValidator
from detectors.input_detector import InputPatternValidator
from detectors.network_detector import NetworkPatternValidator
from detectors.process_detector import ProcessVisibilityValidator
from detectors.screen_detector import ScreenContentProtectionValidator
from detectors.window_detector import WindowUIElementValidator
from detectors._support import TelemetryCorrelationChecker

DetectionChecker = Callable[[Dict[str, Any]], bool]


class ValidationFramework:
    """Runs all validators and produces normalized category results.

    `detection_checkers` should query your approved proctoring telemetry. Each
    checker accepts one observation dictionary and returns whether it was detected.
    """

    def __init__(self, detection_checkers: Optional[Mapping[str, DetectionChecker]] = None,
                 screen_markers: Optional[Iterable[Dict[str, Any]]] = None,
                 clipboard_events: Optional[Iterable[Dict[str, Any]]] = None,
                 input_events: Optional[Iterable[Dict[str, Any]]] = None,
                 artifact_directories: Optional[Iterable[str | Path]] = None,
                 config_directories: Optional[Iterable[str | Path]] = None,
                 telemetry_events: Optional[Mapping[str, Iterable[Mapping[str, Any]]]] = None,
                 target_rates: Optional[Mapping[str, float]] = None) -> None:
        self.logger = logging.getLogger(__name__)
        checkers = dict(detection_checkers or {})
        for category, events in (telemetry_events or {}).items():
            if checkers.get(category) is None:
                checkers[category] = TelemetryCorrelationChecker(events)
        self.target_rates = dict(target_rates or {})
        paths = list(artifact_directories or [Path.cwd() / "validation_test_artifacts"])
        config_paths = list(config_directories or [Path.cwd()])
        self.validators = {
            "process_visibility": ProcessVisibilityValidator(checkers.get("process_visibility")),
            "network_patterns": NetworkPatternValidator(checkers.get("network_patterns")),
            "screen_protection": ScreenContentProtectionValidator(screen_markers, checkers.get("screen_protection")),
            "filesystem_artifacts": FilesystemArtifactValidator(paths, checkers.get("filesystem_artifacts")),
            "configuration_files": ConfigResearch(config_paths, detection_checker=checkers.get("configuration_files")),
            "clipboard_access": ClipboardAccessValidator(clipboard_events, checkers.get("clipboard_access")),
            "input_patterns": InputPatternValidator(input_events, checkers.get("input_patterns")),
            "ui_elements": WindowUIElementValidator(checkers.get("ui_elements")),
        }

    def run_all(self) -> Dict[str, Any]:
        categories: Dict[str, Dict[str, Any]] = {}
        for name, validator in self.validators.items():
            try:
                categories[name] = validator.validate_detection_gaps()
            except Exception:  # Keep the complete audit report useful if one collector fails.
                self.logger.exception("Validation failed for %s", name)
                categories[name] = {"total_observed": 0, "detected": 0, "undetected": 0,
                                    "detection_rate": 0.0, "details": [], "error": "validator failed"}
        average = sum(float(item["detection_rate"]) for item in categories.values()) / len(categories)
        target_status = {name: {"target_rate": self.target_rates.get(name, 85.0),
                                "met": float(result["detection_rate"]) >= self.target_rates.get(name, 85.0)}
                         for name, result in categories.items()}
        return {"generated_at": datetime.now(timezone.utc).isoformat(), "categories": categories,
                "overall_average_detection_rate": round(average, 2), "target_status": target_status}
