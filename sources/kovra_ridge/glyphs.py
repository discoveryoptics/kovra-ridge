"""Base glyph drawings for Kovra Ridge.

Each drawing receives a Pen ``p`` and the outer shape width ``w`` (already
adjusted for weight) and draws centre-line skeletons in font units with the
baseline at y=0 and the shape starting at x=0.
"""
import math

from shapely import affinity

from .geometry import SQ, arc, ext_both, se_point
from .metrics import ASC, DESC, H, MATH, X

GLYPHS = {}


def glyph(chars, w, l="S", r="S", k=1.0, tab=False):
    """Register a drawing. chars: string of characters (each gets same drawing)."""
    def deco(fn):
        for ch in chars:
            GLYPHS[ch] = dict(fn=fn, w=w, l=l, r=r, k=k, tab=tab)
        return fn
    return deco


def rot180(geom, cx, cy):
    return affinity.rotate(geom, 180, origin=(cx, cy))


def mirror(geom, cx):
    return affinity.scale(geom, -1, 1, origin=(cx, 0))


# ---------------------------------------------------------------------------
# shared constructions
# ---------------------------------------------------------------------------

def stem(p, x, y0, y1, cut=None):
    """vertical stem; ascender stems get the slanted 'ridge cut' on top."""
    if cut is None:
        cut = abs(y1 - ASC) < 0.5
    if not cut:
        p.line([(x, y0), (x, y1)])
        return
    from .geometry import Pen
    from shapely.geometry import Polygon
    q = Pen(p.W, p.t)
    q.line([(x, y0), (x, y1)], tilt=False)
    drop = p.t * 0.55 + 14
    keep = Polygon([(x - 400, y0 - 400), (x + 400, y0 - 400),
                    (x + 400, y1 + drop * 400 / p.t), (x - 400, y1 - drop * 400 / p.t - drop)])
    # line through (x - t2, y1 - drop) and (x + t2, y1)
    k = drop / p.t
    keep = Polygon([(x - 400, y0 - 400), (x + 400, y0 - 400),
                    (x + 400, y1 + k * (400 - p.t2)), (x - 400, y1 - drop - k * (400 - p.t2))])
    p.add(q.geom().intersection(keep))


def V_shape(p, w, h, y0=0, t=None):
    t = p.t if t is None else t
    hw = p.hw(w / 2, h, t)
    hw = p.hw(w / 2 - hw, h, t)
    pts = [(hw, y0 + h), (w / 2, y0), (w - hw, y0 + h)]
    p.line(ext_both(pts, 80), clip=(-50, y0, w + 50, y0 + h), t=t)


def A_shape(p, w, h, bar=0.28):
    hw = p.hw(w / 2, h)
    hw = p.hw(w / 2 - hw, h)
    pts = [(hw, 0), (w / 2, h), (w - hw, 0)]
    p.line(ext_both(pts, 80), clip=(-50, 0, w + 50, h))
    yb = h * bar
    xa = hw + (w / 2 - hw) * yb / h
    p.line([(xa, yb), (w - xa, yb)], t=p.t)
    return hw


def X_shape(p, w, h, y0=0):
    hw = p.hw(w - p.t, h)
    p.line(ext_both([(hw, y0), (w - hw, y0 + h)], 80), clip=(-50, y0, w + 50, y0 + h))
    p.line(ext_both([(hw, y0 + h), (w - hw, y0)], 80), clip=(-50, y0, w + 50, y0 + h))


def Z_shape(p, w, h):
    hw = p.hw(w - p.t, h)
    pts = [(-40, h - p.h2), (w - hw, h - p.h2), (hw, p.h2), (w + 40, p.h2)]
    p.line(pts, clip=(0, 0, w, h), limit=20)


def K_shape(p, w, h, y_top):
    t2 = p.t2
    stem(p, t2, 0, y_top)
    hw = p.hw(w - p.t, h * 0.7)
    # arm from upper right into the stem
    ya = h * 0.30
    p.line(ext_both([(w - hw, h), (t2, ya)], 60, 0), clip=(0, 0, w, h))
    # leg from the arm down to the right
    s = 0.42
    xj = t2 + (w - hw - t2) * s
    yj = ya + (h - ya) * s
    p.line(ext_both([(xj, yj), (w - p.hw(w - xj, yj), 0)], 0, 60), clip=(0, 0, w, h))


def S_shape(p, w, h, spine=0.53, n=SQ):
    t2, h2 = p.t2, p.h2
    cx = w / 2
    yt, yb = h - h2, h2
    ym = h * spine
    rxu = w / 2 - t2 - w * 0.03
    rxl = w / 2 - t2
    cyu, ryu = (yt + ym) / 2, (yt - ym) / 2
    cyl, ryl = (ym + yb) / 2, (ym - yb) / 2
    pts = arc(cx, cyu, rxu, ryu, 32, 270, n) + arc(cx, cyl, rxl, ryl, 90, -148, n)
    p.line(pts)


def C_shape(p, w, h, a0=40, a1=320, n=SQ):
    cx, cy, rx, ry = p.ell(0, 0, w, h)
    p.line(arc(cx, cy, rx, ry, a0, a1, n))


def bowl_ring(p, x0, y0, x1, y1, n=SQ):
    p.oval(x0, y0, x1, y1, n)


def shoulder(p, xl, xr, top, ry=None, n=SQ, a0=180):
    """n-shoulder from left stem centre xl over to right stem centre xr, down to 0."""
    rx = (xr - xl) / 2
    ry = ry if ry is not None else (top - p.h2) * 0.60
    cy = top - p.h2 - ry
    p.line(arc(xl + rx, cy, rx, ry, a0, 0, n) + [(xr, 0)])


def bowl_u(p, xl, xr, top, ry=None, n=SQ):
    rx = (xr - xl) / 2
    ry = ry if ry is not None else (top - p.h2) * 0.60
    cy = p.h2 + ry
    p.line([(xl, top)] + arc(xl + rx, cy, rx, ry, 180, 360, n))


# ---------------------------------------------------------------------------
# UPPERCASE
# ---------------------------------------------------------------------------

@glyph("A", 650, "D", "D")
def _A(p, w):
    hw = A_shape(p, w, H)
    p.anchors["ogonek"] = w - hw * 0.8


@glyph("B", 560, "S", "R")
def _B(p, w):
    t2, h2 = p.t2, p.h2
    xl, yt, yb = t2, H - h2, h2
    ym = H * 0.535
    xru = w - w * 0.06 - t2
    xrl = w - t2
    cx1 = xl + (xru - xl) * 0.40
    cx2 = xl + (xrl - xl) * 0.40
    stem(p, xl, 0, H)
    p.line([(xl, yt), (cx1, yt)] + arc(cx1, (yt + ym) / 2, xru - cx1, (yt - ym) / 2, 90, -90) + [(xl, ym)])
    p.line([(xl, ym), (cx2, ym)] + arc(cx2, (ym + yb) / 2, xrl - cx2, (ym - yb) / 2, 90, -90) + [(xl, yb)])


@glyph("C", 590, "R", "R")
def _C(p, w):
    C_shape(p, w, H, 38, 322)


@glyph("D", 610, "S", "R")
def _D(p, w):
    t2, h2 = p.t2, p.h2
    xl, xr, yt, yb = t2, w - t2, H - h2, h2
    cx = xl + (xr - xl) * 0.38
    p.ring([(xl, yb), (xl, yt), (cx, yt)] + arc(cx, H / 2, xr - cx, H / 2 - h2, 90, -90))
    p.anchors["top"] = w * 0.46


@glyph("E", 480, "S", "R")
def _E(p, w):
    t2, h2 = p.t2, p.h2
    p.line([(w, H - h2), (t2, H - h2), (t2, h2), (w, h2)])
    p.line([(t2, H * 0.52), (w - w * 0.08, H * 0.52)])
    p.anchors["top"] = w * 0.48
    p.anchors["ogonek"] = w * 0.78


@glyph("F", 460, "S", "D")
def _F(p, w):
    t2, h2 = p.t2, p.h2
    p.line([(w, H - h2), (t2, H - h2), (t2, 0)])
    p.line([(t2, H * 0.49), (w - w * 0.08, H * 0.49)])


@glyph("G", 620, "R", "S")
def _G(p, w):
    cx, cy, rx, ry = p.ell(0, 0, w, H)
    p.line(arc(cx, cy, rx, ry, 38, 360))
    gy = cy - p.h2
    p.line([(cx + rx * 0.05, gy), (w, gy)])


@glyph("H", 590, "S", "S", k=2)
def _H(p, w):
    t2 = p.t2
    stem(p, t2, 0, H)
    stem(p, w - t2, 0, H)
    p.line([(t2, H * 0.51), (w - t2, H * 0.51)])


@glyph("I", 0, "S", "S")
def _I(p, w):
    stem(p, p.t2, 0, H)
    p.anchors["ogonek"] = p.t * 0.7


@glyph("J", 440, "D", "S")
def _J(p, w):
    cx, _, rx, _ = p.ell(0, 0, w, H)
    ry = H * 0.33
    cy = p.h2 + ry
    p.line([(w - p.t2, H)] + arc(cx, cy, rx, ry, 360, 196))
    p.anchors["top"] = w - p.t2


@glyph("K", 590, "S", "D")
def _K(p, w):
    K_shape(p, w, H, H)


@glyph("L", 450, "S", "D")
def _L(p, w):
    t2, h2 = p.t2, p.h2
    p.line([(t2, H), (t2, h2), (w, h2)])
    p.anchors["top"] = p.t * 1.6
    p.anchors["caron_x"] = p.t + 50


@glyph("M", 740, "S", "S", k=2.3)
def _M(p, w):
    t2 = p.t2
    stem(p, t2, 0, H)
    stem(p, w - t2, 0, H)
    tm = p.t * 0.92
    hw = p.hw(w / 2 - p.t, H, tm)
    pts = [(t2 + (hw - t2), H), (w / 2, 0), (w - t2 - (hw - t2), H)]
    p.line(ext_both(pts, 80), clip=(0, 0, w, H), t=tm)


@glyph("N", 610, "S", "S", k=2)
def _N(p, w):
    t2 = p.t2
    stem(p, t2, 0, H)
    stem(p, w - t2, 0, H)
    tn = p.t * 0.98
    hw = p.hw(w - p.t, H, tn)
    pts = [(t2 + (hw - t2), H), (w - t2 - (hw - t2), 0)]
    p.line(ext_both(pts, 80), clip=(0, 0, w, H), t=tn)


def scope(p, d, reticle=True):
    """o / O: concentric true circles (outer and counter both perfectly round) and,
    for the plain English o/O only, a fine crosshair reticle across the counter."""
    from shapely.geometry import Point
    R = d / 2
    r = R - p.t * 0.96
    c = Point(R, R)
    p.add(c.buffer(R, quad_segs=90).difference(c.buffer(r, quad_segs=90)))
    if not reticle:
        return
    tr = p.t * 0.11 + 5          # hairline reticle
    p.fill([(R - r - 2, R - tr / 2), (R + r + 2, R - tr / 2), (R + r + 2, R + tr / 2), (R - r - 2, R + tr / 2)])
    p.fill([(R - tr / 2, R - r - 2), (R + tr / 2, R - r - 2), (R + tr / 2, R + r + 2), (R - tr / 2, R + r + 2)])


@glyph("O", 700, "R", "R")
def _O(p, w):
    scope(p, H)
    p.anchors["horn"] = (H * 0.86, H * 0.84)


def _O_plain(p, w):
    scope(p, H, reticle=False)
    p.anchors["horn"] = (H * 0.86, H * 0.84)


# accented / other-language O and o: plain ring, no reticle
GLYPHS["O.plain"] = dict(fn=_O_plain, w=700, l="R", r="R", k=1.0, tab=False)


@glyph("P", 550, "S", "R")
def _P(p, w):
    t2, h2 = p.t2, p.h2
    xl, xr, yt = t2, w - t2, H - h2
    ym = H * 0.43
    cx = xl + (xr - xl) * 0.45
    stem(p, xl, 0, H)
    p.line([(xl, yt), (cx, yt)] + arc(cx, (yt + ym) / 2, xr - cx, (yt - ym) / 2, 90, -90) + [(xl, ym)])


@glyph("Q", 650, "R", "R")
def _Q(p, w):
    bowl_ring(p, 0, 0, w, H)
    p.line([(w * 0.60, H * 0.24), (w * 1.02, -H * 0.11)], clip=(-100, -H * 0.11, w * 1.1, H))


@glyph("R", 575, "S", "D")
def _R(p, w):
    t2, h2 = p.t2, p.h2
    xl, yt = t2, H - h2
    xr = w - w * 0.05 - t2
    ym = H * 0.45
    cx = xl + (xr - xl) * 0.45
    stem(p, xl, 0, H)
    p.line([(xl, yt), (cx, yt)] + arc(cx, (yt + ym) / 2, xr - cx, (yt - ym) / 2, 90, -90) + [(xl, ym)])
    xs = xl + (xr - xl) * 0.42
    xe = w - p.hw(w - xs, ym)
    p.line(ext_both([(xs, ym), (xe, 0)], 0, 60), clip=(0, 0, w, H))


@glyph("S", 560, "R", "R")
def _S(p, w):
    S_shape(p, w, H)


@glyph("T", 540, "D", "D")
def _T(p, w):
    h2 = p.h2
    p.line([(0, H - h2), (w, H - h2)])
    stem(p, w / 2, 0, H - h2)


@glyph("U", 600, "S", "S", k=2)
def _U(p, w):
    t2 = p.t2
    rx = w / 2 - t2
    ry = H * 0.36
    p.line([(t2, H)] + arc(w / 2, p.h2 + ry, rx, ry, 180, 360) + [(w - t2, H)])
    p.anchors["ogonek"] = w * 0.62
    p.anchors["horn"] = (w - p.t * 0.5, H - 10)


@glyph("V", 630, "D", "D")
def _V(p, w):
    V_shape(p, w, H)


@glyph("W", 900, "D", "D", k=2.5)
def _W(p, w):
    tw = p.t * 0.94
    hw = p.hw(w * 0.25, H, tw)
    pts = [(hw, H), (w * 0.26, 0), (w / 2, H), (w * 0.74, 0), (w - hw, H)]
    p.line(ext_both(pts, 80), clip=(-50, 0, w + 50, H), t=tw)


@glyph("X", 610, "D", "D")
def _X(p, w):
    X_shape(p, w, H)


@glyph("Y", 610, "D", "D")
def _Y(p, w):
    yj = H * 0.42
    hw = p.hw(w / 2, H - yj)
    p.line(ext_both([(hw, H), (w / 2, yj), (w - hw, H)], 80, 80), clip=(-50, 0, w + 50, H))
    stem(p, w / 2, 0, yj)


@glyph("Z", 540, "R", "R")
def _Z(p, w):
    Z_shape(p, w, H)


# ---------------------------------------------------------------------------
# lowercase
# ---------------------------------------------------------------------------

@glyph("a", 500, "R", "S")
def _a(p, w):
    t2, h2 = p.t2, p.h2
    xl, xr = t2, w - t2
    # top arch + right stem
    ryt = X * 0.27
    cyt = X - h2 - ryt
    cxt = (xl + 20 + xr) / 2
    p.line(arc(cxt, cyt, xr - cxt, ryt, 152, 0) + [(xr, 0)])
    # bowl
    ybt = X * 0.555
    cxb = (xl + xr) / 2 - 5
    ry = (ybt - h2) / 2
    p.line([(xr, ybt), (cxb, ybt)] + arc(cxb, h2 + ry, cxb - xl, ry, 90, 270) + [(xr, h2)])
    p.anchors["ogonek"] = xr
    p.anchors["top"] = w * 0.50


@glyph("b", 530, "S", "R")
def _b(p, w):
    stem(p, p.t2, 0, ASC)
    bowl_ring(p, 0, 0, w, X)
    p.anchors["top"] = w * 0.55


@glyph("c", 470, "R", "R")
def _c(p, w):
    C_shape(p, w, X, 42, 318)


@glyph("d", 530, "R", "S")
def _d(p, w):
    stem(p, w - p.t2, 0, ASC)
    bowl_ring(p, 0, 0, w, X)
    p.anchors["top"] = w * 0.45
    p.anchors["caron_x"] = w + 40


@glyph("e", 505, "R", "R")
def _e(p, w):
    cx, cy, rx, ry = p.ell(0, 0, w, X)
    yb = X * 0.50
    p.line([(p.t2, yb), (w - p.t2, yb)] + arc(cx, cy, rx, ry, 0, 322))
    p.anchors["ogonek"] = w * 0.62


@glyph("f", 330, "S", "D")
def _f(p, w):
    t2, h2 = p.t2, p.h2
    xs = t2 + 34
    ry = 135
    rx = (w - xs - t2) * 0.72
    cy = ASC - h2 - ry
    p.line([(xs, 0), (xs, cy)] + arc(xs + rx, cy, rx, ry, 180, 62))
    p.line([(0, X - h2), (w - 36, X - h2)])


@glyph("g", 530, "R", "S")
def _g(p, w):
    t2, h2 = p.t2, p.h2
    bowl_ring(p, 0, 0, w, X)
    xr = w - t2
    ry = 150
    cy = DESC + h2 + ry
    p.line([(xr, X), (xr, cy)] + arc(w / 2, cy, xr - w / 2, ry, 360, 205))


@glyph("h", 505, "S", "S", k=2)
def _h(p, w):
    stem(p, p.t2, 0, ASC)
    shoulder(p, p.t2, w - p.t2, X)
    p.anchors["top"] = p.t2


@glyph("i", 0, "S", "S")
def _i(p, w):
    stem(p, p.t2, 0, X)
    p.dot(p.t2, X + p.W.idot_gap)


@glyph("ı", 0, "S", "S")
def _dotless_i(p, w):
    stem(p, p.t2, 0, X)
    p.anchors["ogonek"] = p.t * 0.7


@glyph("j", 230, -40, "S")
def _j(p, w):
    t2, h2 = p.t2, p.h2
    xr = w - t2
    ry = 120
    cy = DESC + h2 + ry
    p.line([(xr, X), (xr, cy)] + arc(xr - 110, cy, 110, ry, 360, 235))
    p.dot(xr, X + p.W.idot_gap)


@glyph("ȷ", 230, -40, "S")
def _dotless_j(p, w):
    t2, h2 = p.t2, p.h2
    xr = w - t2
    ry = 120
    cy = DESC + h2 + ry
    p.line([(xr, X), (xr, cy)] + arc(xr - 110, cy, 110, ry, 360, 235))
    p.anchors["top"] = xr


@glyph("k", 490, "S", "D")
def _k(p, w):
    t2 = p.t2
    stem(p, t2, 0, ASC)
    hw = p.hw(w - p.t, X * 0.7)
    ya = X * 0.24
    p.line(ext_both([(w - hw, X), (t2, ya)], 60, 0), clip=(0, 0, w, X))
    s = 0.40
    xj = t2 + (w - hw - t2) * s
    yj = ya + (X - ya) * s
    p.line(ext_both([(xj, yj), (w - p.hw(w - xj, yj), 0)], 0, 60), clip=(0, 0, w, X))
    p.anchors["top"] = p.t2


@glyph("l", 0, "S", "S")
def _l(p, w):
    stem(p, p.t2, 0, ASC)
    p.anchors["caron_x"] = p.t + 45


@glyph("m", 780, "S", "S", k=3)
def _m(p, w):
    t2 = p.t2
    xm = w / 2
    stem(p, t2, 0, X)
    shoulder(p, t2, xm, X, ry=(X - p.h2) * 0.62)
    shoulder(p, xm, w - t2, X, ry=(X - p.h2) * 0.62)


@glyph("n", 505, "S", "S", k=2)
def _n(p, w):
    stem(p, p.t2, 0, X)
    shoulder(p, p.t2, w - p.t2, X)


@glyph("o", 520, "R", "R")
def _o(p, w):
    scope(p, X)
    p.anchors["horn"] = (X * 0.86, X * 0.84)


def _o_plain(p, w):
    scope(p, X, reticle=False)
    p.anchors["horn"] = (X * 0.86, X * 0.84)


GLYPHS["o.plain"] = dict(fn=_o_plain, w=520, l="R", r="R", k=1.0, tab=False)


@glyph("p", 530, "S", "R")
def _p(p, w):
    stem(p, p.t2, DESC, X)
    bowl_ring(p, 0, 0, w, X)


@glyph("q", 530, "R", "S")
def _q(p, w):
    stem(p, w - p.t2, DESC, X)
    bowl_ring(p, 0, 0, w, X)


@glyph("r", 345, "S", "D")
def _r(p, w):
    t2 = p.t2
    stem(p, t2, 0, X)
    rx = (w - t2 - t2) * 0.66
    ry = (X - p.h2) * 0.58
    cy = X - p.h2 - ry
    p.line(arc(t2 + rx, cy, rx, ry, 180, 58))
    p.anchors["top"] = w * 0.42


@glyph("s", 455, "R", "R")
def _s(p, w):
    S_shape(p, w, X, spine=0.53)


@glyph("t", 345, "D", "D")
def _t(p, w):
    t2, h2 = p.t2, p.h2
    xs = t2 + 34
    ry = 120
    rx = (w - xs - t2) * 0.72
    cy = h2 + ry
    p.line([(xs, ASC * 0.86 - 40), (xs, cy)] + arc(xs + rx, cy, rx, ry, 180, 298))
    stem(p, xs, X - 40, ASC * 0.86, cut=True)
    p.line([(0, X - h2), (w - 40, X - h2)])
    p.anchors["bottom"] = xs + 20
    p.anchors["caron_x"] = xs + p.t2 + 45
    p.anchors["caron_y"] = ASC * 0.86


@glyph("u", 505, "S", "S", k=2)
def _u(p, w):
    bowl_u(p, p.t2, w - p.t2, X)
    stem(p, w - p.t2, 0, X)
    p.anchors["ogonek"] = w - p.t2
    p.anchors["horn"] = (w - p.t * 0.5, X - 10)


@glyph("v", 490, "D", "D")
def _v(p, w):
    V_shape(p, w, X)


@glyph("w", 740, "D", "D", k=2.5)
def _w(p, w):
    tw = p.t * 0.93
    hw = p.hw(w * 0.25, X, tw)
    pts = [(hw, X), (w * 0.26, 0), (w / 2, X), (w * 0.74, 0), (w - hw, X)]
    p.line(ext_both(pts, 80), clip=(-50, 0, w + 50, X), t=tw)


@glyph("x", 490, "D", "D")
def _x(p, w):
    X_shape(p, w, X)


@glyph("y", 495, "D", "D")
def _y(p, w):
    hw = p.hw(w / 2, X)
    # right arm runs straight down into the descender
    xb = w / 2
    dx = (w - hw) - xb
    x_desc = xb - dx * (-DESC) / X
    p.line(ext_both([(w - hw, X), (x_desc, DESC)], 80), clip=(-80, DESC, w + 50, X))
    p.line(ext_both([(hw, X), (xb + 8, 0)], 80, 0), clip=(-50, 0, w + 50, X))


@glyph("z", 430, "R", "R")
def _z(p, w):
    Z_shape(p, w, X)


# ---------------------------------------------------------------------------
# figures (tabular, cap height)
# ---------------------------------------------------------------------------
FIG_W = 480


def fig(ch):
    return glyph(ch, FIG_W, "Z", "Z", tab=True)


@fig("0")
def _0(p, w):
    from shapely.geometry import Polygon as _P
    bowl_ring(p, 0, 0, w, H, n=SQ + 0.2)
    outer = _P(p.geom().exterior)
    from .geometry import Pen
    q = Pen(p.W, p.t * 0.72)
    q.line([(w * 0.86, H * 0.90), (w * 0.14, H * 0.10)])     # slash: top right to bottom left
    p.add(q.geom().intersection(outer))


@fig("1")
def _1(p, w):
    xs = w * 0.58
    stem(p, xs, 0, H)
    p.line(ext_both([(xs - 175, H - 150), (xs, H - p.h2 * 0.2)], 0, 40), clip=(0, 0, w, H))


@fig("2")
def _2(p, w):
    t2, h2 = p.t2, p.h2
    cx = w / 2
    rx = w / 2 - t2
    ry = H * 0.27
    cy = H - h2 - ry
    pts = arc(cx, cy, rx, ry, 158, -28)
    pts += [(t2 + 10, h2 + 10), (t2 - 20, h2)]
    p.line(pts, clip=(0, 0, w, H), limit=6)
    p.line([(0, h2), (w, h2)])


@fig("3")
def _3(p, w):
    t2, h2 = p.t2, p.h2
    cx = w / 2
    ym = H * 0.545
    rxu = w / 2 - t2 - w * 0.04
    ryu = (H - h2 - ym) / 2
    ryl = (ym - h2) / 2
    p.line(arc(cx - w * 0.02, ym + ryu, rxu, ryu, 152, -90) + [(cx - w * 0.14, ym)])
    p.line([(cx - w * 0.14, ym)] + arc(cx, h2 + ryl, w / 2 - t2, ryl, 90, -152))


@fig("4")
def _4(p, w):
    t2, h2 = p.t2, p.h2
    xs = w * 0.70
    yb = H * 0.27
    stem(p, xs, 0, H)
    hw = p.hw(xs - p.t, H - yb)
    p.line([(xs, H - 1), (hw, yb), (w + 30, yb)], clip=(0, 0, w, H), limit=20)


@fig("5")
def _5(p, w):
    t2, h2 = p.t2, p.h2
    xl = t2 + 8
    ybt = H * 0.585
    ry = (ybt - h2) / 2
    cx = w / 2
    pts = [(w - 15, H - h2), (xl, H - h2), (xl, ybt), (cx - 20, ybt)]
    pts += arc(cx, h2 + ry, w / 2 - t2, ry, 90, -150)
    p.line(pts)


def six(p, w):
    t2, h2 = p.t2, p.h2
    ybt = H * 0.60
    bowl_ring(p, 0, 0, w, ybt + h2)
    cyb = (ybt + h2) / 2
    ry = H * 0.30
    cy = H - h2 - ry
    p.line([(t2, cyb), (t2, cy)] + arc(w / 2, cy, w / 2 - t2, ry, 180, 42))


@fig("6")
def _6(p, w):
    six(p, w)


@fig("7")
def _7(p, w):
    h2 = p.h2
    xb = w * 0.30
    hw = p.hw(w - xb, H)
    p.line([(-40, H - h2), (w - hw, H - h2), (xb, -40)], clip=(0, 0, w, H), limit=20)


@fig("8")
def _8(p, w):
    th = p.th
    ylt = H * 0.555
    bowl_ring(p, 0, 0, w, ylt)
    bowl_ring(p, w * 0.045, ylt - th, w - w * 0.045, H)


@fig("9")
def _9(p, w):
    six(p, w)
    g = rot180(p.geom(), w / 2, H / 2)
    p.parts = [g]


# ---------------------------------------------------------------------------
# special letters
# ---------------------------------------------------------------------------

@glyph("ß", 545, "S", "R")
def _germandbls(p, w):
    t2, h2 = p.t2, p.h2
    xl = t2
    ym = X * 0.80
    cxu = xl + (w - 40 - t2 - xl) / 2
    ryu = (ASC - h2 - ym) / 2
    pts = [(xl, 0), (xl, ym + ryu)] + arc(cxu, ym + ryu, w - 40 - t2 - cxu, ryu, 180, -90)
    p.line(pts)
    ryl = (ym - h2) / 2
    cxl = w / 2 + 25
    p.line([(cxu - 30, ym)] + arc(cxl, h2 + ryl, w - t2 - cxl, ryl, 90, -150))


@glyph("ẞ", 600, "S", "R")
def _Germandbls(p, w):
    t2, h2 = p.t2, p.h2
    xl, xr = t2, w - t2
    yt = H - h2
    ym = H * 0.56
    xd = w * 0.36                      # where the diagonal lands
    stem(p, xl, 0, H)
    p.line([(xl, yt), (xr, yt), (xd, ym)], clip=(0, 0, w, H), limit=20)
    cx = w * 0.54
    ry = (ym - h2) / 2
    p.line([(xd, ym), (cx, ym)] + arc(cx, h2 + ry, xr - cx, ry, 90, -128))


@glyph("æ", 800, "R", "R", k=2)
def _ae(p, w):
    wa = 470
    _a(p, wa)
    # e shifted so its left side overlaps the a stem
    from .geometry import Pen
    q = Pen(p.W, p.t)
    _e(q, w - wa + p.t)
    p.add(affinity.translate(q.geom(), wa - p.t, 0))


@glyph("œ", 840, "R", "R", k=2)
def _oe(p, w):
    wo = 480
    bowl_ring(p, 0, 0, wo, X)
    from .geometry import Pen
    q = Pen(p.W, p.t)
    _e(q, w - wo + p.t)
    p.add(affinity.translate(q.geom(), wo - p.t, 0))


@glyph("Æ", 880, "D", "R", k=2)
def _AE(p, w):
    t2, h2 = p.t2, p.h2
    xe = w * 0.47
    hw = p.hw(xe, H)
    p.line(ext_both([(hw, 0), (xe + t2, H - h2)], 80, 0), clip=(0, 0, w, H))
    stem(p, xe + t2, 0, H - h2)
    p.line([(xe, H - h2), (w, H - h2)])
    p.line([(xe + t2, H * 0.52), (w - 30, H * 0.52)])
    p.line([(xe + t2, h2), (w, h2)])
    yb = H * 0.28
    xa = hw + (xe + t2 - hw) * yb / H
    p.line([(xa, yb), (xe + t2, yb)])


@glyph("Œ", 920, "R", "R", k=2)
def _OE(p, w):
    t2, h2 = p.t2, p.h2
    xe = w * 0.52
    rx = xe / 2
    cx = rx + t2
    stem(p, xe + t2, 0, H)
    p.line([(xe + t2, H - h2), (cx, H - h2)] + arc(cx, H / 2, rx, H / 2 - h2, 90, 270) + [(xe + t2, h2)])
    p.line([(xe + t2, H - h2), (w, H - h2)])
    p.line([(xe + t2, H * 0.52), (w - 30, H * 0.52)])
    p.line([(xe + t2, h2), (w, h2)])


@glyph("Ø", 660, "R", "R")
def _Oslash(p, w):
    w = H
    scope(p, H, reticle=False)
    p.line(ext_both([(w * 0.08, -30), (w * 0.92, H + 30)], 0), t=p.t * 0.9)


@glyph("ø", 540, "R", "R")
def _oslash(p, w):
    w = X
    scope(p, X, reticle=False)
    p.line([(w * 0.06, -30), (w * 0.94, X + 30)], t=p.t * 0.9)


@glyph("Đ", 650, "D", "R")
def _Dcroat(p, w):
    from .geometry import Pen
    q = Pen(p.W, p.t)
    off = 70
    _D(q, w - off)
    p.add(affinity.translate(q.geom(), off, 0))
    p.line([(0, H * 0.5), (off + p.t + 140, H * 0.5)], t=p.t)
    p.anchors["top"] = off + (w - off) * 0.46


GLYPHS["Ð"] = GLYPHS["Đ"]


@glyph("đ", 560, "R", "D")
def _dcroat(p, w):
    wd = w - 30
    _d(p, wd)
    xs = wd - p.t2
    p.line([(xs - 140, ASC - 105), (min(w, xs + 110), ASC - 105)])


@glyph("ð", 525, "R", "R")
def _eth(p, w):
    bowl_ring(p, 0, 0, w, X)
    xr = w - p.t2
    p.line([(xr, X * 0.5), (xr, X * 0.98), (w * 0.30, ASC)], limit=4)
    p.line([(w * 0.30, ASC - 175), (w * 0.95, ASC - 70)], t=p.t * 0.9)


@glyph("Þ", 550, "S", "R")
def _Thorn(p, w):
    t2, h2 = p.t2, p.h2
    xl, xr = t2, w - t2
    yt, ym = H * 0.80, H * 0.22
    cx = xl + (xr - xl) * 0.45
    stem(p, xl, 0, H)
    p.line([(xl, yt), (cx, yt)] + arc(cx, (yt + ym) / 2, xr - cx, (yt - ym) / 2, 90, -90) + [(xl, ym)])


@glyph("þ", 530, "S", "R")
def _thorn(p, w):
    stem(p, p.t2, DESC, ASC)
    bowl_ring(p, 0, 0, w, X)


@glyph("Ł", 480, "D", "D")
def _Lslash(p, w):
    from .geometry import Pen
    q = Pen(p.W, p.t)
    off = 40
    _L(q, w - off)
    p.add(affinity.translate(q.geom(), off, 0))
    xs = off + p.t2
    p.line([(xs - 120, H * 0.30), (xs + 150, H * 0.58)], clip=(0, 0, w, H), t=p.t * 0.9)


@glyph("ł", 300, "D", "D")
def _lslash(p, w):
    xs = w / 2
    stem(p, xs, 0, ASC)
    p.line([(xs - 140, X * 0.40), (xs + 140, X * 0.98)], clip=(0, 0, w, ASC), t=p.t * 0.9)


@glyph("Ħ", 650, "S", "S", k=2)
def _Hbar(p, w):
    from .geometry import Pen
    q = Pen(p.W, p.t)
    off = 30
    _H(q, w - 2 * off)
    p.add(affinity.translate(q.geom(), off, 0))
    p.line([(0, H * 0.77), (w, H * 0.77)])


@glyph("ħ", 535, "D", "S", k=2)
def _hbar(p, w):
    off = 30
    from .geometry import Pen
    q = Pen(p.W, p.t)
    _h(q, w - off)
    p.add(affinity.translate(q.geom(), off, 0))
    p.line([(0, ASC - 120), (off + p.t + 150, ASC - 120)])


@glyph("Ŧ", 540, "D", "D")
def _Tbar(p, w):
    _T(p, w)
    p.line([(w * 0.2, H * 0.48), (w * 0.8, H * 0.48)])


@glyph("ŧ", 345, "D", "D")
def _tbar(p, w):
    _t(p, w)
    p.line([(0, X * 0.55), (w - 70, X * 0.55)])


@glyph("ŋ", 505, "S", "S", k=2)
def _eng(p, w):
    t2, h2 = p.t2, p.h2
    stem(p, t2, 0, X)
    xr = w - t2
    rx = (xr - t2) / 2
    ry = (X - h2) * 0.60
    cy = X - h2 - ry
    ryj = 120
    cyj = DESC + h2 + ryj
    p.line(arc(t2 + rx, cy, rx, ry, 180, 0) + [(xr, cyj)] + arc(xr - 110, cyj, 110, ryj, 360, 235))


@glyph("Ŋ", 610, "S", "S", k=2)
def _Eng(p, w):
    t2, h2 = p.t2, p.h2
    stem(p, t2, 0, H)
    xr = w - t2
    rx = (xr - t2) / 2
    ry = H * 0.55
    cy = H - h2 - ry
    ryj = 120
    cyj = DESC + h2 + ryj
    p.line(arc(t2 + rx, cy, rx, ry, 180, 0) + [(xr, cyj)] + arc(xr - 120, cyj, 120, ryj, 360, 235))


@glyph("ĸ", 490, "S", "D")
def _kgreenland(p, w):
    K_shape(p, w, X, X)


@glyph("ſ", 300, "S", "D")
def _longs(p, w):
    t2, h2 = p.t2, p.h2
    xs = t2 + 34
    ry = 135
    rx = (w - xs - t2) * 0.72
    cy = ASC - h2 - ry
    p.line([(xs, 0), (xs, cy)] + arc(xs + rx, cy, rx, ry, 180, 62))


@glyph("µμ", 505, "S", "S", k=2)
def _mu(p, w):
    bowl_u(p, p.t2, w - p.t2, X)
    stem(p, w - p.t2, 0, X)
    stem(p, p.t2, DESC, X)


# ---------------------------------------------------------------------------
# punctuation
# ---------------------------------------------------------------------------

def comma_shape(p, x0, ytop):
    d = p.W.dot
    pts = [(x0, ytop), (x0 + d, ytop), (x0 + d, ytop - d), (x0 + d * 0.42, ytop - d * 2.05),
           (x0 - d * 0.22, ytop - d * 2.05), (x0 + d * 0.12, ytop - d)]
    p.fill(pts)


@glyph(".", 0, "P", "P")
def _period(p, w):
    p.dot(p.W.dot / 2, 0)


@glyph(",", 0, "P", "P")
def _comma(p, w):
    comma_shape(p, 0, p.W.dot)


@glyph(":", 0, "P", "P")
def _colon(p, w):
    d = p.W.dot
    p.dot(d / 2, 0)
    p.dot(d / 2, X - d)


@glyph(";", 0, "P", "P")
def _semicolon(p, w):
    d = p.W.dot
    comma_shape(p, 0, d)
    p.dot(d / 2, X - d)


@glyph("!", 0, "P", "P")
def _exclam(p, w):
    d = p.W.dot
    tw = p.t * 1.05
    y0 = d + 80
    cx = d / 2
    p.fill([(cx - tw / 2, H), (cx + tw / 2, H), (cx + tw * 0.38, y0), (cx - tw * 0.38, y0)])
    p.dot(cx, 0)


@glyph("?", 450, "R", "R")
def _question(p, w):
    t2, h2 = p.t2, p.h2
    d = p.W.dot
    cx = w / 2
    ry = H * 0.25
    cy = H - h2 - ry
    xs = w * 0.47
    p.line(arc(cx, cy, w / 2 - t2, ry, 158, -90) + [(xs, cy - ry), (xs, d + 80)], limit=4)
    p.dot(xs, 0)


@glyph("¡", 0, "P", "P")
def _exclamdown(p, w):
    _exclam(p, w)
    g = p.geom()
    b = g.bounds
    p.parts = [rot180(g, (b[0] + b[2]) / 2, (H + DESC + 50) / 2)]


@glyph("¿", 450, "R", "R")
def _questiondown(p, w):
    _question(p, w)
    p.parts = [rot180(p.geom(), w / 2, (H + DESC + 50) / 2)]


@glyph("'", 0, "P", "P")
def _quotesingle(p, w):
    tw = p.t * 1.0
    p.fill([(0, H), (tw, H), (tw * 0.85, H - 230), (tw * 0.15, H - 230)])


@glyph('"', 0, "P", "P")
def _quotedbl(p, w):
    tw = p.t * 1.0
    g = p.t * 0.9
    for x in (0, tw + g):
        p.fill([(x, H), (x + tw, H), (x + tw * 0.85, H - 230), (x + tw * 0.15, H - 230)])


@glyph("’", 0, "P", "P")
def _quoteright(p, w):
    comma_shape(p, 0, H)


@glyph("‘", 0, "P", "P")
def _quoteleft(p, w):
    comma_shape(p, 0, H)
    g = p.geom()
    b = g.bounds
    p.parts = [rot180(g, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)]


@glyph("‚", 0, "P", "P")
def _quotesinglbase(p, w):
    comma_shape(p, 0, p.W.dot)


@glyph("”", 0, "P", "P")
def _quotedblright(p, w):
    d = p.W.dot
    comma_shape(p, 0, H)
    comma_shape(p, d + p.t * 0.85, H)


@glyph("“", 0, "P", "P")
def _quotedblleft(p, w):
    _quotedblright(p, w)
    g = p.geom()
    b = g.bounds
    p.parts = [rot180(g, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)]


@glyph("„", 0, "P", "P")
def _quotedblbase(p, w):
    d = p.W.dot
    comma_shape(p, 0, d)
    comma_shape(p, d + p.t * 0.85, d)


def chevron(p, x0, w, left=True):
    hgt = X * 0.74
    yc = X * 0.5
    pts = [(x0 + w, yc + hgt / 2), (x0, yc), (x0 + w, yc - hgt / 2)]
    if not left:
        pts = [(x0, yc + hgt / 2), (x0 + w, yc), (x0, yc - hgt / 2)]
    p.line(pts, clip=(x0, yc - hgt / 2, x0 + w, yc + hgt / 2), t=p.t * 0.95, limit=20)


@glyph("‹", 255, "P", "P")
def _guilsinglleft(p, w):
    chevron(p, 0, w, True)


@glyph("›", 255, "P", "P")
def _guilsinglright(p, w):
    chevron(p, 0, w, False)


@glyph("«", 450, "P", "P")
def _guillemotleft(p, w):
    cw = 255
    chevron(p, 0, cw, True)
    chevron(p, w - cw, cw, True)


@glyph("»", 450, "P", "P")
def _guillemotright(p, w):
    cw = 255
    chevron(p, 0, cw, False)
    chevron(p, w - cw, cw, False)


@glyph("-‐‑­", 300, "P", "P")
def _hyphen(p, w):
    p.line([(0, X * 0.50), (w, X * 0.50)])


@glyph("–", 500, 0, 0)
def _endash(p, w):
    p.line([(0, X * 0.50), (w, X * 0.50)])


@glyph("—", 1000, 0, 0)
def _emdash(p, w):
    p.line([(0, X * 0.50), (w, X * 0.50)])


@glyph("_", 520, 0, 0)
def _underscore(p, w):
    p.line([(0, -120), (w, -120)])


PAREN_TOP, PAREN_BOT = ASC + 20, DESC + 40


@glyph("(", 230, "R", "P")
def _parenleft(p, w):
    h = PAREN_TOP - PAREN_BOT
    cy = (PAREN_TOP + PAREN_BOT) / 2
    rx = 300
    p.line(arc(p.t2 + rx, cy, rx, h / 2 - p.h2 + 40, 104, 256, n=2.6), clip=(-100, PAREN_BOT, 1000, PAREN_TOP))


@glyph(")", 230, "P", "R")
def _parenright(p, w):
    _parenleft(p, w)
    g = p.geom()
    b = g.bounds
    p.parts = [mirror(g, (b[0] + b[2]) / 2)]


@glyph("[", 250, "S", "P")
def _bracketleft(p, w):
    t2, h2 = p.t2, p.h2
    p.line([(w, PAREN_TOP - h2), (t2, PAREN_TOP - h2), (t2, PAREN_BOT + h2), (w, PAREN_BOT + h2)])


@glyph("]", 250, "P", "S")
def _bracketright(p, w):
    _bracketleft(p, w)
    p.parts = [mirror(p.geom(), w / 2)]


@glyph("{", 290, "P", "P")
def _braceleft(p, w):
    t2, h2 = p.t2, p.h2
    xm = w * 0.42
    mid = (PAREN_TOP + PAREN_BOT) / 2
    p.line([(w, PAREN_TOP - h2), (xm, PAREN_TOP - h2), (xm, mid + 70), (0, mid), (xm, mid - 70),
            (xm, PAREN_BOT + h2), (w, PAREN_BOT + h2)], clip=(0, PAREN_BOT, w, PAREN_TOP), limit=4)


@glyph("}", 290, "P", "P")
def _braceright(p, w):
    _braceleft(p, w)
    p.parts = [mirror(p.geom(), w / 2)]


@glyph("/", 380, "D", "D")
def _slash(p, w):
    hw = p.hw(w, H + 160)
    p.line(ext_both([(hw, -110), (w - hw, H + 50)], 60), clip=(-50, -110, w + 50, H + 50))


@glyph("\\", 380, "D", "D")
def _backslash(p, w):
    _slash(p, w)
    p.parts = [mirror(p.geom(), w / 2)]


@glyph("⁄", 300, -60, -60)
def _fraction(p, w):
    hw = p.hw(w, H)
    p.line(ext_both([(hw, 0), (w - hw, H)], 60), clip=(-50, 0, w + 50, H), t=p.t * 0.85)


@glyph("|", 0, "P", "P")
def _bar(p, w):
    stem(p, p.t2, DESC, ASC + 20)


@glyph("¦", 0, "P", "P")
def _brokenbar(p, w):
    stem(p, p.t2, DESC, 220)
    stem(p, p.t2, 340, ASC + 20)


@glyph("@", 820, "R", "R")
def _at(p, w):
    t = p.t * 0.88
    from .geometry import Pen
    q = Pen(p.W, t)
    y0, y1 = -140, H + 20
    cx, cy = w / 2, (y0 + y1) / 2
    rxo, ryo = w / 2 - q.t2, (y1 - y0) / 2 - q.h2
    xs = w * 0.70
    yb = cy - 175
    q.line([(xs, cy + 175), (xs, yb), (w - q.t2, yb)] + arc(cx, cy, rxo, ryo, 0, 290), limit=4)
    q.oval(w * 0.30, yb - q.h2, xs + q.t2, cy + 175 + q.h2)
    p.add(q.geom())


@glyph("#", 620, "D", "D")
def _numbersign(p, w):
    t = p.t * 0.92
    top = H - 40
    for x in (w * 0.36, w * 0.74):
        p.line([(x - 70, 0), (x + 0, top)], t=t)
    for y in (top * 0.33, top * 0.68):
        p.line([(0, y), (w, y)], t=t)


@glyph("$", 560, "R", "R")
def _dollar(p, w):
    S_shape(p, w, H)
    cx = w / 2 + w * 0.01
    t = p.t * 0.9
    p.line([(cx, H - 10), (cx, H + 90)], t=t)
    p.line([(cx, -90), (cx, 10)], t=t)


@glyph("%", 760, "R", "R")
def _percent(p, w):
    t = p.t * 0.85
    from .geometry import Pen
    q = Pen(p.W, t)
    rw = w * 0.36
    q.oval(0, H * 0.53, rw, H)
    q.oval(w - rw, 0, w, H * 0.47)
    hw = q.hw(w * 0.6, H)
    q.line(ext_both([(w * 0.18 + hw, 0), (w * 0.82 - hw, H)], 60), clip=(0, 0, w, H))
    p.add(q.geom())


@glyph("‰", 1060, "R", "R")
def _perthousand(p, w):
    t = p.t * 0.8
    from .geometry import Pen
    q = Pen(p.W, t)
    rw = 255
    q.oval(0, H * 0.53, rw, H)
    q.oval(w - 2 * rw - 40, 0, w - rw - 40, H * 0.47)
    q.oval(w - rw, 0, w, H * 0.47)
    hw = q.hw(260, H)
    q.line(ext_both([(rw * 0.55 + hw, 0), (rw * 0.55 + 260 - hw + 120, H)], 60), clip=(0, 0, w, H))
    p.add(q.geom())


@glyph("&", 680, "R", "D")
def _ampersand(p, w):
    t2, h2 = p.t2, p.h2
    # upper loop
    g = p.t - 96
    ux0, ux1, uy0 = w * 0.08 - g * 0.2, w * 0.64 + g * 0.5, H * 0.50 - g * 0.55
    p.oval(ux0, uy0, ux1, H)
    # lower bowl grows out of the loop's left side, ends low on the right
    cx, cy, rx, ry = p.ell(0, 0, w * 0.80, H * 0.60)
    p.line(arc(cx, cy, rx, ry, 128, 342))
    # diagonal leg from the loop's lower right to the baseline
    x0, y0 = ux1 - t2 - w * 0.05, uy0 + h2
    hw = p.hw(w - x0, y0)
    p.line(ext_both([(x0, y0), (w - hw, 0)], 30, 60), clip=(0, 0, w, H))


@glyph("*", 420, "P", "P")
def _asterisk(p, w):
    cy = H - 160
    r = 150
    t = p.t * 0.85
    cx = w / 2
    for a in (90, 30, 150):
        dx = r * math.cos(math.radians(a))
        dy = r * math.sin(math.radians(a))
        p.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], t=t)


def math_w():
    return 520


@glyph("+", 520, "P", "P")
def _plus(p, w):
    r = w / 2
    p.line([(0, MATH), (w, MATH)])
    p.line([(w / 2, MATH - r), (w / 2, MATH + r)])


@glyph("−", 520, "P", "P")
def _minus(p, w):
    p.line([(0, MATH), (w, MATH)])


@glyph("=", 520, "P", "P")
def _equal(p, w):
    p.line([(0, MATH + 85), (w, MATH + 85)])
    p.line([(0, MATH - 85), (w, MATH - 85)])


@glyph("≠", 520, "P", "P")
def _notequal(p, w):
    _equal(p, w)
    p.line([(w * 0.22, MATH - 230), (w * 0.78, MATH + 230)], t=p.t * 0.9)


@glyph("×", 460, "P", "P")
def _multiply(p, w):
    r = w / 2
    p.line([(0, MATH - r), (w, MATH + r)], t=p.t * 0.95)
    p.line([(0, MATH + r), (w, MATH - r)], t=p.t * 0.95)


@glyph("÷", 520, "P", "P")
def _divide(p, w):
    d = p.W.dot
    p.line([(0, MATH), (w, MATH)])
    p.dot(w / 2, MATH + p.h2 + 55)
    p.dot(w / 2, MATH - p.h2 - 55 - d)


@glyph("±", 520, "P", "P")
def _plusminus(p, w):
    r = w / 2 - 20
    c = MATH + 70
    p.line([(0, c), (w, c)])
    p.line([(w / 2, c - r), (w / 2, c + r)])
    p.line([(0, c - r - 80), (w, c - r - 80)])


@glyph("<", 500, "P", "P")
def _less(p, w):
    r = w * 0.52
    p.line([(w, MATH + r), (0, MATH), (w, MATH - r)], clip=(0, MATH - r, w, MATH + r))


@glyph(">", 500, "P", "P")
def _greater(p, w):
    r = w * 0.52
    p.line([(0, MATH + r), (w, MATH), (0, MATH - r)], clip=(0, MATH - r, w, MATH + r))


@glyph("≤", 500, "P", "P")
def _lessequal(p, w):
    r = w * 0.40
    c = MATH + 70
    p.line([(w, c + r), (0, c), (w, c - r)], clip=(0, c - r, w, c + r))
    p.line([(0, c - r - 90), (w, c - r - 90)])


@glyph("≥", 500, "P", "P")
def _greaterequal(p, w):
    r = w * 0.40
    c = MATH + 70
    p.line([(0, c + r), (w, c), (0, c - r)], clip=(0, c - r, w, c + r))
    p.line([(0, c - r - 90), (w, c - r - 90)])


def wave(p, x0, w, yc, amp=55, t=None):
    """two elliptical half-waves, ends cut on the slope."""
    rx = w / 4
    pts = arc(x0 + rx, yc, rx, amp, 155, 0, n=2.0) + arc(x0 + 3 * rx, yc, rx, amp, 180, 335, n=2.0)
    p.line(pts, t=t)


def sine(p, x0, w, yc, amp=55, t=None):
    """smooth sine, used for the tilde accent."""
    k = 24
    p.line([(x0 + w * i / k, yc - amp * math.sin(math.pi * 2 * i / k)) for i in range(k + 1)], t=t)


@glyph("~", 520, "P", "P")
def _asciitilde(p, w):
    wave(p, 0, w, MATH, amp=70, t=p.t * 0.92)


@glyph("≈", 520, "P", "P")
def _approxequal(p, w):
    wave(p, 0, w, MATH + 100, amp=54, t=p.t * 0.92)
    wave(p, 0, w, MATH - 100, amp=54, t=p.t * 0.92)


@glyph("¬", 520, "P", "P")
def _logicalnot(p, w):
    p.line([(0, MATH + 60), (w - p.t2, MATH + 60), (w - p.t2, MATH - 150)])


@glyph("^", 480, "P", "P")
def _asciicircum(p, w):
    hgt = 320
    y0 = H - hgt
    hw = p.hw(w / 2, hgt)
    p.line(ext_both([(hw, y0), (w / 2, H), (w - hw, y0)], 60), clip=(0, y0, w, H))


@glyph("°", 300, "P", "P")
def _degree(p, w):
    p.oval(0, H - w, w, H, t=p.t * 0.85)


@glyph("·", 0, "P", "P")
def _periodcentered(p, w):
    d = p.W.dot
    p.dot(d / 2, X / 2 - d / 2 + 20)


@glyph("•", 0, "P", "P")
def _bullet(p, w):
    d = p.W.dot * 1.9
    p.dot(d / 2, X / 2 - d / 2 + 20, size=d)


@glyph("…", 0, "P", "P")
def _ellipsis(p, w):
    d = p.W.dot
    g = d + 90
    for i in range(3):
        p.dot(d / 2 + i * g, 0)


@glyph("§", 460, "R", "R")
def _section(p, w):
    """top hook + middle ring + bottom hook, sharing strokes; dips below baseline."""
    t2, h2, th = p.t2, p.h2, p.th
    bot = -110
    seg = (H - bot + 2 * th) / 3
    cx = w / 2
    ry = seg / 2 - h2
    from .geometry import Pen
    q = Pen(p.W, p.t)
    q.line(arc(cx, H - seg / 2, w / 2 - t2 - w * 0.02, ry, 28, 270))
    hook = q.geom()
    p.add(hook)
    p.add(rot180(hook, cx, (H + bot) / 2))
    p.oval(0, H - 2 * seg + th, w, H - seg + th)


@glyph("¶", 520, "R", "S")
def _paragraph(p, w):
    t2, h2 = p.t2, p.h2
    xs1, xs2 = w * 0.55, w - t2
    stem(p, xs1, DESC + 60, H)
    stem(p, xs2, DESC + 60, H)
    p.line([(xs1, H - h2), (xs2, H - h2)])
    cx = xs1
    p.fill(arc(cx, H * 0.70, cx, H * 0.30, 90, 270) + [(cx, H * 0.40)])


@glyph("†", 480, "P", "P")
def _dagger(p, w):
    stem(p, w / 2, DESC + 40, H)
    p.line([(0, H - 210), (w, H - 210)])


@glyph("‡", 480, "P", "P")
def _daggerdbl(p, w):
    stem(p, w / 2, DESC + 40, H)
    p.line([(0, H - 210), (w, H - 210)])
    p.line([(0, 90), (w, 90)])


@glyph("©", 780, "R", "R")
def _copyright(p, w):
    t = p.t * 0.80
    from .geometry import Pen
    q = Pen(p.W, t)
    q.oval(0, -20, w, H + 20, n=SQ + 0.2)
    inner = Pen(p.W, t)
    C_shape(inner, w * 0.44, H * 0.48, 40, 320)
    q.add(affinity.translate(inner.geom(), w * 0.28, H * 0.26))
    p.add(q.geom())


@glyph("®", 440, "R", "R")
def _registered(p, w):
    s = 0.56
    from .geometry import Pen
    q = Pen(p.W, p.t * 0.85 / s)
    ww = w / s
    q.oval(0, -20, ww, H + 20, n=SQ + 0.2)
    inner = Pen(p.W, q.t)
    _R(inner, ww * 0.40)
    q.add(affinity.translate(affinity.scale(inner.geom(), 0.50, 0.50, origin=(0, 0)), ww * 0.33, H * 0.25))
    g = affinity.scale(q.geom(), s, s, origin=(0, 0))
    p.add(affinity.translate(g, 0, H - (H + 20) * s))


@glyph("™", 760, "P", "P")
def _trademark(p, w):
    s = 0.46
    from .geometry import Pen
    t = p.t * 0.80 / s
    q = Pen(p.W, t)
    ww = 640
    _T(q, ww)
    m = Pen(p.W, t)
    _M(m, 820)
    q.add(affinity.translate(m.geom(), ww + 120, 0))
    g = affinity.scale(q.geom(), s, s, origin=(0, 0))
    p.add(affinity.translate(g, 0, H - H * s))


@glyph("¢", 470, "R", "R")
def _cent(p, w):
    C_shape(p, w, X, 42, 318)
    p.line([(w * 0.55, -90), (w * 0.55, X + 90)], t=p.t * 0.9)


@glyph("£", 540, "D", "R")
def _sterling(p, w):
    t2, h2 = p.t2, p.h2
    xs = w * 0.26
    rx = (w - 30 - t2 - xs) / 2
    ry = H * 0.27
    cy = H - h2 - ry
    p.line(arc(xs + rx, cy, rx, ry, 25, 180) + [(xs, h2 + 40), (xs - 50, h2)], limit=4)
    p.line([(0, h2), (w, h2)])
    p.line([(0, H * 0.45), (w * 0.66, H * 0.45)])


@glyph("€", 610, "D", "R")
def _euro(p, w):
    off = 70
    from .geometry import Pen
    q = Pen(p.W, p.t)
    C_shape(q, w - off, H, 38, 322)
    p.add(affinity.translate(q.geom(), off, 0))
    t = p.t * 0.95
    p.line([(0, H * 0.60), (w * 0.62, H * 0.60)], t=t)
    p.line([(0, H * 0.41), (w * 0.62, H * 0.41)], t=t)


@glyph("¥", 610, "D", "D")
def _yen(p, w):
    _Y(p, w)
    p.line([(w * 0.18, H * 0.36), (w * 0.82, H * 0.36)], t=p.t * 0.95)
    p.line([(w * 0.18, H * 0.17), (w * 0.82, H * 0.17)], t=p.t * 0.95)


@glyph("₫", 520, "R", "D")
def _dong(p, w):
    s = 0.80
    from .geometry import Pen
    q = Pen(p.W, p.t / s)
    _dcroat(q, (w - 20) / s)
    g = affinity.scale(q.geom(), s, s, origin=(0, 0))
    p.add(affinity.translate(g, 10, 130))
    p.line([(0, p.h2), (w, p.h2)])


@glyph("₱", 600, "D", "R")
def _peso(p, w):
    off = 50
    from .geometry import Pen
    q = Pen(p.W, p.t)
    _P(q, w - off)
    p.add(affinity.translate(q.geom(), off, 0))
    t = p.t * 0.85
    p.line([(0, H * 0.78), (w, H * 0.78)], t=t)
    p.line([(0, H * 0.62), (w, H * 0.62)], t=t)


@glyph("฿", 560, "S", "R")
def _baht(p, w):
    _B(p, w)
    x = w * 0.40
    t = p.t * 0.9
    p.line([(x, H - 10), (x, H + 100)], t=t)
    p.line([(x, -100), (x, 10)], t=t)


@glyph("¤", 520, "P", "P")
def _currency(p, w):
    t = p.t * 0.85
    from .geometry import Pen
    q = Pen(p.W, t)
    inset = 85
    q.oval(inset, MATH - w / 2 + inset, w - inset, MATH + w / 2 - inset)
    for sx, sy in ((0, 1), (1, 1), (0, -1), (1, -1)):
        x0 = 0 if sx == 0 else w
        y0 = MATH + sy * w / 2
        xi = inset + 40 if sx == 0 else w - inset - 40
        yi = MATH + sy * (w / 2 - inset - 40)
        q.line([(x0, y0), (xi, yi)])
    p.add(q.geom())


# ---------------------------------------------------------------------------
# arrows, checks, stars, misc UI symbols
# ---------------------------------------------------------------------------

def arrow(p, w, angle):
    from .geometry import Pen
    q = Pen(p.W, p.t)
    L = w
    cy = MATH
    q.line([(0, cy), (L - 20, cy)])
    hd = 250
    q.line([(L - hd, cy + hd), (L, cy), (L - hd, cy - hd)], limit=4, clip=(0, cy - hd, L, cy + hd))
    g = affinity.rotate(q.geom(), angle, origin=(L / 2, cy))
    p.add(g)


@glyph("→", 760, "P", "P")
def _arrowright(p, w):
    arrow(p, w, 0)


@glyph("←", 760, "P", "P")
def _arrowleft(p, w):
    arrow(p, w, 180)


@glyph("↑", 760, "P", "P")
def _arrowup(p, w):
    arrow(p, w, 90)


@glyph("↓", 760, "P", "P")
def _arrowdown(p, w):
    arrow(p, w, -90)


@glyph("↗", 640, "P", "P")
def _arrowne(p, w):
    arrow(p, w, 45)


@glyph("✓", 620, "P", "P")
def _check(p, w):
    p.line([(0, MATH + 10), (w * 0.36, MATH - 230), (w, MATH + 330)], limit=6, t=p.t * 1.05)


@glyph("✕", 560, "P", "P")
def _cross(p, w):
    r = w / 2
    p.line([(0, MATH - r), (w, MATH + r)])
    p.line([(0, MATH + r), (w, MATH - r)])


def star_pts(cx, cy, R, r):
    pts = []
    for i in range(10):
        a = math.radians(90 + 36 * i)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


@glyph("★", 760, "P", "P")
def _starblack(p, w):
    R = w / 2
    p.fill(star_pts(w / 2, H / 2 - 20, R, R * 0.46))


@glyph("☆", 760, "P", "P")
def _starwhite(p, w):
    R = w / 2
    pts = star_pts(w / 2, H / 2 - 20, R, R * 0.46)
    p.ring(pts + [pts[0]], t=p.t * 0.85)
    g = p.geom()
    from shapely.geometry import Polygon
    outer = Polygon(pts)
    p.parts = [g.intersection(outer)]


@glyph("№", 980, "S", "R", k=2.5)
def _numero(p, w):
    wn = 610
    _N(p, wn)
    from .geometry import Pen
    q = Pen(p.W, p.t * 0.9)
    ow = w - wn - 70
    q.oval(0, H * 0.32, ow, H)
    q.line([(0, H * 0.12), (ow, H * 0.12)])
    p.add(affinity.translate(q.geom(), wn + 70, 0))


@glyph("′", 0, "P", "P")
def _minute(p, w):
    tw = p.t * 1.05
    p.fill([(70, H), (70 + tw, H), (tw * 0.5, H - 260), (0, H - 260)])


@glyph("″", 0, "P", "P")
def _second(p, w):
    tw = p.t * 1.05
    for x in (0, tw + p.t * 0.7):
        p.fill([(x + 70, H), (x + 70 + tw, H), (x + tw * 0.5, H - 260), (x, H - 260)])


@glyph("∞", 820, "R", "R")
def _infinity(p, w):
    t = p.t * 0.9
    from .geometry import Pen
    q = Pen(p.W, t)
    half = (w + t) / 2
    q.oval(0, MATH - 160, half, MATH + 160)
    q.oval(w - half, MATH - 160, w, MATH + 160)
    p.add(q.geom())


# ---------------------------------------------------------------------------
# small figures: superiors, ordinals
# ---------------------------------------------------------------------------

def small_fig(p, ch, s=0.58, y=None):
    from .geometry import Pen
    q = Pen(p.W, p.t * 0.88 / s)
    spec = GLYPHS[ch]
    spec["fn"](q, FIG_W)
    g = affinity.scale(q.geom(), s, s, origin=(0, 0))
    y = H - H * s if y is None else y
    return affinity.translate(g, 0, y)


for _ch, _base in (("¹", "1"), ("²", "2"), ("³", "3")):
    def _make(base):
        def fn(p, w):
            p.add(small_fig(p, base))
        return fn
    GLYPHS[_ch] = dict(fn=_make(_base), w=0, l="P", r="P", k=1.0, tab=False)


def frac(num, den):
    def fn(p, w):
        s = 0.50
        a = small_fig(p, num, s, H - H * s)
        b = small_fig(p, den, s, 0)
        wa = a.bounds[2]
        from .geometry import Pen
        q = Pen(p.W, p.t * 0.85)
        sw = 300
        hw = q.hw(sw, H)
        q.line(ext_both([(hw, 0), (sw - hw, H)], 60), clip=(-50, 0, sw + 50, H))
        p.add(a)
        p.add(affinity.translate(q.geom(), wa - 40, 0))
        p.add(affinity.translate(b, wa + sw - 120 - b.bounds[0], 0))
    return fn


for _fc, _fn, _fd in (("½", "1", "2"), ("¼", "1", "4"), ("¾", "3", "4")):
    GLYPHS[_fc] = dict(fn=frac(_fn, _fd), w=0, l="P", r="P", k=1.0, tab=False)


def ordinal(base):
    def fn(p, w):
        from .geometry import Pen
        s = 0.60
        q = Pen(p.W, p.t * 0.85 / s)
        GLYPHS[base]["fn"](q, GLYPHS[base]["w"])
        g = affinity.scale(q.geom(), s, s, origin=(0, 0))
        g = affinity.translate(g, 0, H - X * s)
        p.add(g)
        b = g.bounds
        p.line([(b[0], H - X * s - 90), (b[2], H - X * s - 90)], t=p.t * 0.8)
    return fn


GLYPHS["ª"] = dict(fn=ordinal("a"), w=0, l="P", r="P", k=1.0, tab=False)
GLYPHS["º"] = dict(fn=ordinal("o.plain"), w=0, l="P", r="P", k=1.0, tab=False)


# ---------------------------------------------------------------------------
# signature arcs: every curved letter gets exactly one long sloping corner.
#   rising  = contour climbs left->right: "tl" (left side up to the top line) or
#             "br" (bottom line up to the right side)
#   falling = contour descends left->right: "tr" (top line down to the right side) or
#             "bl" (left side down to the bottom line)
# Only the corner's shape changes; tops and bottoms stay on x-height / cap height /
# baseline. Value: (quadrant, height of the targeted curve's top or bottom edge).
# ---------------------------------------------------------------------------
TILTS = {
    "h": ("tr", X), "n": ("tr", X),     # right side: shoulder into the right stem
    "u": ("bl", 0), "d": ("bl", 0),     # lower left: bowl down to the baseline
    "q": ("bl", 0),                     # lower left: bowl down to the baseline
    "g": ("bl", 0),                     # middle left: bowl's lower-left (mid-height of the whole g)
    "p": ("tr", X),                     # upper right of the bowl
    "a": ("tr", X), "D": ("tr", H),     # upper right
    "P": ("tr", H), "R": ("tr", H),     # upper right of the bowl
    "b": ("tr", X),                     # middle right: bowl's upper-right (mid-height of the whole b)
    "5": ("tr", H * 0.585),             # middle right: top-right of the bowl
    "6": ("tr", H * 0.60),              # middle right: top-right of the lower bowl
    "e": ("tr", X),                     # upper right: top arc down toward the bar
    "9": ("bl", 0),                     # upper right of 9's bowl: 9 is 6 turned 180 degrees,
}                                       # so the cut is made on the bowl's lower-left first
TILT_CUT = 1.5  # straight corner cut ("直弧线"): 1.0 = full diagonal, 1.5 = half of that
