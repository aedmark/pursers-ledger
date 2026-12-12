# The Purser's Ledger

A night crossing on the steam airship *Cormorant*. You are Wren, the purser. Four passengers
boarded at dusk, each with one secret; when the ship docks, you write one entry beside each
name in the ledger. Built on the [BeSpoke Engine](https://github.com/aedmark/bespoke-engine)
`v1.9.0`, for Phase 72 (an external jam game). `DESIGN.md` holds the scope; `FRICTION.md`
logs what got in the way.

## How to play

Click a mark to walk; right-click (or the verb bar) picks WALK, LOOK, TALK, TAKE, or USE.
Walk through a door to change rooms. Passengers keep their own clocks, and what you overhear
depends on where you stand. `R` rewinds and the timeline bar scrubs: the ship rolls back, but
what you learned stays with you. Number keys answer a dialogue. The ship docks after eight
minutes; after the ending, press Enter and type RESTART or UNDO.

## Layout

| Path | Purpose |
| --- | --- |
| `scripts/main.bespoke` | Scenes, rooms, relations, the player, and the includes |
| `scripts/art.bespoke`, `scripts/music.bespoke` | Images, sprites, click areas; the scores |
| `scripts/passengers.bespoke`, `scripts/ship.bespoke` | Passenger routines and talk; the valve, docking, and the ledger |
| `art/`, `tools/draw_art.py` | Every PNG, painted from code (`python3 tools/draw_art.py`, `--check` fails on drift) |
| `src/main.zig` | The host: runs the script in a window, or headless |
| `src/game_test.zig` | Tests that compile the script and check its simulation |
| `src/web.zig`, `web/` | The browser version: the engine's WebAssembly runtime, a page, and a smoke check |
| `.github/workflows/build.yml` | Builds and tests on Linux and macOS, and builds the browser version |
| `build.zig`, `build.zig.zon` | The build, with the engine as the `bespoke` dependency |

## Commands

Play while writing; the game reads `scripts/` each time it starts:

```bash
zig build run
```

```bash
zig build run -- --headless --ticks 80
```

Check the story:

```bash
zig build test
```

One test plays a whole crossing and compares everything said with `golden.txt`; a mismatch writes
`golden.actual.txt`. After an intended story change, rewrite it with `zig build test -Dupdate-golden`
and read the diff.

Build a release. `-Dbundle` compiles the script with the engine's compiler and embeds it, so
the executable in `zig-out/bin/` runs on its own:

```bash
zig build -Dbundle -Doptimize=ReleaseSafe
```

Build the browser version into `zig-out/web/`, check it, and serve it (a browser will not load
the module from a `file://` page):

```bash
zig build web
```

```bash
node web/smoke.js
```

```bash
python3 -m http.server -d zig-out/web 8000
```

Pack the browser build into one HTML file for upload (the packer will not overwrite, so
remove the old file first):

```bash
rm -f dist/index.html && python3 ../bespoke-engine-1.11.0/tools/pack_game_page.py zig-out/web dist/index.html
```

## Requirements

Zig 0.17.1 and the SDL2 development libraries (`libsdl2-dev` on Debian and Ubuntu, `sdl2` in
Homebrew, `mingw-w64-x86_64-SDL2` in MSYS2 on Windows, building with
`-Dtarget=x86_64-windows-gnu --search-prefix <msys64>/mingw64`). The browser build needs no
SDL at run time; its build compiles the script with the engine's native tool. `node` is needed
only for the smoke check.

`build.zig.zon` points at the engine checkout used by `bespoke init`. Update `.path` if the
engine moves. Both CI jobs fetch the released tag in `BESPOKE_ENGINE_REF` from GitHub.
Test your game against a new release before changing that pin. To reproduce the CI engine
version locally, point `.path` at a checkout of the same tag.

## Licensing

There is no project-wide license. Choose how to license your own code, writing, and art.
[LICENSE-BeSpoke](LICENSE-BeSpoke) contains the MIT notice for BeSpoke and the starter
files copied from it. Keep that notice with copies or substantial portions of BeSpoke
that you distribute, including native bundles and browser builds that contain the engine.
The BeSpoke notice encourages disclosure of agentic use and does not require it.

## Next steps

Change a line in `scripts/main.bespoke`, run `zig build test`, and add a test to
`src/game_test.zig` for each puzzle you write. The engine's `docs/AUTHORING.md` teaches the
language, and its `docs/script_spec.md` is the full reference.
