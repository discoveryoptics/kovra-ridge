"""Diacritic marks and accented-letter composition."""
import unicodedata

from shapely import affinity

from .geometry import Pen, arc, ext_both
from .glyphs import comma_shape, sine
from .metrics import H, X

ABOVE = {0x300: "grave", 0x301: "acute", 0x302: "circumflex", 0x303: "tilde", 0x304: "macron",
         0x306: "breve", 0x307: "dotaccent", 0x308: "dieresis", 0x309: "hook", 0x30A: "ring",
         0x30B: "hungarumlaut", 0x30C: "caron"}
BELOW = {0x323: "dotbelow", 0x326: "commaaccent", 0x327: "cedilla", 0x328: "ogonek"}
ATTACH = {0x31B: "horn"}
ALL_MARKS = {**ABOVE, **BELOW, **ATTACH}


def _mark_pen(W):
    return Pen(W, 22 + 0.62 * W.t)


def draw_mark(W, name, cap=False):
    """Return geometry. Above marks: bbox centred on x=0, bottom on y=0.
    Below / attached marks: drawn relative to their attachment point (0, 0)."""
    p = _mark_pen(W)
    k = 0.80 if cap else 1.0
    gw = (W.t - 96)          # growth of mark size with weight
    k = k + gw * 0.0022
    d = W.dot * 0.94
    if name in ("acute", "grave"):
        h = 165 * k
        hw = p.hw(90, h)
        p.line(ext_both([(-45, 0), (45, h)], 60), clip=(-200, 0, 200, h), t=p.t * 1.05)
        g = p.geom()
        if name == "grave":
            g = affinity.scale(g, -1, 1, origin=(0, 0))
        return _norm(g)
    if name == "hungarumlaut":
        h = 165 * k
        for dx in (-62, 62):
            p.line(ext_both([(dx - 40, 0), (dx + 40, h)], 60), clip=(-300, 0, 300, h))
        return _norm(p.geom())
    if name in ("circumflex", "caron"):
        h = 150 * k
        w = 250 + gw * 1.0
        hw = p.hw(w / 2, h)
        if name == "circumflex":
            pts = [(-w / 2 + hw, 0), (0, h), (w / 2 - hw, 0)]
        else:
            pts = [(-w / 2 + hw, h), (0, 0), (w / 2 - hw, h)]
        p.line(ext_both(pts, 60), clip=(-300, 0, 300, h))
        return _norm(p.geom())
    if name == "breve":
        h = 120 * k
        rx = 112 + gw * 0.5 - p.t2
        ry = h - p.h2
        p.line(arc(0, h, rx, ry, 180, 360, n=2.6), clip=(-300, 0, 300, h))
        return _norm(p.geom())
    if name == "tilde":
        sine(p, -125 - gw * 0.4, 250 + gw * 0.8, 0, amp=38 * k, t=p.t)
        return _norm(p.geom())
    if name == "macron":
        p.line([(-120 - gw * 0.3, 0), (120 + gw * 0.3, 0)])
        return _norm(p.geom())
    if name == "dieresis":
        gap = 62 + W.t * 0.15
        p.dot(-gap - d / 2 + d / 2 - d / 2, 0, size=d)
        p.dot(gap + d / 2 - d / 2 + d / 2, 0, size=d)
        return _norm(p.geom())
    if name == "dotaccent":
        p.dot(0, 0, size=d)
        return _norm(p.geom())
    if name == "ring":
        h = 170 * k
        r = 90 + gw * 0.5
        p.oval(-r, 0, r, h, t=p.t * 0.85)
        return _norm(p.geom())
    if name == "hook":
        h = 175 * k
        ry = 48 * k
        cy = h - p.h2 - ry
        p.line(arc(0, cy, 62 + gw * 0.3, ry, 165, -90) + [(0, 0)], t=p.t * 0.9, limit=4)
        return _norm(p.geom())
    # ----- below / attached
    if name == "cedilla":
        p.line([(0, 20), (0, -70)] + arc(0, -132, 72, 62, 90, -150), t=p.t * 0.85, limit=4)
        return p.geom()
    if name == "ogonek":
        p.line([(0, 20), (0, -50)] + arc(78, -50, 78, 125, 180, 292), t=p.t * 0.9, limit=4)
        return p.geom()
    if name == "commaaccent":
        q = Pen(W, W.t)
        dd = W.dot * 0.9
        comma_shape(q, -dd / 2, -60)
        return q.geom()
    if name == "dotbelow":
        p.dot(0, -60 - d, size=d)
        return p.geom()
    if name == "horn":
        p.line([(-30, -20), (40, 20), (62, 130)], t=p.t * 0.95, limit=4)
        return p.geom()
    raise KeyError(name)


def _norm(g):
    b = g.bounds
    return affinity.translate(g, -(b[0] + b[2]) / 2, -b[1])


def decompose(ch):
    """Return (base_char, [mark codepoints]) using canonical decomposition."""
    marks = []
    cur = ch
    while True:
        dec = unicodedata.decomposition(cur)
        if not dec or dec.startswith("<"):
            break
        parts = [int(x, 16) for x in dec.split()]
        cur = chr(parts[0])
        marks = parts[1:] + marks
    if cur == ch:
        return None
    return cur, marks


VERT_CARON = set("dlLt")
VIET_SIDE = {"acute", "grave", "hook"}


def compose(W, base_ch, marks, base_geom, anchors, base_is_cap, dotless_geom=None):
    """Combine a drawn base with marks. Returns geometry in the base's frame."""
    parts = [base_geom]
    geom = base_geom
    if dotless_geom is not None and any(m in ABOVE for m in marks):
        geom = dotless_geom
        parts = [dotless_geom]
    b = geom.bounds
    cx = anchors.get("top", (b[0] + b[2]) / 2)
    top = b[3]
    if base_is_cap:
        top = min(top, H)
    gap = (62 if base_is_cap else 78) + (W.t - 96) * 0.2
    stack_gap = 34
    prev = None   # (name, geom)
    for m in marks:
        name = ALL_MARKS[m]
        if m in ABOVE:
            if name == "caron" and base_ch in VERT_CARON:
                q = Pen(W, W.t)
                dd = W.dot * 0.95
                x = anchors.get("caron_x", b[2] + 30)
                yt = anchors.get("caron_y", b[3])
                comma_shape(q, x - dd / 2, yt)
                parts.append(q.geom())
                continue
            mg = draw_mark(W, name, cap=base_is_cap)
            mb = mg.bounds
            if prev is None:
                y = top + gap
                g = affinity.translate(mg, cx, y)
            elif prev[0] == "circumflex" and name in VIET_SIDE:
                pb = prev[1].bounds
                x = pb[2] - (mb[2] - mb[0]) * 0.15 + (mb[2] - mb[0]) / 2 - 6
                y = pb[1] + (pb[3] - pb[1]) * 0.55
                g = affinity.translate(mg, x, y)
            else:
                pb = prev[1].bounds
                g = affinity.translate(mg, cx, pb[3] + stack_gap)
            parts.append(g)
            prev = (name, g)
        elif m in BELOW:
            mg = draw_mark(W, name, cap=base_is_cap)
            if name == "ogonek":
                x = anchors.get("ogonek", b[2] - W.t * 0.5)
            else:
                x = anchors.get("bottom", (b[0] + b[2]) / 2)
            parts.append(affinity.translate(mg, x, 0))
        elif name == "horn":
            hx, hy = anchors.get("horn", (b[2] - W.t * 0.5, top - 30))
            parts.append(affinity.translate(draw_mark(W, "horn"), hx, hy))
    from shapely.ops import unary_union
    return unary_union(parts)
