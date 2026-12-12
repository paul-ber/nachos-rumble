# Mac playtest handoff

The persistent Linux workspace owns implementation, simulation, visual and HUD changes, integration, review and merging. The Mac owns Unity verification and playtests only. Linux can keep coding while the Mac sleeps. Resume Mac checks when the laptop is awake.

Use a fresh worktree at the exact integration revision supplied by the lead. The visual revision must include the approved import fixes from `63c81af`. Do not test a visual branch alone. Check that `game/Assets/Analyzers/Microsoft.Unity.Analyzers.dll.meta` exists before starting Unity. Stop and report a missing importer rather than creating a GUID.

## Task for a local Codex session

1. Work only with the personal GitHub CLI account `paul-ber`. Check `gh auth status` before GitHub operations. Switch accounts if needed. Use the HTTPS repo `https://github.com/paul-ber/nachos-rumble.git`. Never post credentials, local paths, screenshots or raw logs.
2. Use a fresh clone or isolated worktree of the owner-approved preview commit. Read AGENTS.md. Install missing tools with `./scripts/setup-mac.sh` if needed. Confirm the Unity editor version in `game/ProjectSettings/ProjectVersion.txt`. Let Paul handle Unity Hub sign-in, activation and any pending license acceptance. If tools are already installed, run `./scripts/configure-git-local`.
3. With the project closed in Unity, run `./scripts/mac-playtest`. Use `--report` only for the published `feat/mac-playtest` head when Paul authorizes reporting. For separate integration revisions report via the confirmed Herdr thread instead. It writes a GitHub commit status for the current preview SHA with a fixed stage description. No output files are uploaded. No GitHub Actions secrets are needed for this local run.
4. On success, open `builds/macos/NachosRumble.app` for Paul. Test the controls below. Inspect the console, Play mode and game view through MCP when available. Keep captures local. A passing build alone leaves visuals, camera feel and frame rates unverified.
5. Return a short sanitized result to the workspace session via Herdr. Include tested SHA, step, error code or pass counts, route time and any visual issues. Keep generated artifacts for review in the worktree. Leave code changes to Linux. Never handwrite Unity metadata or publish logs, builds or personal details.

## Visual verification

Run the new bootstrap twice. Confirm that the pipeline and renderer assets are stable and URP is active. Check the timer, pickup count, hint, both control rows and marker at 1280×800, 1920×1080 and a narrow window. Verify no overlap while paused, running or finished. Follow all six chips in both views. Test the sombrero from both shoulders, pass under the stage canopy, and check that the arch is legible in shadow. Record any missing materials and check for abrupt visibility transitions. Screenshots stay on the Mac unless explicitly approved.

## Two-way coordination

The Linux session publishes project revisions. The Mac verifies the specific reviewed revision. The Linux session can check `./scripts/mac-status` when active. The report stays attached to that exact commit, so an older result cannot stand in for a newer build. A status does not wake an idle conversation.

For repeated checks, a local scheduled task may compare the latest preview SHA with the last reviewed SHA and flag changes. Limit execution to explicitly approved revisions. Never run arbitrary pull request code automatically on a personal Mac. No public self-hosted Actions runner is needed.

## How to play

Click to capture the mouse. Run through six spinning tortilla chips in order. The clock starts on movement and stops at the last pickup. Duck under the teal arch or take the long way around. Jump the pink rail. Retry to beat the best time in this session.

| Input | Action |
| --- | --- |
| WASD and mouse | Move and look |
| Shift, Space, C or left Ctrl | Sprint, jump, crouch |
| V and Q | Switch camera and swap shoulder |
| Escape and click | Pause and resume |
| R | Restart the course |

## Sources

[Movement PR](https://github.com/paul-ber/nachos-rumble/pull/6) · [Course PR](https://github.com/paul-ber/nachos-rumble/pull/7) · [Editor PR](https://github.com/paul-ber/nachos-rumble/pull/5) · [OpenAI remote connections](https://learn.chatgpt.com/docs/remote-connections)

## Assumptions

This first course is single-player. It uses the original fighter, placeholder poses and a procedural plaza.

## Open Questions

Does the imported rig face forward? Are the low tunnel and shoulder camera comfortable in both views?

## Confidence

Movement and timed pickup logic have automated .NET coverage. Editor import, PlayMode physics, the rendered scene and the macOS player require real Mac evidence.
