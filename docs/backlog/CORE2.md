---
id: "CORE2"
title: "Drive the fixed tick from a controlled clock"
milestone: "M1"
size: "M"
depends_on: ["CORE1"]
design: "../design/01-architecture.md"
acceptance_criteria: ["[CI] Run an identical 600-tick command trace at 60, 120 and 240 render FPS. Final scores, tick count and event order agree. An injected hitch preserves tick debt."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Drive the fixed tick from a controlled clock

[Design and constraints](../design/01-architecture.md) · M1 · Size M

**Prerequisites** · [CORE1](CORE1.md)

## Verification

[CI] Run an identical 600-tick command trace at 60, 120 and 240 render FPS. Final scores, tick count and event order agree. An injected hitch preserves tick debt.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
