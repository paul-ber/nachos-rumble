# Gate 1 • Nachos Rumble 2

**Approved by Paul on 2026-12-12**

Paul selected [Direction 4](vision.md) with a 12-weapon first milestone, both cameras and Classic plus Rumble free-for-all. He approved the repository-local GitHub identity `Paul <95321894+paul-ber@users.noreply.github.com>` for commits. The [noreply format](https://docs.github.com/en/account-and-profile/reference/email-addresses-reference) keeps personal email out of Git history.

## Decisions already made

| Topic | Direction |
| --- | --- |
| Project | Keep `paul-ber/nachos-rumble` public with no `LICENSE` file for now. |
| Scope | Switch between first and third person. Expand well beyond three weapons. To contain the extra animation work, use one arena, a practice range, six modifiers and two free-for-all variants. Defer bots to M1.5. |
| Art | Keep Paul's player, hat and mustache. The old project has **11 gun models**, three used in play. Paul confirmed creating all 11 models. Keep them. Replace third-party clips, audio and other excluded content with original or cleared alternatives. |
| Voice | Natural, expressive Mexican accent. Audition English with short Mexican Spanish reactions. Final language mix and performer remain open. |
| Performance | Aim for 120 FPS at native 1080p on mid-range desktops. Test both views, host and client. Stretch to 240 FPS on an RTX 5070 and Ryzen 7 7800X3D. Both targets remain unverified. |
| Builds | Run fast checks and Unity tests on PRs. Build Windows, Linux and macOS after tests pass on `develop`. Release tags on `main` produce drafts for Paul to review. |

## Sources

[Vision](vision.md) · [Direction comparison](../research/game-direction.md) · [Asset audit](../research/old-project-audit.md) · [Build policy](../adr/0001-unity-version-and-ci-strategy.md) · [Status](../STATUS.md)

## Assumptions

Gate 1 authorizes design only. Runtime dependencies need separate approval. Gameplay code waits for Gate 2.

## Open Questions

Which stock voice passes the listening test? Casting is deferred.

## Confidence

The account ID and model count are verified. Twelve is the approved roster size. No performance or voice-quality result is available yet.
