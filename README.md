# Nachos Rumble 2 (Working Title)

A multiplayer shooter built in **Unity 6.7 LTS (`6000.7.0f1`)** with URP and an agent-first engineering workflow, on a permanent **€0** budget.

> **Status:** Pre-production (Phase 0 bootstrap + Phase 1 discovery + Phase 2 intent). No gameplay code is written before Gate 2 approval. See [`docs/STATUS.md`](docs/STATUS.md).

## Code License

Paul has chosen to leave the repository without a `LICENSE` file for now. Original code, documentation and character art remain **all rights reserved**. See the [asset manifest](assets/manifest.yaml) for provenance and [third-party notices](THIRD_PARTY_NOTICES.md) for separate terms.

## Quickstart (macOS Apple Silicon)

```bash
./scripts/setup-mac.sh
./scripts/bootstrap-unity-project
./scripts/lint
./scripts/compile
./scripts/test editmode
```

## Opening Unsigned Builds (Friends / Playtesters)

Because this project operates at €0 with no paid code-signing certificates, GitHub Release builds are unsigned:

- **macOS (ad-hoc signed, not notarized):** Unzip the archive, move the `.app` to Applications (or Desktop), then either right-click -> **Open** (or open **System Settings -> Privacy & Security -> Open Anyway** after the first Gatekeeper prompt), or remove the quarantine flag in Terminal: `xattr -dr com.apple.quarantine "/path/to/NachosRumble.app"`.
- **Windows (unsigned, triggers SmartScreen):** Unzip the archive, run `NachosRumble.exe`, click **More info** on the Microsoft Defender SmartScreen prompt, then click **Run anyway**. Always verify the download against the `SHA256SUMS.txt` file attached to the GitHub Release.
- **Linux / Steam Deck:** Unzip the archive, make the binary executable (`chmod +x NachosRumble.x86_64`), and run `./NachosRumble.x86_64`.

## Repository Guide

Read [`AGENTS.md`](AGENTS.md) for commands, conventions, code-first Unity rules, and guardrails.
