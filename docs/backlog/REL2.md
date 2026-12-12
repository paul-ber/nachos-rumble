---
id: "REL2"
title: "Implement previewable Copy Logs"
milestone: "M1"
size: "S"
depends_on: ["UI1", "CORE3"]
design: "../design/18-release.md"
acceptance_criteria: ["[CI] Inject fake names, paths, addresses and join codes. None survive in the last 200 previewed events. Cancel changes neither clipboard nor network state."]
verification_commands: ["./scripts/lint", "./scripts/build windows", "./scripts/build linux", "./scripts/build macos"]
---

# Implement previewable Copy Logs

[Design and constraints](../design/18-release.md) · M1 · Size S

**Prerequisites** · [UI1](UI1.md), [CORE3](CORE3.md)

## Verification

[CI] Inject fake names, paths, addresses and join codes. None survive in the last 200 previewed events. Cancel changes neither clipboard nor network state.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
