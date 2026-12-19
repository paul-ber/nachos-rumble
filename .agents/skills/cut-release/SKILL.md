---
name: cut-release
description: Cut and publish a Nachos Rumble 2 release by drafting validated release notes in a PR to main, then fast-forwarding origin/release (and optionally pushing vX.Y.Z for a draft GitHub Release) after merge and owner approval.
---

# Skill: cut-release

Cut and publish a Nachos Rumble 2 release in `paul-ber/nachos-rumble`. Stable game snapshots track `origin/release`, not `origin/main`. Every release has two phases: open a draft release PR against `main`, then fast-forward `origin/release` only after the PR merges and the owner explicitly approves publishing.

## Guardrails

- Never run `./scripts/publish-release --publish` without explicit owner approval after the release PR is merged to `main`.
- Never force-push or rewrite history on `main` or `release`.
- Never bundle gameplay, code, or asset changes into a release PR. Include only `release.json`, `release-notes/<version>.md`, and `release-notes/README.md`.
- Never publish a GitHub Release automatically. Draft releases stay in draft until the owner publishes them.
- Always confirm `gh auth status` shows `paul-ber` active and `./scripts/check-commit-identity --local` passes before committing or pushing.

## Step 1: Preflight

1. Confirm personal GitHub CLI auth (`paul-ber` active) and local commit identity:
   ```bash
   gh auth status
   ./scripts/check-commit-identity --local
   ```
2. Fetch `origin/main` and `origin/release` and create a clean isolated worktree from `origin/main`:
   ```bash
   git fetch origin main
   git fetch origin +refs/heads/release:refs/remotes/origin/release
   git worktree add --detach /tmp/nr-release-draft origin/main
   cd /tmp/nr-release-draft
   ```
   Verify the working tree is clean (`git status --porcelain` returns empty output).

## Step 2: Gather Changes and Pick the Next Version

1. Inspect commits between `origin/release` and `origin/main`:
   ```bash
   git log --no-merges --format='- %h %s' origin/release..HEAD
   ```
   If there are no commits since `origin/release`, stop and report that there is nothing new to release.
2. Pick the next `X.Y.Z` semantic version strictly greater than `version` in `release.json`:
   - Bump `patch` (`0.1.0` -> `0.1.1`) for fixes and maintenance.
   - Bump `minor` (`0.1.0` -> `0.2.0`) for new playable features, maps, or assets.
   - Bump `major` (`0.1.0` -> `1.0.0`) for major milestones or breaking changes.
3. Run the draft helper:
   ```bash
   ./scripts/publish-release --draft <next-version>
   ```

## Step 3: Draft Release Notes and Validate

1. Create a release branch from `origin/main`:
   ```bash
   git checkout -b chore/release-<next-version>
   ```
2. Append a new entry to the end of `history` in `release.json` (oldest entries stay first):
   ```json
   {
     "version": "<next-version>",
     "highlights": [
       "Short user-facing change in plain English."
     ]
   }
   ```
   Highlight rules:
   - 1 to 3 items.
   - Each item is a single line of at most 100 characters.
   - Plain English with no em dashes.
3. Write `release-notes/<next-version>.md` covering what changed, why it matters, and any player or setup notes.
4. Add `- [<next-version>](<next-version>.md)` to the `## Index` list in `release-notes/README.md`.
5. Sync and validate the manifest and fast-tier lint checks:
   ```bash
   ./scripts/publish-release --sync
   ./scripts/publish-release --check
   ./scripts/lint
   ```

## Step 4: Open a Draft Release PR and Stop

1. Stage and commit only the three release files:
   ```bash
   git add release.json release-notes/<next-version>.md release-notes/README.md
   git commit -m "Release <next-version>"
   ```
2. Push the branch and open a draft PR targeting `main`:
   ```bash
   git push -u origin chore/release-<next-version>
   gh pr create --draft \
     --repo paul-ber/nachos-rumble \
     --base main \
     --head chore/release-<next-version> \
     --title "Release <next-version>" \
     --body-file <body-file>
   ```
3. Verify the PR diff touches only the release files:
   ```bash
   gh pr diff <pr-number> --repo paul-ber/nachos-rumble --name-only
   ```
4. Report the PR URL, version, highlights, and release notes to the owner. Stop here and wait for both:
   - The release PR is merged into `main`.
   - The owner explicitly approves publishing `origin/release` (and confirms whether to also push tag `v<next-version>` for draft desktop player zips).

## Step 5: Publish `origin/release`

Run this step only after the release PR is merged to `main` and the owner explicitly approves publishing.

1. Prepare a clean checkout on `main` at `origin/main` (use a temporary worktree or clone if `main` is already checked out elsewhere):
   ```bash
   git fetch origin main
   git worktree add /tmp/nr-release-publish main
   cd /tmp/nr-release-publish
   git pull --ff-only origin main
   ```
2. Validate and fast-forward `origin/release`:
   ```bash
   ./scripts/publish-release --check
   ./scripts/publish-release --publish
   ```
   Pass `--tag` (`./scripts/publish-release --publish --tag`) only when the owner wants to tag `v<next-version>` and trigger `.github/workflows/release-draft.yml` for draft per-platform builds.

## Step 6: Post-Publish Verification

1. Confirm `origin/release` matches `origin/main`:
   ```bash
   git ls-remote origin refs/heads/main refs/heads/release
   ```
2. Remove temporary worktrees (`/tmp/nr-release-draft`, `/tmp/nr-release-publish`).
3. If `--tag` was used, share the draft GitHub Release URL with the owner and never publish it automatically.
