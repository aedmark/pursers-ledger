# Friction log (BeSpoke Phase 72)

Authoring problems met while building this game as an outside user of BeSpoke `v1.9.0`, then `v1.10.0` and `v1.11.0`.
Each entry: what happened, how it was seen, and whether it is still open. These feed P72-03.

| # | Date | Area | What happened | Status |
| --- | --- | --- | --- | --- |
| F1 | 2026-12-11 | `bespoke init` | `--engine ../bespoke-engine-1.9.0` (relative to the new project) failed with "the engine checkout was not found"; the path resolves from the current directory, and the error does not name the path it tried. | Open |
| F2 | 2026-12-11 | Starter build | `zig build test` caches its run: `scripts/` and `art/` are read at run time but are not build inputs, so a broken script or a missing PNG still reports success. Seen by appending a junk line to `scripts/music.bespoke` (`run test cached`, exit 0). Worked around here with `run_tests.has_side_effects = true` in `build.zig`; the engine's `src/scaffold/build.zig.tmpl` still has it on `main`. `zig build web` does rerun its package step. | Worked around locally |
| F3 | 2026-12-11 | Starter host | The headless run prints "REWINDING TO TICK 2" then "Rewound Simulation Clock Restored: Tick 3". | Open, not yet checked whether this is intended |
| F4 | 2026-12-11 | Starter layout | `pack_game_page.py` writes `dist/index.html`, which the generated `.gitignore` does not ignore. | Worked around locally |
| F5 | 2026-12-11 | Starter docs | The generated README says typed commands are not available in the browser, but the generated `src/web.zig` turns the command bar on (`.command_bar = true`), and it works. | Fixed in this README |
| F6 | 2026-12-11 | Language | `if Correct(A) and Correct(B):` fails with `expected ':', found 'and'`. `when` rules, `where` guards, and choice guards take `and`; an `if` takes one condition. The guide's "Conditions may use not, and, and or" sits under choices, and was untrue for them too. Nested the ifs. | Fixed upstream after 1.11.0 (P73-01, D-335, unreleased): `if`, `wait until`, and choice guards take `and` and `or`. This game stays on 1.11.0, so its ifs stay nested |
| F7 | 2026-12-11 | Language | `when Valve forgets Tampered:` answers only expiry, not an explicit `forget`; the alarm music never stopped after mending. The spec says so ("an expiry rule"), but the word reads as any forgetting and `bespoke check` gives no hint. The generated starter uses `forgets` on a timed fact, which teaches the pattern. Moved `stop score` into the handler that forgets. | Worked around locally |
| F8 | 2026-12-11 | Packing | `pack_game_page.py` refuses to overwrite its own earlier output ("refusing to overwrite dist/index.html"), so every rebuild needs an `rm` first. | Open |
| F9 | 2026-12-11 | Browser page | The stage HUD says `[-]/[+] speed`, but the generated page ignores both keys (pressed and dispatched in Chrome; the clock stayed at 1.0 s). Waiting out a four-minute crossing while testing hurts. | Open |
| F10 | 2026-12-11 | Browser page | After `game over` the graphic page shows the ending text and nothing else: no RESTART, RESTORE, or UNDO prompt, and the clock keeps counting. A player must know to press Enter and type RESTART. | Open |
| F12 | 2026-12-11 | Movement | `walk X to Room at Mark` with no walkway sets the person down in the other room on the next tick, so they vanish from wherever they stood (maintainer playtest: "people just randomly disappear from the deck"). The fix is a walk to the door, a pause, then the set-down; with walkers covering ~33 art px a tick and the page drawing a tick behind, a one-tick pause was not always seen, so it is two. A `walk X through <ExitMark>` form, or an exit that also takes non-players, would say this in one line. A host test also has no supported way to ask which room someone stands in; `src/game_test.zig` reads the internal spatial graph. | Worked around locally |
| F13 | 2026-12-11 | Testing positions | `SpatialSystem.get_position` is in coarse units (the promenade's bow reads about 35, its door about 3), not art pixels, and a cross-room walk slides that position toward the other room's mark while the drawn person has already gone. A position-based "did they walk to the door" test passed with the bug present. | Noted |
| F11 | 2026-12-11 | Guide | Learning `if` / `if not` from the Lamplighter proof, which orders branches so a mutating branch comes last, led to the same ordering trick here; the spec has `else:` (D-271), which removes the trap. The reference proof predates `else`. | Switched to `else`; `src/game_test.zig` now checks the mend says one line, and `golden.txt` holds a whole crossing. Upstream after 1.11.0 (P73-02, D-336, unreleased): `else if`, and `bespoke check` warns when an `if` follows its opposite and the first branch changes the fact; it found seven such double replies in Signal 47 and The Paper Kingdom |
| F14 | 2026-12-11 | Presentation | Every `say` line went to the scrolling log under the stage, so dialogue and the Captain's warnings were missed while the clock ran on (maintainer playtest: "dialog and important messages get lost in the bottom ticker"). A script could not send lines to the click-through box that duels use. | Fixed upstream in 1.10.0: `speech: click` (D-332); the game uses it, and the clock waits while a box is open |
| F15 | 2026-12-11 | Starter smoke | After adding `speech: click`, the generated `web/smoke.js` failed at tick 4: it steps the clock 40 times, and the first message box holds it. Fixed here by pressing Enter while `wasm_message_pending()`; the template's smoke check could do the same. | Fixed locally; template fixed upstream after 1.10.0 |

## Checked and working

- Publishing: the generated CI already fetches the engine at the pinned tag and rewrites the local `.path`, so the repository builds on GitHub with no change. Adding Pages took one packing step and a deploy job (`.github/workflows/build.yml`); the template could offer that job.

- `include "scripts/music.bespoke"` from `scripts/main.bespoke`, and `image Title from "art/title.png"`: `bespoke check`, `zig build test`, headless run, `zig build web`, and `web/smoke.js` pass. The web build compiles the package on the host, so includes and PNGs reach the browser.
- `python3 ../bespoke-engine-1.9.0/tools/pack_game_page.py zig-out/web dist/index.html` gives one 875 KB HTML file for the starter.

- The game, The Purser's Ledger: three rooms, seven people drawn from code, four passengers on their own clocks, a timed sabotage, and a ledger of chained `dialogue` blocks. `zig build test` (6 story tests, one broken on purpose and seen to fail), a headless run of the whole crossing, `zig build web`, `web/smoke.js`, and the packed page (1,032,057 bytes) all pass. After the first playtest the crossing doubled to eight minutes (docking at 480) and every passenger now leaves and enters by a door; seen frame by frame in Chrome. Played in Chrome from boarding to the perfect ending: TALK by click walks Wren over and opens the dialogue, doors change rooms, LOOK and USE answer, the valve hisses and mends, the ship docks, and the ledger counts four of four. No console errors.

## Not yet tried

- BeSpoke Studio opening and saving this folder from disk (needs a folder picker by hand).
- Sound in the browser (the page starts muted; not listened to).
- The desktop window (`zig build run` without `--headless`).
