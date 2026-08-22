"""Verify imports, tests, and report generation for the research framework."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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
from run_research import CATEGORIES, UnifiedResearchFramework


EXPECTED_TEST_COUNT = 41
MODULES = {
    "process": ProcessSignatureMonitor,
    "network": NetworkMonitor,
    "screen": ScreenCaptureDetector,
    "clipboard": ClipboardMonitor,
    "config": lambda: ConfigResearch([Path.cwd()]),
    "input": lambda: InputPatternValidator([]),
    "filesystem": lambda: FilesystemArtifactValidator([Path.cwd() / "validation_test_artifacts"]),
    "window": WindowUIElementValidator,
}


def count_and_run_tests() -> int:
    suite = unittest.defaultTestLoader.discover("tests", pattern="test*.py")
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    if not result.wasSuccessful():
        raise RuntimeError("The test suite failed.")
    return result.testsRun


def verify_modules() -> None:
    if set(MODULES) != set(CATEGORIES):
        raise RuntimeError("Verification module list does not match the eight research categories.")
    for name, factory in MODULES.items():
        detector = factory() if callable(factory) else factory()
        if detector is None:
            raise RuntimeError(f"Could not load {name} module.")


def verify_report() -> Path:
    framework = UnifiedResearchFramework()
    framework.run_all()
    summary = framework.generate_summary()
    json.dumps(summary)
    with tempfile.TemporaryDirectory() as directory:
        report_path = framework.save_report(directory, "verification_report.md")
        report = report_path.read_text(encoding="utf-8")
    if "SECURITY RESEARCH FRAMEWORK" not in report:
        raise RuntimeError("Generated report did not contain the expected heading.")
    return report_path


def main() -> int:
    print("Verifying eight research modules...")
    verify_modules()
    print("OK: 8/8 modules loaded")

    print("Running test suite...")
    test_count = count_and_run_tests()
    if test_count != EXPECTED_TEST_COUNT:
        raise RuntimeError(f"Expected {EXPECTED_TEST_COUNT} tests, discovered {test_count}.")
    print(f"OK: {test_count}/{EXPECTED_TEST_COUNT} tests passed")

    print("Generating a full research report...")
    verify_report()
    print("OK: report generation succeeded")
    print("Research framework verification passed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        raise SystemExit(1)
