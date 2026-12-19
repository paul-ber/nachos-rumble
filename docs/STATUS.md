# Nachos Rumble 2

**Phase 4 started on 2026-12-12.** Paul [approved Gate 2](design/gate-2-packet.md) and FishNet Free for the LAN milestone. The package has not been added. M0 remains open. See the [decision record](00-intent/gate-1-packet.md), [vision](00-intent/vision.md) and [source audit](research/old-project-audit.md).

## Completed

- Phase 0 scaffolding includes Unity editor scripts, assembly definitions, hooks, command wrappers, CI and release workflows. The public repo is under the approved personal account.
- Phase 1 produced the [direction study](research/game-direction.md), [feel research](research/feel-references.md), [tool evaluations](research/tooling.md), [review](research/red-team-review.md), [cost audit](research/license-cost-audit.md) and [12 ADRs](adr/).
- Paul confirmed his GitHub noreply identity, the public repository name and no project LICENSE. Fourteen original FBXs have owner approval and [manifest entries](../assets/manifest.yaml). No old source code or third-party animation pack was imported.
- M1 includes both cameras and twelve choices. Target 120 FPS on a mid-range desktop and 240 FPS as a stretch goal. Both use native 1080p. Casting is deferred.
- Phase 3 includes [18 feature designs and budgets](roadmap.md) and [72 tasks](backlog-index.md). The first work is editor bootstrap and hosted verification.

## Implementation and evidence

Each row describes the linked branch. Codex reviews and merges its own PRs. The core work can be tested independently with .NET while BOOT1 and BOOT2 are pending.

| Check | State | Evidence |
| --- | --- | --- |
| Merge identity | Passed locally | [PR #1](https://github.com/paul-ber/nachos-rumble/pull/1) was squash-merged into develop at `83b1aad`. GitHub verified its own signature and the personal author identity. Check the signed merge against the [GitHub signature fields](https://docs.github.com/en/graphql/reference/git#gitsignature) and the [merged PR](https://docs.github.com/en/graphql/reference/pulls#pullrequest). |
| Mac preview | Local fixes reported | The Mac agent reported a failed clean import at `893c4c1`, then 14 EditMode and 3 PlayMode tests, a local arm64 build and six pickups after local fixes. Reproduce on a clean checkout before declaring the pushed revision green. |
| Original assets | Passed | The 14 FBXs match 3,604 original data arrays. Personal paths were sanitized. The separate palette stays excluded. |
| BOOT1 tooling | Passed locally | [PR #5](https://github.com/paul-ber/nachos-rumble/pull/5) includes the approved MIT analyzer, notice, SHA-256 checks and a two-pass bootstrap. Verified LFS and rejection of a modified DLL. |
| BOOT1 live editor | Blocked | No supported Unity Editor on the Linux ARM64 host. The Mac must generate the scene and metadata. |
| BOOT2 authorization | Passed | The personal CLI now has workflow permission. [PR #2](https://github.com/paul-ber/nachos-rumble/pull/2) published four workflows. [CodeQL passed](https://github.com/paul-ber/nachos-rumble/actions/runs/49011155719). |
| BOOT2 fast check | Failed | [Strict hygiene](https://github.com/paul-ber/nachos-rumble/actions/runs/49011155638) reported 45 missing metadata paths on the CI branch. New assets on other branches also need their own metadata. |
| BOOT2 Unity test job | Failed | [Configuration check](https://github.com/paul-ber/nachos-rumble/actions/runs/49011155633) confirmed missing credentials. EditMode, PlayMode and desktop build evidence is blocked. |
| CORE1 boundaries | Passed for static checks | [PR #3](https://github.com/paul-ber/nachos-rumble/pull/3) checks eight assembly definitions with six positive and negative tests. Unity compilation remains blocked. |
| CORE2 timing | Passed for .NET | [PR #4](https://github.com/paul-ber/nachos-rumble/pull/4) and [hosted replay](https://github.com/paul-ber/nachos-rumble/actions/runs/49011600766). Run `./scripts/test-simulation` on the clock branch. Eight scenarios at 60, 120, 144 and 240 render FPS reproduced 600 ordered events and identical scores. The 500 ms stall preserved debt. Clock-only allocation was zero across 240,000 calls. |
| Gameplay performance | Inconclusive | Simulation replay does not measure rendering, networking or GPU work. Both frame-rate goals need real hardware. |
| Branch protection | Partial | Ruleset 29374484 requires PRs and prevents deletion and force pushes on both branches. Required checks await working workflows. |

## Needs Paul

1. Start a Mac-local agent with [the preview handoff](https://github.com/paul-ber/nachos-rumble/blob/feat/mac-playtest/docs/mac-agent.md). It can install Unity and run local checks. Handle any macOS approval dialogs, Unity sign-in and Personal activation. The local run works independently of GitHub Actions secrets.
2. After activating Unity Personal, follow [GameCI activation](https://game.ci/docs/github/activation/) to configure `UNITY_LICENSE`, `UNITY_EMAIL` and `UNITY_PASSWORD` privately in [GitHub Actions secrets](https://github.com/paul-ber/nachos-rumble/settings/secrets/actions). Never share values or license files in chat, commits or logs.

## Mac and workspace handoff

Keep the lead Codex session on the persistent workspace. The local agent runs the approved preview when the Mac is awake. It can install Unity through the setup script. Use the [Mac handoff](https://github.com/paul-ber/nachos-rumble/blob/feat/mac-playtest/docs/mac-agent.md) for opt-in commit status reporting. The lead session can read that status with `./scripts/mac-status` on the same branch.

When both agents can reach the same [Herdr server](https://herdr.dev/tui/docs/persistence-remote/), a remote workspace terminal can also read the lead agent’s recent output and submit a short follow-up. Verify the target’s identity with `herdr agent get` first. Herdr pane IDs belong to a server. A local terminal on a different machine may point to an unrelated pane with the same ID. Use a fixed message asking the lead to check the result. Keep terminal contents, user paths and connection details out of the repository. See [Herdr CLI](https://herdr.dev/tui/docs/cli-reference/#agents).

## Next verification

Use [the Mac test branch](https://github.com/paul-ber/nachos-rumble/tree/feat/mac-playtest) for integrated testing only. [Movement](https://github.com/paul-ber/nachos-rumble/pull/6) and [Plaza Sprint](https://github.com/paul-ber/nachos-rumble/pull/7) have [hosted simulation evidence](https://github.com/paul-ber/nachos-rumble/actions/runs/49012747153). Test the actual Unity player and recover the editor-generated files on the corresponding feature branches. Codex should retarget each stacked PR to develop after its prerequisite lands and verify the resulting diff before merging.

Repeat the hosted checks once the generated files and credentials are available. Verify both job names and enforce the [full ruleset](../.github/rulesets/branch-rulesets.json) only after the checks can run. Confirm the three develop artifacts. Keep new gameplay work in review until the prerequisites pass.

## Sources

[Gate 1 record](00-intent/gate-1-packet.md) · [Design packet](design/gate-2-packet.md) · [Tooling evidence](research/tooling.md)

## Assumptions

The initial editor import is performed on a supported machine.

## Open Questions

Which exact FishNet revision passes the LAN test? Voice casting remains deferred. No hosted account or release has been authorized.

## Confidence

Local structure and original file integrity are verified. Live Unity behavior remains unknown.
