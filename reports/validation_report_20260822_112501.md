# Proctoring Detection Validation Report

Generated: 2026-08-22T05:55:01.628783+00:00

## Summary

```text
┌─────────────────────────────┬────────────────────┐
│ Category                    │ Detection Rate     │
├─────────────────────────────┼────────────────────┤
│ Process Visibility          │            79.7% │
│ Network Patterns            │             0.0% │
│ Screen Protection           │           100.0% │
│ Filesystem Artifacts        │             0.0% │
│ Configuration Files         │           100.0% │
│ Clipboard Access            │             0.0% │
│ Input Patterns              │           100.0% │
│ UI Elements                 │           100.0% │
├─────────────────────────────┼────────────────────┤
│ OVERALL AVERAGE             │            60.0% │
└─────────────────────────────┴────────────────────┘
```

## Gap analysis

- **Network Patterns** — 0.0% (Critical)
- **Filesystem Artifacts** — 0.0% (Critical)
- **Clipboard Access** — 0.0% (Critical)
- **Process Visibility** — 79.7% (Medium)

## Priority ranking

| Priority | Category | Detection rate |
| --- | --- | ---: |
| Critical | Network Patterns | 0.0% |
| Critical | Filesystem Artifacts | 0.0% |
| Critical | Clipboard Access | 0.0% |
| Medium | Process Visibility | 79.7% |
| Medium | Screen Protection | 100.0% |
| Medium | Configuration Files | 100.0% |
| Medium | Input Patterns | 100.0% |
| Medium | UI Elements | 100.0% |

Priority thresholds: Critical below 50%; High 50–74.9%; Medium 75% or above. Categories below 90% are listed as improvement gaps.

## Actionable recommendations

- **Network Patterns (0.0%)**: Confirm connection telemetry includes remote endpoint, port, PID, and collection status.
- **Filesystem Artifacts (0.0%)**: Restrict artifact scans to test paths and verify creation, modification, and deletion events reach telemetry.
- **Clipboard Access (0.0%)**: Use consented synthetic clipboard events and verify action metadata is recorded without retaining content.
- **Process Visibility (79.7%)**: Confirm process telemetry is ingested and correlate PID plus image name with the session.

