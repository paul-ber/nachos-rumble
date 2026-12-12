---
id: "CORE1"
title: "Separate simulation and presentation assemblies"
milestone: "M1"
size: "S"
depends_on: ["BOOT2"]
design: "../design/01-architecture.md"
acceptance_criteria: ["[CI] An assembly dependency test rejects an engine reference in Core and cycles between adapters. All owned assemblies compile with warnings treated as errors."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Separate simulation and presentation assemblies

[Design and constraints](../design/01-architecture.md) · M1 · Size S

**Prerequisites** · [BOOT2](BOOT2.md)

## Verification

[CI] An assembly dependency test rejects an engine reference in Core and cycles between adapters. All owned assemblies compile with warnings treated as errors.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
