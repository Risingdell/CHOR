"""Network observation gap-validator for authorized test environments.

Scans outbound connection metadata and checks whether a proctoring system's
own telemetry already reported it. Never inspects packet contents -- only
connection metadata (host, port, protocol).

For active classification/alerting on suspicious connections (e.g. AI-provider
API calls), see network_monitor.py.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from ._support import DetectionChecker, detection_summary


class NetworkPatternValidator:
    """
    Validates whether approved network observations reach the detector.

    This is the original validator that works with the validation framework.
    It scans for network patterns and checks if they're detected.
    """

    def __init__(self, detection_checker: Optional[DetectionChecker] = None) -> None:
        self.logger = logging.getLogger(__name__)
        self.detection_checker = detection_checker

    def validate_detection_gaps(self) -> Dict[str, Any]:
        """Scan connections and report detection gaps"""
        results = detection_summary(self.scan_for_network_patterns(), self.detection_checker)
        self.logger.info("Network validation: %s/%s detected", results["detected"], results["total_observed"])
        return results

    def scan_for_network_patterns(self) -> List[Dict[str, Any]]:
        """Scan for network patterns using psutil"""
        observations: List[Dict[str, Any]] = []
        try:
            import psutil
            for connection in psutil.net_connections(kind="inet"):
                if not connection.raddr:
                    continue
                observations.append({
                    "pid": connection.pid,
                    "status": connection.status,
                    "local_port": connection.laddr.port if connection.laddr else 0,
                    "remote_host": connection.raddr.ip,
                    "remote_port": connection.raddr.port,
                })
        except ImportError:
            self.logger.warning("psutil is unavailable; install requirements.txt to enumerate connections")
        except psutil.AccessDenied:
            self.logger.warning("Network connection enumeration was denied")
        return observations
