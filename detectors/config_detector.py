"""Configuration-file research scoped to explicitly approved directories.

The scanner records file metadata only. It never opens or parses configuration
contents, so API keys and other secrets are not collected.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ._support import DetectionChecker, detection_summary


DEFAULT_CONFIG_NAMES = {".env", ".env.local", ".env.production", ".env.development"}
DEFAULT_CONFIG_SUFFIXES = {".ini", ".cfg", ".conf", ".json", ".toml", ".yaml", ".yml"}


class ConfigResearch:
    """Find likely configuration files under directories explicitly approved by the caller."""

    def __init__(self, approved_directories: Iterable[str | Path],
                 extra_names: Optional[Iterable[str]] = None,
                 extra_suffixes: Optional[Iterable[str]] = None,
                 detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.approved_directories = [Path(directory).resolve() for directory in approved_directories]
        self.detection_checker = detection_checker
        self.config_names = DEFAULT_CONFIG_NAMES | {name.lower() for name in (extra_names or [])}
        self.config_suffixes = DEFAULT_CONFIG_SUFFIXES | {
            suffix.lower() if suffix.startswith(".") else f".{suffix.lower()}"
            for suffix in (extra_suffixes or [])
        }

    def scan_config_storage(self) -> List[Dict[str, Any]]:
        """Return metadata for likely configuration files in approved directories."""
        observations: List[Dict[str, Any]] = []
        for directory in self.approved_directories:
            if not directory.is_dir():
                self.logger.warning("Approved configuration directory is unavailable: %s", directory)
                continue
            for path in directory.rglob("*"):
                if not path.is_file() or not self._is_config_file(path):
                    continue
                try:
                    stat = path.stat()
                except OSError:
                    continue
                observations.append({
                    "path": str(path),
                    "name": path.name,
                    "suffix": path.suffix.lower(),
                    "size": stat.st_size,
                })
        return observations

    def validate_detection_gaps(self) -> Dict[str, Any]:
        """Summarize whether approved telemetry reported each config observation."""
        results = detection_summary(self.scan_config_storage(), self.detection_checker)
        self.logger.info(
            "Configuration validation: %s/%s detected",
            results["detected"], results["total_observed"],
        )
        return results

    def _is_config_file(self, path: Path) -> bool:
        name = path.name.lower()
        return name in self.config_names or path.suffix.lower() in self.config_suffixes
