# Gate 2 · Design approval

**Awaiting Paul.** Gate 1 approved the vision. This packet proposes how to build it. No gameplay has been implemented.

## Decisions

1. **Approve the [design and roadmap](../roadmap.md)?** I recommend one LAN match on the practice range first, then internet play and the full plaza. The internal session tests both cameras early. M1 still requires 12 playable choices, both modes, six modifiers and seven rounds.
2. **Approve FishNet Free as the first new runtime dependency?** I recommend a pinned package after license and compatibility checks, with its local transport first. If declined, hold the networking task and continue offline features. Keep Relay, its adapter, Unity services, Animation Rigging, AI Navigation, VContainer, UniTask and Steam Audio pending separate review. No hosted account or license acceptance follows from this decision.
3. **Approve the proposed playtest rules?** Use eight familiar arcade choices and four party originals, one inactive card per modifier slot and the last-place player as picker. The alternative is twelve familiar choices with the party effects confined to rule cards. Keep voices subtitled pending a successful audition.

## What the first match proves

- [Camera](03-camera.md) and [multiplayer](02-networking.md) tests check that changing perspective cannot change the authoritative outcome. Host departure ends M1 matches.
- [Roster](04-arsenal.md) and [rounds](13-rounds.md) give the group one Classic and one Rumble match on the same plaza. The [test plan](16-verification.md) captures confusion, fairness, laughter and rematches.
- [Performance](15-performance.md) measures native 1080p. At 120 FPS the p99 limit is 8.33 ms on the provisional mid-range references. At 240 FPS it is 4.17 ms on the RTX 5070 and Ryzen 7 7800X3D. The second threshold is aspirational.

## Readiness

[72 tasks](../backlog-index.md) cover 18 designs. Start with [editor bootstrap](../backlog/BOOT1.md) and [CI](../backlog/BOOT2.md). The editor, package compatibility, internet service, hardware and playtests remain unverified. Approval of a plan does not mark those checks passed.

## Sources

[Approved intent](../00-intent/gate-1-packet.md) · [Risk review](../research/red-team-review.md) · [License audit](../research/license-cost-audit.md) · [Verification record](../STATUS.md)

## Assumptions

A pull request is the review unit. Paul publishes any release manually.

## Open Questions

The decisions above remain with Paul. Separate follow-up approvals cover additional dependencies and external services.

## Confidence

The proposal is ready for review. The largest unknowns are two-view content effort, cross-network join reliability and frame-time variance on the host.
