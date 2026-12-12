# The Purser's Ledger

A jam-scale mystery on the night airship *Cormorant*, built with BeSpoke `v1.11.0` as an outside
user (Phase 72 of the BeSpoke roadmap). One crossing, four passengers, four secrets, one ledger.

## Pitch

You are Wren, purser of the steam airship *Cormorant* on its night run to Port Sable. Four
passengers boarded at dusk, and each carries one secret. When the ship docks, Captain Osgood
signs the ledger, and you must write one entry beside each name. The passengers walk the ship
on their own clocks; talk to them, look at their things, and be in the right room when two of
them meet. Rewind (`R`) and the timeline scrub are part of play: the ship's world rolls back, but
what you learned stays in your head.

## The four passengers and the four secrets

| Passenger | Secret (the true ledger entry) | How the player can learn it |
| --- | --- | --- |
| Mr Ambrose Tellwright, clockwork salesman | Sabotage | His sample case holds a spanner too big for clockwork birds; he visits the Engine Gallery mid-crossing and the relief valve is loosened after he leaves |
| Countess Ilse Marrow | A false name | Her trunk's lock plate bears a coronet and initials that do not match her name; Dr Quint calls her "Your Grace" when they meet on the Promenade |
| Dr Pell Quint, ship's guest physician | Smuggling | Their medical case hums and glows; the Countess warns them to keep it from the customs men |
| Miss Juniper Lark, aeronaut | Elopement (the harmless one) | She sneaks to the Engine Gallery, which looks like sabotage, to meet Fenwick the stoker and plan the registry at Port Sable |

Every passenger looks suspicious once; only the evidence separates them.

## Shape

- **Clock:** realtime, one tick a second. The ship docks at tick 480 (eight minutes). The Promenade meeting comes at about 1:36, the sabotage at about 3:10, and Lark's meeting at about 4:30.
- **Rooms (3):** Promenade Deck, Saloon, Engine Gallery, joined by exit marks.
- **People (7):** Wren (player), Captain Osgood, the four passengers, Fenwick the stoker.
- **Meetings:** passenger routines walk them between rooms at fixed ticks, always to a door first and in through the matching door, so nobody vanishes mid-room. A meeting's lines are
  said only when the player is in that room (`if Here(...)`), so where you stand decides what
  you hear.
- **Tension:** Tellwright loosens the relief valve. A hiss starts; mending it (USE the valve)
  saves the ship a rough landing and is itself proof.
- **Ending:** at docking the Captain opens the ledger, a chain of `dialogue` blocks, one choice
  per passenger. The count of true entries picks the ending, then `game over` offers RESTART
  and UNDO.
- **Music:** a calm cruise score per room and a tense score while the valve hisses.

## Engine features exercised

Realtime routines that cross scenes (`walk X to Room at Mark`), `Here`, timed facts, `when`
rules, `respond` tables, `dialogue` chains with `talk`, `{count ...}` in text, `game over`,
`hands off`, PNG backdrops and sprite sheets with mirrored walk loops, `room` blocks with walk
areas and exits, `include` across files, scores per scene, rewind, and the browser page packed
into one HTML file.

## Files

| Path | Holds |
| --- | --- |
| `scripts/main.bespoke` | Scenes, rooms, relations, the player, includes |
| `scripts/art.bespoke` | Images, sprites, areas |
| `scripts/passengers.bespoke` | Passenger routines, meetings, and their things |
| `scripts/ship.bespoke` | The valve, the Captain, docking, and the ledger |
| `scripts/music.bespoke` | Scores |
| `tools/draw_art.py` | Paints every PNG under `art/` from code (stdlib only) |
| `src/game_test.zig` | Story tests |
| `FRICTION.md` | Authoring friction for BeSpoke P72-03 |

## Out of scope for the jam

Layer images (behind / no-go), portraits, more than three rooms, saves across versions.
