---
name: add-console-command
description: Add a Counter-Strike-style dev console command or cvar using attribute registration, authority/cheat flags, unit tests, and auto-generated command reference docs.
---

# Skill: add-console-command

Use this skill when adding or modifying a developer console command or cvar (Phase 4+).

## Steps

1. Register the command or cvar via the project's attribute system in the appropriate plain-C# / feature assembly (never via a giant switch statement).
2. Set explicit flags:
   - `Cheat` — gated by server-authoritative `sv_cheats 1`.
   - `Server` — executable only by host/server or authorized admin.
   - `Saved` — persisted in user config / `autoexec.cfg`.
3. Ensure zero per-frame allocations during command lookup/autocomplete and validate all arguments safely (never crash on malformed input).
4. Add EditMode unit tests covering argument parsing, permission/cheat gating, and expected side effects.
5. Regenerate the auto-generated console command reference doc and run `./scripts/lint && ./scripts/compile && ./scripts/test editmode`.
