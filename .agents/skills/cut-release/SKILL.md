---
name: cut-release
description: Prepare a semantic-versioned draft GitHub Release (vX.Y.Z) from main with per-platform zips, SHA-256 checksums, unsigned-build opening instructions, and release notes — never publishing without Paul.
---

# Skill: cut-release

Use this skill when preparing a release for playtesting or distribution.

## Rules & Steps

1. Confirm with Paul before tagging or creating any external release artifact.
2. Verify `develop` is green on both fast-tier and Unity-tier CI, and merge/fast-forward to `main` via PR.
3. Tag `main` with semantic version `vX.Y.Z` (local git identity verified via `./scripts/check-commit-identity --local`).
4. Pushing tag `vX.Y.Z` triggers `.github/workflows/release-draft.yml`, which:
   - Builds Windows, Linux, and macOS players on GitHub-hosted standard runners.
   - Packages per-platform zips and verifies every asset is strictly under GitHub's 2 GiB per-file limit.
   - Generates `SHA256SUMS.txt` and release notes from merged PRs.
   - Appends exact unsigned-build opening instructions for macOS Gatekeeper and Windows SmartScreen.
   - Creates a **DRAFT** GitHub Release (`gh release create --draft`).
5. **Never publish the draft release automatically.** Hand the draft URL to Paul for review and manual publication.
