import unittest

from detectors.clipboard_monitor import ClipboardMonitor


class ClipboardMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = ClipboardMonitor()

    def test_detects_ditto(self):
        matches = self.monitor.classify_process({
            "pid": 1, "name": "ditto.exe",
            "exe": r"C:\Program Files\Ditto\ditto.exe", "cmdline": "ditto.exe",
        })
        self.assertTrue(any(m["category"] == "clipboard_monitor_tool" for m in matches))

    def test_detects_clipboardfusion(self):
        matches = self.monitor.classify_process({
            "pid": 2, "name": "clipboardfusion.exe",
            "exe": r"C:\Program Files\ClipboardFusion\clipboardfusion.exe", "cmdline": "clipboardfusion.exe",
        })
        self.assertTrue(any(m["category"] == "clipboard_monitor_tool" for m in matches))

    def test_detects_clipx(self):
        matches = self.monitor.classify_process({
            "pid": 3, "name": "clipx.exe",
            "exe": r"C:\Program Files\ClipX\clipx.exe", "cmdline": "clipx.exe",
        })
        self.assertTrue(any(m["category"] == "clipboard_monitor_tool" for m in matches))

    def test_detects_clipmate(self):
        matches = self.monitor.classify_process({
            "pid": 4, "name": "clipmate.exe",
            "exe": r"C:\Program Files\ClipMate\clipmate.exe", "cmdline": "clipmate.exe",
        })
        self.assertTrue(any(m["category"] == "clipboard_monitor_tool" for m in matches))

    def test_detects_copyq(self):
        matches = self.monitor.classify_process({
            "pid": 5, "name": "copyq.exe",
            "exe": r"C:\Program Files\CopyQ\copyq.exe", "cmdline": "copyq.exe",
        })
        self.assertTrue(any(m["category"] == "clipboard_monitor_tool" for m in matches))

    def test_ignores_benign_processes(self):
        matches = self.monitor.classify_process({
            "pid": 6, "name": "notepad.exe",
            "exe": r"C:\Windows\System32\notepad.exe", "cmdline": "notepad.exe",
        })
        self.assertEqual(matches, [])

    def test_scan_and_generate_alerts_deduplicates_within_ttl(self):
        self.monitor.scan_processes = lambda: [
            {"pid": 7, "name": "ditto.exe", "exe": "ditto.exe", "cmdline": "ditto.exe"}
        ]
        first = self.monitor.scan_and_generate_alerts()
        second = self.monitor.scan_and_generate_alerts()
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])


if __name__ == "__main__":
    unittest.main()
