# ADR-0008: Audio Engine and Spatialization Stack

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is a cross-desktop (Windows, macOS Apple Silicon, Linux) multiplayer shooter built in Unity 6.7 LTS under a permanent €0 budget and hosted in a public GitHub monorepo. Competitive shooter audio requires crisp, low-latency weapon shots, directional footsteps, occlusion/reverb cues, hit-confirmation feedback, and voice barks.

Because the repository is public and code-first, two constraints heavily shape the audio decision:
1. **Public-repo redistribution:** Any middleware SDK binaries, authoring tools, or libraries checked into the repository must be legally redistributable under open-source or explicitly permissive terms.
2. **Agent-friendly workflow:** Audio routing, sound variations, volume curves, and mixes must be authored and diffed cleanly in text-based formats (JSON, ScriptableObjects, C#) rather than locked inside opaque proprietary binary bank editors.

## Decision Criteria

1. **Permanent €0 cost:** Free forever for indie/commercial releases in the EU (France) with zero revenue-cap cliff or per-title fee risk.
2. **Public-repo redistribution safety:** Must never require committing proprietary SDK binaries under an EULA that forbids public redistribution.
3. **Spatial audio quality:** Reliable 3D HRTF spatialization, attenuation, and occlusion/reverb for competitive desktop play (Windows, macOS, Linux).
4. **Code-first & agent-friendliness:** Text-based sound manifests and mixing rules; no mandatory external GUI studio that outputs opaque binary `.bank` / `.bnk` files.
5. **WebGL compatibility:** Must clearly identify any platform restriction and avoid locking out a future WebGL build.

## Options Evaluated

### 1. Unity Built-in Audio (`AudioSource` + `AudioMixer`) + Steam Audio (`v4.8.1`) on Desktop
- **License & Cost:**
  - Unity Built-in Audio: Included with Unity 6.7 LTS (€0 under Unity Personal).
  - Steam Audio `v4.8.1`: **Apache-2.0**, €0 permanently, commercial use permitted worldwide including the EU ([Steam Audio repository](https://github.com/ValveSoftware/steam-audio), [Steam Audio LICENSE.md](https://github.com/ValveSoftware/steam-audio/blob/master/LICENSE.md)).
- **Public-Repo Redistribution:** Permitted under Apache-2.0 (preserving license and NOTICE files). To keep git bloat low, native binaries should ideally be fetched via a reproducible setup/CI script or Unity package reference rather than committed directly, though Apache-2.0 legally permits vendoring if needed.
- **Desktop Platform Support & Apple Silicon Caveat:**
  - Steam Audio's general SDK lists Windows, Linux, macOS, Android, and iOS, and Valve announced Apple Silicon macOS support in `4.1.4` ([Valve 4.1.4 announcement](https://steamcommunity.com/app/596420/discussions/0/3397428060598868983/)).
  - **Important caveat:** Steam Audio's Unity integration Getting Started page still lists macOS as **64-bit Intel** and its Unity build-instructions page lists macOS under `x64` ([Steam Audio Unity Getting Started](https://valvesoftware.github.io/steam-audio/doc/unity/getting-started.html), [Steam Audio Unity Build Instructions](https://valvesoftware.github.io/steam-audio/doc/unity/build-instructions.html)). The `4.8.1` Unity package does not explicitly certify Unity 6.7 or document universal/arm64 macOS dylib packaging; native Apple Silicon binaries must be verified upon download (and can be built from Apache-2.0 source if absent).
- **WebGL Impact:** **Steam Audio does NOT support Unity WebGL.** While Steam Audio `4.6.0` added experimental WebAssembly (Emscripten) build support for the C SDK, there is no supported Unity WebGL plugin ([Steam Audio releases](https://github.com/ValveSoftware/steam-audio/releases)). Unity 6.7 WebGL builds use the browser's Web Audio API, where `AudioMixer` supports only group volume (no DSP effects or other mixer properties) and browsers enforce autoplay-after-interaction rules ([Unity 6.7 Web Audio docs](https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/develop/audio)).
  - **Mitigation:** Wrapping all audio playback behind an `IAudioService` / `ISpatialAudioBackend` abstraction with `#if !UNITY_WEBGL` around Steam Audio components ensures a future WebGL build compiles cleanly and falls back to Unity's built-in 3D WebAudio panner.
- **Pros:**
  - Permanent €0 cost, Apache-2.0 open source, zero EULA/public-repo traps.
  - High-quality HRTF binaural spatialization, geometry-based occlusion, transmission, and reverb for desktop shooters.
  - Fully code-first: sound cues, pitch/volume randomization, cooldowns, and pooling live in JSON/ScriptableObject manifests and C#.
- **Cons:**
  - Lacks a DAW-like interactive music/adaptive-mixing authoring suite (acceptable for an arena shooter focused on SFX, footsteps, and lightweight music stems).
  - Requires validating Unity 6.7 + Apple Silicon `arm64` binary packaging during Mac bootstrap.

### 2. Unity Built-in Audio Only (`AudioSource` + `AudioMixer`)
- **License & Cost:** Included with Unity (€0 under Unity Personal).
- **Public-Repo Redistribution:** Zero third-party binaries; 100% public-repo safe.
- **WebGL Impact:** Works on WebGL with the documented Web Audio API limitations (volume-only `AudioMixer`, no mixer DSP effects, user-gesture unlock) ([Unity 6.7 Web Audio docs](https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/develop/audio)).
- **Pros:**
  - Zero native plugin complexity, zero Apple Silicon binary risk, simplest CI pipeline.
- **Cons:**
  - Unity's stock 3D panner lacks HRTF elevation cues and geometry-aware occlusion, reducing directional footstep and gunshot clarity in multi-level maps.

### 3. FMOD Studio / FMOD Engine (Indie License)
- **License & Cost:** Free only if total development budget is under **$600,000** AND developer annual gross revenue/funding is under **$200,000**; otherwise **$2,000 per game**. Requires project registration and an in-game FMOD credit line ([FMOD Licensing](https://www.fmod.com/licensing/), [FMOD Legal / EULA](https://fmod.com/legal)).
- **EU Validity:** Available commercially in the EU subject to EULA terms and revenue thresholds.
- **Public-Repo Redistribution:** **Disqualified.** FMOD's EULA prohibits redistributing FMOD SDK files (outside compiled FMOD Engine runtime libraries shipped inside a game application) and prohibits redistributing FMOD Studio. Even FMOD's official public `fmod-for-unity` GitHub repository distributes only C# glue code and requires downloading proprietary binaries separately ([FMOD Legal / EULA](https://fmod.com/legal), [FMOD Unity repo](https://github.com/fmod/fmod-for-unity)).
- **WebGL Impact:** FMOD supports HTML5/WebGL via its own runtime, but adds binary size and integration overhead.
- **Pros:**
  - Industry-standard adaptive audio, mixing, and profiling tools for dedicated sound designers.
- **Cons:**
  - Violates permanent €0 / no-revenue-cliff principle and cannot be cleanly bundled in a public GitHub monorepo.
  - Opaque binary `.bank` files and external FMOD Studio GUI authoring clash with code-first agent workflows.

### 4. Audiokinetic Wwise (Indie License)
- **License & Cost:** Free Indie license covers commercial projects with a production budget up to **$250,000** with **unlimited media assets** (the widely cited 200-asset cap applies to the non-commercial free trial, not the Indie license) ([Audiokinetic Wwise Pricing](https://www.audiokinetic.com/en/wwise/pricing/)). Licenses are title-specific.
- **EU Validity:** Available commercially in the EU subject to Audiokinetic's title license.
- **Public-Repo Redistribution:** **Disqualified.** Audiokinetic's SDK Agreement prohibits publishing or distributing SDK files except as expressly permitted (compiled into a shipping product), making it unsafe to commit Wwise SDK/runtime/authoring files to a public GitHub repo without explicit written permission ([Audiokinetic SDK Agreement](https://www.audiokinetic.com/download/documents/License_Agreements/Audiokinetic_SDK_Agreement_v3_2024-07-30.pdf)).
- **WebGL Impact:** Limited/non-standard compared to native desktop platforms.
- **Pros:**
  - Deepest enterprise audio profiling, dynamic mixing, and sound-design tooling.
- **Cons:**
  - Heavy binary footprint, proprietary authoring tool, opaque binary soundbanks, and public-repo redistribution restrictions make it incompatible with an agent-built public monorepo.

## Comparison Table

| Option | License & Cost (2026) | EU Commercial | Public Repo Safe | Code-First / Agent Friendly | WebGL Impact | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Unity Audio + Steam Audio `4.8.1` | Built-in + Apache-2.0 (€0) | Yes | Yes | High (JSON/SO manifests) | Fallback to Unity WebAudio | **Recommended** |
| Unity Built-in Audio Only | Built-in (€0) | Yes | Yes | High | Full (volume-only Mixer) | Fallback |
| FMOD Indie | Free <$200k rev / <$600k budget; else $2k/game | Yes (with credit/reg) | **No** (SDK EULA) | Low (binary `.bank` + GUI) | Supported via FMOD HTML5 | Rejected |
| Wwise Indie | Free <=$250k budget (unlimited assets) | Yes (title license) | **No** (SDK EULA) | Low (binary banks + GUI) | Limited | Rejected |

## Recommendation

Adopt **Unity Built-in Audio (`AudioSource` + `AudioMixer`) paired with Steam Audio `v4.8.1` (Apache-2.0) on desktop platforms**, behind a thin C# `IAudioService` and `ISpatialAudioBackend` abstraction.

Implementation blueprint:
1. **Data-driven sound catalog:** Define every weapon shot, reload, footstep surface, hitmarker, UI click, and voice bark in versioned JSON or `ScriptableObject` cue definitions (clip list, pitch/gain jitter, max polyphony, priority, spatial rolloff, occlusion mode).
2. **Pooled playback:** Pre-allocate a fixed pool of `AudioSource` voice objects on match load to guarantee zero per-shot GC allocations and deterministic voice stealing.
3. **Conditional Steam Audio integration:** Isolate Steam Audio spatializer/occlusion components in a dedicated desktop audio assembly guarded by `#if !UNITY_WEBGL && STEAM_AUDIO_ENABLED`. This guarantees that:
   - Desktop builds (Windows, macOS, Linux) get HRTF spatialization and geometry occlusion once verified.
   - If Apple Silicon `arm64` binaries need a local rebuild or if a future WebGL build is enabled, the game seamlessly falls back to Unity's built-in 3D audio without touching gameplay code.
4. **WebGL-ready mixer discipline:** Keep core volume routing (Master, SFX, Footsteps, UI, Music, Voice) on `AudioMixer` group volumes so a future WebGL build preserves mix balance even without mixer DSP effects.

## Consequences & Risks

- **Positive:** Permanent €0 cost; zero EULA or public-repo redistribution violations; text-diffable audio configuration ideal for coding agents; competitive HRTF/occlusion audio on desktop; WebGL remains unblocked.
- **Risks & Mitigations:**
  - *Steam Audio macOS Apple Silicon packaging uncertainty:* Verify whether the official `4.8.1` Unity package includes universal/`arm64` macOS `.bundle`/`.dylib` binaries during Mac bootstrap. If it ships `x86_64`-only, either compile `arm64` from Valve's Apache-2.0 source in CI or temporarily run Unity Built-in Audio on macOS Apple Silicon until compiled.
  - *Unity 6.7 LTS compatibility:* Steam Audio officially states Unity 2017.3+ without explicit Unity 6.7 certification. Run an early audio smoke test in `6000.7.0f1` covering spatialized playback, occlusion raycasts, and headless dedicated-server stripping (dedicated servers must disable audio initialization).
  - *No built-in interactive music sequencer:* Acceptable for an arena shooter; implement simple bar/stem crossfading in C# if dynamic match-state music is added later.

## Sources

- [Valve Steam Audio GitHub Repository (`v4.8.1`)](https://github.com/ValveSoftware/steam-audio)
- [Steam Audio Apache-2.0 License](https://github.com/ValveSoftware/steam-audio/blob/master/LICENSE.md)
- [Steam Audio Releases (`4.6.0` WebAssembly experimental, `4.8.1` latest)](https://github.com/ValveSoftware/steam-audio/releases)
- [Steam Audio Unity Getting Started (Platform Matrix)](https://valvesoftware.github.io/steam-audio/doc/unity/getting-started.html)
- [Steam Audio Unity Build Instructions](https://valvesoftware.github.io/steam-audio/doc/unity/build-instructions.html)
- [Steam Audio 4.1.4 Apple Silicon Announcement](https://steamcommunity.com/app/596420/discussions/0/3397428060598868983/)
- [Unity 6.7 Web Audio & AudioMixer Documentation](https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/develop/audio)
- [FMOD Licensing Page](https://www.fmod.com/licensing/)
- [FMOD Legal / EULA](https://fmod.com/legal)
- [FMOD for Unity GitHub Repository](https://github.com/fmod/fmod-for-unity)
- [Audiokinetic Wwise Pricing](https://www.audiokinetic.com/en/wwise/pricing/)
- [Audiokinetic SDK Agreement (v3, 2024-07-30)](https://www.audiokinetic.com/download/documents/License_Agreements/Audiokinetic_SDK_Agreement_v3_2024-07-30.pdf)

## Assumptions

- Audio assets (WAV/OGG/FLAC) will be stored in Git LFS (within GitHub Free LFS budgets) or generated procedurally/via open-licensed packs, with metadata in text manifests.
- Dedicated server builds will run with a null audio service (`NullAudioService`) so audio plugins are never loaded on headless Linux servers.

## Open Questions

- Does the official Steam Audio `4.8.1` Unity `.unitypackage` ship a native `arm64`/universal macOS library, or will we need a GitHub Actions macOS runner step to build the `arm64` library from Apache-2.0 source?
- Should we keep Steam Audio binaries out of git entirely via a pinned release download script in `scripts/`, or vendor the Apache-2.0 UPM package in `Packages/`?

## Confidence

**High (85%)** — FMOD and Wwise public-repo/EULA disqualifications and Steam Audio's Apache-2.0 license and WebGL gap are clearly verified. Confidence is capped at 85% until Steam Audio `4.8.1` is smoke-tested on Unity 6.7 LTS and macOS Apple Silicon `arm64`.
