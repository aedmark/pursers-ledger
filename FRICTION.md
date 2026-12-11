# Friction log (BeSpoke Phase 72)

Authoring problems met while building this game as an outside user of BeSpoke `v1.9.0`.
Each entry: what happened, how it was seen, and whether it is still open. These feed P72-03.

| # | Date | Area | What happened | Status |
| --- | --- | --- | --- | --- |
| F1 | 2026-12-11 | `bespoke init` | `--engine ../bespoke-engine-1.9.0` (relative to the new project) failed with "the engine checkout was not found"; the path resolves from the current directory, and the error does not name the path it tried. | Open |
| F2 | 2026-12-11 | Starter build | `zig build test` caches its run: `scripts/` and `art/` are read at run time but are not build inputs, so a broken script or a missing PNG still reports success. Seen by appending a junk line to `scripts/music.bespoke` (`run test cached`, exit 0). Worked around here with `run_tests.has_side_effects = true` in `build.zig`; the engine's `src/scaffold/build.zig.tmpl` still has it on `main`. `zig build web` does rerun its package step. | Worked around locally |
| F3 | 2026-12-11 | Starter host | The headless run prints "REWINDING TO TICK 2" then "Rewound Simulation Clock Restored: Tick 3". | Open, not yet checked whether this is intended |
| F4 | 2026-12-11 | Starter layout | `pack_game_page.py` writes `dist/index.html`, which the generated `.gitignore` does not ignore. | Worked around locally |

## Checked and working

- `include "scripts/music.bespoke"` from `scripts/main.bespoke`, and `image Title from "art/title.png"`: `bespoke check`, `zig build test`, headless run, `zig build web`, and `web/smoke.js` pass. The web build compiles the package on the host, so includes and PNGs reach the browser.
- `python3 ../bespoke-engine-1.9.0/tools/pack_game_page.py zig-out/web dist/index.html` gives one 875 KB HTML file for the starter.

## Not yet tried

- BeSpoke Studio opening and saving this folder from disk (needs a folder picker by hand).
- A real game: the starter is still the generated lighthouse scene.
