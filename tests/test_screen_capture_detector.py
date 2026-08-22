import unittest

from detectors.screen_capture_detector import ScreenCaptureDetector


class ScreenCaptureDetectorTests(unittest.TestCase):
    def setUp(self):
        self.detector = ScreenCaptureDetector()

    def test_detects_obs(self):
        matches = self.detector.classify_process({
            "pid": 1, "name": "obs64.exe",
            "exe": r"C:\Program Files\OBS\obs64.exe", "cmdline": "obs64.exe",
        })
        self.assertTrue(any(m["category"] == "screen_capture_software" for m in matches))

    def test_detects_tesseract(self):
        matches = self.detector.classify_process({
            "pid": 2, "name": "tesseract.exe",
            "exe": r"C:\Program Files\Tesseract\tesseract.exe", "cmdline": "tesseract.exe",
        })
        self.assertTrue(any(m["category"] == "ocr_software" for m in matches))

    def test_detects_bandicam(self):
        matches = self.detector.classify_process({
            "pid": 3, "name": "bandicam.exe",
            "exe": r"C:\Program Files\Bandicam\bandicam.exe", "cmdline": "bandicam.exe",
        })
        self.assertTrue(any(m["category"] == "screen_capture_software" for m in matches))

    def test_detects_snagit(self):
        matches = self.detector.classify_process({
            "pid": 4, "name": "snagit32.exe",
            "exe": r"C:\Program Files\Snagit\snagit32.exe", "cmdline": "snagit32.exe",
        })
        self.assertTrue(any(m["category"] == "screen_capture_software" for m in matches))

    def test_detects_capture_library_in_cmdline(self):
        matches = self.detector.classify_process({
            "pid": 5, "name": "python.exe", "exe": r"C:\Python312\python.exe",
            "cmdline": r"python.exe -c import mss",
        })
        self.assertTrue(any(m["category"] == "capture_library" for m in matches))

    def test_ignores_pil_as_substring_of_compile(self):
        """'PIL' must not match inside unrelated words like 'compile'."""
        matches = self.detector.classify_process({
            "pid": 6, "name": "compile.exe", "exe": r"C:\tools\compile.exe", "cmdline": "compile.exe --fast",
        })
        self.assertFalse(any(m["category"] == "capture_library" for m in matches))

    def test_detects_suspicious_window(self):
        matches = self.detector.classify_window({"hwnd": 12345, "title": "OBS - Screen Recorder"})
        self.assertTrue(any(m["category"] == "suspicious_window" for m in matches))

    def test_ignores_benign_processes(self):
        matches = self.detector.classify_process({
            "pid": 7, "name": "chrome.exe",
            "exe": r"C:\Program Files\Google\Chrome\chrome.exe", "cmdline": "chrome.exe",
        })
        self.assertEqual(matches, [])

    def test_scan_and_generate_alerts_deduplicates_within_ttl(self):
        self.detector.scan_processes = lambda: [
            {"pid": 8, "name": "obs64.exe", "exe": "obs64.exe", "cmdline": "obs64.exe"}
        ]
        self.detector.scan_windows = lambda: []
        first = self.detector.scan_and_generate_alerts()
        second = self.detector.scan_and_generate_alerts()
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])


if __name__ == "__main__":
    unittest.main()
