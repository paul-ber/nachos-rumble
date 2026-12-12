# Nachos Rumble 2

**Gate 1 approved on 2026-12-12.** Phase 3 design is in progress. Gameplay waits for Gate 2. See the [decision record](00-intent/gate-1-packet.md), [vision](00-intent/vision.md) and [source audit](research/old-project-audit.md).

## Completed

- Phase 0 scaffolding includes Unity editor scripts, assembly definitions, hooks, command wrappers, CI and release workflows. The public repo is under the approved personal account.
- Phase 1 produced the [direction study](research/game-direction.md), [feel research](research/feel-references.md), [tool evaluations](research/tooling.md), [review](research/red-team-review.md), [cost audit](research/license-cost-audit.md) and [12 ADRs](adr/).
- Paul confirmed his GitHub noreply identity, the public repository name and no project LICENSE. Fourteen original FBXs have owner approval and [manifest entries](../assets/manifest.yaml). No old source code or third-party animation pack was imported.
- M1 includes both cameras and twelve choices. Target 120 FPS on a mid-range desktop and 240 FPS as a stretch goal. Both use native 1080p. Casting is deferred.

## Verification and blockers

| Check | State | Evidence |
| --- | --- | --- |
| FBX preservation | Passed | 3,604 arrays matched the read-only originals after sanitization. The palette is separate and remains excluded. |
| Pre-bootstrap checks | Passed | Local lint in the existing pre-import mode, owner identity, and negative tests for raw Git blobs and mismatched LFS hashes. |
| Strict hygiene | Failed | 45 files or folders await Unity-generated metadata. Keep the strict CI check. |
| Editor, MCP, tests, builds and performance | Blocked | No editor or GPU on the Linux ARM64 host. The Mac specifications were supplied privately. |
| Live Unity jobs | Blocked | No Unity secrets configured at inspection. |
| Voice quality | Inconclusive | No takes auditioned. |

## Needs Paul

Unity Hub sign-in and Personal activation on the Mac, then the Unity CI secrets in GitHub. Do not paste credentials in chat. Run the [bootstrap procedure](../README.md) on the Mac, generate real metadata and the bootstrap scene, and verify the editor and MCP before treating Phase 0 as complete.

## Publishing status

GitHub rejected the initial branch update because the personal CLI lacks workflow permission. The four Actions files are held locally for a separate commit. Hosted checks and branch rules are pending.
