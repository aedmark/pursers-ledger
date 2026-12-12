#!/usr/bin/env python3
"""Paints every PNG the game uses into art/, from code, with the standard library only.

BeSpoke art is 320x180 per backdrop, every pixel opaque or fully transparent. Run from the
project root:  python3 tools/draw_art.py   (add --check to fail when art/ differs from the code).
"""
import math
import random
import struct
import sys
import zlib
from pathlib import Path

ART = Path(__file__).resolve().parent.parent / "art"
CLEAR = None


class Canvas:
    def __init__(self, w, h, fill=CLEAR):
        self.w, self.h = w, h
        self.px = [[fill] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x0, x1, y, c):
        self.rect(x0, y, x1 - x0 + 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, 1, y1 - y0 + 1, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=1):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = math.hypot(xx - cx, yy - cy)
                if r - t < d <= r + 0.5:
                    self.set(xx, yy, c)

    def blit(self, other, ox, oy):
        for y in range(other.h):
            for x in range(other.w):
                if other.px[y][x] is not None:
                    self.set(ox + x, oy + y, other.px[y][x])

    def mirrored(self):
        out = Canvas(self.w, self.h)
        for y in range(self.h):
            out.px[y] = list(reversed(self.px[y]))
        return out

    def png(self):
        raw = bytearray()
        for row in self.px:
            raw.append(0)
            for c in row:
                raw += bytes((0, 0, 0, 0)) if c is None else bytes((*c, 255))

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def hexc(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


BRASS, BRASS_DK, BRASS_LT = hexc("b8862b"), hexc("7a5518"), hexc("e8c060")
IRON, IRON_DK, IRON_LT = hexc("3a3d44"), hexc("23252b"), hexc("5d626c")
WOOD, WOOD_DK, WOOD_LT = hexc("6b3f24"), hexc("472814"), hexc("8c5a35")
NIGHT_TOP, NIGHT_LOW = hexc("0b1030"), hexc("2a2f63")
CLOUD, CLOUD_LT = hexc("4a4f86"), hexc("6e72a8")
CREAM, BLACK = hexc("efe4c8"), hexc("141218")
GLOW, GLOW_LT, EMBER = hexc("ff9a2e"), hexc("ffd27a"), hexc("c2401c")


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky(c, y0, y1, seed):
    rnd = random.Random(seed)
    for y in range(y0, y1):
        c.hline(0, c.w - 1, y, lerp(NIGHT_TOP, NIGHT_LOW, (y - y0) / max(1, y1 - y0 - 1)))
    for _ in range(70):
        c.set(rnd.randrange(c.w), rnd.randrange(y0, y1 - 10), CREAM if rnd.random() < 0.3 else CLOUD_LT)
    for _ in range(6):
        cx, cy, n = rnd.randrange(c.w), rnd.randrange(y0 + 25, y1), rnd.randrange(3, 6)
        for i in range(n):
            c.disc(cx + i * 7, cy - (i % 2) * 3, 5, CLOUD)
        c.hline(cx - 4, cx + n * 7, cy - 4, CLOUD_LT)


def planks(c, y0, y1, base, dark, light, step=6):
    for y in range(y0, y1):
        c.hline(0, c.w - 1, y, base)
    for y in range(y0, y1, step):
        c.hline(0, c.w - 1, y, dark)
    for i, y in enumerate(range(y0, y1, step)):
        for x in range((i * 23) % 40, c.w, 40):
            c.vline(x, y, min(y1 - 1, y + step - 1), dark)
            c.set(x + 1, y + 1, light)


def pipe_h(c, x0, x1, y, t=4):
    c.rect(x0, y, x1 - x0, t, BRASS)
    c.hline(x0, x1 - 1, y, BRASS_LT)
    c.hline(x0, x1 - 1, y + t - 1, BRASS_DK)
    for x in range(x0 + 10, x1, 30):
        c.rect(x, y - 1, 3, t + 2, BRASS_DK)


def pipe_v(c, x, y0, y1, t=4):
    c.rect(x, y0, t, y1 - y0, BRASS)
    c.vline(x, y0, y1 - 1, BRASS_LT)
    c.vline(x + t - 1, y0, y1 - 1, BRASS_DK)
    for y in range(y0 + 8, y1, 24):
        c.rect(x - 1, y, t + 2, 3, BRASS_DK)


def porthole(c, cx, cy, r, seed):
    inner = Canvas(2 * r + 1, 2 * r + 1)
    sky(inner, 0, inner.h, seed)
    for y in range(inner.h):
        for x in range(inner.w):
            if (x - r) ** 2 + (y - r) ** 2 > (r - 2) ** 2:
                inner.px[y][x] = None
    c.blit(inner, cx - r, cy - r)
    c.ring(cx, cy, r, BRASS, 3)
    c.ring(cx, cy, r - 2, BRASS_DK, 1)
    for a in range(0, 360, 45):
        c.set(round(cx + (r - 1) * math.cos(math.radians(a))), round(cy + (r - 1) * math.sin(math.radians(a))), BRASS_LT)


def gauge(c, cx, cy, r, angle):
    c.disc(cx, cy, r, CREAM)
    c.ring(cx, cy, r, BRASS, 2)
    for i in range(int(r * 0.8)):
        c.set(round(cx + i * math.cos(angle)), round(cy + i * math.sin(angle)), EMBER)


# Floors end at row 125: the message log covers the stage from row 126 (BeSpoke D-124).
def promenade():
    c = Canvas(320, 180)
    c.rect(0, 0, 320, 180, WOOD_DK)
    # A glazed gallery: tall windows onto the night, brass mullions.
    sky(c, 8, 78, 11)
    c.disc(250, 26, 9, CREAM)
    c.disc(254, 23, 8, NIGHT_TOP)
    for x in range(0, 321, 64):
        c.rect(x - 3, 6, 6, 74, BRASS)
        c.vline(x - 3, 6, 79, BRASS_LT)
    c.rect(0, 4, 320, 4, BRASS)
    c.rect(0, 78, 320, 4, BRASS)
    c.hline(0, 319, 4, BRASS_LT)
    # The rail along the windows.
    c.rect(0, 70, 320, 2, BRASS_LT)
    for x in range(4, 320, 10):
        c.vline(x, 72, 78, BRASS_DK)
    # A lifeboat slung outside, seen through the glass.
    c.rect(130, 48, 60, 10, WOOD)
    c.rect(134, 58, 52, 4, WOOD_DK)
    c.hline(130, 189, 48, WOOD_LT)
    c.vline(140, 20, 48, IRON_LT)
    c.vline(180, 20, 48, IRON_LT)
    # A speaking tube from the bridge.
    pipe_v(c, 296, 30, 96, 5)
    c.disc(298, 30, 5, BRASS)
    c.disc(298, 30, 3, BLACK)
    planks(c, 82, 180, WOOD, WOOD_DK, WOOD_LT)
    # The door aft to the saloon.
    c.rect(10, 40, 26, 46, WOOD_LT)
    c.rect(13, 43, 20, 40, WOOD_DK)
    c.disc(29, 64, 1, BRASS_LT)
    return c


def saloon():
    c = Canvas(320, 180)
    c.rect(0, 0, 320, 88, WOOD)
    for x in range(0, 320, 32):
        c.rect(x + 3, 10, 26, 32, WOOD_DK)
        c.rect(x + 5, 12, 22, 28, WOOD)
        c.rect(x + 3, 48, 26, 32, WOOD_DK)
        c.rect(x + 5, 50, 22, 28, WOOD)
    c.rect(0, 84, 320, 4, BRASS)
    porthole(c, 70, 30, 14, 21)
    porthole(c, 250, 30, 14, 22)
    # The chandelier.
    c.vline(160, 0, 14, BRASS_DK)
    c.rect(146, 14, 28, 4, BRASS)
    for x in (146, 153, 160, 167, 173):
        c.rect(x, 10, 2, 4, CREAM)
        c.set(x, 9, GLOW_LT)
    # Carpet.
    for y in range(88, 180):
        c.hline(0, 319, y, hexc("5a1d24") if (y // 4) % 2 else hexc("641f28"))
    for x in range(0, 320, 16):
        c.vline(x, 88, 179, hexc("7d3a2a"))
    # The purser's desk with the ledger, right of centre.
    c.rect(196, 74, 44, 6, WOOD_LT)
    c.rect(198, 80, 4, 18, WOOD_DK)
    c.rect(234, 80, 4, 18, WOOD_DK)
    c.rect(210, 70, 16, 4, hexc("2b3d6b"))
    c.hline(210, 225, 70, CREAM)
    # The countess's trunk, left of centre.
    c.rect(92, 76, 30, 18, hexc("3b2a4a"))
    c.rect(92, 76, 30, 3, BRASS)
    c.rect(105, 82, 4, 4, BRASS_LT)
    # The hatch down to the engine gallery, far right.
    c.rect(286, 46, 28, 42, IRON)
    c.rect(289, 49, 22, 36, IRON_DK)
    for y in range(52, 84, 6):
        c.hline(291, 308, y, IRON_LT)
    # The door forward to the promenade, far left.
    c.rect(6, 42, 26, 46, WOOD_LT)
    c.rect(9, 45, 20, 40, WOOD_DK)
    c.disc(25, 66, 1, BRASS_LT)
    return c


def engine_gallery():
    c = Canvas(320, 180)
    c.rect(0, 0, 320, 180, IRON_DK)
    for y in range(0, 90, 12):
        c.hline(0, 319, y, IRON)
    for x in range(0, 320, 20):
        for y in range(4, 90, 12):
            c.set(x + 3, y, IRON_LT)
    # The boiler, glowing through its door.
    c.rect(120, 20, 90, 70, IRON)
    c.rect(120, 20, 90, 3, IRON_LT)
    for y in range(26, 88, 10):
        c.hline(122, 207, y, IRON_DK)
    c.rect(148, 54, 34, 26, BLACK)
    c.rect(151, 57, 28, 20, EMBER)
    c.rect(155, 61, 20, 12, GLOW)
    c.rect(160, 64, 10, 6, GLOW_LT)
    gauge(c, 140, 36, 7, -0.6)
    gauge(c, 190, 36, 7, 0.4)
    pipe_h(c, 0, 320, 12, 5)
    pipe_v(c, 112, 12, 90, 5)
    pipe_v(c, 214, 12, 90, 5)
    pipe_h(c, 214, 270, 50, 4)
    # The relief valve stands on its pipe at x 270 (the valve sprite draws over it).
    pipe_v(c, 268, 50, 96, 4)
    # The coal bunker, left.
    c.rect(34, 58, 50, 32, WOOD_DK)
    c.rect(34, 58, 50, 3, WOOD_LT)
    rnd = random.Random(5)
    for _ in range(80):
        c.set(rnd.randrange(38, 80), rnd.randrange(52, 60), BLACK if rnd.random() < 0.6 else IRON_LT)
    # The ladder up to the saloon, far left.
    for x in (8, 22):
        c.vline(x, 0, 92, BRASS_DK)
    for y in range(6, 92, 8):
        c.hline(8, 22, y, BRASS)
    # An iron grating floor.
    for y in range(90, 180):
        c.hline(0, 319, y, IRON)
    for y in range(90, 180, 5):
        c.hline(0, 319, y, IRON_DK)
    for x in range(0, 320, 5):
        c.vline(x, 90, 179, IRON_DK)
    return c


# People: 12x24 frames. Frame 0 and 1 face the viewer (1 bobs), frames 2 and 3 step right.
def person(look, frame):
    c = Canvas(12, 24)
    coat, coat_dk, skin, hair, legs = look["coat"], look["coat_dk"], look["skin"], look["hair"], look["legs"]
    bob = 1 if frame == 1 else 0
    side = frame >= 2
    # Legs.
    if not side:
        c.rect(4, 18, 2, 6, legs)
        c.rect(7, 18, 2, 6, legs)
    elif frame == 2:
        c.rect(3, 18, 2, 6, legs)
        c.rect(7, 18, 2, 5, legs)
        c.rect(8, 23, 2, 1, legs)
    else:
        c.rect(5, 18, 2, 6, legs)
        c.rect(6, 23, 2, 1, legs)
    # Coat or dress.
    top = 8 + bob
    if look.get("dress"):
        for i, y in enumerate(range(top, 21)):
            w = 6 + i // 3
            c.hline(6 - w // 2, 5 + (w + 1) // 2, y, coat if y % 4 else coat_dk)
    else:
        c.rect(3 if not side else 4, top, 6 if not side else 5, 11 - bob, coat)
        c.vline(5 if not side else 7, top, 18, coat_dk)
        c.set(6, top + 2, look.get("button", BRASS_LT))
        c.set(6, top + 5, look.get("button", BRASS_LT))
    # Arms.
    if not side:
        c.rect(2, top + 1, 1, 7, coat_dk)
        c.rect(9, top + 1, 1, 7, coat_dk)
        c.set(2, top + 8, skin)
        c.set(9, top + 8, skin)
    else:
        c.rect(6, top + 1, 2, 6, coat_dk)
        c.set(7 if frame == 2 else 5, top + 7, skin)
    # Head.
    hy = 3 + bob
    c.rect(4, hy, 4, 5, skin)
    if not side:
        c.set(5, hy + 2, BLACK)
        c.set(7, hy + 2, BLACK)
    else:
        c.set(7, hy + 2, BLACK)
        c.set(8, hy + 3, skin)
    c.rect(4, hy, 4, 1, hair)
    if not side:
        c.vline(3, hy, hy + 3, hair)
        c.vline(8, hy, hy + 3, hair)
    else:
        c.vline(4, hy, hy + 3, hair)
    hat = look["hat"]
    if hat == "top":
        c.rect(4, hy - 4, 4, 4, BLACK)
        c.rect(3, hy - 1, 6, 1, BLACK)
        c.hline(4, 7, hy - 2, EMBER)
    elif hat == "cap":
        c.rect(3, hy - 2, 6, 2, look["cap"])
        c.hline(3 if not side else 5, 8 if not side else 9, hy, BLACK)
        c.set(6, hy - 2, BRASS_LT)
    elif hat == "bonnet":
        c.rect(3, hy - 2, 6, 3, look["cap"])
        c.set(9, hy - 1, hexc("d05080"))
    elif hat == "goggles":
        c.rect(3, hy - 1, 6, 2, hair)
        c.set(5 if not side else 7, hy, BRASS_LT)
        c.set(7 if not side else 8, hy, BRASS_LT)
    elif hat == "bun":
        c.rect(5, hy - 2, 2, 2, hair)
    return c


PEOPLE = {
    "wren": dict(coat=hexc("2b3d6b"), coat_dk=hexc("1c2848"), skin=hexc("c98d62"), hair=hexc("3a2416"),
                 legs=hexc("1c1c24"), hat="cap", cap=hexc("2b3d6b")),
    "osgood": dict(coat=hexc("eae2cf"), coat_dk=hexc("b8ad94"), skin=hexc("e8b48e"), hair=hexc("9a9a9a"),
                   legs=hexc("23252b"), hat="cap", cap=hexc("1c2848"), button=BRASS),
    "tellwright": dict(coat=hexc("6b5a2a"), coat_dk=hexc("4a3d1a"), skin=hexc("f0c09a"), hair=hexc("7a4a1a"),
                       legs=hexc("3a3020"), hat="top"),
    "marrow": dict(coat=hexc("5c2a6b"), coat_dk=hexc("3b1a48"), skin=hexc("f2d0b8"), hair=hexc("1a1418"),
                   legs=hexc("3b1a48"), hat="bun", dress=True),
    "quint": dict(coat=hexc("2f5a4a"), coat_dk=hexc("1e3c31"), skin=hexc("8a5a3c"), hair=hexc("1a1a1a"),
                  legs=hexc("1e1e1e"), hat="top"),
    "lark": dict(coat=hexc("a0562a"), coat_dk=hexc("74391a"), skin=hexc("f0c8a8"), hair=hexc("c87a2a"),
                 legs=hexc("4a3020"), hat="goggles"),
    "fenwick": dict(coat=hexc("4a4a52"), coat_dk=hexc("2e2e34"), skin=hexc("b87a52"), hair=hexc("2a1a10"),
                    legs=hexc("2a2a2a"), hat="cap", cap=hexc("2e2e34"), button=IRON_LT),
}


def sheet(frames):
    w, h = frames[0].w, frames[0].h
    out = Canvas(w * len(frames), h)
    for i, f in enumerate(frames):
        out.blit(f, i * w, 0)
    return out


def valve_sheet():
    frames = []
    for hiss in range(3):
        f = Canvas(16, 24)
        f.rect(6, 10, 4, 14, BRASS)
        f.vline(6, 10, 23, BRASS_LT)
        f.ring(8, 8, 6, BRASS, 2)
        f.disc(8, 8, 2, BRASS_DK)
        for a in range(0, 360, 60):
            f.set(round(8 + 6 * math.cos(math.radians(a))), round(8 + 6 * math.sin(math.radians(a))), BRASS_LT)
        if hiss:
            for i in range(6):
                f.set(11 + (i + hiss) % 4, 4 - i // 2 + (hiss % 2), CREAM)
                f.set(12 + (i * 2 + hiss) % 4, 2 + i // 3, hexc("c8c8d8"))
        frames.append(f)
    return sheet(frames)


def case_sheet(glow):
    frames = []
    for i in range(2 if glow else 1):
        f = Canvas(14, 10)
        body = hexc("2a1a10") if glow else hexc("6b5a2a")
        f.rect(0, 3, 14, 7, body)
        f.rect(5, 0, 4, 3, BRASS_DK)
        f.rect(6, 1, 2, 2, CLEAR)
        f.hline(0, 13, 3, BRASS)
        f.set(3, 6, BRASS_LT)
        f.set(10, 6, BRASS_LT)
        if glow:
            seam = hexc("7affc8") if i == 0 else hexc("3ac890")
            f.hline(1, 12, 4, seam)
        frames.append(f)
    return sheet(frames)


def build():
    out = {
        "promenade.png": promenade(),
        "saloon.png": saloon(),
        "engine_gallery.png": engine_gallery(),
        "valve.png": valve_sheet(),
        "medical_case.png": case_sheet(True),
        "sample_case.png": case_sheet(False),
    }
    for name, look in PEOPLE.items():
        out[f"{name}.png"] = sheet([person(look, f) for f in range(4)])
    return {name: canvas.png() for name, canvas in out.items()}


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    ART.mkdir(exist_ok=True)
    for name, data in sorted(build().items()):
        path = ART / name
        if check:
            if not path.exists() or path.read_bytes() != data:
                stale.append(name)
        else:
            path.write_bytes(data)
    if check:
        if stale:
            print("stale art: " + ", ".join(stale))
            return 1
        print("art is current")
        return 0
    print(f"wrote {len(build())} images to {ART}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
