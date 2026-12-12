# 16 · Verification and playtesting

**Size L** · Quality engineering · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0002](../adr/0002-netcode.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Player-experience goal

Before inviting friends, know that joining, playing and rematching work together.

## Approach and rejected alternatives

Use pure C# EditMode suites for tick order, scoring, modifiers and replay. Use PlayMode suites for prefab binding, input, invalid references and rematches. Require a headless server and separate scripted player processes on loopback for smoke testing. Test peers submit prerecorded inputs and never require production bot AI. A mocked transport alone misses process and serialization failures.

Run `./scripts/lint`, `./scripts/compile`, `./scripts/test editmode` and `./scripts/test playmode`. Replace the current smoke stub after Gate 2. Only `./scripts/smoke --strict` with real peer evidence can count. In CI, use a bounded job timeout, clean up child processes on every exit and retain redacted logs, test XML and seeds for three days.

Capture UI at 1280×800, 1920×1080 and 2560×1080 with fixed strings, fonts, clock and fixtures. Compare on the same OS and graphics backend. Fail if over 0.5% of unmasked pixels differ by more than 8/255 per channel or any interactive element clips. Mask only declared animated world regions. Baseline changes require visual review. If no renderer is available, mark comparison blocked.

## Data structures and tunables

CaseRecord stores build, task ID, seed, fixture, expected outcome, actual outcome, status and evidence reference. Record passed, failed, blocked or inconclusive separately. Keep failed seeds. A known-good machine trace is the performance reference. Flag same-hardware p99 growth above 5% independently of absolute targets.

## Network implications

Test 0/40/90 ms round-trip latency with 0/1/2% loss and a diagnostic stress run at 150 ms with 5% loss. Vary each independently. Compare authoritative tick, scoreboard and round hashes after convergence. Do not use a hosted relay in CI.

**Friends protocol** · Two to four people on separate home networks time joining from extracted build to spawn. Play 30 minutes alternating Classic and Rumble. Swap cameras halfway. Observe interruptions and rematch behavior before asking about responsiveness, one memorable change and strongest frustration. Assign roster cells to cover both views. Ask permission for recordings and collect sanitized notes only.

## Performance budget

Reserve **0.03 ms** main-thread time per frame, **8 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Unity Test Framework and project-owned test clients, standard GitHub runners, no paid test service. See ADR-0001 for artifact limits. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[QA1](../backlog/QA1.md)** · The same command stream produces an identical score history in two fresh processes. Corrupting one expected tick reports the first mismatch with its seed.
- [CI] **[SMOKE1](../backlog/SMOKE1.md)** · A server and two scripted clients join, complete a match, draft and rematch within the test timeout. Killing one client fails the strict command and leaves no processes behind.
- [CI] **[SMOKE2](../backlog/SMOKE2.md)** · All nine normal cases converge on identical final rounds and scores. Archive corrections and packet counts. Record the stress case separately.
- [CI] **[QA2](../backlog/QA2.md)** · Compare all three resolutions and two UI scales. A deliberately clipped label and an out-of-tolerance image both fail with a diff artifact.
- [local] **[QA3](../backlog/QA3.md)** · A fresh Windows, Mac and Linux install each joins, finishes a round and returns to the lobby. Attach build identifiers and sanitized logs.
- [playtest] **[QA4](../backlog/QA4.md)** · Two to four friends join in under two minutes, finish 30 minutes without a crash or unexpected disconnect, rate responsiveness at least 4/5 and request a rematch. Record failures verbatim with consent.

## Risks

A successful process exit can hide a disconnected client. Require each client's final state independently.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0002](../adr/0002-netcode.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Assumptions

A skipped or absent result is unverified.

## Open Questions

Which CI backend can render the UI fixtures reproducibly?

## Confidence

High for deterministic rules. End-to-end testing remains blocked on Unity.
