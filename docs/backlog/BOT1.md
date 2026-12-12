---
id: "BOT1"
title: "Implement bounded perception and navigation"
milestone: "M1.5"
size: "M"
depends_on: ["MAP2", "CORE2", "QA4"]
design: "../design/08-bots.md"
acceptance_criteria: ["[CI] A hidden actor creates no sight memory. A noise expires on schedule. All authored traversal links finish without a stuck interval longer than five seconds."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Implement bounded perception and navigation

[Design and constraints](../design/08-bots.md) · M1.5 · Size M

**Prerequisites** · [MAP2](MAP2.md), [CORE2](CORE2.md), [QA4](QA4.md)

## Verification

[CI] A hidden actor creates no sight memory. A noise expires on schedule. All authored traversal links finish without a stuck interval longer than five seconds.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
