---
id: "NET3"
title: "Validate authoritative action history"
milestone: "M1"
size: "M"
depends_on: ["NET2", "ITEM1"]
design: "../design/02-networking.md"
acceptance_criteria: ["[CI] Boundary tests cover tick zero, oldest sample, stale and future inputs. A replayed command cannot score twice and current state survives each history query."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Validate authoritative action history

[Design and constraints](../design/02-networking.md) · M1 · Size M

**Prerequisites** · [NET2](NET2.md), [ITEM1](ITEM1.md)

## Verification

[CI] Boundary tests cover tick zero, oldest sample, stale and future inputs. A replayed command cannot score twice and current state survives each history query.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
