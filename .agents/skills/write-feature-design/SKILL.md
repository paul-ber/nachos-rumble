---
name: write-feature-design
description: Author a feature design document in docs/design/ following the project's mandatory template, budgets, license checks, and tagged acceptance criteria.
---

# Skill: write-feature-design

Use this skill in Phase 3 (after Gate 1 approval) or when designing a new gameplay/platform feature.

## Required Sections

1. Header: Feature name, Size (`S` / `M` / `L`), Owner role, Linked ADRs.
2. **Player-Experience Goal** and **References** (linked docs/talks/games).
3. **Approach & Rejected Alternatives** (keep simulation separated from presentation in plain C# assemblies).
4. **Data Structures & Tunables** (ScriptableObjects/JSON schema, complexity notes where relevant).
5. **Network Implications** (authority, prediction, replication payload & bandwidth budget, local-only derivation).
6. **Performance Budget** (frame time ms, memory, draw calls, zero per-frame allocations in gameplay hot paths).
7. **Licenses & Free-Tier Terms** of every library, tool, or asset involved.
8. **Acceptance Criteria** — every item explicitly tagged `[local]`, `[CI]`, or `[playtest]`.
9. **Risks & Open Questions**.
10. Required footer: `Sources`, `Assumptions`, `Open Questions`, `Confidence`.

## Guardrail

Never write gameplay implementation code before Paul approves Gate 2 (`docs/design/gate-2-packet.md`).
