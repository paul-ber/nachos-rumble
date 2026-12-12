---
id: "CON1"
title: "Generate the command registry and reference"
milestone: "M1"
size: "S"
depends_on: ["CORE1"]
design: "../design/09-console.md"
acceptance_criteria: ["[CI] A duplicate name fails generation. The sorted Markdown list matches the build-specific registry and has argument help for every entry."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Generate the command registry and reference

[Design and constraints](../design/09-console.md) · M1 · Size S

**Prerequisites** · [CORE1](CORE1.md)

## Verification

[CI] A duplicate name fails generation. The sorted Markdown list matches the build-specific registry and has argument help for every entry.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
