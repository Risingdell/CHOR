"""Markdown report rendering for detection validation results."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Mapping

CATEGORY_NAMES = {
    "process_visibility": "Process Visibility",
    "network_patterns": "Network Patterns",
    "screen_protection": "Screen Protection",
    "filesystem_artifacts": "Filesystem Artifacts",
    "configuration_files": "Configuration Files",
    "clipboard_access": "Clipboard Access",
    "input_patterns": "Input Patterns",
    "ui_elements": "UI Elements",
}

COMPARISON_ORDER = ("input_patterns", "network_patterns", "clipboard_access", "filesystem_artifacts",
                    "configuration_files", "process_visibility", "screen_protection", "ui_elements")

RECOMMENDATIONS = {
    "process_visibility": "Confirm process telemetry is ingested and correlate PID plus image name with the session.",
    "network_patterns": "Confirm connection telemetry includes remote endpoint, port, PID, and collection status.",
    "screen_protection": "Exercise approved screen markers and verify alerts contain the marker test-case ID.",
    "filesystem_artifacts": "Restrict artifact scans to test paths and verify creation, modification, and deletion events reach telemetry.",
    "configuration_files": "Restrict configuration research to approved paths and record metadata without collecting file contents or secrets.",
    "clipboard_access": "Use consented synthetic clipboard events and verify action metadata is recorded without retaining content.",
    "input_patterns": "Use synthetic aggregate timing events and tune rules against documented test cases.",
    "ui_elements": "Verify visible-window telemetry includes window identity and title metadata required by policy.",
}


def priority_for(rate: float) -> str:
    if rate < 50:
        return "Critical"
    if rate < 75:
        return "High"
    return "Medium"


def render_summary_table(category_results: Mapping[str, Mapping[str, Any]], overall_rate: float) -> str:
    width = 27
    lines = [
        "┌─────────────────────────────┬────────────────────┐",
        "│ Category                    │ Detection Rate     │",
        "├─────────────────────────────┼────────────────────┤",
    ]
    for key, name in CATEGORY_NAMES.items():
        rate = float(category_results[key]["detection_rate"])
        lines.append(f"│ {name:<{width}} │ {rate:>15.1f}% │")
    lines.extend([
        "├─────────────────────────────┼────────────────────┤",
        f"│ {'OVERALL AVERAGE':<{width}} │ {overall_rate:>15.1f}% │",
        "└─────────────────────────────┴────────────────────┘",
    ])
    return "\n".join(lines)


def render_improvement_table(before_rates: Mapping[str, float], category_results: Mapping[str, Mapping[str, Any]]) -> str:
    """Render baseline versus measured detection rates; values are never projected."""
    after_average = sum(float(value["detection_rate"]) for value in category_results.values()) / len(category_results)
    before_average = sum(float(before_rates[key]) for key in COMPARISON_ORDER) / len(COMPARISON_ORDER)
    lines = [
        "┌────────────────────────────┬────────┬────────┬───────────────┐",
        "│ Category                   │ Before │ After  │ Improvement   │",
        "├────────────────────────────┼────────┼────────┼───────────────┤",
    ]
    for key in COMPARISON_ORDER:
        before, after = float(before_rates[key]), float(category_results[key]["detection_rate"])
        change = after - before
        marker = "▲" if change >= 0 else "▼"
        lines.append(f"│ {CATEGORY_NAMES[key]:<26} │ {before:>5.1f}% │ {after:>5.1f}% │ {change:+10.1f}% {marker} │")
    change = after_average - before_average
    marker = "▲" if change >= 0 else "▼"
    lines.extend([
        "├────────────────────────────┼────────┼────────┼───────────────┤",
        f"│ {'OVERALL AVERAGE':<26} │ {before_average:>5.1f}% │ {after_average:>5.1f}% │ {change:+10.1f}% {marker} │",
        "└────────────────────────────┴────────┴────────┴───────────────┘",
    ])
    return "\n".join(lines)


def generate_markdown_report(run_results: Mapping[str, Any]) -> str:
    """Render a self-contained report from ValidationFramework.run_all() output."""
    categories = run_results["categories"]
    overall = float(run_results["overall_average_detection_rate"])
    created_at = run_results.get("generated_at", datetime.now(timezone.utc).isoformat())
    summary = render_summary_table(categories, overall)
    gaps = [(key, result) for key, result in categories.items() if float(result["detection_rate"]) < 90]
    gap_lines = ["No categories are below the 90% review threshold."] if not gaps else [
        f"- **{CATEGORY_NAMES[key]}** — {result['detection_rate']:.1f}% ({priority_for(float(result['detection_rate']))})"
        for key, result in sorted(gaps, key=lambda item: float(item[1]["detection_rate"]))
    ]
    priority_lines = [
        f"| {priority_for(float(result['detection_rate']))} | {CATEGORY_NAMES[key]} | {result['detection_rate']:.1f}% |"
        for key, result in sorted(categories.items(), key=lambda item: float(item[1]["detection_rate"]))
    ]
    recommendation_lines = [
        f"- **{CATEGORY_NAMES[key]} ({result['detection_rate']:.1f}%)**: {RECOMMENDATIONS[key]}"
        for key, result in sorted(gaps, key=lambda item: float(item[1]["detection_rate"]))
    ] or ["- Continue regression testing against the approved test suite."]
    improvement_section = ""
    if "baseline_rates" in run_results:
        improvement_section = f"""\n## Improvement verification

```text
{render_improvement_table(run_results['baseline_rates'], categories)}
```

The **After** column is measured from the supplied audit telemetry. It is not a target projection.
"""
    return f"""# Proctoring Detection Validation Report

Generated: {created_at}

## Summary

```text
{summary}
```

## Gap analysis

{chr(10).join(gap_lines)}

## Priority ranking

| Priority | Category | Detection rate |
| --- | --- | ---: |
{chr(10).join(priority_lines)}

Priority thresholds: Critical below 50%; High 50–74.9%; Medium 75% or above. Categories below 90% are listed as improvement gaps.

## Actionable recommendations

{chr(10).join(recommendation_lines)}
{improvement_section}
"""


def save_markdown_report(run_results: Mapping[str, Any], output_directory: str | Path = ".") -> Path:
    output_path = Path(output_directory)
    output_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = output_path / f"validation_report_{timestamp}.md"
    report_path.write_text(generate_markdown_report(run_results), encoding="utf-8")
    return report_path
