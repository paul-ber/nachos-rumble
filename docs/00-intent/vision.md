# Nachos Rumble 2 • Game vision

**Approved 2026-12-12 · Gate 1** · [Decisions](gate-1-packet.md)

## A match with friends

Two to eight friends drop into a sunlit plaza. After a minute of free-for-all, the player in last place picks one of three ways to change the next round. Suddenly everyone jumps twice as high. A round later the floor turns slippery. The same courtyard plays differently each time, and even the person at the bottom of the scoreboard gets a turn shaping the match.

This is **Direction 4, a party arena shooter**. A lobby switch turns off the draft for Classic free-for-all. A co-op horde game remains the alternative if the group would prefer to play together against the game.

## What matters

- **Responsive play in either view.** Switch between first person and over-the-shoulder third person from the first playtest. Keep movement, scoring and game rules consistent. Test corners, tight doorways and the wide brim of the hat in both views.
- **Variety players can feel.** A different sound, silhouette and rhythm should tell a player what they picked up. A recolor adds no entry to the roster.
- **Comedy through timing.** Give the trailing player a meaningful choice. Announce changes clearly and leave enough quiet for friends to talk over the match.

## First playable milestone (M1)

Host a private match, share a short code and choose colors. Play seven 60–120 second rounds with up to 15 seconds between rounds to draft. Aim for a 10–15 minute match, then offer a one-click rematch or a switch to Classic.

| Area | First friend playtest | Later |
| --- | --- | --- |
| Views | First and third person, switchable during play | Additional camera preferences |
| Arsenal | **12 distinct playable weapons**, all supported in both views | Expand based on favorites and gaps |
| Places | One compact plaza plus a practice range | More arenas and hazards |
| Rules | Rumble and Classic free-for-all, six compatible modifiers | Team modes, objectives and more modifiers |
| Players | 2–8 humans, player-hosted on desktop | Fill bots in M1.5 |
| Presentation | Original fighter, readable HUD and scoreboard, surface sounds, one voiced character with subtitles | More characters and languages |

The first dozen combines **eight familiar arcade choices and four party originals**. For example, a Salsa Splash leaves a bright patch of slippery ground and a Piñata Pop scatters bouncing candy. Try a few entries early to find out how much animation work each view takes. Keep the full roster as the milestone target. If the workload grows, discuss the trade-off with Paul before changing it.

No paid services, dedicated hosting, persistent progression, store integration, mobile or web builds in M1. Connectivity and runtime libraries remain proposals pending validation and approval.

## Art and voice

Keep Paul's low-poly fighter, sombrero and mustache. Check the existing silhouette before attaching separate accessories so the fighter never wears two hats. Use sunlit terracotta, papel picado, and oversized food stalls as landmarks. Keep the backgrounds quiet enough to read a moving silhouette in either view.

Aim for a natural Mexican accent with understated comic timing. Audition English lines and short Mexican Spanish reactions with subtitles. The voice should sound like a friend reacting to a close round. The joke comes from the situation. Let a good take breathe, avoid constant repetition and leave out any robotic takes. See the [audition plan](../adr/0012-content-generation-voice-and-sfx.md).

## Performance target

**120 FPS at native 1920 × 1080 on mid-range desktops** in either view. The frame budget is 8.33 ms. Use the default gameplay preset at 100% render scale, with no frame generation, dynamic resolution, upscaling, VSync or frame cap for the benchmark.

- Use a six-core CPU and 16 GB RAM with an RTX 3060 or RX 6600 as provisional comparison machines. Include a slower desktop when available to find the lower bound. The Apple Silicon development Mac provides a separate compatibility check. Keep personal machine details private.
- Measure a standalone player after warm-up, with eight participants, active effects and the full HUD. Run three 60-second captures per view as both host and client. Record hardware class, preset, build, frame-time percentiles and worst stalls.
- Proposed pass criterion for **each** run is a 99th-percentile frame time of at most 8.33 ms. Aim for 7.5 ms or less at the 95th percentile for headroom. Target zero managed allocations per frame in steady gameplay and HUD updates. Report each machine separately.
- Stretch goal on an RTX 5070 and Ryzen 7 7800X3D at the same native resolution and preset is 240 FPS, or 4.17 ms per frame. Report separately from the 120 FPS baseline.
- Steam Deck has a separate provisional goal of 60 FPS at 800p. All targets remain unmeasured.

## First playtest success

1. Two to four friends on Windows and macOS join via code within two minutes of opening the extracted build, without help or port forwarding.
2. Finish a 30-minute session with no crashes or unexpected disconnects. Ask about fairness under 40–90 ms round-trip latency and record any disputed moments.
3. Everyone tries both views. Across the group, try all 12 choices in both views. Record clipping, confusing feedback, obvious camera advantages and which choices feel interchangeable.
4. Players rate responsiveness at least 4/5, recall a favorite modifier combination or line, and ask for a rematch. Ask what they would cut.
5. Record the separate eight-player benchmark above. A small friend session alone leaves performance unverified.

## Sources

- [Direction study](../research/game-direction.md), [scope critique](../research/red-team-review.md), [feel references](../research/feel-references.md), [asset audit](../research/old-project-audit.md) and [owner feedback](gate-1-packet.md).

## Assumptions

The voice language mix is provisional. Voice casting can wait until after the first subtitled prototype. Keeping one map and two related modes leaves more time for both cameras and the larger roster.

## Open Questions

Which hardware classes actually meet the target?

## Confidence

Paul confirmed both views, a larger roster, character reuse, the vocal direction and the performance goal. Scope, voice quality and frame times still need playtest evidence.
