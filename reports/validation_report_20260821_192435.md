# Proctoring Detection Validation Report

Generated: 2026-08-21T13:54:35.350322+00:00

## Summary

```text
┌─────────────────────────────┬────────────────────┐
│ Category                    │ Detection Rate     │
├─────────────────────────────┼────────────────────┤
│ Process Visibility          │            80.1% │
│ Network Patterns            │             0.0% │
│ Screen Protection           │           100.0% │
│ Filesystem Artifacts        │             0.0% │
│ Clipboard Access            │             0.0% │
│ Input Patterns              │           100.0% │
│ UI Elements                 │            85.7% │
├─────────────────────────────┼────────────────────┤
│ OVERALL AVERAGE             │            52.2% │
└─────────────────────────────┴────────────────────┘
```

## Gap analysis

- **Network Patterns** — 0.0% (Critical)
- **Filesystem Artifacts** — 0.0% (Critical)
- **Clipboard Access** — 0.0% (Critical)
- **Process Visibility** — 80.1% (Medium)
- **UI Elements** — 85.7% (Medium)

## Priority ranking

| Priority | Category | Detection rate |
| --- | --- | ---: |
| Critical | Network Patterns | 0.0% |
| Critical | Filesystem Artifacts | 0.0% |
| Critical | Clipboard Access | 0.0% |
| Medium | Process Visibility | 80.1% |
| Medium | UI Elements | 85.7% |
| Medium | Screen Protection | 100.0% |
| Medium | Input Patterns | 100.0% |

Priority thresholds: Critical below 50%; High 50–74.9%; Medium 75% or above. Categories below 90% are listed as improvement gaps.

## Actionable recommendations

- **Network Patterns (0.0%)**: Confirm connection telemetry includes remote endpoint, port, PID, and collection status.
- **Filesystem Artifacts (0.0%)**: Restrict artifact scans to test paths and verify creation, modification, and deletion events reach telemetry.
- **Clipboard Access (0.0%)**: Use consented synthetic clipboard events and verify action metadata is recorded without retaining content.
- **Process Visibility (80.1%)**: Confirm process telemetry is ingested and correlate PID plus image name with the session.
- **UI Elements (85.7%)**: Verify visible-window telemetry includes window identity and title metadata required by policy.

