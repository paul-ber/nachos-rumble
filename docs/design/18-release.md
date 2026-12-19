# 18 · Packaging and playtester support

**Size M** · Release engineering · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md)

## Player-experience goal

Friends can verify a build, open it and report trouble with minimal setup.

## Approach and rejected alternatives

Use semantic version tags matching vX.Y.Z on commits reachable from main. Verify ancestry, build three clean players, check signatures as applicable, package, calculate SHA-256, generate merged PR notes and open a draft. Never auto-publish or distribute to a store. Fail closed if any platform, checksum or required package is missing. Keep the build version visible in the main menu.

**Opening a trusted build** · Download the matching zip and SHA256SUMS.txt from the same release. Compare the filename and digest before opening. Stop on mismatch or a warning about detected malware.

- **macOS** · Use `shasum -a 256 <zip>`, unzip in Finder and move NachosRumble.app to Applications. The build is ad-hoc signed and unnotarized. Try opening once. For an unidentified-developer warning on a trusted build, use System Settings → Privacy & Security → Open Anyway, confirm and authenticate if prompted. See [Apple](https://support.apple.com/en-us/102445).
- **Windows** · Use `Get-FileHash -Algorithm SHA256 <zip>` in PowerShell. Extract all files together and open NachosRumble.exe. If an unsigned reputation prompt appears for the verified build, select More info → Run anyway only if offered. Respect managed-device restrictions. See [Microsoft](https://support.microsoft.com/en-us/windows/security/windows-security/app-browser-control-in-the-windows-security-app).
- **Linux or Steam Deck** · Use `sha256sum <zip>` in Desktop Mode, extract, run `chmod +x NachosRumble.x86_64` if necessary, then `./NachosRumble.x86_64`.

In Pause, Copy Logs previews the last 200 sanitized events. Remove names, absolute paths, room codes, addresses and credentials. The tester chooses whether to paste into the issue template. Avoid automatic uploads.

## Data structures and tunables

BuildRecord holds version, SHA, platform, artifact name, byte size, digest, test summary and draft URL. Keep each zip below 2 GiB. The diagnostic ring stores event IDs and bounded messages. Format only on request.

## Network implications

Compare version and catalog fingerprints before joining. No reporting backend or network traffic from Copy Logs.

## Performance budget

Reserve **0.00 ms** main-thread time per frame, **4 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Standard hosted runners only. Retain test and integration artifacts for three days. Verify account quotas before tagging. Author owns project outputs and bundles required third-party notices. No paid signing or publishing service. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[BOOT2](../backlog/BOOT2.md)** · Publish all four workflows after personal workflow authorization. Verify fast and Unity checks on a real PR and three develop artifacts. Confirm both required checks are active on both protected branches.
- [local] **[REL1](../backlog/REL1.md)** · Build three local packages below 2 GiB each, verify executable names, ad-hoc Mac signature, extracted launches and SHA-256. A missing package fails the dry run.
- [CI] **[REL2](../backlog/REL2.md)** · Inject fake names, paths, addresses and join codes. None survive in the last 200 previewed events. Cancel changes neither clipboard nor network state.
- [local] **[REL3](../backlog/REL3.md)** · A dry run rejects a tag outside main and a corrupt zip. Valid fixtures produce three digests, notices, opening steps and merged PR notes without publishing.

## Risks

Missing executable bits, nested macOS signing problems and platform-dependent filenames need fresh-machine tests.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md)

## Assumptions

Paul reviews and publishes every release manually.

## Open Questions

Can friends on unmanaged machines follow these instructions without help?

## Confidence

Medium until package verification runs on each OS. No release has been published.
