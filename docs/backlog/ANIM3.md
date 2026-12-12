---
id: "ANIM3"
title: "Reconstruct remote poses from snapshots"
milestone: "M1"
size: "S"
depends_on: ["ANIM2", "NET2"]
design: "../design/05-animation.md"
acceptance_criteria: ["[CI] After a missed snapshot the next valid action resumes within one simulation tick of its expected phase and the packet contains zero bone transforms."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Reconstruct remote poses from snapshots

[Design and constraints](../design/05-animation.md) · M1 · Size S

**Prerequisites** · [ANIM2](ANIM2.md), [NET2](NET2.md)

## Verification

[CI] After a missed snapshot the next valid action resumes within one simulation tick of its expected phase and the packet contains zero bone transforms.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
