# 11 · HUD and lobby experience

**Size L** · UI and accessibility · [ADR-0010](../adr/0010-runtime-ui-toolkit.md), [ADR-0004](../adr/0004-lobbies-invites-and-identity.md)

## Player-experience goal

A new guest joins without coaching and can tell what changed between rounds.

## Approach and rejected alternatives

Use UI Toolkit UXML templates with shared USS tokens for spacing, high-contrast ink, warm paper, teal focus and amber emphasis. Use shape and text as redundant signals. Reuse ActionButton, Field, SlotRow, Toast and DraftCard. Keep a visible focus outline and restore focus to the invoking control when a dialog closes. A polling rebuild of the whole HUD would waste the high-refresh budget.

**Screen flow** · Home → Host or Join → roster and ready → match → draft → results → rematch. Put settings and diagnostics in Pause. The scoreboard is a held overlay. The console traps input above other layers. Show join errors next to the code field without discarding the entered code.

**Reference study**

| Interaction | Observation | Decision for the plaza |
| --- | --- | --- |
| [VALORANT crosshair profiles](https://playvalorant.com/en-us/news/game-updates/valorant-patch-notes-5-04/) | Independent color and line controls | Preview a color, thickness and outline against bright sand before entering a round. Defer profile sharing. |
| [Halo Infinite accessibility](https://support.halowaypoint.com/hc/en-us/articles/4408122295444-Accessibility-Features-in-Halo-Infinite) | Separate outline and feed readability controls | Keep reticle visibility independent from feed opacity and add a symbol to each status. |
| [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/basic/) | Remapping, legible captions and redundant information | Support scalable two-line captions on a backing plate, remapping and a reduced-motion preset. |

Keep the reticle and confirmation marker centered. Put clock and active rules at top center, feed upper right, health lower left, selected item lower right and subtitles above the bottom safe margin. Test 16:10 and ultrawide layouts.

## Data structures and tunables

View models subscribe to field changes. Cap feed rows at five and scoreboard rows at eight. Cache reusable labels and update timer text at most ten times per second. Draft presents three named options, their effects, the picker and remaining time.

## Network implications

Consume confirmed match and lobby state. Send one ready or draft request per deliberate action and wait for acknowledgement. No new per-frame messages.

## Performance budget

Reserve **0.35 ms** main-thread time per frame, **48 MiB** resident memory and **30 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

UI Toolkit, original graphics and project-owned icons. Any font needs manifest clearance before inclusion. Reference designs inform behavior only. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[UI1](../backlog/UI1.md)** · Navigate every component by keyboard and controller, including modal return focus, at 1280×800 and 1920×1080. No clipped focus outlines.
- [local] **[UI2](../backlog/UI2.md)** · Join by pasting a code, recover from full, expired and mismatch states, cancel and retry. Focus returns to the correct control each time.
- [CI] **[UI3](../backlog/UI3.md)** · Golden frames show eight scores, five feed entries, health, item state and a two-line caption without overlap at 100% and 150% UI scale.
- [playtest] **[UI4](../backlog/UI4.md)** · Four testers each identify the picker, effect and deadline without coaching and reach rematch in one action. Check once with sound muted.

## Risks

Long captions and display names can collide at large interface scale.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0010](../adr/0010-runtime-ui-toolkit.md), [ADR-0004](../adr/0004-lobbies-invites-and-identity.md)

## Assumptions

Players use mouse, keyboard or a controller.

## Open Questions

Can everyone identify the next picker with sound off?

## Confidence

Medium pending screenshot comparisons and first-time player feedback.
