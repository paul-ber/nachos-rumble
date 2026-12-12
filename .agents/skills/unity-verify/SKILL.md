---
name: unity-verify
description: Run deterministic local verification for Unity and C# changes (lint, compile, EditMode/PlayMode tests, missing-reference validation, and optional MCP screenshot inspection) and record structured evidence.
---

# Skill: unity-verify

Use this skill before opening a PR or marking any `game/` task complete.

## Verification Ladder (run in order)

1. `./scripts/lint` — CSharpier check, gitleaks, commit identity, asset-hygiene, generated-file guard.
2. `./scripts/compile` — headless Unity compile + `Microsoft.Unity.Analyzers` (warnings as errors) + `MissingReferenceValidator`.
3. `./scripts/test editmode` — plain-C# and Editor unit tests.
4. `./scripts/test playmode` — runtime scene/gameplay tests (when PlayMode tests exist or runtime behavior changed).
5. `./scripts/build <target>` — verify player packaging when build/shader/plugin configs changed.
6. Optional MCP check (when Unity Editor is open on macOS): read console for zero errors, enter Play mode, capture verification screenshot.

## Reporting Rule

Record every check explicitly as `passed`, `failed`, `blocked`, or `inconclusive` with exact command output / artifact path in the PR Acceptance Criteria -> Evidence table. Never weaken tests or analyzer rules to force a pass.
