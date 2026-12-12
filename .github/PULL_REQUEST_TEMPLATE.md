## Summary

- **Design doc:** `docs/design/...` (or `N/A — Phase 0/1/2`)
- **Backlog task:** `docs/backlog/...` (or `N/A`)
- **ADRs referenced:** `docs/adr/...`

What changed and why:

## Acceptance Criteria -> Evidence

Every check must be recorded as `passed`, `failed`, `blocked`, or `inconclusive` with concrete evidence.

| Criterion | Tag | Status | Evidence (command / output / artifact) |
| --- | --- | --- | --- |
| Fast-tier lint clean (`./scripts/lint`) | `[CI]` | | |
| Unity headless compile + analyzers (`./scripts/compile`) | `[CI]` | | |
| EditMode / PlayMode tests (`./scripts/test ...`) | `[CI]` | | |
| Feature-specific criterion | `[local]` / `[playtest]` | | |

## Public Repo, License & Cost Checklist

- [ ] Zero secrets, personal emails, local user paths, or work references.
- [ ] Authors and ordinary committers use `95321894+paul-ber@users.noreply.github.com`. GitHub squash merges must pass the signed PR check.
- [ ] Any new binary asset is tracked in Git LFS and logged in `assets/manifest.yaml` with `commercial_use: true`, `eu_valid: true`, and `redistributable_public_repo: true`.
- [ ] Any new third-party dependency has an approved ADR (€0 permanently).
- [ ] `docs/STATUS.md` updated if phase/blockers changed.
