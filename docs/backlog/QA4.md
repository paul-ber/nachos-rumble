---
id: "QA4"
title: "Run the first friend session"
milestone: "M1"
size: "S"
depends_on: ["QA3", "UI2", "UI4", "MODE3", "ITEM7", "PERF2", "REL2", "SET3", "CAM3", "VOX2"]
design: "../design/16-verification.md"
acceptance_criteria: ["[playtest] Two to four friends join in under two minutes, finish 30 minutes without a crash or unexpected disconnect, rate responsiveness at least 4/5 and request a rematch. Record failures verbatim with consent."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Run the first friend session

[Design and constraints](../design/16-verification.md) · M1 · Size S

**Prerequisites** · [QA3](QA3.md), [UI2](UI2.md), [UI4](UI4.md), [MODE3](MODE3.md), [ITEM7](ITEM7.md), [PERF2](PERF2.md), [REL2](REL2.md), [SET3](SET3.md), [CAM3](CAM3.md), [VOX2](VOX2.md)

## Verification

[playtest] Two to four friends join in under two minutes, finish 30 minutes without a crash or unexpected disconnect, rate responsiveness at least 4/5 and request a rematch. Record failures verbatim with consent.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
