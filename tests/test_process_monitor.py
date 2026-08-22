import unittest

from detectors.process_monitor import ProcessSignatureMonitor


class ProcessSignatureMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = ProcessSignatureMonitor()

    def test_flags_known_ocr_tool_by_name(self):
        matches = self.monitor.classify({"pid": 1, "name": "tesseract.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "ocr_tool" for match in matches))

    def test_flags_known_screen_capture_tool(self):
        matches = self.monitor.classify({"pid": 2, "name": "obs64.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "screen_capture" for match in matches))

    def test_flags_known_clipboard_monitor(self):
        matches = self.monitor.classify({"pid": 3, "name": "ditto.exe", "exe": "", "cmdline": ""})
        self.assertTrue(any(match["category"] == "clipboard_monitor" for match in matches))

    def test_flags_python_launched_from_temp_directory(self):
        matches = self.monitor.classify({
            "pid": 4, "name": "python.exe", "exe": r"C:\Python312\python.exe",
            "cmdline": r"python.exe C:\Users\test\AppData\Local\Temp\payload.py",
        })
        self.assertTrue(any(match["category"] == "temp_script_execution" for match in matches))

    def test_ignores_python_outside_temp_directory(self):
        matches = self.monitor.classify({
            "pid": 5, "name": "python.exe", "exe": r"C:\Python312\python.exe",
            "cmdline": r"python.exe C:\projects\bot\run_validation.py",
        })
        self.assertFalse(any(match["category"] == "temp_script_execution" for match in matches))

    def test_benign_process_produces_no_matches(self):
        matches = self.monitor.classify({"pid": 6, "name": "explorer.exe", "exe": "", "cmdline": ""})
        self.assertEqual(matches, [])

    def test_scan_and_generate_alerts_deduplicates_within_ttl(self):
        self.monitor.scan_processes = lambda: [
            {"pid": 7, "name": "tesseract.exe", "exe": "", "cmdline": "", "create_time": 0}
        ]
        first = self.monitor.scan_and_generate_alerts()
        second = self.monitor.scan_and_generate_alerts()
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])


if __name__ == "__main__":
    unittest.main()
