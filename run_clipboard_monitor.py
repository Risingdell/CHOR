"""Run the clipboard monitor and report alerts.

One-shot by default; pass --watch to poll continuously until Ctrl+C.
"""

import argparse
import json
import logging

from detectors.clipboard_monitor import ClipboardMonitor


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect clipboard monitoring/manager tools.")
    parser.add_argument("--watch", action="store_true", help="Poll continuously instead of scanning once.")
    parser.add_argument("--interval", type=float, default=10.0, help="Seconds between scans in --watch mode.")
    parser.add_argument("--json", action="store_true", help="Print alerts as JSON lines instead of text.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    monitor = ClipboardMonitor()

    def report(alert: dict) -> None:
        if args.json:
            print(json.dumps(alert))
            return
        print(f"[{alert['severity'].upper()}] {alert['category']}: {alert.get('reason', 'Unknown')}")
        if alert.get("process_name"):
            print(f"    process: {alert['process_name']} (pid={alert.get('pid')})")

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
            print("No clipboard monitoring tools detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
