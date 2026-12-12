# Nachos Rumble 2

**Gate 1 approved on 2026-12-12.** Phase 3 is ready for [Gate 2 review](design/gate-2-packet.md). Gameplay implementation is on hold. See the [decision record](00-intent/gate-1-packet.md), [vision](00-intent/vision.md) and [source audit](research/old-project-audit.md).

## Completed

- Phase 0 scaffolding includes Unity editor scripts, assembly definitions, hooks, command wrappers, CI and release workflows. The public repo is under the approved personal account.
- Phase 1 produced the [direction study](research/game-direction.md), [feel research](research/feel-references.md), [tool evaluations](research/tooling.md), [review](research/red-team-review.md), [cost audit](research/license-cost-audit.md) and [12 ADRs](adr/).
- Paul confirmed his GitHub noreply identity, the public repository name and no project LICENSE. Fourteen original FBXs have owner approval and [manifest entries](../assets/manifest.yaml). No old source code or third-party animation pack was imported.
- M1 includes both cameras and twelve choices. Target 120 FPS on a mid-range desktop and 240 FPS as a stretch goal. Both use native 1080p. Casting is deferred.

- Phase 3 includes [18 feature designs and budgets](roadmap.md) and [72 tasks](backlog-index.md). The first work is editor bootstrap and hosted verification.

## Verification and blockers

| Check | State | Evidence |
| --- | --- | --- |
| FBX preservation | Passed | 3,604 arrays matched the read-only originals after sanitization. The palette is separate and remains excluded. |
| Pre-bootstrap checks | Passed | Local lint in the existing pre-import mode, owner identity, and negative tests for raw Git blobs and mismatched LFS hashes. |
| Strict hygiene | Failed | 45 files or folders await Unity-generated metadata. Keep the strict CI check. |
| Editor, MCP, tests, builds and performance | Blocked | No editor or GPU on the Linux ARM64 host. The Mac specifications were supplied privately. |
| Live Unity jobs | Blocked | No Unity secrets configured at inspection. |
| Voice quality | Inconclusive | No takes auditioned. |
| Design consistency | Passed | Checked 18 feature templates, 72 front-matter records and their dependency graph, acceptance links, local references and budget sums. No gameplay tests were run. |
| GitHub branches | Passed | Both branches initialized at `09a94b3`. Active ruleset 29374484 requires PRs and blocks deletion and force pushes. |
| Actions and required checks | Blocked | The personal GitHub CLI lacks workflow scope. All four YAML files and embedded shell scripts passed static checks in local commit `0d0d32d` on `feat/ci-bootstrap`. Required status checks still need enforcement after the jobs run. |

## Needs Paul

1. Decide the [Gate 2 questions](design/gate-2-packet.md) before implementation.
2. For workflow publication, confirm `paul-ber` is active with `gh auth status` and authorize the personal GitHub CLI with `gh auth refresh -h github.com -s workflow`. Use the environment that will push the workflow branch. Keep codes private.
3. Complete Unity Hub sign-in and Personal activation on the Mac, then set the Unity CI secrets in GitHub. Follow the [bootstrap procedure](../README.md) for real metadata and scene generation.

## Next verification

Open the CI bootstrap PR after workflow authorization. Keep strict asset hygiene enabled and check the actual results. After both required jobs run successfully, enforce the [full ruleset](../.github/rulesets/branch-rulesets.json) and confirm the exact check names on both protected branches. An absent check leaves M0 incomplete.

## Sources

[Gate 1 record](00-intent/gate-1-packet.md) · [Design packet](design/gate-2-packet.md) · [Tooling evidence](research/tooling.md)

## Assumptions

The initial editor import is performed on a supported machine.

## Open Questions

See Gate 2. No new runtime dependency, hosted account, voice or release has been approved here.

## Confidence

Local structure and original file integrity are verified. Live Unity behavior remains unknown.
