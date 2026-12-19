# 12 · Sound events and mixing

**Size M** · Audio · [ADR-0008](../adr/0008-audio-stack.md), [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md)

## Player-experience goal

A player can locate the next event in a busy plaza without missing a round change.

## Approach and rejected alternatives

Use an AudioMixer with Master, Music, UI, World, Dialogue and Effects groups. World splits into Steps, Ambience and Actions. Route action tails and impacts to Effects. Duck music briefly under dialogue and use snapshots for lobby, match, pause and results. Begin with distance attenuation, stereo panning and a smoothed obstruction low-pass. Test Steam Audio later only if measured localization warrants CPU and dependency cost. Avoid baking sound banks into each iteration.

## Data structures and tunables

EventSpec stores variants, bus, priority, distance curve, cooldown, gain range, spatial blend, surface and voice limit. Reserve four of 32 pooled voices for interface and round cues. Steal the quietest lower-priority voice. Limit obstruction queries to four per frame.

| Family | M1 cue IDs | Treatment |
| --- | --- | --- |
| UI | focus, accept, back, invalid, copy, join, leave, ready | Dry stereo, short repeat guard |
| Round | countdown, start, warning, end, win, loss, rematch | Reserved, readable over music |
| Draft | offer, select, confirm, timeout, activate, clear | Local selection, shared resolution |
| Movement | walk, run, crouch, jump, land, slide, fall, respawn | Material variations and spatial distance |
| Items | equip, stow, draw, use, empty, reload, inspect, zoom, tail | Owner transient, remote near and far layers |
| Contact | sand, wood, stone, metal, player, confirm, elimination | Spatial contact, local confirmation |
| Party | splash, slip, candy bounce, ring return, foam, expiry | Capped repeats and short tails |
| World | plaza wind, banner, fountain, range reset, music loop | Low priority and seamless loops |
| Voice | close call, reaction, round result, rematch, idle | One speaker, captions independent |

## Network implications

Deduplicate owner sounds on event sequence. Derive footsteps and environmental sounds locally. Record no audio streams and transmit no sample data.

## Performance budget

Reserve **0.20 ms** main-thread time per frame, **72 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Unity audio plus owner recordings, procedural sounds and verified CC0 files. Retain notices if Apache-2.0 Steam Audio is later approved. No paid middleware or hosted voices. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[AUDIO1](../backlog/AUDIO1.md)** · Every listed event has a route or explicit silent placeholder. A 100-event burst uses at most 32 voices, preserves four priority slots and releases all loops on reset.
- [local] **[AUDIO2](../backlog/AUDIO2.md)** · Record open and obstructed passages at three distances. Verify no clipping, no abrupt cutoff and correct music ducking with mixer meters.
- [playtest] **[AUDIO3](../backlog/AUDIO3.md)** · At least three of four listeners locate six of eight hidden directional cues on headphones. Record the speaker comparison and missed cues.

## Risks

Voice stealing can mask a countdown or cause abrupt tails.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0008](../adr/0008-audio-stack.md), [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md)

## Assumptions

Stereo headphones and speakers must both work.

## Open Questions

Will the built-in spatial mix meet the direction test on speakers?

## Confidence

High for the event catalog and medium for spatial quality.
