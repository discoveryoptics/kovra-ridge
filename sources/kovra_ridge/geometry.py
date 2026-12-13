"""Stroke-based geometry engine for Kovra Ridge.

Every glyph is drawn as centre-line skeletons (polylines and superellipse
arcs) which are expanded into outlines with a flat cap / mitre join stroke.
Stroke contrast is produced by expanding in a vertically stretched space:
vertical stems get the full stem width ``t`` while horizontals come out at
``t / CONTRAST``.
"""
import math

from shapely import affinity
from shapely.geometry import LinearRing, LineString, Polygon, box
from shapely.ops import unary_union

CONTRAST = 1.16   # vertical stem / horizontal stroke ratio
SQ = 4.2          # superellipse exponent: 2 = ellipse, higher = squarer


# Signature arc ("rising" / "falling"), set by the build while one base glyph is drawn:
# dict(quad="tl"|"tr"|"bl"|"br", y=height of the targeted curve's top/bottom edge,
#      cut=chamfer level, see chamfer()).
# One corner of the glyph's outer curves is cut with a straight line. The arc extremes
# (top, bottom, sides) are untouched, so x-height, cap height and baseline never move.
TILT = None


def _tilt_quad(cy, ry):
    """The quadrant to cut, if this arc is the one the glyph's TILT targets: the arc's
    top edge (for tl/tr) or bottom edge (for bl/br) must lie at the target height."""
    T = TILT
    if not T:
        return None
    q, y = T["quad"], T["y"]
    edge = cy + ry if q in ("tl", "tr") else cy - ry
    return q if abs(edge - y) <= 75 else None


def se_point(cx, cy, rx, ry, ang, n=SQ):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    x = cx + rx * math.copysign(abs(c) ** (2.0 / n), c)
    y = cy + ry * math.copysign(abs(s) ** (2.0 / n), s)
    return (x, y)


def arc(cx, cy, rx, ry, a0, a1, n=SQ, step=2.0):
    """Superellipse arc from angle a0 to a1 (degrees, either direction)."""
    k = max(2, int(abs(a1 - a0) / step))
    pts = [se_point(cx, cy, rx, ry, a0 + (a1 - a0) * i / k, n) for i in range(k + 1)]
    q = _tilt_quad(cy, ry)
    return chamfer(pts, cx, cy, rx, ry, q, TILT["cut"]) if q else pts


QSIGN = {"tr": (1, 1), "tl": (-1, 1), "bl": (-1, -1), "br": (1, -1)}


def chamfer(pts, cx, cy, rx, ry, q, cut):
    """Cut the quadrant's corner with a straight line u + v = cut, where u, v are the
    normalised distances from the centre (cut 1.0 = full diagonal between the extremes,
    1.5 = half-size cut, 2.0 = no cut). Extremes are untouched for cut >= 1."""
    sx, sy = QSIGN[q]

    def uv(p):
        u, v = (p[0] - cx) * sx / rx, (p[1] - cy) * sy / ry
        return u, v, (u > 0 and v > 0 and u + v > cut)

    out = []
    for i, p in enumerate(pts):
        u, v, outside = uv(p)
        if i:
            pu, pv, pout = uv(pts[i - 1])
            if outside != pout:           # crossing the cut line: add the intersection
                f0, f1 = pu + pv - cut, u + v - cut
                tt = f0 / (f0 - f1) if f0 != f1 else 0
                a, b = pts[i - 1], p
                out.append((a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt))
        if not outside:
            out.append(p)
    return out


def dedupe(pts, eps=0.01):
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > eps or abs(out[-1][1] - p[1]) > eps:
            out.append(p)
    return out


def extend(p, q, d):
    """Return q pushed further along the direction p->q by d."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    return (q[0] + dx / L * d, q[1] + dy / L * d)


def ext_both(pts, d0, d1=None):
    d1 = d0 if d1 is None else d1
    pts = list(pts)
    pts[0] = extend(pts[1], pts[0], d0)
    pts[-1] = extend(pts[-2], pts[-1], d1)
    return pts


def stroke_geom(geom, t, cap="flat", limit=10.0):
    g = affinity.scale(geom, 1, CONTRAST, origin=(0, 0))
    g = g.buffer(t / 2.0, cap_style=cap, join_style="mitre", mitre_limit=limit, quad_segs=6)
    return affinity.scale(g, 1, 1 / CONTRAST, origin=(0, 0))


def half_w(t, dx, dy):
    """Horizontal half-width of a diagonal stroke spanning dx, dy."""
    dys = abs(dy) * CONTRAST
    if dys < 1e-6:
        return 1e6
    return (t / 2.0) * math.hypot(dx, dys) / dys


class Pen:
    """Collects stroked / filled parts for one glyph at one weight."""

    def __init__(self, W, t=None):
        self.W = W
        self.t = W.t if t is None else t
        self.parts = []
        self.anchors = {}
        self.advance = None   # explicit advance (otherwise from bbox + sidebearings)
        self.lsb = None       # explicit lsb override

    # derived stroke metrics
    @property
    def t2(self):
        return self.t / 2.0

    @property
    def th(self):
        return self.t / CONTRAST

    @property
    def h2(self):
        return self.th / 2.0

    def hw(self, dx, dy, t=None):
        return half_w(self.t if t is None else t, dx, dy)

    def _clip(self, g, clip):
        if clip is not None:
            g = g.intersection(box(*clip))
        return g

    def line(self, pts, clip=None, t=None, limit=10.0, cap="flat", tilt=True):
        pts = dedupe(pts)
        if len(pts) < 2:
            return
        g = stroke_geom(LineString(pts), self.t if t is None else t, cap=cap, limit=limit)
        self.parts.append(self._clip(g, clip))

    def ring(self, pts, clip=None, t=None, limit=10.0, tilt=True):
        pts = dedupe(pts)
        if abs(pts[0][0] - pts[-1][0]) < 0.01 and abs(pts[0][1] - pts[-1][1]) < 0.01:
            pts = pts[:-1]
        g = stroke_geom(LinearRing(pts), self.t if t is None else t, limit=limit)
        self.parts.append(self._clip(g, clip))

    def fill(self, pts, clip=None):
        g = Polygon(pts).buffer(0)
        self.parts.append(self._clip(g, clip))

    def add(self, geom):
        self.parts.append(geom)

    def cut(self, geom):
        u = self.geom()
        self.parts = [u.difference(geom)]

    # superellipse box helpers -------------------------------------------
    def ell(self, x0, y0, x1, y1, t=None):
        """centre and radii of a skeleton fitting the outer box."""
        t = self.t if t is None else t
        h2 = t / CONTRAST / 2.0
        return ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (x1 - x0) / 2.0 - t / 2.0, (y1 - y0) / 2.0 - h2)

    def oval(self, x0, y0, x1, y1, n=SQ, t=None, tilt=True):
        cx, cy, rx, ry = self.ell(x0, y0, x1, y1, t)
        self.ring(arc(cx, cy, rx, ry, 0, 360, n), t=t, tilt=tilt)

    def dot(self, cx, y0, size=None):
        d = self.W.dot if size is None else size
        self.fill([(cx - d / 2, y0), (cx + d / 2, y0), (cx + d / 2, y0 + d), (cx - d / 2, y0 + d)])

    def geom(self):
        parts = [p for p in self.parts if p is not None and not p.is_empty]
        if not parts:
            return Polygon()
        return unary_union(parts)
