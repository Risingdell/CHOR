import tempfile
import unittest
from pathlib import Path

from detectors.clipboard_detector import ClipboardAccessValidator
from detectors.config_detector import ConfigResearch
from detectors.filesystem_detector import FilesystemArtifactValidator
from detectors.input_detector import InputPatternValidator
from detectors.screen_detector import ScreenContentProtectionValidator
from detectors._support import TelemetryCorrelationChecker


class ValidatorTests(unittest.TestCase):
    def test_supplied_events_have_a_deterministic_rate(self):
        validator = InputPatternValidator([{"case_id": "a"}, {"case_id": "b"}], lambda item: item["case_id"] == "a")
        self.assertEqual(validator.validate_detection_gaps()["detection_rate"], 50.0)

    def test_clipboard_events_are_not_read_from_the_os(self):
        result = ClipboardAccessValidator([{"action": "copy", "case_id": "test"}]).validate_detection_gaps()
        self.assertEqual(result["total_observed"], 1)

    def test_screen_markers_are_metadata_only(self):
        result = ScreenContentProtectionValidator([{"case_id": "watermark"}]).validate_detection_gaps()
        self.assertEqual(result["undetected"], 1)

    def test_artifacts_are_limited_to_the_approved_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "test-artifact.txt").write_text("fixture")
            result = FilesystemArtifactValidator([directory]).validate_detection_gaps()
        self.assertEqual(result["total_observed"], 1)

    def test_config_research_reports_metadata_without_reading_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory, ".env")
            config_path.write_text("API_KEY=secret-value")
            Path(directory, "notes.txt").write_text("not configuration")
            observations = ConfigResearch([directory]).scan_config_storage()
        self.assertEqual(len(observations), 1)
        self.assertEqual(observations[0]["name"], ".env")
        self.assertNotIn("secret-value", observations[0])

    def test_telemetry_correlation_uses_metadata_not_content(self):
        checker = TelemetryCorrelationChecker([{"case_id": "approved-event", "action": "copy"}])
        result = ClipboardAccessValidator(
            [{"case_id": "approved-event", "action": "copy", "content": "not inspected"}], checker
        ).validate_detection_gaps()
        self.assertEqual(result["detection_rate"], 100.0)


if __name__ == "__main__":
    unittest.main()
