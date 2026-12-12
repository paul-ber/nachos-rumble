# 02 · Multiplayer and connectivity

**Size L** · Networking · [ADR-0002](../adr/0002-netcode.md), [ADR-0003](../adr/0003-nat-connectivity-and-relay.md), [ADR-0004](../adr/0004-lobbies-invites-and-identity.md), [ADR-0005](../adr/0005-backend-services.md)

## Player-experience goal

A friend joins with one code and can play on ordinary home internet.

## Approach and rejected alternatives

Start with the approved FishNet Free LAN transport. Use a replaceable Relay adapter for private sessions after validation. Avoid paid hosting, accounts for friends and a persistent backend. A dedicated public service would add recurring operational risk.

Host creates an anonymous session and private listing, allocates seven guest places and shares a short lobby code. Client checks capacity, build and catalog before receiving the connection allocation. Show joining, timeout, expired, full and version-mismatch states with a return to entry. Cancel cleans up reservations. On host loss return everyone to a re-host prompt. A departing guest frees the slot. No mid-match migration in M1.

## Data structures and tunables

Use 64 input slots per participant, sequence acknowledgements and a 16-sample history covering 15 tick intervals (250 ms). Validate ownership, action timing, bounds and sequence on the server. Ignore duplicate or future inputs. Bound historical queries to the accepted window and restore current state immediately. Reconcile from the acknowledged simulation state and replay remaining commands. Interpolate peers two snapshots behind. Never accept client scores or hit claims.

## Network implications

| Stream | Delivery | Approximate payload per remote client |
| --- | --- | --- |
| Commands | Unreliable sequenced, 60 Hz | 32 bytes × 60 = 1,920 B/s upstream |
| Player snapshots | Unreliable sequenced, 20 Hz | 8 × 48 bytes × 20 = 7,680 B/s downstream |
| World, action and cosmetic events | Delta, disposable where recoverable | 4,000 B/s |
| Lobby, draft and score transitions | Reliable and idempotent | 2,000 B/s averaged |

Reserve 9,400 B/s for headers, acknowledgements and retransmission. Measure combined traffic at **25,000 B/s per remote client**, at most 175,000 B/s for seven peers. No bones, audio samples or footprints on the wire.

## Performance budget

Reserve **0.48 ms** main-thread time per frame, **24 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

FishNet Free via package reference only, Apache-2.0 per ADR-0002. Unity packages stay Unity-only. Recheck adapter license and compatibility before approval. [Unity pricing](https://unity.com/products/gaming-services/pricing) lists 50 average CCU and 3 GiB per CCU up to 150 GiB monthly. Verify no card and a provider-enforced stop before enabling any hosted path. Check the dashboard before playtests and monthly. Track actual session bytes and lobby requests. If evidence is missing, stay on LAN and mark internet play blocked. Transmit ephemeral IDs and room state only, no player content or analytics. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[NET1](../backlog/NET1.md)** · Reject a mismatched catalog and ninth participant, free a departing guest slot and return surviving clients to the lobby within ten seconds of host loss.
- [CI] **[NET2](../backlog/NET2.md)** · At 90 ms RTT and 2% packet loss a stopped player converges within 5 cm in 500 ms on ten seeded runs. Duplicate input produces one action.
- [CI] **[NET3](../backlog/NET3.md)** · Boundary tests cover tick zero, oldest sample, stale and future inputs. A replayed command cannot score twice and current state survives each history query.
- [local] **[NET4](../backlog/NET4.md)** · Record current adapter terms, available quota, no-card operation, hard-stop evidence and privacy settings without credentials. Leave internet activation blocked on any missing proof.
- [local] **[NET5](../backlog/NET5.md)** · On two different residential networks join by code, cancel, retry, then expire the room. Confirm all guest reservations clear and no codes appear in logs.
- [local] **[NET6](../backlog/NET6.md)** · Capture a 10-minute seven-guest session. Combined average per remote peer stays within 25,000 B/s including headers and retries. Compare to dashboard when relayed.

## Risks

Relay traffic accounting may differ from payload counters. Treat the provider dashboard as authoritative. A LAN success cannot close the internet acceptance test.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0002](../adr/0002-netcode.md), [ADR-0003](../adr/0003-nat-connectivity-and-relay.md), [ADR-0004](../adr/0004-lobbies-invites-and-identity.md), [ADR-0005](../adr/0005-backend-services.md)

## Assumptions

The host is trusted and remains online until the match ends.

## Open Questions

Does the approved transport adapter work on all target players without an additional runtime package?

## Confidence

Moderate for the LAN topology. Relay eligibility and loss tolerance need integration evidence.
