import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from run_research import CATEGORIES, UnifiedResearchFramework, main


class UnifiedResearchFrameworkTests(unittest.TestCase):
    def test_all_eight_categories_are_available(self):
        self.assertEqual(len(CATEGORIES), 8)

    def test_category_selection_runs_only_requested_module(self):
        framework = UnifiedResearchFramework(["input"])
        results = framework.run_all()
        self.assertEqual(list(results), ["input"])
        self.assertIn("detection_rate", results["input"])

    def test_summary_is_json_serializable_and_compact(self):
        framework = UnifiedResearchFramework(["input"])
        framework.run_all()
        summary = framework.generate_summary()
        json.dumps(summary)
        self.assertEqual(summary["categories_processed"], 1)
        self.assertNotIn("details", summary["categories"]["input"])

    def test_report_can_be_saved_to_requested_directory(self):
        framework = UnifiedResearchFramework(["input"])
        framework.run_all()
        with tempfile.TemporaryDirectory() as directory:
            report_path = framework.save_report(directory, "research.md")
            self.assertEqual(report_path, Path(directory, "research.md"))
            self.assertIn("SECURITY RESEARCH FRAMEWORK", report_path.read_text(encoding="utf-8"))

    def test_list_command_does_not_run_detectors(self):
        with patch("run_research._category_factories", side_effect=AssertionError):
            self.assertEqual(main(["--list"]), 0)


if __name__ == "__main__":
    unittest.main()