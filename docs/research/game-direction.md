# Game Direction & December 2026 Market Research — Nachos Rumble 2

**Date:** December 12, 2026  
**Scope:** Market landscape, cross-genre reference analysis, strategic critique of a Call of Duty–like baseline, and four candidate game directions for *Nachos Rumble 2* (working title).  
**Constraints:** Solo developer + AI agent swarm, permanent €0 budget (no paid servers, no paid assets), Unity 6, initial distribution via GitHub Releases, listen-server + free relay multiplayer for 2–8 friends (with bots filling empty slots).

---

## 1. Executive Summary: The December 2026 PC Multiplayer Landscape

As of **December 12, 2026**, the PC multiplayer market is shaped by four converging forces that directly inform what a €0, 2–8 player friend-group shooter should (and should not) try to be:

1. **The GTA VI Console Vacuum & Crime-Sandbox Surge:** *Grand Theft Auto VI* launched on **November 19, 2026** exclusively on PlayStation 5 and Xbox Series X|S, shattering records with **$3.79 billion in day-one retail sales**, **32.5 million pre-release units**, and a **99 Metacritic score** at launch ([Take-Two SEC filing](https://www.sec.gov/Archives/edgar/data/946581/000162828026075217/exhibit9918k.htm), [Rockstar Newswire](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available), [Reuters/Investing.com](https://www.investing.com/news/stock-market-news/taketwo-shatters-sales-record-as-gta-vi-launches-to-massive-fanfare-5042505)). It has no confirmed PC release date, and *GTA 6 Online* is reportedly at least six months away (mid-2027) ([GamesRadar](https://www.gamesradar.com/games/grand-theft-auto/gta-6-online-reportedly-at-least-6-months-away/), [TechRadar](https://www.techradar.com/gaming/gta-6-online-rumor-suggests-mid-2027-launch-heres-why-story-dlc-could-be-the-priority-as-rockstar-boss-talks-up-great-single-player-experiences)). That launch pulled enough attention to give Steam its first-ever weaker November year-over-year ([PC Gamer](https://www.pcgamer.com/games/grand-theft-auto/gta-6-gave-steam-a-weaker-november-than-the-previous-year-for-the-first-time-ever-and-83-percent-of-new-steam-games-failed-to-crack-10-concurrent-players-but-its-still-on-track-for-a-record-breaking-2026/)), yet PC players hungry for chaotic multiplayer crime sandbox energy immediately propelled Kefir's free-to-play *ROB RUN* (Early Access, November 4, 2026) to a **549,661 all-time Steam peak** and **#5 on Steam's live charts** ([Steam](https://store.steampowered.com/app/4262460/ROB_RUN/), [SteamDB](https://steamdb.info/charts/)).
2. **PvP Fatigue & The PvE/Social Shift in Shooters:** Even the biggest extraction shooters are pivoting toward lower-stress social play. On **December 8, 2026**, both *ARC Raiders* (which hit a 482k Steam peak and 960k cross-platform peak in early 2026) and Bungie's *Marathon* added PvE modes on the same day—*Ceasefire* (no-PvP map condition) and *Expedition* (roguelite PvE), respectively ([GamesRadar](https://www.gamesradar.com/games/fps/arc-raiders-and-marathon-are-both-adding-pve-today-if-youre-wondering-how-extraction-shooters-are-doing/)). Pure sweat-heavy PvP shooters face brutal retention curves unless they offer either billion-dollar matchmaking or high-chaos social laughs.
3. **The Sustained Dominance of Indie "Friendslop" & Breakout Small-Team Games:** Sensor Tower's 2026 market report found that indie games selling over 500,000 paid units in their first 30 days jumped from **13 to 33** year-over-year ([Sensor Tower](https://sensortower.com/blog/indie-and-new-ip-break-out-without-denting-aaa)). Co-op physics/voice-chaos games like *R.E.P.O.* (271,571 Steam peak, ~448k reviews) and *PEAK* (300,000+ Steam reviews) proved that **emergent social comedy and zero-friction onboarding** beat AAA production budgets when friends gather for an evening ([SteamDB](https://steamdb.info/app/3241660/charts/), [GDC 2026 Trends Report](https://investgame.net/wp-content/uploads/2026/05/2026-05-27-gdc26_trends_report_final_wp.pdf)).
4. **AI-Assisted Solo Dev Validation—If the Loop Is Fun:** Velto Games' *Lost Bitcoin* (released December 4, 2026 for $7.99) explicitly discloses on Steam that a **solo developer used generative AI for almost all content**, yet sits at **85% Very Positive across 1,521 reviews** because its junkyard digging-and-automation loop with 1–4 player co-op is immediately rewarding ([Steam](https://store.steampowered.com/app/5427110/Lost_Bitcoin/)). Players forgive modest presentation when the core loop and co-op rhythm click; they punish broken networking, cheaters, and empty promises (as seen in *ROB RUN*'s mixed reviews and *Escape from Tarkov*'s troubled 1.0 Steam launch).

---

## 2. Live Steam Charts & Late-2026 Trending Snapshot (December 12, 2026)

### Live Steam Concurrent Top 5 (December 12, 2026 Snapshot)

In the live [SteamDB Charts](https://steamdb.info/charts/) and [Official Steam Charts](https://store.steampowered.com/charts/) snapshots checked on December 12, 2026, the top five most-played PC games on Steam were:

| Rank | Title | Genre | Live / Peak Context (Dec 12, 2026) | Signal for *Nachos Rumble 2* |
| --- | --- | --- | --- | --- |
| 1 | **Counter-Strike 2** | Tactical Arena FPS (5v5) | ~582k live / 1.14M 24h peak ([SteamDB](https://steamdb.info/app/730/charts/)) | Untouchable competitive incumbent; do not compete on ranked esports. |
| 2 | **Dota 2** | MOBA | Top-2 evergreen live service ([SteamDB](https://steamdb.info/charts/)) | Deep-mastery F2P ecosystem; high onboarding wall. |
| 3 | **PUBG: BATTLEGROUNDS** | Battle Royale | Top-3 evergreen live service ([SteamDB](https://steamdb.info/charts/)) | Large-scale dedicated-server territory; non-transferable to 2–8p listen-server. |
| 4 | **Path of Exile 2** | Action RPG | Top-4 live service ([SteamDB](https://steamdb.info/charts/)) | Deep buildcraft/loot treadmill; content-heavy. |
| 5 | **ROB RUN** | Crime Sandbox / Extraction | ~296k live / 411,581 24h peak / 549,661 all-time peak ([SteamDB](https://steamdb.info/charts/)) | Proves massive PC appetite for F2P chaotic crime/heist sandbox action during the GTA VI console-only window. |

### Late-2026 Trending & Breakout Signals

- **Weekly Steam follower trends (Nov 30 – Dec 6, 2026):** [GameGrin's weekly Steam trend report](https://www.gamegrin.com/news/weekly-top-trending-games-on-steam-30th-of-november-to-the-6th-of-december-2026/?tr=50) (ranked by weekly follower growth) highlights continued demand for compact co-op and PvP indies including *Dumpster Gang*, *Hela: of Mice & Magic*, *Blind Descent*, and *HUNGER*.
- **Long-tail discovery reality:** Even in a record-setting year for Steam overall, PC Gamer reported that **83% of new Steam releases in November 2026 failed to crack 10 concurrent players** ([PC Gamer](https://www.pcgamer.com/games/grand-theft-auto/gta-6-gave-steam-a-weaker-november-than-the-previous-year-for-the-first-time-ever-and-83-percent-of-new-steam-games-failed-to-crack-10-concurrent-players-but-its-still-on-track-for-a-record-breaking-2026/)). For a €0 GitHub-distributed friend-group game, organic discovery is not the primary metric—**repeat friend-night retention** (making 2–8 friends actually launch it a second and tenth time) is the only metric that matters.

---

## 3. Mandatory 2026 Reference Deep-Dives

### 3.1 ROB RUN (Kefir — Early Access, November 4, 2026)

| Dimension | Verified December 2026 Facts |
| --- | --- |
| **What it actually is** | Free-to-play multiplayer **crime sandbox** with extraction-shooter and survival elements: player-controlled cops vs. criminals, clans, raids, territory control, and full-loot risk ([Steam](https://store.steampowered.com/app/4262460/ROB_RUN/)). |
| **Core loop** | Drop into a persistent urban crime sandbox → commit heists/raids or patrol as police → fight rival players/clans → extract or bank loot without losing gear. |
| **Session length** | 20–90+ minutes (open-ended sandbox raids + persistent progression). |
| **Why friends recommend it** | Free to download, immediate "let's play bootleg GTA Online on PC right now" hook while GTA VI is console-only, and high-stakes cops-and-robbers improvisation ([App2top](https://app2top.com/news/kefir-has-a-new-phenomenon-the-crime-sandbox-rob-run-has-entered-the-top-25-most-popular-games-on-steam-298913.html)). |
| **Clippable / streamable moments** | Botched heists, car chases, cop ambushes, clan betrayals, and losing huge hauls at the last second. |
| **Monetization** | Free-to-play with Steam in-app purchases ([Steam](https://store.steampowered.com/app/4262460/ROB_RUN/)). Public primary sources reviewed do not exhaustively confirm whether IAPs are strictly cosmetic or affect gameplay balance. |
| **Team size & scope** | Established commercial studio (Kefir, known for large-scale mobile/PC survival games) running persistent multiplayer infrastructure. |
| **Reception caveat** | Despite its **549,661 peak**, Steam reviews are **Mixed** (~50/50 split), heavily dragged down by cheating and server stability issues ([Anzen Digital Media](https://anzendigitalmedia.com/articles/rob-run-549661-peak-mixed-reviews-cheaters)). |
| **What transfers / does NOT transfer** | **Transfers:** Asymmetric cops-vs-robbers / heist fantasy, loot-carry tension, instant zero-cost entry. **Does NOT transfer:** Persistent MMO-scale servers, anti-cheat arms race, giant open city maps, clan economy. |

### 3.2 Grand Theft Auto VI (Rockstar Games / Take-Two — November 19, 2026)

| Dimension | Verified December 2026 Facts |
| --- | --- |
| **What it actually is** | Flagship open-world crime action-adventure released **November 19, 2026** on **PS5 and Xbox Series X|S** only ([Rockstar Newswire](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available), [Take-Two IR](https://ir.take2games.com/node/32696/)). No confirmed PC release date; *GTA 6 Online* reportedly 6+ months away / mid-2027 ([GamesRadar](https://www.gamesradar.com/games/grand-theft-auto/gta-6-online-reportedly-at-least-6-months-away/)). |
| **Core loop** | Story-driven heists, open-world crime sandbox, driving, shootouts, and emergent NPC/police escalation. |
| **Session length** | 1–4+ hours (single-player campaign and open-world free roam). |
| **Why friends recommend it** | Cultural mega-event ("GTA flu"), universal shared reference point, absurd emergent sandbox stories ([MoneyWeek](https://moneyweek.com/people/sam-houser-the-creative-genius-who-spread-gta-flu)). |
| **Clippable / streamable moments** | Physics/AI chain reactions, high-speed chases, heist set-pieces, satirical world details. |
| **Monetization** | Premium AAA console release ($3.79B day-one retail sales, 32.5M pre-release units, 99 Metacritic at launch) ([SEC 8-K](https://www.sec.gov/Archives/edgar/data/946581/000162828026075217/exhibit9918k.htm)). |
| **Team size & scope** | Multi-thousand-person global AAA production, multi-year budget. |
| **What transfers / does NOT transfer** | **Transfers:** The universal appeal of **heist/escalation fantasy** and **satirical, larger-than-life tone** (which pairs naturally with a silly taco-themed shooter). **Does NOT transfer:** Literally everything about scope, open-world simulation, narrative production, and vehicle/pedestrian density. |

### 3.3 Lost Bitcoin (Velto Games — December 4, 2026)

| Dimension | Verified December 2026 Facts |
| --- | --- |
| **What it actually is** | $7.99 ($6.39 launch sale) junkyard **digging-and-automation** game for solo or **up to 4-player online co-op** ([Steam](https://store.steampowered.com/app/5427110/Lost_Bitcoin/)). |
| **Core loop** | Dig through junkyard trash → collect scrap → sell for coins → buy tools and build automated sorting/processing machines → inspect USB sticks to hunt for a lost Bitcoin wallet. |
| **Session length** | 30–120 minutes (co-op progression sessions). |
| **Why friends recommend it** | Ultra-legible viral premise ("dig in a junkyard with friends to find a lost Bitcoin hard drive"), low $7.99 price, and satisfying co-op upgrade loop. |
| **Clippable / streamable moments** | Finding rare USB drives, chaotic co-op factory mishaps, and "we almost had it" jackpot reactions. |
| **Monetization** | Low-cost premium indie ($7.99 USD), no microtransactions listed. |
| **Team size & scope** | **Solo developer** (Velto Games) who explicitly discloses on the Steam page that **generative AI was used for almost all content** ([Steam](https://store.steampowered.com/app/5427110/Lost_Bitcoin/)). Reached **85% Very Positive across 1,521 reviews** within its first week. |
| **What transfers / does NOT transfer** | **Transfers:** Proof that a **one-person + AI pipeline** can ship a genuinely beloved multiplayer game if the **one-sentence hook is funny/clear**, the **core loop pays off in the first 5 minutes**, and **co-op friction is near zero**. **Does NOT transfer:** Idle/automation progression pacing (a shooter needs moment-to-moment kinetic feel, not just upgrade bars). |

---

## 4. Cross-Genre Market Benchmark (December 2026)

### 4.1 Arena & Competitive Shooters

| Game | Core Loop | Session Length | Social Contagion / Onboarding | Clippable Moments | Monetization | Team Size & Scope | Transfers to €0 2–8p Agent Game? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Counter-Strike 2** ([SteamDB](https://steamdb.info/app/730/charts/)) | 5v5 round-based bomb defusal with economy management | 30–45 min (13-round half) | Free-to-play, universal PC staple, crisp readable rules | 1v4 clutches, AWP flicks, wallbangs, eco-round upsets | F2P + weapon cases/cosmetics ([NY AG filing](https://ag.ny.gov/sites/default/files/court-filings/new-york-v-valve-corporation-complaint-2026.pdf)) | Valve (AAA live-service team, dedicated servers) | **Transfers:** Short readable rounds, tight gun recoil/audio clarity, 2v2 Wingman format. **No:** Ranked matchmaking, deep economy meta, 5v5-only map design. |
| **VALORANT** ([Comparison](https://turbosmurfs.gg/article/cs2-vs-valorant)) | 5v5 tactical bomb defusal + hero utility/ultimates | 30–45 min | F2P, distinct character roles let friends pick identities | Ability combos, ace clutches, post-plant lineups | F2P + high-price cosmetic bundles & battle passes | Riot Games (large AAA live-service org) | **Transfers:** Distinct, readable active abilities that create team combos. **No:** 25+ balanced agents, strict competitive anti-cheat, 5v5 esports focus. |
| **Call of Duty: Modern Warfare 4** (Oct 23, 2026) ([CoD Blog](https://www.callofduty.com/blog/2026/10/call-of-duty-intel-modern-warfare-4-launch-xbox-game-pass), [Steam](https://store.steampowered.com/app/4435490/Call_of_Duty_Modern_Warfare_4/)) | Respawn arcade FPS (TDM/Domination/Search) + gunsmith camo grind | 8–12 min matches | Ubiquitous console/PC brand + Xbox Game Pass day-one access; Steam reviews **Mixed (67% positive)** | Killstreaks, quickscopes, multi-kill feeds, death comms | Premium AAA / Game Pass + battle pass + store bundles | Multi-studio AAA (~thousands across Activision studios) | **Transfers:** Snappy ADS/sprint-to-fire gun feel, hitmarker audio/visual dopamine, fast respawn pacing, Gunfight 2v2. **No:** Huge map pools, 6v6/12v12 player counts, progression/camo treadmill. |
| **THE FINALS** ([SteamDB](https://steamdb.info/app/2073850/charts/)) | 3v3v3(v3) objective cashout heist with full building destruction | 10–15 min tournaments | F2P, flashy game-show presentation; Season 12 hit 32,330 Steam peak (~7.5k live snapshot) | Dropping a cashout box through 3 destructible floors, last-second steals | F2P + cosmetics & battle pass | Embark Studios (well-funded AA/AAA studio, server-side destruction) | **Transfers:** Game-show framing, multi-team objective steals, physics-forward sandbox gadgets. **No:** Server-authoritative full structural destruction, complex 3-class balancing. |

### 4.2 Extraction Shooters

| Game | Core Loop | Session Length | Social Contagion / Onboarding | Clippable Moments | Monetization | Team Size & Scope | Transfers to €0 2–8p Agent Game? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **ARC Raiders** (Oct 30, 2025) ([SteamDB](https://steamdb.info/app/1808500/), [Nexon IR](https://pdf.irpocket.com/C3659/YpwX/MxJ9/ynGD.pdf), [GamesRadar](https://www.gamesradar.com/games/fps/arc-raiders-and-marathon-are-both-adding-pve-today-if-youre-wondering-how-extraction-shooters-are-doing/)) | Squad raid against lethal AI machines + rival raiders → loot → extract; added **Ceasefire PvE** mode Dec 8, 2026 | 15–30 min raids | Approachable extraction onboarding; 482k Steam peak (81% positive), 960k cross-platform peak Jan 2026, ~6M WAU | Giant robot ambushes, chaotic elevator extractions, tense standoffs | Premium + live-service cosmetics | Embark Studios (large studio, Nexon-backed) | **Transfers:** **PvE extraction option** (huge 2026 signal!), readable AI enemy archetypes, dramatic extraction countdowns. **No:** Persistent stash economy, giant open raid maps, AAA animation/AI fidelity. |
| **Escape from Tarkov** (1.0 on Steam Nov 15, 2025) ([Steam](https://store.steampowered.com/app/3932890/Escape_from_Tark/), [GamesRadar](https://www.gamesradar.com/games/fps/after-9-years-escape-from-tarkov-version-1-0-arrives-on-steam-full-of-bugs-with-obscene-matchmaking-queues-ive-played-11-hours-that-recorded-on-steam-but-i-havent-entered-the-game-yet/)) | Hardcore tactical raid → scavenge/quest → survive ballistic simulation → extract to hideout | 25–45 min raids (+stash management) | Word-of-mouth hardcore prestige; Steam 1.0 launch hit Mixed reviews due to bugs and extreme queues | Heart-pounding solo wipes, scav betrayals, extracting with 1 HP | Premium editions + expansions | Battlestate Games (mid-to-large studio, 9+ years dev) | **Transfers:** Crisp weapon audio and high-stakes extraction tension. **No:** Hardcore inventory Tetris, punishing gear loss, brutal onboarding, long matchmaking queues. |

### 4.3 Co-op "Friendslop" & PvE Squad Shooters

| Game | Core Loop | Session Length | Social Contagion / Onboarding | Clippable Moments | Monetization | Team Size & Scope | Transfers to €0 2–8p Agent Game? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **R.E.P.O.** (EA Feb 26, 2025) ([SteamDB](https://steamdb.info/app/3241660/charts/), [PC Gamer](https://www.pcgamer.com/games/horror/lets-just-fail-quickly-this-time-semiwork-took-a-big-risk-on-repo-after-its-first-game-took-6-years-to-make-and-didnt-sell-very-well/)) | Physics-based co-op scavenging with fragile valuables, proximity voice, and escalating monsters | 20–45 min runs | Low price, instant laugh-per-minute comedy; 271,571 Steam peak, ~448k Very Positive reviews | Dropping a priceless vase on a friend's head, screaming mid-chase in proximity voice | Low-cost premium indie | **Semiwork** (small Swedish indie studio; exact headcount undisclosed) | **Transfers:** **Physics-driven comedy**, proximity-voice/social slapstick, escalating quota runs, stylized low-poly readability. **No:** Horror stealth pacing (if Nachos Rumble wants kinetic gunplay first). |
| **Lethal Company** ([Steam](https://store.steampowered.com/app/1966720/Lethal_Company/), [Fast Company](https://www.fastcompany.com/91039890/zeekerss-most-innovative-companies-2024)) | 1–4p moon scavenging to meet rising corporate scrap quota | 20–60 min runs | $9.99 price, runs on potatoes, instant "join my lobby" viral loop | Voice cutting off mid-sentence as a monster grabs a teammate, ship leaving a friend behind | $9.99 flat premium (no MTX) | **Solo developer** (Zeekerss) | **Transfers:** **Solo-dev scope discipline**, potato-PC friendliness, clear quota structure, emergent audio comedy. **No:** Pure horror/non-combat fragility as the sole loop. |
| **PEAK** (June 16, 2025) ([Steam](https://store.steampowered.com/app/3527290/PEAK/), [GDC 2026 Report](https://investgame.net/wp-content/uploads/2026/05/2026-05-27-gdc26_trends_report_final_wp.pdf)) | Co-op mountain climbing where stamina, items, and daily-changing terrain force mutual reliance | 20–45 min climbs | Ultra-clear premise, hilarious failure states; 300,000+ Steam reviews | Throwing a teammate a rope—or accidentally knocking them off a cliff | Low-cost premium indie | **Aggro Crab + Landfall** (started as a focused small-team game jam collaboration) | **Transfers:** **Jam-sized scope with razor-sharp core mechanic**, shared-fate slapstick, zero tutorial needed. **No:** Non-combat traversal-only loop. |
| **Deep Rock Galactic** ([Steam](https://store.steampowered.com/app/548430/Deep_Rock_Galactic/), [Ghost Ship](https://ghostship.dk/)) | 1–4p class-based co-op mining + alien horde combat + mad dash to drop pod | 20–35 min missions | Iconic "Rock and Stone!" salute button, friendly community, free seasons | Swarm defense at extraction, friendly-fire satchel charges, clutch revives | $29.99 (frequent $8.99 sales) + cosmetic-only DLC | **Ghost Ship Games** (founded by 6 veterans; ~37 staff in 2025 corporate presentation) | **Transfers:** **One-button team emote/taunt** (e.g., taco-themed cheer/bark!), frantic extraction sprint, readable enemy silhouettes. **No:** Full procedural voxel terrain + deep 4-class meta progression. |

### 4.4 Sandboxes

| Game | Core Loop | Session Length | Social Contagion / Onboarding | Clippable Moments | Monetization | Team Size & Scope | Transfers to €0 2–8p Agent Game? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Rust** ([SteamCharts](https://steamcharts.com/app/252490), [Steam](https://store.steampowered.com/app/252490/Rust/), [Facepunch](https://facepunch.com/)) | Gather → build base → craft guns → raid/defend in persistent wipe-cycle servers | 2–8+ hours (multi-day wipes) | High-drama YouTube raid stories; 78.8k avg / 156.9k peak in Nov 2026 | Offline raid counter-attacks, voice-chat diplomacy/betrayal, bow-to-AK snowballs | $39.99 + paid DLC + skin store | Facepunch Studios (110+ company headcount across projects) | **Transfers:** Punchy gun audio, emergent voice/taunt politics. **No:** Persistent servers, base-building/raiding time sink, 100-player map scale. |
| **Garry's Mod** ([SteamCharts](https://steamcharts.com/app/4000), [Steam](https://store.steampowered.com/app/4000/Garry%27s_Mod/)) | Physics sandbox + community game modes (TTT, Prop Hunt, Murder, Sandbox) | 15–60+ min | $9.99 evergreen friend-night staple (22k avg / 38k peak Nov 2026); infinite silly modes | Prop Hunt hiding in plain sight, Trouble in Terrorist Town betrayals, ragdoll physics | $9.99 flat + free Workshop | Originated as a solo mod (Garry Newman), now supported by Facepunch | **Transfers:** **Short, wildly varied custom-rule modes** (Prop Hunt / Infection / TTT-lite / Low-Grav) on one shared FPS engine, hilarious ragdolls, dev console/mutators. **No:** Full Lua modding SDK & Workshop infrastructure at MVP. |

### 4.5 Party & Physics Games

| Game | Core Loop | Session Length | Social Contagion / Onboarding | Clippable Moments | Monetization | Team Size & Scope | Transfers to €0 2–8p Agent Game? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **ROUNDS** ([Steam](https://store.steampowered.com/app/1557740/ROUNDS/)) | 1v1 fast shooter rounds where the **loser picks a wild upgrade card** between rounds | 5–10 min matches | $5.99, instant "one more match" addiction, built-in comeback rubber-banding | Bouncing homing poison bullets filling the entire screen | $5.99 flat | Landfall (small Swedish studio) | **Transfers:** **Loser-picks-mutator/upgrade card mechanic**—solves friend skill gaps instantly and makes every match a unique story! **No:** 1v1-only cap (adapt to 2–8p). |
| **Stick Fight: The Game** ([Steam](https://store.steampowered.com/app/674940/Stick_Fight%3A_The_Game/)) | 2–4p 15-second physics arena brawls with random absurd weapons (snake guns, black holes) | 5–15 min sessions | $4.99, zero rules to explain, instant laughter | Shooting a snake-launcher that eats the arena floor under everyone | $4.99 flat | Landfall West / Landfall (tiny team) | **Transfers:** **Rapid map/weapon cycling**, absurd meme weapons, lethal environmental hazards, ultra-short rounds. **No:** 2D side-view only. |
| **Bopl Battle** ([Steam](https://store.steampowered.com/app/1686940/Bopl_Battle/)) | 2–4p arena combat combining 3 goofy physics abilities (shrink ray, black hole, grow platform) | 5–15 min | Free demo viral loop, instant sandbox combos | Shrinking a rock, tossing it, then growing it to crush a friend | Low-cost indie | **Solo developer** (Johan Grönvall) | **Transfers:** **Combinatorial ability/mutator chaos** built by one dev on simple geometry. **No:** 2D physics-only combat. |
| **SpiderHeck** ([Steam](https://store.steampowered.com/app/1329500/SpiderHeck/)) | 1–4p neon physics lightsaber/grenade spider brawls + co-op wave mode | 10–20 min | $14.99, stylish minimalist visuals, both PvP and co-op waves | Mid-air web-swing lightsaber deflections | $14.99 flat | Neverjam (small indie; exact headcount unverified) | **Transfers:** **Clean stylized low-poly/neon readability** + shipping both PvP brawl and co-op wave survival on the same combat core. |
| **Ultimate Chicken Horse** ([Steam](https://store.steampowered.com/app/386940/UltimateChickenHorse/)) | 2–4p players build the level together with traps between rounds, then race to the flag | 15–25 min | $14.99, self-balancing party classic | Someone dying to the exact trap they just placed | $14.99 flat | Clever Endeavour Games (small indie studio) | **Transfers:** **Player-voted round modifiers/hazards** that escalate over a 7–10 round match. **No:** 2D platformer building UI. |
| **Gang Beasts** ([Steam](https://store.steampowered.com/app/285900/Gang%20Beasts/)) | 2–4p+ floppy ragdoll brawling on hazardous stages (trucks, blimps, grinders) | 10–20 min | $19.99, pure physical comedy anyone understands in 5 seconds | Mutual KO falling off a moving truck while gripping each other | $19.99 flat | Boneloaf (small indie studio) | **Transfers:** **Hazardous, memorable micro-arenas** and exaggerated ragdoll knockback/death physics. **No:** Clumsy melee-only controls (we want snappy guns!). |

---

## 5. Strategic Critique: Is a Call of Duty–Like the Right Game?

**Short answer: No—not as the primary identity.** A traditional Call of Duty–like (respawn TDM/Domination/Search with grounded military loadouts) is one of the **highest-risk, lowest-differentiation bets** a solo developer with AI agents on a €0 budget can make in late 2026.

Here is why the classic CoD baseline breaks down under *Nachos Rumble 2*'s real constraints:

1. **Friend-Group Math Fails at 2–8 Players:** Classic CoD maps and modes are tuned for **12 players (6v6)** with strangers of matched skill. With **2–4 friends** in a private listen-server lobby, standard TDM/Domination maps feel empty, bots become obvious cannon fodder, and spawns turn predictable.
2. **Skill-Gap Toxicity Kills Friend Nights:** In a pure aim-and-reflex arena shooter with symmetrical loadouts, the one friend who plays CS2/Valorant every night goes 28–3 while casual friends go 2–19. Without comeback mechanics, chaos mutators, or cooperative goals, the group stops launching the game after night one.
3. **Zero Progression Treadmill:** Modern CoD retains players through massive content pipelines (gunsmith attachments, 50+ weapons, camo grinds, battle passes, seasonal maps). A €0 GitHub-distributed game without persistent cloud accounts cannot—and should not—compete on grind volume.
4. **Unwinnable Incumbent Comparison:** If the game *plays* like a budget CoD or CS2, friends instinctively compare its netcode, hit-reg, animations, and maps to *CS2* (free), *THE FINALS* (free), and *Modern Warfare 4* (on Game Pass). Even great indie gun feel looks "unfinished" when framed as a serious tactical shooter, whereas the **exact same gun feel feels extraordinary** inside a chaotic, stylized party-shooter or co-op wrapper (see *ROUNDS*, *R.E.P.O.*, *PEAK*, *Lost Bitcoin*).
5. **What *Should* Be Kept from CoD:** Keep the **tactile gun feel** (snappy ADS, punchy recoil/audio, crisp hitmarkers, fast movement, 2v2 Gunfight tension) as the **shared mechanical engine**, and wrap it in a game loop built specifically for **2–8 friends on a Friday night**.

---

## 6. Four Candidate Directions for *Nachos Rumble 2*

All four directions are designed to sit on top of the **same direction-agnostic shared shooter core**: FPS/TPS character controller, tactile gun feel & weapon data framework, Unity Netcode listen-server + free relay multiplayer, bot AI scaffolding, developer console, settings/rebinds, UI shell, and spatial audio.

---

### Direction 1: Pure Arena / Tactical-Arcade FPS (Modular Classic Modes)

- **Pitch:** A snappy, lightweight retro-arcade FPS/TPS for 2–8 friends featuring classic modes (Free-for-All DM, 2v2/4v4 Gunfight, King of the Hill, Gun Game) with bot backfill and crisp, zero-bloat gunplay.
- **Core Loop:** Join host via lobby code → pick map & classic mode → 5–8 minute match of pure gunplay → scoreboard → rematch or rotate map.
- **3 Pillars:**
  1. **Zero-Friction Launch:** Under 30 seconds from double-click to shooting friends.
  2. **Crisp Tactical-Arcade Gunplay:** Tight recoil, readable hit feedback, fast TTK.
  3. **Modular Classic Rulesets:** Familiar modes nobody needs explained.
- **Friend-Session Fit (2p / 4p / 8p):**
  - *2 players:* Works well for **1v1 Gunfight / Aim Duels**, but gets sweaty fast if skill differs.
  - *4 players:* Solid for **2v2 Gunfight** or 4p FFA on tiny maps; KOTH feels thin without bots.
  - *8 players:* Peak sweet spot (4v4 KOTH/TDM or 8p FFA), but 8-friend nights are the rarest scheduling case.
- **Differentiator:** Extremely weak outside of "it's our friend group's custom lightweight shooter with no 150 GB download."
- **Feature List:**
  - *MVP:* 4–6 weapons, 3 small symmetrical arena maps, FFA DM + 2v2/4v4 Gunfight + KOTH, bot backfill, scoreboard, lobby/relay join.
  - *Post-MVP:* Gun Game, Capture the Flag, custom match rules (HP/gravity/weapons), replay/killcam, 3 more maps.
- **Scope & Risk Assessment (1 dev + AI, €0):**
  - *Scope:* **Lowest technical risk.** Cleanly agent-buildable greybox/stylized arenas and weapon configs.
  - *Design Risk:* **High retention risk.** High skill-gap punishment, low clippability after week one, direct unfavorable comparison to free AAA shooters.
- **Shared Core Leverage:** Uses 100% of the shared shooter core directly, with minimal extra game-mode systems.

---

### Direction 2: Small-Scale Heist & Crime Sandbox Shooter (*ROB RUN* / *Payday-Lite* Scaled to €0)

- **Pitch:** A chaotic, taco-cartel heist shooter where 2–8 friends play either **Cops vs. Robbers** (asymmetric PvP) or **Crew vs. Bot Security** (co-op) inside compact, interactive heist venues (a Salsa Bank, a Nacho Casino, a Guac Vault) to crack objectives, haul heavy loot bags, and reach the getaway van.
- **Core Loop:** Briefing & loadout (30s) → infiltrate compact venue → crack vault / grab physical loot bags (which slow you down or force pistol-only carry) → trigger alarm & fend off rival player cops or bot SWAT → haul loot to getaway van before timer expires (8–12 min).
- **3 Pillars:**
  1. **Physical Loot-Carry Tension:** Grabbing more loot makes you richer *and* more vulnerable.
  2. **Compact, Interactive Heist Venues:** Small, vertical micro-sandboxes (breakable glass, alarm switches, vents, getaway gates) instead of an unbuildable open city.
  3. **Cops-and-Robbers Improvisation:** Captures the viral 2026 *ROB RUN* / *GTA* heist fantasy without needing persistent MMO servers.
- **Friend-Session Fit (2p / 4p / 8p):**
  - *2 players:* Fun as a **2-person co-op heist vs. bot guards** (or 1v1 cat-and-mouse stealth/chase), though PvP cops-vs-robbers feels sparse at 1v1.
  - *4 players:* **Golden sweet spot** for 4p co-op heist vs. bot SWAT or 2v2 Cops vs. Robbers.
  - *8 players:* Hilarious **4v4 Cops vs. Robbers** chaos—vault ambushes, roadblocks, last-second bag throws.
- **Differentiator:** Rides the exact late-2026 PC heist/crime wave (*ROB RUN* + *GTA VI* PC drought) while being private-lobby, cheater-free, and playable in 10 minutes.
- **Feature List:**
  - *MVP:* 1–2 compact heist maps (e.g., *Salsa Vault*), physical loot bag pickup/throw/deposit, alarm & getaway timer, 2 modes (Co-op vs. Bot Cops + Asymmetric PvP Cops vs. Robbers), 5 weapons + 2 heist gadgets (drill/breach charge, smoke/flash).
  - *Post-MVP:* 3 more themed heist venues, drivable getaway van / extraction chopper, stealth phase before loud alarm, cash-out meta upgrades between heists.
- **Scope & Risk Assessment (1 dev + AI, €0):**
  - *Scope:* **Medium-High.** Requires interactive level scripting (doors, alarms, drills, loot bags, extraction zones), smarter bot AI (patrol/SWAT waves), and asymmetric balancing.
  - *Risk:* Level design is much harder for AI agents to block out cleanly than arena maps; stealth/alarm edge cases can create frustrating bugs.
- **Shared Core Leverage:** Reuses character controller, gun feel, multiplayer, bots, audio, and UI, while adding an interaction/objective layer (carryables, hackable/drillable props, asymmetric team rules).

---

### Direction 3: Co-op PvE Tactical-Chaos Extraction / Horde Shooter ("Friendslop" Meets Tight Gunplay)

- **Pitch:** A 1–8 player co-op PvE extraction shooter where a squad of heavily armed taco-shop mercenaries drops into hostile, escalating zones to harvest absurd ingredients, survive waves of goofy-but-deadly AI enemies, and sprint back to the extraction truck before the zone collapses.
- **Core Loop:** Drop into compact zone → scavenge high-value objectives while fighting escalating AI waves → spend mid-run cash on absurd guns/turrets/perks → trigger loud extraction countdown → survive the final rush and escape (15–20 min run).
- **3 Pillars:**
  1. **Tight Gunplay in a Comedy-Chaos Wrapper:** *Deep Rock Galactic* / *ARC Raiders Ceasefire* gun satisfaction meets *R.E.P.O.* / *PEAK* slapstick.
  2. **Zero Skill-Gap Alienation:** Everyone is on the same team; skilled players clutch revives while casual friends carry loot or spam goofy gadgets.
  3. **Dramatic Extraction Climax:** Every run ends in a 60-second frantic sprint to the getaway vehicle—guaranteed clippable moments.
- **Friend-Session Fit (2p / 4p / 8p):**
  - *2 players:* **Excellent.** Co-op extraction scales naturally to duos with dynamic enemy scaling (plus optional bot squaddies).
  - *4 players:* **Peak sweet spot**—classic 4-player co-op squad chemistry (the *Lethal Company* / *DRG* / *R.E.P.O.* standard).
  - *8 players:* Works via scaled horde chaos ("mega-squad"), though voice comms get loud and map bottlenecks must be wide enough for 8 players.
- **Differentiator:** Directly answers the December 2026 market shift (PvE extraction demand validated by *ARC Raiders* & *Marathon* adding PvE on Dec 8, plus the massive *R.E.P.O.* / *PEAK* co-op wave) with punchier gun feel than typical physics-only "friendslop."
- **Feature List:**
  - *MVP:* 2 compact extraction zones, 3 distinct AI enemy archetypes (rusher, ranged shooter, heavy charger), loot/quota objective, downed-and-revive mechanic, loud extraction timer, 6 weapons + between-run perk upgrades, one-button team cheer/bark.
  - *Post-MVP:* Boss encounters, procedural room/objective mutators, friendly-fire hazard gadgets, endless horde mode, 4+ zones.
- **Scope & Risk Assessment (1 dev + AI, €0):**
  - *Scope:* **Medium-High.** PvE lives or dies on **enemy AI variety, navigation meshes, animation/telegraphing, and pacing director**—which are significantly more work to make feel great than PvP opponents.
  - *Risk:* If AI enemies feel dumb or repetitive, replayability drops faster than PvP. Also leaves the classic PvP friend-rivalry itch unscratched.
- **Shared Core Leverage:** Heavy use of FPS/TPS controller, gun feel, multiplayer, audio, and UI; stretches the bot AI system hardest (requires specialized PvE enemy behaviors and spawn director).

---

### Direction 4: Hybrid Party Arena Shooter (Escalating Mutator Rounds + Classic Modes)

- **Pitch:** A high-chaos, 2–8 player FPS/TPS party shooter (*ROUNDS* + *Stick Fight* + *Garry's Mod* energy built on crisp arcade gun feel) where matches play out as **7–9 lightning-fast rounds (60–120 seconds each)** with **between-round mutator/modifier drafts**—where trailing players pick the next round's wild rule or weapon twist—alongside a toggleable **Classic Arena playlist** (DM, Gunfight, KOTH) on the exact same core.
- **Core Loop:** Jump into a compact arena → play a 90-second shootout (FFA, Teams, or Objective) → **losing player(s) pick 1 of 3 absurd mutator/loadout cards** (e.g., *Extra Spicy Floor Is Lava*, *Low-Gravity Snipers*, *Big-Head Ricochet*, *Hot Potato Taco Bomb*, *Giant Knockback Shotguns*) → chaos escalates across 7 rounds → crown the Rumble Champion → instant 1-click rematch (8–12 min full match).
- **3 Pillars:**
  1. **Crisp Gun Feel First, Absurdity Second:** Underneath the comedy, shooting, moving, and hitting targets feel legitimately great—not clumsy ragdoll jank.
  2. **Built-In Comeback & Skill-Gap Equalizer:** Borrowing *ROUNDS*' genius, trailing players pick the next round's mutator or perk, turning skill gaps into hilarious upsets rather than stomps.
  3. **Data-Driven Variety at €0:** Because mutators, weapon stats, physics tweaks, and micro-arenas are modular ScriptableObject/JSON data, a solo dev + AI agent swarm can ship **dozens of hilarious combinations** with tiny art/code overhead.
- **Friend-Session Fit (2p / 4p / 8p):**
  - *2 players:* **Fantastic.** 1v1 *ROUNDS*-style escalating duels (with optional chaotic bot third-parties) are endlessly replayable and self-balancing.
  - *4 players:* **Fantastic.** 4p FFA Chaos or 2v2 Mutator Gunfight is the exact sweet spot of *Stick Fight*, *Bopl Battle*, and *Ultimate Chicken Horse*.
  - *8 players:* **Fantastic.** 8p FFA Rumble, 4v4 Team Mutator, or Infection/Taco-Tag turns into peak *Garry's Mod* / LAN-party pandemonium.
- **Differentiator:** Almost nobody in 2026 is combining **snappy 3D FPS/TPS gunplay** with ***ROUNDS*-style escalating mutator drafts** and **zero-friction 2–8p private lobbies**. It owns the "Nachos Rumble" name effortlessly instead of fighting it.
- **Feature List:**
  - *MVP:*
    - Tight FPS/TPS movement + 6 punchy base weapons (pistol, SMG, pump shotgun, rifle, sniper, meme launcher).
    - 4 compact, hazard-rich micro-arenas (agent-buildable stylized geometry: launch pads, pit hazards, verticality).
    - **Rumble Party Mode** (7-round match, 60–120s rounds, loser-picks-mutator draft with **15–20 data-driven mutators** modifying physics, weapons, scale, gravity, ricochet, explosive deaths, etc.).
    - **Classic Toggle** (Pure FFA DM, 2v2/4v4 Gunfight, KOTH with mutators off) using the exact same maps and weapons.
    - Bot backfill that respects mutators, exaggerated ragdoll deaths, one-button taunt/bark, instant rematch lobby.
  - *Post-MVP:*
    - Asymmetric party mini-modes on the same engine (Hot Potato / Taco Tag, Infection, Prop-Hunt-lite, Mini-Heist/Cashout).
    - Co-op PvE Survival Wave mutator mode (borrowing Direction 3's PvE appeal as a secondary mode!).
    - Custom Mutator Deck Builder & shareable match presets via dev console / JSON.
    - 4+ more arenas and 30+ additional mutators/meme weapons.
- **Scope & Risk Assessment (1 dev + AI, €0):**
  - *Scope:* **Best fit for 1 dev + AI agents.** Small arenas are fast to build and test; mutators are isolated, testable gameplay modifiers; no persistent economy, no complex stealth scripting, no massive AI director required for MVP.
  - *Risk:* **Medium-Low.** Main risk is mutator stacking bugs (e.g., two physics modifiers breaking player bounds)—easily mitigated by clean modifier architecture, kill-floor respawns, and automated agent soak tests.
- **Shared Core Leverage:** Maximizes every single shared-core pillar (gun feel, FPS/TPS controller, listen-server multiplayer, bots, dev console for live mutator testing, audio/barks, snappy UI) while keeping Classic Arena modes alive as a zero-cost bonus.

---

## 7. Comparative Scoring Matrix & Recommendation

Scoring scale: **1 (Poor) to 5 (Excellent)** weighted toward *Nachos Rumble 2*'s actual constraints (solo dev + AI agents, €0 permanent budget, 2–8 friends, listen-server + free relay, GitHub Releases).

| Criterion | Weight | Dir 1: Pure Arena (CoD-like) | Dir 2: Small-Scale Heist | Dir 3: Co-op PvE Extraction | Dir 4: Hybrid Party Arena |
| --- | :---: | :---: | :---: | :---: | :---: |
| **Fun at 2, 4, AND 8 players** | 20% | 3.0 | 3.5 | 4.0 | **5.0** |
| **Solo + AI €0 Feasibility (MVP in weeks, not years)** | 20% | **5.0** | 3.0 | 3.0 | **4.5** |
| **Skill-Gap Tolerance (mixed-skill friend groups)** | 15% | 1.5 | 3.5 | **5.0** | **4.5** |
| **Clippability & Friend-Night Replayability** | 15% | 2.0 | 4.5 | 4.5 | **5.0** |
| **Agent-Buildable Content Velocity (maps/modes/twists)** | 15% | 4.0 | 2.5 | 3.0 | **5.0** |
| **Shared Shooter Core Leverage** | 10% | **5.0** | 4.0 | 4.0 | **5.0** |
| **2026 Market Differentiation** | 5% | 1.0 | 4.0 | 4.0 | **4.5** |
| **Weighted Total (out of 5.0)** | **100%** | **3.28** | **3.48** | **3.88** | **4.80** |

### Clear Recommendation: **Direction 4 — Hybrid Party Arena Shooter (Escalating Mutator Rounds + Classic Modes)**

**Why Direction 4 wins decisively:**

1. **It solves the fatal flaw of a CoD-like without sacrificing gun feel.** You still build a legitimately snappy FPS/TPS shooter (and still let friends toggle on Pure Gunfight/DM/KOTH whenever they want a clean warm-up), but the flagship mode (*Rumble*) uses short 90-second rounds and **loser-drafted mutators** to guarantee laughter, comebacks, and fresh stories every single match.
2. **It is the only direction that plays at a 5/5 across 2, 4, and 8 players.** Two friends get an instant 3D *ROUNDS* duel; four friends get chaotic *Stick Fight*/*Bopl Battle* shootouts; eight friends get *Garry's Mod* LAN-party madness—with bots seamlessly filling gaps in any configuration.
3. **It is tailor-made for a solo developer + AI agent swarm at €0.** Instead of needing 12 AAA maps, complex stealth scripts, or a deep PvE AI director to feel "complete," 4 tight stylized micro-arenas + 6 punchy weapons + 20 modular mutators create **hundreds of distinct match permutations**. AI agents excel at implementing, balancing, and testing data-driven weapon/mutator modifiers and compact arenas.
4. **It naturally opens the door to Directions 2 & 3 post-MVP.** Once the shared shooter core and mutator/mode framework are rock-solid, adding a **Co-op Horde/Extraction Survival mode** (borrowing Direction 3's 2026 PvE appeal) or a **Vault-Grab / Cashout Party Mode** (borrowing Direction 2's *ROB RUN*/*THE FINALS* heist energy) becomes a clean post-MVP mode expansion rather than an upfront scope trap.
5. **It fits the brand.** *Nachos Rumble 2* sounds joyful, loud, spicy, and social—not like a grey-brown military simulator. Leaning into crisp arcade gunplay wrapped in escalating party chaos turns the €0 indie constraint into a creative superpower.

---

## Sources

- [ROB RUN on Steam](https://store.steampowered.com/app/4262460/ROB_RUN/)
- [SteamDB Live Charts (checked Dec 12, 2026)](https://steamdb.info/charts/)
- [Official Steam Charts](https://store.steampowered.com/charts/)
- [Anzen Digital Media — ROB RUN 549,661 Peak & Mixed Reviews](https://anzendigitalmedia.com/articles/rob-run-549661-peak-mixed-reviews-cheaters)
- [App2top — Kefir's ROB RUN Crime Sandbox Surge](https://app2top.com/news/kefir-has-a-new-phenomenon-the-crime-sandbox-rob-run-has-entered-the-top-25-most-popular-games-on-steam-298913.html)
- [Rockstar Newswire — Grand Theft Auto VI Now Available (Nov 19, 2026)](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available)
- [Take-Two Interactive Press Release (Nov 19, 2026)](https://ir.take2games.com/node/32696/)
- [Take-Two SEC Form 8-K Exhibit 99.1 (GTA VI Launch Sales & Metacritic)](https://www.sec.gov/Archives/edgar/data/946581/000162828026075217/exhibit9918k.htm)
- [Reuters / Investing.com — Take-Two Shatters Sales Record as GTA VI Launches](https://www.investing.com/news/stock-market-news/taketwo-shatters-sales-record-as-gta-vi-launches-to-massive-fanfare-5042505)
- [GamesRadar — GTA 6 Online Reportedly at Least 6 Months Away](https://www.gamesradar.com/games/grand-theft-auto/gta-6-online-reportedly-at-least-6-months-away/)
- [TechRadar — GTA 6 Online Mid-2027 Rumor](https://www.techradar.com/gaming/gta-6-online-rumor-suggests-mid-2027-launch-heres-why-story-dlc-could-be-the-priority-as-rockstar-boss-talks-up-great-single-player-experiences)
- [PC Gamer — GTA 6 Gave Steam a Weaker November & 83% Discovery Stat](https://www.pcgamer.com/games/grand-theft-auto/gta-6-gave-steam-a-weaker-november-than-the-previous-year-for-the-first-time-ever-and-83-percent-of-new-steam-games-failed-to-crack-10-concurrent-players-but-its-still-on-track-for-a-record-breaking-2026/)
- [MoneyWeek — Sam Houser & GTA Launch Cultural Impact](https://moneyweek.com/people/sam-houser-the-creative-genius-who-spread-gta-flu)
- [Lost Bitcoin on Steam (Velto Games, Dec 4, 2026)](https://store.steampowered.com/app/5427110/Lost_Bitcoin/)
- [Counter-Strike 2 on SteamDB](https://steamdb.info/app/730/charts/)
- [New York Attorney General Complaint — CS2 Loot Boxes (2026)](https://ag.ny.gov/sites/default/files/court-filings/new-york-v-valve-corporation-complaint-2026.pdf)
- [CS2 vs. VALORANT 2026 Player Metric Comparison](https://turbosmurfs.gg/article/cs2-vs-valorant)
- [Call of Duty Official Blog — Modern Warfare 4 Launch (Oct 23, 2026)](https://www.callofduty.com/blog/2026/10/call-of-duty-intel-modern-warfare-4-launch-xbox-game-pass)
- [Call of Duty: Modern Warfare 4 on Steam](https://store.steampowered.com/app/4435490/Call_of_Duty_Modern_Warfare_4/)
- [THE FINALS on SteamDB](https://steamdb.info/app/2073850/charts/)
- [ARC Raiders on SteamDB](https://steamdb.info/app/1808500/)
- [Nexon FY2025 Earnings Letter (ARC Raiders 960k CCU / 6M WAU)](https://pdf.irpocket.com/C3659/YpwX/MxJ9/ynGD.pdf)
- [GamesRadar — ARC Raiders and Marathon Both Adding PvE (Dec 8, 2026)](https://www.gamesradar.com/games/fps/arc-raiders-and-marathon-are-both-adding-pve-today-if-youre-wondering-how-extraction-shooters-are-doing/)
- [Escape from Tarkov on Steam](https://store.steampowered.com/app/3932890/Escape_from_Tark/)
- [GamesRadar — Escape from Tarkov 1.0 Steam Launch Issues](https://www.gamesradar.com/games/fps/after-9-years-escape-from-tarkov-version-1-0-arrives-on-steam-full-of-bugs-with-obscene-matchmaking-queues-ive-played-11-hours-that-recorded-on-steam-but-i-havent-entered-the-game-yet/)
- [R.E.P.O. on SteamDB](https://steamdb.info/app/3241660/charts/)
- [PC Gamer — Semiwork's R.E.P.O. Development Story](https://www.pcgamer.com/games/horror/lets-just-fail-quickly-this-time-semiwork-took-a-big-risk-on-repo-after-its-first-game-took-6-years-to-make-and-didnt-sell-very-well/)
- [Lethal Company on Steam](https://store.steampowered.com/app/1966720/Lethal_Company/)
- [Fast Company — Zeekerss Solo Creator Profile](https://www.fastcompany.com/91039890/zeekerss-most-innovative-companies-2024)
- [PEAK on Steam](https://store.steampowered.com/app/3527290/PEAK/)
- [GDC 2026 Trends Report (PEAK 300k+ Reviews)](https://investgame.net/wp-content/uploads/2026/05/2026-05-27-gdc26_trends_report_final_wp.pdf)
- [Deep Rock Galactic on Steam](https://store.steampowered.com/app/548430/Deep_Rock_Galactic/)
- [Ghost Ship Games About Page](https://ghostship.dk/)
- [Coffee Stain Capital Markets Presentation 2025](https://coffeestain.com/wp-content/uploads/Coffee-Stain-Capital-Markets-Event-2025-2.pdf)
- [Rust on SteamCharts](https://steamcharts.com/app/252490)
- [Rust on Steam](https://store.steampowered.com/app/252490/Rust/)
- [Garry's Mod on SteamCharts](https://steamcharts.com/app/4000)
- [Garry's Mod on Steam](https://store.steampowered.com/app/4000/Garry%27s_Mod/)
- [Facepunch Studios Official Site](https://facepunch.com/)
- [ROUNDS on Steam](https://store.steampowered.com/app/1557740/ROUNDS/)
- [Stick Fight: The Game on Steam](https://store.steampowered.com/app/674940/Stick_Fight%3A_The_Game/)
- [Bopl Battle on Steam](https://store.steampowered.com/app/1686940/Bopl_Battle/)
- [SpiderHeck on Steam](https://store.steampowered.com/app/1329500/SpiderHeck/)
- [Ultimate Chicken Horse on Steam](https://store.steampowered.com/app/386940/UltimateChickenHorse/)
- [Gang Beasts on Steam](https://store.steampowered.com/app/285900/Gang%20Beasts/)
- [Sensor Tower — 2026 Indie & New IP Breakout Report](https://sensortower.com/blog/indie-and-new-ip-break-out-without-denting-aaa)
- [GameGrin — Weekly Top Trending Games on Steam (Nov 30 – Dec 6, 2026)](https://www.gamegrin.com/news/weekly-top-trending-games-on-steam-30th-of-november-to-the-6th-of-december-2026/?tr=50)

## Assumptions

- Target audience for MVP is a private friend group of **2–8 players** coordinating over Discord/voice chat, with bots backfilling empty slots when fewer players are online.
- Permanent **€0 operating budget** rules out dedicated authoritative servers, paid anti-cheat services, paid asset packs, and paid marketing; multiplayer runs on a host listen-server + free relay tier.
- Distribution starts via **GitHub Releases** (zero-cost, frictionless zip/installer for friends), so retention depends on repeat friend-night fun rather than Steam algorithmic discovery or live-service progression grinds.
- Players in the target friend group have **mixed FPS skill levels**, making comeback mechanics, chaos mutators, or cooperative goals essential to prevent one-sided stomps.

## Open Questions

1. **Primary Perspective:** Should the shared shooter core default to **First-Person (FPS)** with an optional TPS toggle, or **Third-Person (TPS)** to better showcase silly character silhouettes, hats/cosmetics, and ragdoll comedy?
2. **Friend-Group Preference on PvP vs. Co-op:** Does the core playtest group lean toward **competitive party laughs (Direction 4)** or **cooperative PvE runs (Direction 3)** as the very first playable vertical slice?
3. **Post-MVP Expansion Order:** If Direction 4 is selected, should the first post-MVP mode pack add a **Co-op PvE Survival/Extraction mode** (Direction 3 DNA) or a **Mini-Heist / Cashout mode** (Direction 2 DNA)?
4. **Voice & Audio Comedy:** Will friends rely exclusively on Discord, or is in-game **one-button comedic voice barks / proximity audio** worth prioritizing in MVP for clippability?

## Confidence

**High (0.88 / 1.00)** on market facts and strategic recommendation. Every 2026 release date, Steam chart snapshot, review score, and studio fact was web-verified against primary or reputable secondary sources on December 12, 2026, with unverified figures (such as VALORANT's live 2026 concurrent count, ROB RUN's exact IAP breakdown, and unpublished indie headcounts) explicitly qualified. The strategic recommendation (Direction 4 over a pure CoD-like) is strongly supported by both the December 2026 market evidence and the hard constraints of a €0, 2–8 player, solo-dev + AI-agent project.
