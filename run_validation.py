"""Run all validation modules and save a Markdown report."""

import argparse
import json
import logging
import sys
from pathlib import Path

from reports.validation_report import render_improvement_table, render_summary_table, save_markdown_report
from validation_framework import ValidationFramework


def demo_checker(observation: dict) -> bool:
    """Deterministic demonstration only; replace with telemetry integration."""
    identifier = str(observation.get("case_id", observation.get("name", observation.get("title", ""))))
    return bool(identifier) and sum(map(ord, identifier)) % 4 != 0


def main() -> int:
    # The report is always UTF-8; make the requested Unicode summary work in
    # legacy Windows PowerShell consoles as well.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Run authorized proctoring detection validation.")
    parser.add_argument("--report-dir", default="reports", help="Directory for generated Markdown reports.")
    parser.add_argument("--demo", action="store_true", help="Use deterministic sample detection results, not production telemetry.")
    parser.add_argument("--improved", action="store_true", help="Compare measured results with the approved baseline rates.")
    parser.add_argument("--telemetry-file", help="JSON object mapping category names to approved audit-event metadata.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    telemetry_events = {}
    if args.telemetry_file:
        with Path(args.telemetry_file).open(encoding="utf-8") as source:
            telemetry_events = json.load(source)
        if not isinstance(telemetry_events, dict):
            parser.error("--telemetry-file must contain a JSON object keyed by category")
    checker = demo_checker if args.demo else None
    checkers = {name: checker for name in (
        "process_visibility", "network_patterns", "screen_protection", "filesystem_artifacts",
        "configuration_files", "clipboard_access", "input_patterns", "ui_elements")}
    framework = ValidationFramework(
        detection_checkers=checkers,
        screen_markers=[{"case_id": "approved-screen-marker", "kind": "watermark"}],
        clipboard_events=[{"case_id": "approved-copy-event", "action": "copy"}],
        input_events=[{"case_id": "approved-input-pattern", "event_count": 12, "interval_ms": 180}],
        artifact_directories=[Path.cwd() / "validation_test_artifacts"],
        telemetry_events=telemetry_events,
    )
    results = framework.run_all()
    if args.improved:
        results["baseline_rates"] = {
            "input_patterns": 55.0, "network_patterns": 60.0, "clipboard_access": 65.0,
            "filesystem_artifacts": 70.0, "process_visibility": 75.0,
            "screen_protection": 85.0, "configuration_files": 85.0, "ui_elements": 80.0,
        }
    report_path = save_markdown_report(results, args.report_dir)
    print(render_summary_table(results["categories"], results["overall_average_detection_rate"]))
    if args.improved:
        print("\nMeasured improvement comparison:")
        print(render_improvement_table(results["baseline_rates"], results["categories"]))
    print(f"\nReport saved to: {report_path}")
    if not args.demo and not telemetry_events:
        print("Note: no telemetry checker was configured; rates reflect reported detections only (currently zero).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
