# Nachos Rumble 2 (Working Title)

A multiplayer shooter built in **Unity 6.7 LTS (`6000.7.0f1`)** with URP and an agent-first engineering workflow, on a permanent **€0** budget.

**Design approved.** Two to eight friends, first- and third-person views, and a choice between Classic free-for-all and seven rounds of changing rules. The player in last place gets the next pick.

[Gate 2 decisions](docs/design/gate-2-packet.md) · [Roadmap](docs/roadmap.md) · [Tasks](docs/backlog-index.md) · [Build status and blockers](docs/STATUS.md)

Implementation has started with the simulation clock and assembly boundaries. No playable build is available yet.

## Code License

Paul has chosen to leave the repository without a `LICENSE` file for now. Original code, documentation and character art remain **all rights reserved**. See the [asset manifest](assets/manifest.yaml) for provenance and [third-party notices](THIRD_PARTY_NOTICES.md) for separate terms.

## Quickstart (macOS Apple Silicon)

The [Mac playtest branch](https://github.com/paul-ber/nachos-rumble/tree/feat/mac-playtest) combines the course and the editor bootstrap for testing. Give the [Mac agent handoff](https://github.com/paul-ber/nachos-rumble/blob/feat/mac-playtest/docs/mac-agent.md) to a local Codex session. It can run `./scripts/setup-mac.sh` to install the tools. Sign in to Unity Hub and activate Personal when prompted. With the project closed, run `./scripts/mac-playtest` on that branch. Use `--report` only if you authorize a public commit status.

## Opening Unsigned Builds (Friends / Playtesters)

For the proposed desktop distributions, see [packaging, checksum verification and platform opening steps](docs/design/18-release.md). Paul publishes releases manually.

## Repository Guide

Read [`AGENTS.md`](AGENTS.md) for commands, conventions, code-first Unity rules, and guardrails.
