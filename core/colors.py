"""Filament colours: grouping near-identical shades and naming them.

Slicers store a colour as an exact hex value, so one spool shows up as several
values that look the same. The library's colours are grouped the way a person
would sort spools: by how different they look (distance in CIE Lab).
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

GROUP_DISTANCE = 16.0          # Lab distance below which two shades count as one colour
GREY_CHROMA = 9.0              # less colourful than this is sorted with black, grey and white

NAMES = {
    "Black": "#141414", "Dark grey": "#4a4a4a", "Grey": "#8c8c8c", "Light grey": "#c4c4c4", "White": "#fafafa",
    "Beige": "#e4d8bd", "Brown": "#6b4426", "Dark red": "#8f2a22", "Red": "#d62828", "Orange": "#f5821f",
    "Gold": "#c99a2e", "Yellow": "#f8e03c", "Lime": "#9fdc3a", "Green": "#2f9e44", "Dark green": "#22603a",
    "Teal": "#26a69a", "Cyan": "#3cc8dc", "Light blue": "#4aa8e0", "Blue": "#1f62d0", "Dark blue": "#1d2f7a",
    "Purple": "#7b3fb5", "Magenta": "#c837a8", "Pink": "#f29ab8",
}


def lab(hex_colour: str) -> tuple[float, float, float]:
    c = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    fx, fy, fz = (t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in xyz)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


_NAMED = {name: lab(h) for name, h in NAMES.items()}


def name(hex_colour: str) -> str:
    c = lab(hex_colour)
    return min(_NAMED, key=lambda n: math.dist(c, _NAMED[n]))


@dataclass(frozen=True)
class ColourGroup:
    hex: str                       # the most used shade, shown for the whole group
    members: frozenset[str]
    count: int                     # models with any of these shades

    @property
    def name(self) -> str:
        return name(self.hex)


def normalise(value: str) -> str | None:
    v = value.strip().upper()[:7]
    return v if len(v) == 7 and v[0] == "#" and all(c in "0123456789ABCDEF" for c in v[1:]) else None


def group_colours(per_model: list[list[str]], limit: int) -> list[ColourGroup]:
    """The library's colours, most used first when cut to `limit`, returned in
    spool-rack order: round the colour wheel, then white to black."""
    sets = [{n for c in colours if (n := normalise(c))} for colours in per_model if colours]
    shades = Counter(c for s in sets for c in s)
    centres: list[tuple[tuple, str, set]] = []
    for shade, _ in sorted(shades.items(), key=lambda kv: (-kv[1], kv[0])):
        p = lab(shade)
        near = min(centres, key=lambda c: math.dist(p, c[0]), default=None)
        if near is None or math.dist(p, near[0]) >= GROUP_DISTANCE:
            near = next((c for c in centres if name(c[1]) == name(shade)), None)      # one swatch per colour name
        if near is not None:
            near[2].add(shade)
        else:
            centres.append((p, shade, {shade}))
    groups = [ColourGroup(shade, frozenset(m), sum(1 for s in sets if s & m)) for _, shade, m in centres]
    groups = sorted(groups, key=lambda g: (-g.count, g.hex))[:limit]

    def rack_order(g):
        light, a, b = lab(g.hex)
        grey = math.hypot(a, b) < GREY_CHROMA
        return (1, -light) if grey else (0, math.degrees(math.atan2(b, a)) % 360)
    return sorted(groups, key=rack_order)
