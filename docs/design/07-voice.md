# 07 · Contextual dialogue and subtitles

**Size M** · Narrative audio · [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md), [ADR-0008](../adr/0008-audio-stack.md)

## Player-experience goal

Let an occasional dry reaction land without talking over friends.

## Approach and rejected alternatives

Build the first pass as timed, subtitled lines. Example beats are a relieved “¡Uy, por poquito!”, an incredulous “Who ate my taco?” and a quiet “Best of three?” after a second loss. The humor is in the timing. Use an original Mexican-accented performance or licensed stock synthesis only after the [audition](../adr/0012-content-generation-voice-and-sfx.md). Skip forced accents and live neural inference.

An existing public video can inform pacing. Do not extract audio, recreate its speaker or treat its availability as consent. If a stock candidate clears the preset and output checks, render offline on the Mac, trim and level-match two takes per cue, test in context, then record only approved clips in the manifest.

## Data structures and tunables

VoiceSet maps character, locale, event and context predicate to weighted line IDs, subtitle keys, duration and optional clip. Priority is objective, round result, reaction, idle. Allow one active line, a four-second shared gap, twelve seconds per character and no repeat among the last three when alternatives exist. Drop stale low-priority lines. Voice volume and subtitle visibility are independent.

## Network implications

Use confirmed simulation events and a seeded choice locally. Share event IDs only. Language, text and clips stay client-side. A missing recording still shows the localized subtitle.

## Performance budget

Reserve **0.03 ms** main-thread time per frame, **12 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Original writing. No paid service. Stock Kokoro is a possible local timing reference under ADR-0012, with per-preset review before use. No model, sample or speaker approved here. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[VOX1](../backlog/VOX1.md)** · A seeded event burst honors priority, expiry, four-second spacing and the three-line history. Muted dialogue and missing clips still display enabled subtitles.
- [playtest] **[VOX2](../backlog/VOX2.md)** · Four players identify the speaker and event for at least five of six cues with audio disabled. No line obscures a draft choice.
- [local] **[VOX3](../backlog/VOX3.md)** · Compare two authorized takes per situation at matched loudness in quiet and busy mixes. Record accent, clarity and timing feedback. Import only owner-approved takes with documented rights.

## Risks

Too many lines bury the draft cue. Accent quality cannot be inferred from language support.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md), [ADR-0008](../adr/0008-audio-stack.md)

## Assumptions

No volunteer or final voice has been selected.

## Open Questions

Will English with short Spanish reactions read naturally in a busy match?

## Confidence

High for subtitle fallback. Voice quality is unverified and casting stays deferred.
