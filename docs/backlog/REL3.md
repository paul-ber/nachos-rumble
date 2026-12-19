---
id: "REL3"
title: "Rehearse the tag and draft checklist"
milestone: "M1"
size: "S"
depends_on: ["REL1", "REL2", "QA3"]
design: "../design/18-release.md"
acceptance_criteria: ["[local] A dry run rejects a tag outside main and a corrupt zip. Valid fixtures produce three digests, notices, opening steps and merged PR notes without publishing."]
verification_commands: ["./scripts/lint", "./scripts/build windows", "./scripts/build linux", "./scripts/build macos"]
---

# Rehearse the tag and draft checklist

[Design and constraints](../design/18-release.md) · M1 · Size S

**Prerequisites** · [REL1](REL1.md), [REL2](REL2.md), [QA3](QA3.md)

## Verification

[local] A dry run rejects a tag outside main and a corrupt zip. Valid fixtures produce three digests, notices, opening steps and merged PR notes without publishing.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
