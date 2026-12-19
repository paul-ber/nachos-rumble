---
id: "PERF1"
title: "Implement the frame capture and comparison tool"
milestone: "M1"
size: "M"
depends_on: ["CORE3"]
design: "../design/15-performance.md"
acceptance_criteria: ["[CI] Synthetic traces produce exact nearest-rank p95 and p99. Reject missing roles, mixed hardware, dropped samples and injected 6% regressions. A clean baseline remains green."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Implement the frame capture and comparison tool

[Design and constraints](../design/15-performance.md) · M1 · Size M

**Prerequisites** · [CORE3](CORE3.md)

## Verification

[CI] Synthetic traces produce exact nearest-rank p95 and p99. Reject missing roles, mixed hardware, dropped samples and injected 6% regressions. A clean baseline remains green.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
