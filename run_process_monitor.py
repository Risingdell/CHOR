"""Run the process signature monitor and report alerts.

One-shot by default; pass --watch to poll continuously until Ctrl+C.
"""

import argparse
import json
import logging

from detectors.process_monitor import ProcessSignatureMonitor


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan running processes for known cheating-tool signatures.")
    parser.add_argument("--watch", action="store_true", help="Poll continuously instead of scanning once.")
    parser.add_argument("--interval", type=float, default=5.0, help="Seconds between scans in --watch mode.")
    parser.add_argument("--json", action="store_true", help="Print alerts as JSON lines instead of text.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    monitor = ProcessSignatureMonitor()

    def report(alert: dict) -> None:
        if args.json:
            print(json.dumps(alert))
        else:
            print(f"[{alert['severity'].upper()}] {alert['category']}: pid={alert['pid']} "
                  f"name={alert['name']!r} — {alert['reason']}")

    if args.watch:
        try:
            monitor.monitor(interval_seconds=args.interval, on_alert=report)
        except KeyboardInterrupt:
            pass
    else:
        alerts = monitor.scan_and_generate_alerts()
        for alert in alerts:
            report(alert)
        if not alerts:
            print("No suspicious processes detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
