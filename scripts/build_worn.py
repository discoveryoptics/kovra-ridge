#!/usr/bin/env python3
"""Build Kovra Ridge Worn: Medium and Bold with battle-worn scratches cut into the letters.

The scratches come from each glyph's own shape, with a fixed random seed per glyph and
weight, so every build is identical:
  - at most 3 scratches per glyph (1 for small glyphs), mostly vertical: each glyph
    leans its blow a little left or right of vertical;
  - the first is a long gouge, the others short nicks; centres are spread apart;
  - each scratch turns (up to 24 degrees) to fit the stroke it sits on;
  - a very few speckles (0-3 small irregular pits) inside the strokes;
  - scratches are clipped to an inset of the outline, so no stroke is ever cut
    through and the silhouette stays intact; small chips are knocked out of the edges.
"""
import math
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402

from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from kovra_ridge.metrics import WEIGHTS  # noqa: E402

WORN_WEIGHTS = ("Medium", "Bold")


def sliver(cx, cy, ang, L, wmax, bend, rng):
    """Tapered, slightly curved scratch polygon centred on (cx, cy)."""
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    k = 10
    skew = rng.uniform(0.25, 0.75)           # where the scratch is deepest
    left, right = [], []
    for i in range(k + 1):
        s = i / k
        d = (s - 0.5) * L
        prof = (s / skew) if s < skew else (1 - s) / (1 - skew)
        hw = wmax * 0.5 * max(prof, 0) ** 0.8
        off = bend * (1 - (2 * s - 1) ** 2)
        x = cx + dx * d + px * off
        y = cy + dy * d + py * off
        left.append((x + px * hw, y + py * hw))
        right.append((x - px * hw, y - py * hw))
    return Polygon(left + right[::-1]).buffer(0)


MAX_SCRATCHES = 3


def scratch_glyph(geom, W, seed):
    """At most MAX_SCRATCHES scratches per glyph, mostly vertical (within ~25 degrees)."""
    if geom.is_empty:
        return geom
    t = W.t
    rng = random.Random(seed)
    interior = geom.buffer(-t * 0.15, join_style="mitre", mitre_limit=3)
    cuts = []
    if not interior.is_empty:
        area = interior.area
        minx, miny, maxx, maxy = interior.bounds
        height = maxy - miny
        # how many: small glyphs 1, mid 2, large 3
        if area < t * t * 0.45:
            n = 0
        elif area < t * t * 1.6:
            n = 1
        elif area < t * t * 3.2:
            n = 2
        else:
            n = MAX_SCRATCHES
        # the glyph's blow: near vertical, leaning a little left or right
        lean = rng.choice((-1, 1)) * rng.uniform(6, 22)
        centres = []
        tries = 0
        while len(centres) < n and tries < 400:
            tries += 1
            c = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
            if interior.contains(c) and all(abs(c.x - o.x) > t * 0.7 or abs(c.y - o.y) > t * 1.6
                                            for o in centres):
                centres.append(c)
        for k, c in enumerate(centres):
            long_one = k == 0               # the first is the long gouge
            L = (rng.uniform(0.55, 0.85) * height) if long_one else rng.uniform(0.9, 1.6) * t
            L = max(L, t * 0.8)
            best, best_in = None, -1
            for step in (0, 8, -8, 16, -16, 24, -24):
                a = math.radians(90 + lean + step + rng.uniform(-3, 3))
                seg = LineString([(c.x - math.cos(a) * L / 2, c.y - math.sin(a) * L / 2),
                                  (c.x + math.cos(a) * L / 2, c.y + math.sin(a) * L / 2)])
                inside = seg.intersection(interior).length / L
                if inside > best_in:
                    best, best_in = a, inside
                if inside > 0.9:
                    break
            wmax = rng.uniform(0.08, 0.13) * t if long_one else rng.uniform(0.05, 0.09) * t
            cuts.append(sliver(c.x, c.y, best, L, wmax, rng.uniform(-0.04, 0.04) * L, rng))
        scr = unary_union(cuts).intersection(interior) if cuts else None
        if scr is not None and not scr.is_empty:
            geom = geom.difference(scr)
    # speckles: a very few small pits inside the strokes
    if not interior.is_empty and interior.area > t * t * 0.6:
        for _ in range(rng.choice((0, 0, 1, 1, 2, 3))):
            for _try in range(40):
                c = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
                if interior.contains(c):
                    break
            else:
                continue
            r = rng.uniform(0.025, 0.045) * t
            k = rng.randint(5, 7)
            a0 = rng.uniform(0, math.pi)
            pit = Polygon([(c.x + math.cos(a0 + 2 * math.pi * i / k) * r * rng.uniform(0.6, 1.25),
                            c.y + math.sin(a0 + 2 * math.pi * i / k) * r * rng.uniform(0.6, 1.25))
                           for i in range(k)]).buffer(0)
            geom = geom.difference(pit.intersection(interior))
    # edge chips
    if geom.area > t * t * 1.0:
        ring = geom.boundary
        for _ in range(rng.randint(0, 2)):
            pt = ring.interpolate(rng.uniform(0, ring.length))
            d = rng.uniform(0.07, 0.13) * t
            a = rng.uniform(0, math.pi)
            chip = Polygon([(pt.x + math.cos(a) * d, pt.y + math.sin(a) * d),
                            (pt.x + math.cos(a + 2.2) * d * 0.7, pt.y + math.sin(a + 2.2) * d * 0.7),
                            (pt.x + math.cos(a + 3.6) * d, pt.y + math.sin(a + 3.6) * d),
                            (pt.x + math.cos(a + 5.0) * d * 0.6, pt.y + math.sin(a + 5.0) * d * 0.6)])
            geom = geom.difference(chip)
    return geom


def add_scratches(W, order, outlines):
    for gn in order:
        if gn == ".notdef":
            continue
        geom, adv = outlines[gn]
        seed = zlib.crc32(f"{W.name}:{gn}".encode())
        outlines[gn] = (scratch_glyph(geom, W, seed), adv)


def main():
    B.FAMILY = "Kovra Ridge Worn"
    B.PS_PREFIX = "KovraRidgeWorn"
    B.HOOK_EXTRA = add_scratches
    out = os.path.join(B.ROOT, "fonts", "worn")
    for W in WEIGHTS:
        if W.name not in WORN_WEIGHTS:
            continue
        res, n, _ = B.build_weight(W, out, ["ttf", "otf", "woff2"])
        print(f"{B.psname(W)}: {n} glyphs -> " + ", ".join(os.path.relpath(p, B.ROOT) for p in res.values()))


if __name__ == "__main__":
    main()
