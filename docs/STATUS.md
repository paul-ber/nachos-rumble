# Plaza Sprint · Mac preview

**Gate 2 is approved. Phase 4 is in progress.** This branch is a standalone integration preview for a Mac Codex session. Follow [the Mac handoff](mac-agent.md). Use the [Gate 2 record](https://github.com/paul-ber/nachos-rumble/blob/docs/gate-2-design/docs/design/gate-2-packet.md) and [task index](https://github.com/paul-ber/nachos-rumble/blob/docs/gate-2-design/docs/backlog-index.md) for scope. The owner reviews and merges the individual PRs. Keep this preview out of develop.

## Ownership and current work

The persistent Linux workspace owns all implementation, simulations, integration, reviews and PR merges. The Mac agent runs the editor, player builds and playtests, then sends verification evidence back through Herdr. Keep Linux work independent of laptop uptime.

The Mac agent reported 78 stable GUIDs over two imports, 14 EditMode and 3 PlayMode passes, an arm64 build, and a 6/6 run in 8.97 seconds with the record retained on retry. Those results apply to the import fixes at `63c81af`, before the new visual changes. Verify the combined revision separately using [the handoff](mac-agent.md).

## Implemented

- [Player motion](https://github.com/paul-ber/nachos-rumble/pull/6) includes fixed-step running, sprinting, crouching, air control, jump buffering and a short grace window at ledges.
- [Plaza Sprint](https://github.com/paul-ber/nachos-rumble/pull/7) wires six sequential pickups, the original fighter, a timer, session record, retries, shoulder camera and first-person view into the generated scene.
- [Editor setup](https://github.com/paul-ber/nachos-rumble/pull/5) supplies the approved analyzer, CLI installation and import verification. GitHub workflow permission was refreshed. [Hosted Unity CI](https://github.com/paul-ber/nachos-rumble/pull/2) still needs Unity credentials. A local Mac run is independent of those secrets.

## Evidence

| Check | State | Evidence |
| --- | --- | --- |
| Movement and course rules | Passed | [Hosted .NET run](https://github.com/paul-ber/nachos-rumble/actions/runs/49012747153) and local replay at 60, 120, 144 and 240 render FPS. The terrain provider is synthetic. |
| Mac handoff script | Passed under simulation | Stubbed command tests exercised no-report default, dirty and outdated checkout rejection, failure forwarding, and fixed status descriptions. No Mac was connected to the Linux host. |
| Strict lint | Failed before editor import | The integrated import fix supplies the analyzer metadata. The other 73 paths still require editor-generated metadata before the new rendering assets are generated. Run the editor bootstrap twice and compare the actual GUIDs. |
| Editor, PlayMode, visuals, local player and performance | Blocked | Awaiting an activated Mac run. Check the capsule on stairs, the 100 camera changes, UI legibility, model pose, materials and the complete route. |

## Needs Paul

Use a personal Mac Codex session with the [handoff instructions](mac-agent.md). Handle Unity sign-in and activation. Public reporting is optional. Only enable it for reviewed revisions. No local logs or credentials belong on GitHub.

## Sources

[Approved design](https://github.com/paul-ber/nachos-rumble/pull/1) · [Editor PR](https://github.com/paul-ber/nachos-rumble/pull/5) · [Course PR](https://github.com/paul-ber/nachos-rumble/pull/7)

## Assumptions

The practice course is single-player. Combat and internet sessions are future work.

## Open Questions

How does the project import and play on the target Mac?

## Confidence

Only the simulation logic and development checks have been exercised. Rendered frame rates are unmeasured.
