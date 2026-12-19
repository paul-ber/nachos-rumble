---
id: "BOOT1"
title: "Generate the bootstrap on a supported editor"
milestone: "M0"
size: "S"
depends_on: []
design: "../design/01-architecture.md"
acceptance_criteria: ["[local] Generate twice, verify stable GUIDs and one enabled scene, then pass strict lint, compile, both test modes and an MCP console, Play mode and screenshot check."]
verification_commands: ["./scripts/bootstrap-unity-project", "./scripts/lint", "./scripts/compile", "./scripts/test editmode", "./scripts/test playmode"]
---

# Generate the bootstrap on a supported editor

[Design and constraints](../design/01-architecture.md) · M0 · Size S

**Prerequisites** · None

## Verification

[local] Generate twice, verify stable GUIDs and one enabled scene, then pass strict lint, compile, both test modes and an MCP console, Play mode and screenshot check.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
