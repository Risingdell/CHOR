# Proctoring Detection Validation Report

Generated: 2026-08-22T05:55:45.441352+00:00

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

## Improvement verification

```text
┌────────────────────────────┬────────┬────────┬───────────────┐
│ Category                   │ Before │ After  │ Improvement   │
├────────────────────────────┼────────┼────────┼───────────────┤
│ Input Patterns             │  55.0% │ 100.0% │      +45.0% ▲ │
│ Network Patterns           │  60.0% │   0.0% │      -60.0% ▼ │
│ Clipboard Access           │  65.0% │   0.0% │      -65.0% ▼ │
│ Filesystem Artifacts       │  70.0% │   0.0% │      -70.0% ▼ │
│ Configuration Files        │  85.0% │ 100.0% │      +15.0% ▲ │
│ Process Visibility         │  75.0% │  79.7% │       +4.7% ▲ │
│ Screen Protection          │  85.0% │ 100.0% │      +15.0% ▲ │
│ UI Elements                │  80.0% │ 100.0% │      +20.0% ▲ │
├────────────────────────────┼────────┼────────┼───────────────┤
│ OVERALL AVERAGE            │  71.9% │  60.0% │      -11.9% ▼ │
└────────────────────────────┴────────┴────────┴───────────────┘
```

The **After** column is measured from the supplied audit telemetry. It is not a target projection.

