---
id: "SMOKE1"
title: "Replace the stub with a multi-process smoke match"
milestone: "M1"
size: "M"
depends_on: ["QA1", "NET2", "MODE2"]
design: "../design/16-verification.md"
acceptance_criteria: ["[CI] A server and two scripted clients join, complete a match, draft and rematch within the test timeout. Killing one client fails the strict command and leaves no processes behind."]
verification_commands: ["./scripts/lint", "./scripts/smoke --strict"]
---

# Replace the stub with a multi-process smoke match

[Design and constraints](../design/16-verification.md) · M1 · Size M

**Prerequisites** · [QA1](QA1.md), [NET2](NET2.md), [MODE2](MODE2.md)

## Verification

[CI] A server and two scripted clients join, complete a match, draft and rematch within the test timeout. Killing one client fails the strict command and leaves no processes behind.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
