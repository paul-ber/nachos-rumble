# Release Notes

Stable snapshots of Nachos Rumble 2 live on the `release` branch, not `main`. Merging a pull request into `main` does not publish a new release until the maintainer promotes `main` to `release`.

## How Releases Work

- `release.json` stores the current `version`, top-level `highlights`, and the full `history` list (oldest first).
- Each release has 1 to 3 plain-English highlights of at most 100 characters in `release.json`, and a full changelog in `release-notes/<version>.md`.
- Pushing an optional `v<version>` tag alongside `origin/release` triggers `.github/workflows/release-draft.yml` to build draft desktop zips when Unity CI is enabled.

## Publishing a Release

1. Run `./scripts/publish-release --draft <version>` on a clean `origin/main` checkout to list commits since `origin/release`.
2. Add `release-notes/<version>.md`, append the release entry to `history` in `release.json`, and add the link to the Index below.
3. Run `./scripts/publish-release --sync` and `./scripts/publish-release --check`.
4. Open a draft pull request to `main` containing only the release files.
5. After the pull request merges to `main`, run `./scripts/publish-release --publish` (or `--publish --tag` to also push `v<version>`) from a clean `main` checkout.

## Index

- [0.1.0](0.1.0.md)
