# Proctoring Detection Validation Report

Generated: 2026-08-21T13:38:39.206066+00:00

## Summary

```text
┌─────────────────────────────┬────────────────────┐
│ Category                    │ Detection Rate     │
├─────────────────────────────┼────────────────────┤
│ Process Visibility          │             0.0% │
│ Network Patterns            │             0.0% │
│ Screen Protection           │           100.0% │
│ Filesystem Artifacts        │             0.0% │
│ Clipboard Access            │             0.0% │
│ Input Patterns              │           100.0% │
│ UI Elements                 │             0.0% │
├─────────────────────────────┼────────────────────┤
│ OVERALL AVERAGE             │            28.6% │
└─────────────────────────────┴────────────────────┘
```

## Gap analysis

- **Process Visibility** — 0.0% (Critical)
- **Network Patterns** — 0.0% (Critical)
- **Filesystem Artifacts** — 0.0% (Critical)
- **Clipboard Access** — 0.0% (Critical)
- **UI Elements** — 0.0% (Critical)

## Priority ranking

| Priority | Category | Detection rate |
| --- | --- | ---: |
| Critical | Process Visibility | 0.0% |
| Critical | Network Patterns | 0.0% |
| Critical | Filesystem Artifacts | 0.0% |
| Critical | Clipboard Access | 0.0% |
| Critical | UI Elements | 0.0% |
| Medium | Screen Protection | 100.0% |
| Medium | Input Patterns | 100.0% |

Priority thresholds: Critical below 50%; High 50–74.9%; Medium 75% or above. Categories below 90% are listed as improvement gaps.

## Actionable recommendations

- **Process Visibility (0.0%)**: Confirm process telemetry is ingested and correlate PID plus image name with the session.
- **Network Patterns (0.0%)**: Confirm connection telemetry includes remote endpoint, port, PID, and collection status.
- **Filesystem Artifacts (0.0%)**: Restrict artifact scans to test paths and verify creation, modification, and deletion events reach telemetry.
- **Clipboard Access (0.0%)**: Use consented synthetic clipboard events and verify action metadata is recorded without retaining content.
- **UI Elements (0.0%)**: Verify visible-window telemetry includes window identity and title metadata required by policy.

## Improvement verification

```text
┌────────────────────────────┬────────┬────────┬───────────────┐
│ Category                   │ Before │ After  │ Improvement   │
├────────────────────────────┼────────┼────────┼───────────────┤
│ Input Patterns             │  55.0% │ 100.0% │      +45.0% ▲ │
│ Network Patterns           │  60.0% │   0.0% │      -60.0% ▲ │
│ Clipboard Access           │  65.0% │   0.0% │      -65.0% ▲ │
│ Filesystem Artifacts       │  70.0% │   0.0% │      -70.0% ▲ │
│ Process Visibility         │  75.0% │   0.0% │      -75.0% ▲ │
│ Screen Protection          │  85.0% │ 100.0% │      +15.0% ▲ │
│ UI Elements                │  80.0% │   0.0% │      -80.0% ▲ │
├────────────────────────────┼────────┼────────┼───────────────┤
│ OVERALL AVERAGE            │  70.0% │  28.6% │      -41.4% ▲ │
└────────────────────────────┴────────┴────────┴───────────────┘
```

The **After** column is measured from the supplied audit telemetry. It is not a target projection.

