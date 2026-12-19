---
id: "NET4"
title: "Verify zero-cost online service eligibility"
milestone: "M1"
size: "S"
depends_on: ["NET1"]
design: "../design/02-networking.md"
acceptance_criteria: ["[local] Record current adapter terms, available quota, no-card operation, hard-stop evidence and privacy settings without credentials. Leave internet activation blocked on any missing proof."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Verify zero-cost online service eligibility

[Design and constraints](../design/02-networking.md) · M1 · Size S

**Prerequisites** · [NET1](NET1.md)

## Verification

[local] Record current adapter terms, available quota, no-card operation, hard-stop evidence and privacy settings without credentials. Leave internet activation blocked on any missing proof.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
