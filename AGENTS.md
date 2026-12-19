# AGENTS.md — Nachos Rumble 2

Day-one context for humans and AI agents working in `paul-ber/nachos-rumble`.
The repository is the system of record. Read `docs/STATUS.md` first to resume without chat history.

## Hard Rules (Non-Negotiable)

1. **Permanent €0 budget.** Open source preferred; free proprietary tiers allowed only if they require no payment method and enforce hard caps (no metered billing, no converting trials, no paid GitHub runners). Every free tier must record limits, quota tracking, and output terms in its ADR.
2. **License, EU validity, and public-repo redistribution.** This repo is **public**. Before adding any library, model, or asset: verify license, commercial use, EU territorial validity (developer is in France — never use EU-excluded models such as Tencent Hunyuan/HY-Motion), output ownership, attribution, and legal redistribution in a public Git repo. "Open weights" is not open source. Never commit Unity Asset Store packages or Mixamo files unless an ADR proves a compliant workflow.
3. **Personal identity only.** Use only personal GitHub account `paul-ber`. Never reference or commit work accounts, work orgs, personal emails, local user paths, hostnames, secrets, or machine serials.
   - Always check `gh auth status` (`paul-ber` active) before GitHub operations.
   - Use HTTPS remotes authenticated via `gh auth git-credential`, never SSH.
   - Local git config only (never global): `user.name = "Paul"`, `user.email = "95321894+paul-ber@users.noreply.github.com"`, `core.hooksPath = .githooks`. Run `./scripts/configure-git-local`.
   - All authors and ordinary committers must use the personal noreply address. For an owner-authored PR from this repo, use `gh pr merge --squash --admin --match-head-commit <reviewed-sha> --author-email 95321894+paul-ber@users.noreply.github.com --subject "<title> (#<PR number>)"`. Only a verified GitHub-signed single-parent merge into main (or historical develop merges) by the owner may use GitHub as committer. See `scripts/check-commit-identity`. Unavailable verification fails the check.
   - Never register self-hosted CI runners on this public repo.
4. **Approval gates & human judgment.**
   - Paul approved Gate 2 and delegated PR code review and merging to the coding agent. Review the diff, verify the task criteria and passing checks, and squash-merge the reviewed PR into `main` (using repo admin bypass when checks pass). Never bypass failed checks. Keep branches unless Paul authorizes deletion.
   - Paul retains game-direction decisions, new dependency approvals, license acceptance and release publication.
   - Ask Paul before: creating accounts, adding third-party runtime dependencies, accepting licenses, publishing outside the repo (including publishing a GitHub Release), deleting files/branches, force-pushing, or touching any repo other than `paul-ber/nachos-rumble`.
   - `paul-ber/projetS2` is strictly read-only; never port its code.
5. **Evidence over summaries.** Every check is `passed`, `failed`, `blocked`, or `inconclusive`. Missing evidence means unverified. Never weaken a test, analyzer, or threshold to force green CI.

## Repository Layout

- `game/` — Unity 6.7 LTS (`6000.7.0f1`) URP project (Force Text, Visible Meta Files, Assembly Definitions everywhere).
  - `game/Assets/Scripts/` — Runtime C# code (plain-C# simulation separated from Unity presentation).
  - `game/Assets/Editor/` — Code-first scene/prefab generators, `AssetPostprocessor` enforcers, validators, build scripts.
  - `game/Assets/Tests/EditMode/` & `game/Assets/Tests/PlayMode/` — Unity Test Framework suites.
  - `game/Assets/Scenes/` — Minimal scenes; `Bootstrap.unity` is code-generated.
- `docs/` — System of record (`STATUS.md`, `00-intent/`, `research/`, `adr/`, `design/`, `roadmap.md`, `backlog/`).
- `scripts/` — Single-command wrappers for compile, test, build, lint, format, smoke, and hygiene.
- `tools/` — Standalone helper scripts/configs (Blender CLI pipelines, MCP config templates).
- `assets/manifest.yaml` — Mandatory provenance/license/redistribution manifest for every committed binary asset.
- `assets-src/` — Editable source assets tracked in LFS when small; keep heavy masters in `assets-src/heavy-masters/` (gitignored).
- `.githooks/` — Deterministic pre-commit and pre-push guardrails.
- `.agents/skills/` — Advisory repo skills (`write-adr`, `write-feature-design`, `unity-verify`, `import-asset`, `add-console-command`, `cut-release`).
- `.github/` — Pinned GitHub Actions workflows (`ci-fast.yml`, `ci-unity.yml`, `release-draft.yml`, `codeql.yml`), Dependabot, PR/issue templates.

## Code-First Unity Rules

- Keep scenes nearly empty with a single bootstrap entry point (`Bootstrap.unity`).
- Generate prefabs and scenes from code/data via Editor scripts wherever practical.
- Put all tunables in `ScriptableObject` assets or JSON files — no magic constants in MonoBehaviours.
- **Never hand-write GUIDs or hand-edit generated serialized YAML** when a script can produce it. Always let Unity generate `.meta` files.
- Generated serialized files protected by `scripts/check-generated-files`:
  - `game/Assets/Scenes/Bootstrap.unity`
  - `game/Assets/Prefabs/Generated/**/*.prefab`
  - `game/Assets/Scenes/Generated/**/*.unity`
- Use **UI Toolkit** (`UXML`/`USS`) rather than uGUI, and the **Input System** `.inputactions` asset for input.
- Use hand-written **URP HLSL shaders** rather than Shader Graph unless an ADR justifies otherwise.
- Use code-driven animation via **Playables API** + **Animation Rigging**, avoiding sprawling Animator graphs.
- Enforce texture/mesh/audio import settings deterministically via `AssetPostprocessor` scripts.
- Use **Assembly Definitions (`.asmdef`)** everywhere; keep simulation assemblies free of Unity presentation dependencies where practical.
- Treat `Microsoft.Unity.Analyzers` warnings as errors in all project-owned assemblies.

## Day-One Commands & Healthy Output Examples

| Purpose | Command | Healthy Output |
| --- | --- | --- |
| Configure local git & hooks | `./scripts/configure-git-local` | `PASS: local git config set for Paul (...), hooks=.githooks, HTTPS via gh.` |
| Format C# | `./scripts/format` | `PASS: CSharpier format clean (N C# file(s)).` |
| Fast-tier lint (no Unity/LFS) | `./scripts/lint` | `PASS: all fast-tier lint checks succeeded.` |
| Asset & license check | `./scripts/asset-hygiene` | `PASS: asset-hygiene clean (X Unity files, Y .meta files, Z manifest-verified LFS binaries).` |
| Commit identity check | `./scripts/check-commit-identity --local` | `PASS: local commit identity matches approved noreply email (...).` |
| Bootstrap Unity `.meta` + scene | `./scripts/bootstrap-unity-project` | `PASS: Unity project bootstrapped (.meta files and Bootstrap.unity generated).` |
| Headless compile + analyzers | `./scripts/compile` | `PASS: Unity headless compile succeeded (0 compiler/analyzer errors).` |
| EditMode tests | `./scripts/test editmode` | `PASS: EditMode tests result=Passed total=N passed=N failed=0 skipped=0` |
| PlayMode tests | `./scripts/test playmode` | `PASS: PlayMode tests result=Passed total=N passed=N failed=0 skipped=0` |
| Build player | `./scripts/build <windows\|linux\|macos>` | `PASS: Unity build for <target> succeeded -> builds/<target>` |
| Smoke match (Phase 0 stub) | `./scripts/smoke` | `PASS (STUB — Phase 0): smoke harness wired...` |

## Branching & Verification Path

- `main` = protected integration trunk (pull requests required; repo admin may bypass when merging).
- `release` = protected fast-forward release channel updated from `main` via `.agents/skills/cut-release/SKILL.md` (`./scripts/publish-release --publish`, with optional `--tag` for `vX.Y.Z` draft GitHub Releases).
- Short-lived `feat/*`, `fix/*`, `docs/*`, and `chore/*` branches squash-merged directly into `main`.
- `spike/*` branches = throwaway design prototypes; never merged (record findings in ADRs).
- **Before opening any PR:** run `./scripts/lint`, and for any `game/` change run `./scripts/compile` + `./scripts/test editmode` (+ `playmode` if applicable), then fill the PR template's Acceptance Criteria -> Evidence table.

## Common Mistakes to Avoid

- Hand-creating `.meta` files or fabricating 32-hex GUIDs (breaks Unity references; run Unity via `scripts/bootstrap-unity-project`).
- Committing a binary asset without adding it to `.gitattributes` (LFS) and `assets/manifest.yaml`.
- Editing `game/Assets/Scenes/Bootstrap.unity` or `Generated/` prefabs by hand instead of updating the generator script.
- Using `git` without running `./scripts/configure-git-local` first (can inherit global work email or signing keys).
- Pulling LFS binaries in fast-tier CI jobs (wastes the 10 GiB/month GitHub Free LFS bandwidth cap).
- Leaving `docs/STATUS.md` stale or forgetting the required `Sources / Assumptions / Open Questions / Confidence` footer on research/ADR docs.

## Deeper Docs

- Project state & blockers: [`docs/STATUS.md`](docs/STATUS.md)
- Architecture Decision Records: [`docs/adr/`](docs/adr/)
- Tooling & LFS quota strategy: [`docs/research/tooling.md`](docs/research/tooling.md)
- Game direction study: [`docs/research/game-direction.md`](docs/research/game-direction.md)
- Vision & Gate 1 packet: [`docs/00-intent/`](docs/00-intent/)
