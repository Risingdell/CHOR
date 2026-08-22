"""Signature-based network monitoring for exam-integrity checks.

Scans live outbound connection metadata (remote host, port, status) and flags
matches against known AI-provider API endpoints, plus repeated-connection and
unusual-port patterns.

This performs active classification and alerting, unlike the gap-validation
detectors elsewhere in this package (see network_detector.py), which only
measure whether a proctoring system's own telemetry caught an observation. It
never inspects packet contents -- only connection metadata (host, port,
protocol).
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Iterable, List, Optional, Pattern

# Known AI provider endpoints to monitor.
AI_ENDPOINTS = [
    "api.groq.com",
    "api.openai.com",
    "api.anthropic.com",
    "api.deepseek.com",
    "api.mistral.ai",
    "api.cohere.ai",
    "api.perplexity.ai",
    "api.telegram.org",
]

SUSPICIOUS_PORTS = [443, 80, 8080, 8443]


@dataclass(frozen=True)
class ConnectionSignature:
    category: str
    severity: str
    description: str
    pattern: Pattern[str]


def _compile_endpoints(endpoints: Iterable[str]) -> Pattern[str]:
    return re.compile("|".join(re.escape(ep) for ep in endpoints), re.IGNORECASE)


class NetworkMonitor:
    """Classifies live outbound connections against known AI-endpoint signatures and raises alerts."""

    def __init__(self, extra_endpoints: Optional[Iterable[str]] = None,
                 realert_after_seconds: float = 300.0) -> None:
        self.logger = logging.getLogger(__name__)
        self.endpoints = list(AI_ENDPOINTS) + list(extra_endpoints or [])
        self.pattern = _compile_endpoints(self.endpoints)
        self.realert_after_seconds = realert_after_seconds
        self._last_alert_at: Dict[str, float] = {}
        self._connection_history: List[Dict[str, Any]] = []

    def scan_connections(self) -> List[Dict[str, Any]]:
        try:
            import psutil
        except ImportError:
            self.logger.warning("psutil is unavailable; install requirements.txt to enumerate connections")
            return []

        connections: List[Dict[str, Any]] = []
        try:
            for conn in psutil.net_connections(kind="inet"):
                if conn.status == "ESTABLISHED" and conn.raddr:
                    connections.append({
                        "local_addr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "",
                        "remote_addr": f"{conn.raddr.ip}:{conn.raddr.port}",
                        "remote_host": conn.raddr.ip,
                        "remote_port": conn.raddr.port,
                        "status": conn.status,
                        "pid": conn.pid,
                    })
        except psutil.AccessDenied:
            self.logger.warning("Network connection enumeration was denied")
        return connections

    def classify(self, connection: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return every signature match for a single connection dict.

        `connection` needs only `remote_host` and `remote_port`.
        """
        matches: List[Dict[str, Any]] = []
        remote_host = connection.get("remote_host", "")
        remote_port = connection.get("remote_port", 0)
        haystack = f"{remote_host}:{remote_port}"

        if self.pattern.search(haystack):
            matches.append({
                "category": "ai_api_call",
                "severity": "high",
                "reason": f"AI API call detected to {remote_host}:{remote_port}",
                "endpoint": remote_host,
                "port": remote_port,
            })

        self._connection_history.append(connection)
        self._connection_history = self._connection_history[-100:]

        same_host = [c for c in self._connection_history if c.get("remote_host") == remote_host]
        if len(same_host) > 5:
            matches.append({
                "category": "multiple_connections",
                "severity": "medium",
                "reason": f"Multiple connections ({len(same_host)}) to {remote_host}",
                "endpoint": remote_host,
                "count": len(same_host),
            })

        if remote_port in SUSPICIOUS_PORTS:
            matches.append({
                "category": "suspicious_port",
                "severity": "low",
                "reason": f"Connection to unusual port: {remote_port}",
                "endpoint": remote_host,
                "port": remote_port,
            })

        return matches

    def scan_and_generate_alerts(self) -> List[Dict[str, Any]]:
        """Scan all connections once and return newly raised alerts.

        A (remote_host, category) pair is suppressed for `realert_after_seconds`
        after it first fires, so a continuous poll doesn't spam duplicates.
        """
        now = time.monotonic()
        alerts: List[Dict[str, Any]] = []

        for connection in self.scan_connections():
            for match in self.classify(connection):
                dedup_key = f"{connection.get('remote_host', '')}:{match['category']}"
                last = self._last_alert_at.get(dedup_key)
                if last is not None and (now - last) < self.realert_after_seconds:
                    continue
                self._last_alert_at[dedup_key] = now

                alert = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "remote_host": connection.get("remote_host", ""),
                    "remote_port": connection.get("remote_port", 0),
                    "pid": connection.get("pid"),
                    **match,
                }
                alerts.append(alert)
                self.logger.warning(
                    "Suspicious connection: %s:%s - %s (%s)",
                    alert["remote_host"], alert["remote_port"],
                    alert["category"], alert["reason"],
                )

        return alerts

    def monitor(self, interval_seconds: float = 5.0,
                on_alert: Optional[Callable[[Dict[str, Any]], None]] = None,
                iterations: Optional[int] = None) -> None:
        """Poll continuously, calling `on_alert` for each newly raised alert.

        Runs until interrupted (Ctrl+C) or `iterations` scans have completed.
        """
        count = 0
        while iterations is None or count < iterations:
            for alert in self.scan_and_generate_alerts():
                if on_alert is not None:
                    on_alert(alert)
            count += 1
            if iterations is None or count < iterations:
                time.sleep(interval_seconds)
