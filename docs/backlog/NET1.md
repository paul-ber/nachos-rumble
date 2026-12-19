---
id: "NET1"
title: "Connect a host and guest over LAN"
milestone: "M1"
size: "M"
depends_on: ["CORE2", "CORE4"]
design: "../design/02-networking.md"
acceptance_criteria: ["[CI] Reject a mismatched catalog and ninth participant, free a departing guest slot and return surviving clients to the lobby within ten seconds of host loss."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Connect a host and guest over LAN

[Design and constraints](../design/02-networking.md) · M1 · Size M

**Prerequisites** · [CORE2](CORE2.md), [CORE4](CORE4.md)

## Verification

[CI] Reject a mismatched catalog and ninth participant, free a departing guest slot and return surviving clients to the lobby within ten seconds of host loss.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
