# Gate 2 · Design approval

**Approved by Paul on 2026-12-12.** Phase 4 implementation is authorized. Track evidence for each change in its PR.

## Decisions

1. **Design and roadmap approved.** Start with a LAN match on the practice range, then test internet play and the full plaza. M1 retains both cameras, 12 weapons, both modes, six modifiers and seven rounds.
2. **FishNet Free approved as the first new runtime dependency.** Pin the package after checking the exact release, license and Unity compatibility. Test its local transport first. Relay, its adapter, Unity services, Animation Rigging, AI Navigation, VContainer, UniTask and Steam Audio require separate review. No hosted service or new account has been authorized.
3. **Playtest rules approved.** Use eight familiar arcade choices and four party originals. Offer one inactive card per modifier slot and let the last-place player pick. Keep subtitles while voice casting is deferred.

Paul separately accepted the MIT terms for Microsoft.Unity.Analyzers 1.28.0 and approved storing the compile-time DLL and notice in Git LFS.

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

Which pinned FishNet release passes the LAN compatibility test? Additional dependencies and external services require separate approval.

## Confidence

The largest unknowns are two-view content effort, cross-network join reliability and frame-time variance on the host.
