# ADR-0012: Content Generation Pipeline for Voice Barks and Sound Effects

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is an agent-built multiplayer shooter targeting Unity 6.7 LTS on a permanent €0 budget, developed on an Apple Silicon Mac in France (EU) and hosted in a public GitHub monorepo. Alongside the runtime audio engine decision in `docs/adr/0008-audio-stack.md`, the project needs a repeatable, legally clean, scriptable content pipeline for two categories of audio assets:

1. **Voice barks:** Short, punchy character callouts and damage/healing quips (for example, `"oh that hurts"`, `"I need a goddamn taco"`, reload warnings, and elimination reactions) with a natural Mexican accent. Audition English and short Mexican Spanish lines before choosing the final language mix.
2. **Sound effects (SFX):** Weapon fire, reloads, shell casings, directional footsteps, impact/hitmarker feedback, taco crunches, and UI clicks.

Because every committed game asset lives in a **public GitHub repository** and must remain safe for commercial distribution from France (EU) at €0 forever, three failure modes must be ruled out by design:

- **Code-vs-weights license mismatches:** Several open-source repositories publish MIT code alongside `CC-BY-NC` pretrained weights, which disqualifies them for commercial use.
- **Public-repo redistribution traps:** Royalty-free game audio bundles often allow shipping sounds inside a compiled game while prohibiting redistribution of raw or modified audio files in a public repository.
- **Consent and likeness violations:** Voice-cloning models make it trivially easy to imitate real people without authorization, creating ethical and legal liability.

## Decision Criteria

1. **Permanent €0 cost:** Zero recurring subscriptions, zero paid API tiers, and no commercial paywall cliff.
2. **EU territorial validity (France):** Must not carry territorial exclusions covering the European Union.
3. **Commercial use and public-repo redistribution:** Generated or sourced assets committed to `game/Assets/` must be legally usable in a commercial release and redistributable in a public GitHub repository without per-file attribution traps or non-commercial clauses.
4. **Apple Silicon Mac support:** Local generation and post-processing must run cleanly on Apple Silicon via MLX, PyTorch MPS, ONNX Runtime, or native ARM64 CPU, and post-processing/procedural scripts should also run headlessly on Linux ARM64 CI/dev hosts where possible.
5. **Agent-friendly repeatability:** Batch generation, normalization, trimming, and provenance logging must be driven by version-controlled scripts and manifests rather than opaque manual DAW projects.
6. **Strict voice-cloning ethics:** Real voices must never be cloned without explicit documented consent.

## Options Evaluated

### Voice Barks (TTS & Voice Synthesis)

| Tool / Model | Code License | Weights / Voice License | Cost | EU Valid | Commercial Use | Public-Repo Output Safe | Apple Silicon Support | Key Tradeoffs (Dec 2026) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Kokoro-82M** (via `mlx-audio` or `kokoro-onnx`) | MIT (`kokoro-onnx`) / MIT (`mlx-audio`) | **Apache-2.0** ([Kokoro-82M card](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/README.md)) | €0 | Yes | Yes | Yes | **Excellent** (native MLX via [MLX-Audio](https://github.com/Blaizzy/mlx-audio), ONNX CPU via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/blob/main/LICENSE)) | Very fast, tiny 82M footprint, supports 8 languages including English and French ([voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)). Limited emotional range/shouting control; non-English quality varies by voice. |
| **Chatterbox** (Resemble AI) | **MIT** ([repo](https://github.com/resemble-ai/chatterbox)) | **MIT** ([HF model card](https://huggingface.co/ResembleAI/chatterbox)) | €0 | Yes | Yes | Yes (note Perth watermark) | **Good** (official PyTorch MPS example in [example_vc.py](https://github.com/resemble-ai/chatterbox/blob/master/example_vc.py); community MLX/CoreML ports) | Built-in `exaggeration` emotion control and 23 languages including English and French ([mtl_tts.py](https://github.com/resemble-ai/chatterbox/blob/master/src/chatterbox/mtl_tts.py)). **Caveats:** Marked retired research / unmaintained as of August 2026; embeds Resemble AI's Perth watermark; MIT card does not make an express output-ownership grant. |
| **Piper** (`rhasspy/piper` vs `OHF-Voice/piper1-gpl`) | MIT (legacy `rhasspy/piper`) / **GPL-3.0-or-later** (`OHF-Voice/piper1-gpl`) | **Per-voice license** ([Piper licensing guide](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md)) | €0 | Yes | Voice-dependent | Voice-dependent (must audit each voice card) | **Excellent** (fast local ONNX CPU) | Ultra-fast CPU fallback, but OHF grants no blanket license for voices—each voice's training chain and license must be verified individually. Lower expressiveness for comedic/combat barks. |
| **Orpheus TTS** (`canopyai/Orpheus-TTS`) | **Apache-2.0** ([LICENSE](https://github.com/canopyai/Orpheus-TTS/blob/main/LICENSE)) | Apache-2.0 | €0 | Yes | Yes | Yes | Moderate (heavier LLM backbone; MLX/MPS possible on higher-RAM Macs) | Supports expressive paralinguistic cues (laughter, sighs, gasps), but heavier to run locally than Kokoro-82M. |
| **Nari Labs Dia (1.6B)** | **Apache-2.0** ([README](https://github.com/nari-labs/dia/blob/main/README.md)) | Apache-2.0 | €0 | Yes | Yes | Yes | Moderate (1.6B PyTorch model; slower on MPS/CPU) | Strong comedic dialogue and non-verbal delivery, but English-only and heavier than Kokoro-82M. |
| **Sesame CSM-1B** | **Apache-2.0** ([LICENSE](https://github.com/SesameAILabs/csm/blob/main/LICENSE)) | Apache-2.0 ([model page](https://huggingface.co/spaces/sesame/csm-1b)) | €0 | Yes | Yes | Yes | Moderate (1B model; MPS/MLX community ports) | Natural conversational prosody; primarily English-focused and heavier than Kokoro-82M. |
| **CosyVoice** (`FunAudioLLM/CosyVoice`) | **Apache-2.0** ([LICENSE](https://github.com/FunAudioLLM/CosyVoice/blob/main/LICENSE)) | Apache-2.0 ([repo](https://github.com/FunAudioLLM/CosyVoice)) | €0 | Yes | Yes | Yes | Moderate (heavier PyTorch stack) | Multilingual (9 common languages + 18+ Chinese dialects) and expressive, but heavier setup than Kokoro-82M. |
| **F5-TTS** (`SWivid/F5-TTS`) | MIT ([README](https://github.com/SWivid/F5-TTS)) | **CC-BY-NC-4.0** ([SHARED.md](https://github.com/SWivid/F5-TTS/blob/main/src/f5_tts/infer/SHARED.md)) | €0 | Yes | **No (NC)** | **No** | Good | **REJECTED.** Pretrained checkpoints are non-commercial (`CC-BY-NC-4.0`), despite the MIT code license. |
| **ElevenLabs (Free Tier)** | Proprietary SaaS | Proprietary Free Tier | €0 | Yes | **No** ([Billing docs](https://elevenlabs.io/docs/overview/administration/billing), [Use Policy](https://elevenlabs.io/use-policy)) | **No** | Cloud API | **REJECTED.** Free-plan generations are strictly non-commercial and require attribution; commercial use on a free plan is explicitly banned by ElevenLabs' Prohibited Use Policy. |

### Sound Effects (Libraries, Procedural Synthesis, CLI Tools, and Text-to-Audio)

| Source / Tool | License | Cost | EU Valid | Commercial Use | Public-Repo Redistribution | Apple Silicon / Headless Support | Assessment |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Kenney Audio Packs** (e.g. Interface Sounds, Impact Sounds) | **CC0 1.0** ([Kenney support](https://kenney.nl/support), [Interface Sounds](https://kenney.nl/assets/interface-sounds), [Impact Sounds](https://kenney.nl/assets/impact-sounds)) | €0 | Yes | Yes | **Yes** (no attribution required) | N/A (static WAV/OGG assets) | **ADOPTED** for UI clicks, hits, and clean baseline foley layers. |
| **Freesound (strictly filtered to `CC0 1.0`)** | Per-file (`CC0`, `CC BY`, `CC BY-NC` — [Freesound FAQ](https://freesound.org/help/faq/)) | €0 | Yes | **CC0 / CC-BY only** (`CC-BY-NC` banned) | **CC0 only** (preferred) | N/A (static WAV/OGG assets) | **ADOPTED with strict `CC0 1.0` filter.** `CC-BY-NC` is banned (non-commercial). `CC-BY` is disallowed by default to avoid fragile per-clip attribution obligations across forks and derivatives; any rare `CC-BY` exception requires an explicit entry in `assets/manifest.yaml` and `THIRD_PARTY_NOTICES.md`. |
| **Sonniss GDC Game Audio Bundles** | Sonniss GDC Bundle License v2.0 (effective 2026-08-27, [license](https://sonniss.com/gdc-bundle-license/)) | €0 | Yes | Yes (in compiled/finished projects) | **NO** | N/A | **REJECTED.** Version 2.0 explicitly prohibits publicly redistributing raw, modified, or redesigned sound files in a public repository, sample pack, or project template. Safe for closed-source builds, incompatible with a public GitHub monorepo. |
| **jsfxr / jfxr / sfxr** | Apache-2.0 ([mneubrand/jsfxr](https://github.com/mneubrand/jsfxr/blob/master/LICENSE.txt)) / Unlicense ([chr15m/jsfxr](https://github.com/chr15m/jsfxr/blob/master/UNLICENSE)); generated audio commercial & no-attribution ([jfxr FAQ](https://github.com/ttencate/jfxr)) | €0 | Yes | Yes | **Yes** | Runs everywhere (Node/browser/CLI) | **ADOPTED** for UI feedback, hitmarkers, pickups, and arcade accents. |
| **Python DSP Synthesis (`numpy`/`scipy`)** | BSD-3-Clause (`numpy`/`scipy`); scripts owned by repo | €0 | Yes | Yes | **Yes** (plain-text scripts in `tools/sfx/*.py`) | **Excellent** (Apple Silicon + Linux ARM64 headless) | **ADOPTED** for deterministic procedural layering (gunshot transients, sub-bass punches, shell clinks, taco crunch noise-bursts, UI sweeps). Zero LFS cost for source scripts. |
| **Audacity / SoX / FFmpeg** | Audacity: **GPLv3** ([LICENSE.txt](https://github.com/audacity/audacity/blob/master/LICENSE.txt)); SoX: GPL CLI / LGPL `libsox` ([SourceForge](https://sourceforge.net/projects/sox/)); FFmpeg: LGPLv2.1+ / GPLv2+ ([legal](https://ffmpeg.org/legal.html)) | €0 | Yes | Yes (tool outputs are user-owned per [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL)) | **Yes** (outputs only; do not vendor GPL binaries) | **Excellent** (native ARM64 via Homebrew / Linux packages) | **ADOPTED.** Use **FFmpeg** and **SoX** in headless scripts for peak/LUFS normalization, silence trimming, mono downmixing, and OGG/WAV encoding; use **Audacity** only for occasional interactive inspection or manual cleanup. |
| **Stable Audio Open 1.0** | **Stability AI Community License** ([model card](https://huggingface.co/stabilityai/stable-audio-open-1.0), [license text](https://huggingface.co/stabilityai/stable-audio-open-1.0/blob/refs/pr/61/LICENSE.md)) | €0 | Yes | Conditional (< US$1M aggregate revenue + mandatory registration + "Powered by Stability AI" notice) | Conditional | **Partial** (community MLX port only) | **REJECTED (aligned with ADR-0011).** The Stability AI Community License imposes mandatory commercial registration, a $1M revenue termination cap, and prominent "Powered by Stability AI" attribution—unnecessary legal friction when CC0 1.0 libraries + procedural DSP already cover 100% of shooter SFX. |
| **AudioGen (Meta AudioCraft)** | MIT code ([LICENSE](https://github.com/facebookresearch/audiocraft/blob/main/LICENSE)) / **CC-BY-NC-4.0 weights** ([model card](https://github.com/facebookresearch/audiocraft/blob/main/model_cards/AUDIOGEN_MODEL_CARD.md)) | €0 | Yes | **No (NC)** | **No** | Moderate | **REJECTED.** Model weights are non-commercial (`CC-BY-NC-4.0`). |
| **TangoFlux** | **Non-commercial research use only** ([model card](https://huggingface.co/declare-lab/TangoFlux)) | €0 | Yes | **No** | **No** | Moderate | **REJECTED.** Checkpoints are restricted to non-commercial research use. |
| **Make-An-Audio** | MIT code ([repo](https://github.com/Text-to-Audio/Make-An-Audio)) | €0 | Yes | Unclear output/training terms | Unclear | Moderate | **REJECTED.** Older architecture with no explicit output-ownership grant and weaker fidelity than CC0 + procedural + Stable Audio Open. |
| **ACE-Step 1.5** | Apache-2.0 repo ([GitHub](https://github.com/ACE-Music/ACE-Step)) / **MIT v1.5 model card** ([HF](https://huggingface.co/ACE-Music/Ace-Step1.5)) | €0 | Yes | Yes (v1.5 music outputs) | Yes (outputs) | Pending Mac check | **OPTIONAL (music stems only).** Not a primary SFX generator, but a clean MIT candidate if lightweight menu/lobby music loops are needed later. |

## Recommendation

Use local tools and original performances within the €0 budget.

### 1. Voice Barks Pipeline

Paul wants a believable, expressive Mexican accent. Casting is deferred. Start with subtitle timing and audition licensed stock voices later. A public video may inform direction, but it supplies no permission to sample, clone or redistribute a speaker. No speaker is currently available. If a volunteer joins, record original performances at €0. Obtain permission covering commercial use and public distribution of the edited clips, agree on credit, and keep personal records private. No performer or recording is secured yet. Recording permission does not authorize voice cloning.

**QT-3 listening test.** Audition the same character in three situations. Use two genuinely different takes per line, with matched playback volume and subtitles.

| Cue | Audition line | Direction |
| --- | --- | --- |
| Close call | “¡Uy, por poquito!” | Catch your breath, then laugh with relief. |
| Rematch | “Best of three?” | Quiet confidence after losing twice. |
| Between rounds | “Who ate my taco?” | Start curious. Let the accusation land on the last word. |

Listen blind both solo and against a busy match. Ask a Mexican Spanish speaker about phrasing and accent. Ask players to describe the emotion without seeing the direction. Record clarity, naturalness and timing separately. Keep a take only if Paul likes it, the words are clear, and listeners hear the intended emotion. Reject robotic cadence or caricature. If no take passes, use subtitles alone while auditioning alternatives.

Use stock Kokoro clips only as a local timing baseline. The candidate table describes tools to evaluate. No listed voice has demonstrated the requested accent. A synthetic take needs the same listening test and a separate check of the specific preset, weights, output terms, EU use and public redistribution before import.

- **Disqualified:** **ElevenLabs Free Tier** (non-commercial + attribution required) and **F5-TTS** (`CC-BY-NC-4.0` weights) are permanently banned from the pipeline. **Piper** is allowed only as a headless CPU prototyping fallback if each voice's individual model card is verified commercial-safe and public-repo-safe.

### 2. Enforceable Voice-Cloning Consent & Ethics Policy

1. **Zero unauthorized cloning:** Cloning any real person's voice (celebrity, streamer, voice actor, friend, or public figure) without explicit, documented written consent is strictly prohibited.
2. **Synthetic auditions** use non-cloned stock presets. Keep voice references and raw recording sessions out of the public project.
3. **Manifest per clip.** Record the source, permission or license, credit, approved use and `cloning_used: false`. Use a public-safe performer credit or the exact model and preset. The hygiene script checks general manifest fields. Reviewers must verify the voice-specific details and consent manually.

### 3. Sound Effects (SFX) Pipeline

- **Primary (core shooter & UI SFX):**
  1. **CC0 1.0 curated libraries:** **Kenney** audio packs + **Freesound** clips strictly filtered to **CC0 1.0** (never `CC-BY-NC`; avoid `CC-BY` to keep public-repo redistribution frictionless).
  2. **Procedural synthesis:** Version-controlled Python DSP scripts (`tools/sfx/*.py` using Python stdlib or `numpy`/`scipy`) and **jsfxr/jfxr** presets for gunshots, hitmarkers, shell clinks, taco crunches, and UI clicks. Scripts live in plain git (kilobytes, diffable, zero LFS cost) and regenerate clean game-ready audio deterministically.
  3. **Headless post-processing:** **FFmpeg** and **SoX** CLI scripts normalize all clips (`-14 LUFS` target for voice/UI, `-1 dBTP` peak ceiling for gunshots), trim leading/trailing silence (`< 5 ms` attack latency for gunshots and footsteps), downmix 3D-spatialized SFX and voice barks to **mono** (required by Unity + Steam Audio HRTF per `docs/adr/0008-audio-stack.md`), and encode game-ready `.ogg` (Vorbis quality 5–6) or trimmed 16-bit PCM `.wav` for ultra-short transients.
- **Disqualified:** **Stable Audio Open 1.0** (Stability AI Community License requires commercial registration, $1M revenue cap, and prominent `"Powered by Stability AI"` notice—rejected to match `docs/adr/0011-content-generation-3d-and-2d.md`), **Sonniss GDC Bundles** (v2.0 forbids public-repo redistribution of audio files), **AudioGen** (`CC-BY-NC-4.0` weights), and **TangoFlux** (non-commercial research only).

### 4. Repository & Git LFS Audio Hygiene

- Store uncompressed multi-track project files and raw long takes in gitignored `assets-src/heavy-masters/audio/` (backed up externally by Paul), never in Git LFS.
- Commit only trimmed, normalized, game-ready clips under `game/Assets/Audio/` (tracked by Git LFS) plus procedural generator scripts under `tools/sfx/` (plain git).
- Keep total committed audio well inside the **400 MiB** combined budget (250 MiB SFX/music + 150 MiB voice barks) defined in `docs/research/tooling.md`.

## Consequences

- **Release condition.** Verify zero cost, EU use, commercial rights and public redistribution for each approved clip.
- **Positive:** Procedural Python DSP scripts and FFmpeg/SoX normalization run headlessly on both macOS Apple Silicon and Linux ARM64, enabling rapid iteration and automated hygiene checks.
- **Negative / Tradeoffs:** Excluding Sonniss GDC and ElevenLabs Free requires more intentional curation of CC0 Freesound layers and tuning of open TTS models (Kokoro/Chatterbox/Orpheus) to reach punchy comedic shooter quality.
- **WebGL impact:** Mono OGG Vorbis / WAV assets work cleanly in both desktop (Unity + Steam Audio) and a future Unity WebGL build (Web Audio API); nothing in this content pipeline blocks WebGL.

## Sources

- [Kokoro-82M Model Card (Apache-2.0)](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/README.md)
- [Kokoro-82M Voice List (English, French, and 6 other languages)](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)
- [MLX-Audio Repository (Apple Silicon MLX TTS)](https://github.com/Blaizzy/mlx-audio)
- [kokoro-onnx License (MIT wrapper)](https://github.com/thewh1teagle/kokoro-onnx/blob/main/LICENSE)
- [Resemble AI Chatterbox Repository (MIT, retired research Aug 2026)](https://github.com/resemble-ai/chatterbox)
- [Resemble AI Chatterbox Hugging Face Model Card (MIT, exaggeration, Perth watermark)](https://huggingface.co/ResembleAI/chatterbox)
- [Chatterbox Multilingual Language List](https://github.com/resemble-ai/chatterbox/blob/master/src/chatterbox/mtl_tts.py)
- [Chatterbox Official PyTorch MPS Example](https://github.com/resemble-ai/chatterbox/blob/master/example_vc.py)
- [OHF-Voice Piper Licensing Guidance (GPL-3.0-or-later engine, per-voice licenses)](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md)
- [Legacy rhasspy/piper License (MIT)](https://github.com/rhasspy/piper/blob/main/LICENSE.md)
- [Orpheus TTS License (Apache-2.0)](https://github.com/canopyai/Orpheus-TTS/blob/main/LICENSE)
- [Nari Labs Dia README (Apache-2.0, 1.6B English)](https://github.com/nari-labs/dia/blob/main/README.md)
- [Sesame CSM-1B License (Apache-2.0)](https://github.com/SesameAILabs/csm/blob/main/LICENSE)
- [CosyVoice License (Apache-2.0)](https://github.com/FunAudioLLM/CosyVoice/blob/main/LICENSE)
- [F5-TTS Pretrained Model Cards (CC-BY-NC-4.0)](https://github.com/SWivid/F5-TTS/blob/main/src/f5_tts/infer/SHARED.md)
- [ElevenLabs Billing Documentation (Free plan non-commercial + attribution)](https://elevenlabs.io/docs/overview/administration/billing)
- [ElevenLabs Prohibited Use Policy (No commercial use on Free plan)](https://elevenlabs.io/use-policy)
- [Kenney Support & CC0 License](https://kenney.nl/support)
- [Kenney Interface Sounds (CC0)](https://kenney.nl/assets/interface-sounds)
- [Kenney Impact Sounds (CC0)](https://kenney.nl/assets/impact-sounds)
- [Freesound FAQ (CC0, CC BY, CC BY-NC)](https://freesound.org/help/faq/)
- [Sonniss GDC Game Audio Bundle License v2.0 (effective 2026-08-27)](https://sonniss.com/gdc-bundle-license/)
- [mneubrand/jsfxr License (Apache-2.0)](https://github.com/mneubrand/jsfxr/blob/master/LICENSE.txt)
- [chr15m/jsfxr Unlicense](https://github.com/chr15m/jsfxr/blob/master/UNLICENSE)
- [jfxr FAQ (Generated audio commercial & no attribution)](https://github.com/ttencate/jfxr)
- [Audacity License (GPLv3)](https://github.com/audacity/audacity/blob/master/LICENSE.txt)
- [GNU GPL FAQ — Output Ownership](https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL)
- [SoX Project License (GPL CLI / LGPL libsox)](https://sourceforge.net/projects/sox/)
- [FFmpeg Legal & Licensing](https://ffmpeg.org/legal.html)
- [Stable Audio Open 1.0 Model Card](https://huggingface.co/stabilityai/stable-audio-open-1.0)
- [Stability AI Community License Text](https://huggingface.co/stabilityai/stable-audio-open-1.0/blob/refs/pr/61/LICENSE.md)
- [Community MLX Conversion for Stable Audio Open 1.0](https://huggingface.co/jasonvassallo/mlx-stable-audio-1.0)
- [Meta AudioGen Model Card (CC-BY-NC-4.0 weights)](https://github.com/facebookresearch/audiocraft/blob/main/model_cards/AUDIOGEN_MODEL_CARD.md)
- [TangoFlux Model Card (Non-commercial research only)](https://huggingface.co/declare-lab/TangoFlux)
- [ACE-Step 1.5 Model Card (MIT)](https://huggingface.co/ACE-Music/Ace-Step1.5)

## Assumptions

Ship prerecorded audio. The proposed English and Mexican Spanish mix is subject to the audition. No hosted voice service is required.

## Open Questions

Which performance sounds natural to Paul and players? Which language mix works best with subtitles? Can a volunteer grant the necessary permissions?

## Confidence

The voice direction is confirmed. Delivery, casting, accent quality and Mac inference performance remain untested.
