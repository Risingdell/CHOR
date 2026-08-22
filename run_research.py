"""Unified, metadata-only research runner for the eight detector modules.

Usage:
    python run_research.py
    python run_research.py --category process --json
    python run_research.py --watch --interval 10

Active monitors classify process, connection, screen/window, and clipboard-tool
metadata. Validator modules use the project's approved synthetic events and
directories. No clipboard contents, pixels, OCR text, or configuration-file
contents are read by this runner.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

from detectors import (
    ClipboardMonitor,
    ConfigResearch,
    FilesystemArtifactValidator,
    InputPatternValidator,
    NetworkMonitor,
    ProcessSignatureMonitor,
    ScreenCaptureDetector,
    WindowUIElementValidator,
)


CategoryFactory = Callable[[], Any]


def _category_factories() -> Dict[str, CategoryFactory]:
    """Build fresh validators while keeping monitor instances stable per runner."""
    return {
        "process": ProcessSignatureMonitor,
        "network": NetworkMonitor,
        "screen": ScreenCaptureDetector,
        "clipboard": ClipboardMonitor,
        "config": lambda: ConfigResearch([Path.cwd()]),
        "input": lambda: InputPatternValidator([
            {"case_id": "research-input-baseline", "event_count": 12, "interval_ms": 180}
        ]),
        "filesystem": lambda: FilesystemArtifactValidator([
            Path.cwd() / "validation_test_artifacts"
        ]),
        "window": WindowUIElementValidator,
    }


CATEGORIES = {
    "process": "Process detection research",
    "network": "Network detection research",
    "screen": "Screen capture research",
    "clipboard": "Clipboard tool research",
    "config": "Configuration file research",
    "input": "Input pattern research",
    "filesystem": "Filesystem research",
    "window": "UI element research",
}


class UnifiedResearchFramework:
    """Run selected research modules and aggregate normalized results."""

    def __init__(self, categories: Optional[Iterable[str]] = None) -> None:
        requested = list(categories) if categories is not None else list(CATEGORIES)
        unknown = [category for category in requested if category not in CATEGORIES]
        if unknown:
            raise ValueError(f"Unknown research category: {', '.join(unknown)}")
        self.categories = requested
        self.results: Dict[str, Dict[str, Any]] = {}
        self.last_run_at: Optional[datetime] = None
        self.detectors: Dict[str, Any] = {}
        self.logger = logging.getLogger(__name__)

    def run_all(self) -> Dict[str, Dict[str, Any]]:
        """Run each selected category once and return its normalized result."""
        self.last_run_at = datetime.now(timezone.utc)
        self.results = {}
        factories = _category_factories()
        for category in self.categories:
            try:
                detector = self.detectors.setdefault(category, factories[category]())
                self.results[category] = self._run_category(detector)
            except Exception as error:  # Keep other categories useful if one collector fails.
                self.logger.exception("Research failed for %s", category)
                self.results[category] = {"error": str(error), "detection_rate": 0.0}
        return self.results

    @staticmethod
    def _run_category(detector: Any) -> Dict[str, Any]:
        if hasattr(detector, "validate_detection_gaps"):
            return detector.validate_detection_gaps()
        if hasattr(detector, "scan_and_generate_alerts"):
            alerts = detector.scan_and_generate_alerts()
            return {
                "total_observed": len(alerts),
                "detected": len(alerts),
                "undetected": 0,
                "detection_rate": 100.0 if alerts else 0.0,
                "alerts": alerts,
            }
        raise TypeError(f"No supported research method for {type(detector).__name__}")

    def generate_summary(self) -> Dict[str, Any]:
        """Return compact status data suitable for JSON or watch-mode output."""
        completed = [
            result for result in self.results.values()
            if "detection_rate" in result and "error" not in result
        ]
        return {
            "timestamp": (self.last_run_at or datetime.now(timezone.utc)).isoformat(),
            "categories_processed": len(self.results),
            "overall_detection_rate": round(
                sum(float(result["detection_rate"]) for result in completed) / len(completed), 2
            ) if completed else 0.0,
            "categories": {
                category: self._summary_for(result)
                for category, result in self.results.items()
            },
        }

    @staticmethod
    def _summary_for(result: Dict[str, Any]) -> Dict[str, Any]:
        if "error" in result:
            return {"status": "error", "detection_rate": 0.0, "error": result["error"]}
        return {
            "status": "completed",
            "detection_rate": float(result.get("detection_rate", 0.0)),
            "total_observed": int(result.get("total_observed", 0)),
            "detected": int(result.get("detected", 0)),
        }

    def generate_report(self) -> str:
        summary = self.generate_summary()
        lines = [
            "=" * 60,
            "SECURITY RESEARCH FRAMEWORK - REPORT",
            "=" * 60,
            f"Generated: {summary['timestamp']}",
            f"Categories Processed: {summary['categories_processed']}",
            f"Overall Detection Rate: {summary['overall_detection_rate']:.1f}%",
            "",
            "CATEGORY RESULTS",
            "=" * 60,
        ]
        for category, data in summary["categories"].items():
            lines.append(f"[{category.upper()}]")
            if data["status"] == "completed":
                lines.append(
                    f"  Detection Rate: {data['detection_rate']:.1f}% "
                    f"({data['detected']}/{data['total_observed']})"
                )
            else:
                lines.append(f"  ERROR: {data['error']}")
            lines.append("")
        lines.extend(["=" * 60, "RESEARCH COMPLETE", "=" * 60])
        return "\n".join(lines)

    def save_report(self, output_directory: str | Path = "reports",
                    filename: Optional[str] = None) -> Path:
        output_path = Path(output_directory)
        output_path.mkdir(parents=True, exist_ok=True)
        filename = filename or f"research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        report_path = output_path / filename
        report_path.write_text(self.generate_report() + "\n", encoding="utf-8")
        return report_path


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run authorized, metadata-only security research modules.")
    parser.add_argument("--category", "-c", choices=list(CATEGORIES), help="Run one research category.")
    parser.add_argument("--list", "-l", action="store_true", help="List available research categories.")
    parser.add_argument("--watch", "-w", action="store_true", help="Repeat scans until Ctrl+C.")
    parser.add_argument("--interval", "-i", type=float, default=10.0, help="Seconds between watch scans.")
    parser.add_argument("--json", "-j", action="store_true", help="Print compact results as JSON.")
    parser.add_argument("--save", "-s", action="store_true", help="Save each report under reports/.")
    args = parser.parse_args(argv)
    if args.interval <= 0:
        parser.error("--interval must be greater than zero")

    if args.list:
        print("Available Research Categories:")
        for name, description in CATEGORIES.items():
            print(f"  {name:12} - {description}")
        return 0

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    framework = UnifiedResearchFramework([args.category] if args.category else None)
    try:
        while True:
            framework.run_all()
            if args.json:
                print(json.dumps(framework.generate_summary(), indent=2))
            else:
                print(framework.generate_report())
            if args.save:
                print(f"Report saved to: {framework.save_report()}")
            if not args.watch:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Research stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
