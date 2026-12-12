---
id: "NET6"
title: "Meter per-peer traffic"
milestone: "M1"
size: "S"
depends_on: ["NET2", "MODE1"]
design: "../design/02-networking.md"
acceptance_criteria: ["[local] Capture a 10-minute seven-guest session. Combined average per remote peer stays within 25,000 B/s including headers and retries. Compare to dashboard when relayed."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Meter per-peer traffic

[Design and constraints](../design/02-networking.md) · M1 · Size S

**Prerequisites** · [NET2](NET2.md), [MODE1](MODE1.md)

## Verification

[local] Capture a 10-minute seven-guest session. Combined average per remote peer stays within 25,000 B/s including headers and retries. Compare to dashboard when relayed.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
