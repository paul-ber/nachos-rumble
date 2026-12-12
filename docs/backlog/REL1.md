---
id: "REL1"
title: "Validate three desktop packages without publication"
milestone: "M1"
size: "M"
depends_on: ["BOOT2", "SMOKE1"]
design: "../design/18-release.md"
acceptance_criteria: ["[local] Build three local packages below 2 GiB each, verify executable names, ad-hoc Mac signature, extracted launches and SHA-256. A missing package fails the dry run."]
verification_commands: ["./scripts/lint", "./scripts/build windows", "./scripts/build linux", "./scripts/build macos"]
---

# Validate three desktop packages without publication

[Design and constraints](../design/18-release.md) · M1 · Size M

**Prerequisites** · [BOOT2](BOOT2.md), [SMOKE1](SMOKE1.md)

## Verification

[local] Build three local packages below 2 GiB each, verify executable names, ad-hoc Mac signature, extracted launches and SHA-256. A missing package fails the dry run.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
