import unittest

from detectors.network_monitor import NetworkMonitor


class NetworkMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = NetworkMonitor()

    def test_detects_groq_api_call(self):
        matches = self.monitor.classify({"remote_host": "api.groq.com", "remote_port": 443})
        self.assertTrue(any(match["category"] == "ai_api_call" for match in matches))

    def test_detects_openai_api_call(self):
        matches = self.monitor.classify({"remote_host": "api.openai.com", "remote_port": 443})
        self.assertTrue(any(match["category"] == "ai_api_call" for match in matches))

    def test_detects_anthropic_api_call(self):
        matches = self.monitor.classify({"remote_host": "api.anthropic.com", "remote_port": 443})
        self.assertTrue(any(match["category"] == "ai_api_call" for match in matches))

    def test_detects_multiple_connections_to_same_host(self):
        self.monitor._connection_history = [
            {"remote_host": "api.groq.com", "remote_port": 443} for _ in range(6)
        ]
        matches = self.monitor.classify({"remote_host": "api.groq.com", "remote_port": 443})
        self.assertTrue(any(match["category"] == "multiple_connections" for match in matches))

    def test_flags_suspicious_port(self):
        matches = self.monitor.classify({"remote_host": "some-host.com", "remote_port": 8080})
        self.assertTrue(any(match["category"] == "suspicious_port" for match in matches))

    def test_ignores_benign_connection(self):
        matches = self.monitor.classify({"remote_host": "www.google.com", "remote_port": 9000})
        self.assertEqual(matches, [])

    def test_scan_and_generate_alerts_deduplicates_within_ttl(self):
        self.monitor.scan_connections = lambda: [
            {"remote_host": "api.groq.com", "remote_port": 9999, "pid": 1234}
        ]
        first = self.monitor.scan_and_generate_alerts()
        second = self.monitor.scan_and_generate_alerts()
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])


if __name__ == "__main__":
    unittest.main()
