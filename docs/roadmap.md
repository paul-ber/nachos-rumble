# Roadmap · Nachos Rumble 2

[Vision](00-intent/vision.md) · [Gate 2 decisions](design/gate-2-packet.md) · [72 one-PR tasks in dependency order](backlog-index.md)

## Sequence

| Milestone | What someone can try | Exit evidence |
| --- | --- | --- |
| M0 · Editor and CI | Open an empty bootstrap on the Mac, then reproduce tests and builds on GitHub. | BOOT1 and BOOT2. Real metadata, scene, MCP screenshot, green checks on a PR, three desktop artifacts on develop, required checks enforced. |
| M1 · First internal session | A host and guest move in the range, swap cameras, then complete Classic. | CORE, MOVE, CAM, NET1–3, MAP1, MODE1 and smoke logs. Test a blind corner early. |
| M1 · Full friend build | Seven rounds on Plaza Limón. Two perspectives, 12 weapons, six rule cards, Classic switch and one-click rematch. | Complete M1 rows in the index. Include cross-network join evidence, the 24-cell roster matrix, sanitized friend notes, release rehearsal and baseline hardware traces. The 240 FPS measurement is a stretch report. |
| M1.5 · Fill | A friend takes a bot's slot and plays either mode. | Seven-bot host capture, slot handoff, no stuck agents or regression over budget. |
| M2 · Voice review | Compare permitted voice candidates against subtitles alone. | Keep subtitles if no take passes the listening test. Approve new modes and maps separately after observing the first sessions. |

**First work after approval** · Finish M0 first. Then separate the simulation assemblies and validate the 14 source models in independent PRs. Test the multiplayer adapter and avatar before spending time on content variants. If a service cannot guarantee €0, keep LAN tests running and record internet join as blocked. Do not claim the friends milestone from LAN results.

**Working agreement** · One isolated branch per task. Map each acceptance criterion to a check before implementing. Submit a squash PR to develop with the task and design attached. Codex reviews the diff and evidence, then squash-merges its own PRs when ready. Paul decides game direction and publishes releases. Findings from friends go back into the vision.

## Frame budget

These are proposed ceilings for an eight-player host at 120 FPS. Count each cost once. The arena owns shared character draws. Offline processing costs are charged at runtime to the systems that load the assets. Use the [capture protocol](design/15-performance.md) for release evidence.

| Design | CPU ms | MiB | Draw calls |
| --- | ---: | ---: | ---: |
| [Architecture and simulation](design/01-architecture.md) | 0.30 | 32 | 0 |
| [Multiplayer and connectivity](design/02-networking.md) | 0.48 | 24 | 0 |
| [Movement and camera switching](design/03-camera.md) | 0.35 | 8 | 0 |
| [The twelve-item roster and game feedback](design/04-arsenal.md) | 0.38 | 100 | 42 |
| [Full-body animation](design/05-animation.md) | 0.60 | 96 | 0 |
| [Footsteps and surfaces](design/06-surfaces.md) | 0.11 | 12 | 20 |
| [Contextual dialogue and subtitles](design/07-voice.md) | 0.03 | 12 | 0 |
| [Server fill bots](design/08-bots.md) | 0.45 | 24 | 0 |
| [Developer console](design/09-console.md) | 0.01 | 4 | 0 |
| [Graphics and controls](design/10-settings.md) | 0.04 | 8 | 0 |
| [HUD and lobby experience](design/11-interface.md) | 0.35 | 48 | 30 |
| [Sound events and mixing](design/12-audio.md) | 0.20 | 72 | 0 |
| [Round rules and comeback draft](design/13-rounds.md) | 0.10 | 8 | 0 |
| [Practice range and the plaza](design/14-maps.md) | 0.12 | 400 | 180 |
| [Frame time and profiling](design/15-performance.md) | 0.05 | 16 | 0 |
| [Verification and playtesting](design/16-verification.md) | 0.03 | 8 | 0 |
| [Art and audio pipeline](design/17-content.md) | 0.00 | 0 | 0 |
| [Packaging and playtester support](design/18-release.md) | 0.00 | 4 | 0 |
| **Total** | 3.60 | 876 | 272 |

The 6 ms main-thread envelope leaves 2.40 ms for engine and submission. There are 28 spare draws under the 300-call cap. Memory figures are resident contributions inside a 2 GiB process budget. Measure graphics memory separately. CPU and GPU timings overlap. At 240 FPS a 60 Hz simulation tick still needs to fit a busy display frame.

## Cost and rights

- **Engine and tools.** [ADR-0001](adr/0001-unity-version-and-ci-strategy.md) records Unity Personal eligibility, package restrictions and CI allowances. Recheck eligibility and usage before release. Use original project code and existing engine APIs. Third-party runtime additions need separate approval and a license decision.
- **Hosting.** No paid runners, card, trial, metered fallback or self-hosted public runner. Check account-wide quotas monthly and before imports or tags. Avoid LFS checkout for fast jobs. Reuse LFS and Library caches on Unity jobs. A cache miss consumes bandwidth. [Tooling](research/tooling.md) records storage allowances and the heavy-master policy.
- **Online play.** [Connectivity](adr/0003-nat-connectivity-and-relay.md) and [lobby](adr/0004-lobbies-invites-and-identity.md) terms require live validation before use. Anonymous room state only. No public profile, server-side progression, advertising or telemetry. At seven peers × 25,000 B/s the host exchanges about 0.59 GiB per hour before provider-specific accounting. This does not imply a fixed number of free hours.
- **Art.** Original assets remain owner-controlled. Check each external file for EU availability, commercial use, public raw redistribution, output rights, attribution and approval. Record source and hashes in the [manifest](../assets/manifest.yaml). Keep private references and consent records outside Git. No project LICENSE.

## Sources

[Project rules](../AGENTS.md) · [Verification design](design/16-verification.md) · [Status](STATUS.md)

## Assumptions

Milestones measure playable outcomes. Task sizes describe review scope, with S for a focused change, M for a bounded subsystem and L for a cross-system design.

## Open Questions

Which real devices are available for the first performance matrix? Does the no-card online path meet every project constraint?

## Confidence

Dependency order and arithmetic are checkable now. Schedule, performance, networking and player response remain unverified.
