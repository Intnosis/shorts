"""Procedural sets as lists of primitives. Deterministic for a given seed.

The stage is the area around the origin; cameras look from -Y towards +Y, so
indoor sets have no front wall. Tall props stay behind or beside the stage.
"""

from __future__ import annotations

import random

from core.constants import INDOOR_LOCATIONS

WOOD = (0.30, 0.14, 0.045)
DARK_WOOD = (0.12, 0.05, 0.02)
METAL = (0.22, 0.24, 0.27)
GLASS = (0.30, 0.62, 0.85)
LEAF = (0.06, 0.30, 0.07)
WHITE = (0.80, 0.80, 0.78)
BRIGHT = ((0.75, 0.08, 0.06), (0.07, 0.25, 0.70), (0.90, 0.62, 0.04),
          (0.10, 0.48, 0.16), (0.45, 0.10, 0.55), (0.85, 0.30, 0.04))


class Builder:
    def __init__(self, seed: int) -> None:
        self.rng = random.Random(seed)
        self.objects: list[dict] = []

    def add(self, shape, center, size, color, emission=0.0):
        self.objects.append({"shape": shape, "center": [round(v, 3) for v in center],
                             "size": [round(v, 3) for v in size], "color": list(color),
                             "emission": emission})

    def box(self, center, size, color, emission=0.0):
        self.add("box", center, size, color, emission)

    def tree(self, x, y):
        h = self.rng.uniform(1.1, 1.8)
        self.add("cylinder", (x, y, h / 2), (0.28, 0.28, h), DARK_WOOD)
        crown = self.rng.uniform(1.1, 1.7)
        shape = self.rng.choice(("box", "sphere", "cone"))
        self.add(shape, (x, y, h + crown / 2 - 0.1), (crown, crown, crown), LEAF)

    def building(self, x, y, width, height, color):
        self.box((x, y, height / 2), (width, 2.0, height), color)
        self.box((x, y, height + 0.08), (width + 0.2, 2.2, 0.16), DARK_WOOD)
        floors = max(1, int(height // 1.3))
        columns = max(1, int(width // 0.9))
        for floor in range(floors):
            for column in range(columns):
                wx = x - width / 2 + (column + 0.5) * width / columns
                self.box((wx, y - 1.02, 0.9 + floor * 1.25), (0.45, 0.05, 0.6), GLASS, 0.15)

    def table(self, x, y, top=WOOD, w=1.2, d=0.7, h=0.75):
        self.box((x, y, h), (w, d, 0.08), top)
        for dx in (-1, 1):
            for dy in (-1, 1):
                self.box((x + dx * (w / 2 - 0.08), y + dy * (d / 2 - 0.08), h / 2),
                         (0.08, 0.08, h), DARK_WOOD)

    def chair(self, x, y, color):
        self.box((x, y, 0.42), (0.5, 0.5, 0.08), color)
        self.box((x, y + 0.23, 0.78), (0.5, 0.07, 0.65), color)
        self.box((x, y, 0.2), (0.4, 0.4, 0.4), METAL)

    def shelves(self, x, y, levels=3):
        self.box((x, y + 0.2, 1.1), (1.5, 0.08, 2.2), DARK_WOOD)
        for level in range(levels):
            z = 0.45 + level * 0.65
            self.box((x, y, z), (1.5, 0.45, 0.06), WOOD)
            for i in range(5):
                h = self.rng.uniform(0.2, 0.42)
                self.box((x - 0.56 + i * 0.28, y, z + h / 2 + 0.03), (0.2, 0.25, h),
                         self.rng.choice(BRIGHT))

    def window(self, x, y, z=1.9, w=1.2, h=1.0):
        self.box((x, y, z), (w + 0.14, 0.06, h + 0.14), WHITE)
        self.box((x, y - 0.05, z), (w, 0.04, h), GLASS, 0.4)
        self.box((x, y - 0.08, z), (0.06, 0.02, h), WHITE)

    def plant(self, x, y):
        self.add("cylinder", (x, y, 0.22), (0.45, 0.45, 0.44), (0.45, 0.14, 0.05))
        self.add("sphere", (x, y, 0.75), (0.7, 0.7, 0.8), LEAF)

    def room(self, wall, floor):
        self.box((0, -10, -0.1), (30, 28, 0.2), floor)
        self.box((0, 3.8, 7.0), (30, 0.2, 14.0), wall)
        for x in (-5.0, 5.0):
            self.box((x, 1.0, 7.0), (0.2, 5.6, 14.0), tuple(c * 0.85 for c in wall))
        self.box((0, 3.68, 0.09), (30, 0.06, 0.18), WHITE)


def _school(b: Builder):
    b.room((0.75, 0.62, 0.36), (0.34, 0.20, 0.10))
    b.box((0, 3.65, 1.9), (3.4, 0.08, 1.5), DARK_WOOD)
    b.box((0, 3.58, 1.9), (3.2, 0.05, 1.3), (0.02, 0.12, 0.07))
    for i in range(6):
        b.box((-1.2 + i * 0.4, 3.54, 2.2 - 0.12 * (i % 3)), (0.25, 0.01, 0.04), WHITE)
    for x in (-2.4, 0.0, 2.4):
        b.table(x, 2.2, w=0.9, d=0.55, h=0.65)
        b.chair(x, 2.8, b.rng.choice(BRIGHT))
    for i in range(4):
        b.box((-4.7, 0.4 + i * 0.62, 0.95), (0.4, 0.55, 1.9), BRIGHT[1] if i % 2 else METAL)
    b.window(3.3, 3.66)


def _house(b: Builder):
    b.room((0.55, 0.66, 0.60), (0.36, 0.17, 0.06))
    b.box((0, 0.2, 0.01), (3.6, 2.4, 0.02), b.rng.choice(BRIGHT))
    sofa = b.rng.choice(BRIGHT)
    b.box((-2.4, 2.8, 0.35), (2.2, 0.9, 0.5), sofa)
    b.box((-2.4, 3.2, 0.85), (2.2, 0.25, 0.75), sofa)
    b.table(1.2, 2.5, w=1.0)
    b.window(0.3, 3.66)
    b.shelves(3.4, 3.3)
    b.plant(-4.3, 2.4)


def _office(b: Builder):
    b.room((0.45, 0.52, 0.62), (0.10, 0.11, 0.13))
    for x in (-2.4, 0.0, 2.4):
        b.window(x, 3.66, z=2.1, w=1.8, h=1.6)
    for x in (-2.3, 2.3):
        b.table(x, 2.2, top=WHITE, w=1.5)
        b.box((x, 2.35, 1.13), (0.75, 0.06, 0.45), METAL)
        b.box((x, 2.31, 1.13), (0.67, 0.02, 0.37), (0.1, 0.55, 0.8), 0.8)
        b.chair(x, 1.55, METAL)
    b.plant(-4.3, 3.0)
    b.plant(4.3, 3.0)
    for i in range(4):
        h = 0.2 + i * 0.18
        b.box((-0.6 + i * 0.35, 3.3, 0.5 + h / 2), (0.22, 0.22, h), (0.95, 0.65, 0.05), 0.2)
    b.table(0.0, 3.3, w=1.8, d=0.5, h=0.45)


def _shop(b: Builder):
    b.room((0.80, 0.45, 0.28), (0.55, 0.52, 0.46))
    for x in (-3.3, -1.6, 1.6, 3.3):
        b.shelves(x, 3.25)
    b.box((2.6, 1.7, 0.5), (1.8, 0.7, 1.0), WOOD)
    b.box((2.6, 1.7, 1.04), (1.9, 0.8, 0.08), WHITE)
    b.box((2.9, 1.7, 1.22), (0.4, 0.3, 0.28), METAL)
    b.box((0, 3.6, 3.0), (2.4, 0.08, 0.6), BRIGHT[0], 0.3)
    for i in range(6):
        b.box((-4.2 + (i % 2) * 0.55, 1.0 + (i // 2) * 0.55, 0.25), (0.5, 0.5, 0.5),
              (0.50, 0.30, 0.10))


def _restaurant(b: Builder):
    b.room((0.45, 0.10, 0.08), (0.20, 0.09, 0.04))
    for x in (-2.7, 0.0, 2.7):
        b.table(x, 2.4, top=WHITE, w=1.1, d=0.8)
        b.chair(x, 3.0, DARK_WOOD)
        b.add("cylinder", (x, 2.4, 0.9), (0.12, 0.12, 0.22), b.rng.choice(BRIGHT))
        b.add("sphere", (x, 2.2, 3.0), (0.45, 0.45, 0.35), (1.0, 0.7, 0.3), 2.0)
    b.window(-1.5, 3.66)
    b.window(1.5, 3.66)
    b.plant(-4.3, 2.8)


def _bedroom(b: Builder):
    b.room((0.25, 0.30, 0.52), (0.28, 0.15, 0.07))
    blanket = b.rng.choice(BRIGHT)
    b.box((-2.6, 2.4, 0.3), (1.8, 2.4, 0.4), DARK_WOOD)
    b.box((-2.6, 2.2, 0.58), (1.7, 1.9, 0.18), blanket)
    b.box((-2.6, 3.25, 0.62), (1.2, 0.45, 0.2), WHITE)
    b.box((-2.6, 3.55, 0.85), (1.9, 0.15, 1.1), WOOD)
    b.table(2.4, 3.0)
    b.add("cone", (2.7, 3.0, 1.2), (0.4, 0.4, 0.35), (1.0, 0.75, 0.3), 1.5)
    b.window(0.2, 3.66)
    for _ in range(3):
        b.box((b.rng.uniform(-1.5, 4.0), 3.66, b.rng.uniform(1.9, 2.8)), (0.55, 0.04, 0.4),
              b.rng.choice(BRIGHT))
    b.shelves(4.0, 3.2)


def _ground(b: Builder, color):
    b.box((0, 6, -0.1), (60, 50, 0.2), color)


def _street(b: Builder):
    _ground(b, (0.30, 0.30, 0.30))
    b.box((0, 3.2, 0.005), (60, 2.6, 0.01), (0.035, 0.037, 0.042))
    for i in range(-14, 15):
        b.box((i * 1.8, 3.2, 0.015), (0.8, 0.1, 0.01), (0.9, 0.7, 0.05))
    x = -14.0
    while x < 14:
        width = b.rng.uniform(2.2, 3.6)
        b.building(x + width / 2, b.rng.uniform(6.4, 7.4), width, b.rng.uniform(2.8, 6.5),
                   b.rng.choice(BRIGHT))
        x += width + 0.3
    for lamp in (-4.0, 4.0):
        b.add("cylinder", (lamp, 1.7, 1.4), (0.12, 0.12, 2.8), METAL)
        b.add("sphere", (lamp, 1.7, 2.9), (0.35, 0.35, 0.35), (1.0, 0.8, 0.4), 2.0)


def _park(b: Builder):
    _ground(b, (0.09, 0.30, 0.05))
    b.box((0, 0, 0.005), (60, 1.8, 0.01), (0.50, 0.38, 0.22))
    for _ in range(18):
        b.tree(b.rng.uniform(-13, 13), b.rng.uniform(3.5, 14))
    for x in (-3.2, 3.2):
        b.box((x, 1.8, 0.45), (1.6, 0.5, 0.1), WOOD)
        b.box((x, 2.05, 0.8), (1.6, 0.08, 0.4), WOOD)
        for dx in (-0.65, 0.65):
            b.box((x + dx, 1.8, 0.22), (0.1, 0.45, 0.44), METAL)
    for _ in range(40):
        b.add("sphere", (b.rng.uniform(-6, 6), b.rng.uniform(1.2, 3.4), 0.1),
              (0.16, 0.16, 0.16), b.rng.choice(BRIGHT))


def _playground(b: Builder):
    _ground(b, (0.55, 0.38, 0.18))
    for x in (-4.2, -2.2):
        b.box((x, 3.4, 1.2), (0.14, 0.14, 2.4), BRIGHT[0])
    b.box((-3.2, 3.4, 2.4), (2.2, 0.14, 0.14), BRIGHT[0])
    for x in (-3.6, -2.8):
        b.box((x, 3.4, 1.5), (0.04, 0.04, 1.8), METAL)
        b.box((x, 3.4, 0.6), (0.45, 0.25, 0.07), BRIGHT[1])
    for i in range(6):
        b.box((3.8 - i * 0.35, 3.2, 1.6 - i * 0.27), (0.4, 0.8, 0.1), BRIGHT[2])
    b.box((4.15, 3.2, 0.8), (0.18, 0.7, 1.6), BRIGHT[3])
    for x in range(-12, 13):
        b.box((x, 5.6, 0.45), (0.14, 0.14, 0.9), WHITE)
    b.box((0, 5.6, 0.7), (25, 0.08, 0.12), WHITE)
    for _ in range(8):
        b.tree(b.rng.uniform(-12, 12), b.rng.uniform(7, 13))


def _outdoor(b: Builder):
    _ground(b, (0.16, 0.34, 0.07))
    for _ in range(9):
        size = b.rng.uniform(4, 9)
        b.add("cone", (b.rng.uniform(-20, 20), b.rng.uniform(16, 26), size / 2),
              (size * 1.4, size * 1.4, size), (0.16, 0.20, 0.30))
    for _ in range(12):
        x = b.rng.choice((-1, 1)) * b.rng.uniform(3.5, 12)
        b.tree(x, b.rng.uniform(2.5, 11))
    for _ in range(14):
        s = b.rng.uniform(0.2, 0.55)
        b.box((b.rng.uniform(-8, 8), b.rng.uniform(2.0, 8), s / 3), (s, s, s * 0.7), METAL)


GENERATORS = {
    "school": _school, "house": _house, "street": _street, "office": _office, "park": _park,
    "shop": _shop, "restaurant": _restaurant, "playground": _playground,
    "bedroom": _bedroom, "outdoor": _outdoor,
}
SKY = {"day": (0.35, 0.58, 0.90), "evening": (0.80, 0.35, 0.20), "night": (0.015, 0.025, 0.09)}
SUN = {"day": ((1.0, 0.96, 0.88), 2.6), "evening": ((1.0, 0.55, 0.28), 2.2),
       "night": ((0.40, 0.52, 1.0), 1.0)}


def generate_environment(location: str, seed: int, time_of_day: str = "day") -> dict:
    """Return {'objects', 'sky', 'lights'} for one location."""
    builder = Builder(seed)
    GENERATORS[location](builder)
    indoor = location in INDOOR_LOCATIONS
    color, strength = SUN[time_of_day]
    dim = 0.45 if time_of_day == "night" else 1.0
    lights = [
        {"type": "SUN", "direction": [-0.4, 0.7, -0.65], "color": list(color),
         "energy": strength * (0.8 if indoor else 1.0)},
        {"type": "AREA", "position": [2.5, -3.5, 3.5], "color": [1.0, 0.95, 0.9],
         "energy": (130 if indoor else 90) * dim, "size": 3.0},
    ]
    if indoor:
        lights.append({"type": "AREA", "position": [-1.5, 1.0, 3.8], "color": list(color),
                       "energy": 120 * dim, "size": 4.0})
    return {"objects": builder.objects, "sky": list(SKY[time_of_day]), "lights": lights}
