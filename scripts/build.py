#!/usr/bin/env python3
"""Build Kovra Ridge: fonts/ttf, fonts/otf and fonts/webfonts (woff2)."""
import argparse
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sources"))

from fontTools.agl import UV2AGL  # noqa: E402
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString  # noqa: E402
from fontTools.fontBuilder import FontBuilder  # noqa: E402
from fontTools.pens.t2CharStringPen import T2CharStringPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import MultiPolygon, Polygon  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402

from kovra_ridge import marks as M  # noqa: E402
from kovra_ridge.features import build_fea  # noqa: E402
from kovra_ridge.geometry import Pen  # noqa: E402
from kovra_ridge import geometry as G  # noqa: E402
from kovra_ridge.glyphs import FIG_W, GLYPHS, TILT_CUT, TILTS  # noqa: E402
from kovra_ridge.metrics import ASC, DESC, H, UPM, WEIGHTS, X  # noqa: E402

FAMILY = "Kovra Ridge"
VERSION = "1.000"
VENDOR = "DSCO"
COPYRIGHT = "Copyright 2026 The Kovra Ridge Project Authors (https://github.com/discoveryoptics/kovra-ridge)"
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"

TYPO_ASC, TYPO_DESC = 950, -250

# hooks used by scripts/build_worn.py to derive the scratched family
PS_PREFIX = "KovraRidge"
HOOK_EXTRA = None   # fn(W, order, outlines) -> appends extra (unencoded) glyphs
HOOK_POST = None    # fn(W, font, order, outlines) -> adds tables before saving


# ---------------------------------------------------------------------------
# character repertoire
# ---------------------------------------------------------------------------

def repertoire():
    cps = list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) + list(range(0x100, 0x180))
    cps += [0x1A0, 0x1A1, 0x1AF, 0x1B0, 0x218, 0x219, 0x21A, 0x21B, 0x237, 0x1E9E]
    cps += list(range(0x1EA0, 0x1EFA))                       # Vietnamese
    cps += list(M.ALL_MARKS)                                 # combining marks
    cps += [0x2C6, 0x2C7, 0x2D8, 0x2D9, 0x2DA, 0x2DB, 0x2DC, 0x2DD]
    cps += [0x3BC, 0x2010, 0x2011, 0x2013, 0x2014, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D,
            0x201E, 0x2020, 0x2021, 0x2022, 0x2026, 0x2030, 0x2032, 0x2033, 0x2039, 0x203A,
            0x2044, 0x20AC, 0x20AB, 0x20B1, 0x0E3F, 0x2122, 0x2116, 0x2190, 0x2191, 0x2192,
            0x2193, 0x2197, 0x2212, 0x2248, 0x2260, 0x2264, 0x2265, 0x221E, 0x2713, 0x2715,
            0x2605, 0x2606]
    cps += [0x2007, 0x2008, 0x2009, 0x200A, 0x200B, 0x202F]
    return sorted(set(cps))


SPACES = {0x20: "space", 0xA0: "space", 0x2007: "figurespace", 0x2008: "punctuationspace",
          0x2009: "thinspace", 0x200A: "hairspace", 0x200B: "zerowidthspace", 0x202F: "narrownbspace"}
SPACING_MARKS = {0x60: "grave", 0xB4: "acute", 0x5E: None, 0xA8: "dieresis", 0xAF: "macron",
                 0xB8: "cedilla", 0x2C6: "circumflex", 0x2C7: "caron", 0x2D8: "breve",
                 0x2D9: "dotaccent", 0x2DA: "ring", 0x2DB: "ogonek", 0x2DC: "tilde",
                 0x2DD: "hungarumlaut"}
SPECIAL_COMPOSE = {"ŉ": ("’", "n"), "Ŀ": ("L", "·"), "ŀ": ("l", "·"), "Ĳ": ("I", "J"), "ĳ": ("i", "j")}


def glyph_name(cp):
    if cp in SPACES:
        return SPACES[cp] if cp != 0xA0 else "uni00A0"
    n = UV2AGL.get(cp)
    if n and n not in ("space",):
        return n
    return "uni%04X" % cp if cp <= 0xFFFF else "u%05X" % cp


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------

class Drawn:
    def __init__(self, geom, advance, shift, anchors):
        self.geom, self.advance, self.shift, self.anchors = geom, advance, shift, anchors


def draw_base(W, ch, cache):
    if ch in cache:
        return cache[ch]
    spec = GLYPHS[ch]
    w = spec["w"] + W.grow(spec["k"]) if spec["w"] else 0
    p = Pen(W)
    tl = TILTS.get(ch)
    if tl:
        G.TILT = dict(quad=tl[0], y=tl[1], cut=TILT_CUT)
    try:
        spec["fn"](p, w)
    finally:
        G.TILT = None
    g = p.geom()
    b = g.bounds if not g.is_empty else (0, 0, 0, 0)
    if spec["tab"]:
        adv = FIG_W + W.grow(1) + 2 * fig_sb(W)
        shift = (adv - (b[2] - b[0])) / 2 - b[0]
    else:
        lsb, rsb = W.sb(spec["l"]), W.sb(spec["r"])
        adv = lsb + (b[2] - b[0]) + rsb
        shift = lsb - b[0]
    d = Drawn(g, adv, shift, p.anchors)
    cache[ch] = d
    return d


def fig_sb(W):
    return 40 + 0.18 * W.t


def draw_char(W, ch, cache):
    """Return (geometry positioned in final glyph frame, advance) or None."""
    cp = ord(ch)
    if cp in SPACES:
        sp = {0x20: 240, 0xA0: 240, 0x2007: None, 0x2008: None, 0x2009: 170, 0x200A: 80,
              0x200B: 0, 0x202F: 150}[cp]
        if cp == 0x2007:
            sp = FIG_W + W.grow(1) + 2 * fig_sb(W)
        if cp == 0x2008:
            sp = draw_base(W, ".", cache).advance
        return Polygon(), sp + (W.t - 96) * 0.3 if sp else sp
    if ch in GLYPHS:
        d = draw_base(W, ch, cache)
        return affinity.translate(d.geom, d.shift, 0), d.advance
    if cp in M.ALL_MARKS:   # combining, zero width, drawn over the preceding letter
        name = M.ALL_MARKS[cp]
        mg = M.draw_mark(W, name)
        if cp in M.ABOVE:
            mg = affinity.translate(mg, -260, X + 78)
        elif name == "horn":
            mg = affinity.translate(mg, -60, X - 50)
        else:
            mg = affinity.translate(mg, -260, 0)
        return mg, 0
    if cp in SPACING_MARKS and SPACING_MARKS[cp]:
        name = SPACING_MARKS[cp]
        mg = M.draw_mark(W, name)
        if name in ("cedilla", "ogonek"):
            pass
        else:
            mg = affinity.translate(mg, 0, X + 78)
        b = mg.bounds
        sb = W.sb("P")
        return affinity.translate(mg, sb - b[0], 0), (b[2] - b[0]) + 2 * sb
    if ch in SPECIAL_COMPOSE:
        a, bch = SPECIAL_COMPOSE[ch]
        ga, wa = draw_char(W, a, cache)
        gb, wb = draw_char(W, bch, cache)
        tight = -W.sb("S") * 0.6 if ch in "Ŀŀ" else 0
        from shapely.ops import unary_union
        return unary_union([ga, affinity.translate(gb, wa + tight, 0)]), wa + wb + tight
    dec = M.decompose(ch)
    if dec:
        base, mks = dec
        if any(m not in M.ALL_MARKS for m in mks):
            return None
        has_above = any(m in M.ABOVE for m in mks)
        if base == "i" and has_above:
            base = "ı"
        if base == "j" and has_above:
            base = "ȷ"
        is_cap = base.isupper()
        if base in ("o", "O"):          # reticle only on the plain English o/O
            base += ".plain"
        if base not in GLYPHS:
            return None
        d = draw_base(W, base, cache)
        g = M.compose(W, base, mks, d.geom, d.anchors, is_cap)
        return affinity.translate(g, d.shift, 0), d.advance
    return None


# ---------------------------------------------------------------------------
# outlines
# ---------------------------------------------------------------------------

def polygons(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    out = []
    for g in getattr(geom, "geoms", []):
        out += polygons(g)
    return out


def rings(geom, ttf=True):
    sign = -1.0 if ttf else 1.0
    geom = geom.buffer(0).simplify(0.35, preserve_topology=True)
    out = []
    for poly in polygons(geom):
        if poly.area < 4:
            continue
        poly = orient(poly, sign=sign)
        for r in [poly.exterior] + list(poly.interiors):
            pts = [(round(x), round(y)) for x, y in r.coords[:-1]]
            clean = []
            for pt in pts:
                if not clean or clean[-1] != pt:
                    clean.append(pt)
            while len(clean) > 1 and clean[0] == clean[-1]:
                clean.pop()
            # drop collinear points
            changed = True
            while changed and len(clean) > 3:
                changed = False
                for i in range(len(clean)):
                    a, b, c = clean[i - 1], clean[i], clean[(i + 1) % len(clean)]
                    if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) == 0:
                        clean.pop(i)
                        changed = True
                        break
            if len(clean) >= 3:
                out.append(clean)
    return out


def draw_into(pen, contours):
    for c in contours:
        pen.moveTo(c[0])
        for pt in c[1:]:
            pen.lineTo(pt)
        pen.closePath()


def notdef(W):
    from shapely.geometry import box
    g = box(50, 0, 450, H).difference(box(50 + W.t * 0.6, W.t * 0.6, 450 - W.t * 0.6, H - W.t * 0.6))
    return g, 500


# ---------------------------------------------------------------------------
# font assembly
# ---------------------------------------------------------------------------

def build_weight(W, outdir, formats):
    cache = {}
    order = [".notdef"]
    outlines = {".notdef": notdef(W)}
    cmap = {}
    name_of_spec = {}
    char_to_glyph = {}
    base_of = {}
    missing = []
    for cp in repertoire():
        ch = chr(cp)
        spec = GLYPHS.get(ch)
        if spec is not None and id(spec) in name_of_spec:
            cmap[cp] = name_of_spec[id(spec)]
            char_to_glyph[ch] = cmap[cp]
            continue
        gn = glyph_name(cp)
        if cp in SPACES and gn in outlines:
            cmap[cp] = gn
            continue
        res = draw_char(W, ch, cache)
        if res is None:
            missing.append("U+%04X %s" % (cp, ch))
            continue
        if gn in outlines:
            gn = "uni%04X" % cp
        order.append(gn)
        outlines[gn] = res
        cmap[cp] = gn
        char_to_glyph[ch] = gn
        if spec is not None:
            name_of_spec[id(spec)] = gn
        dec = M.decompose(ch)
        if dec:
            base_of[ch] = dec[0]
    if missing:
        print("  missing:", ", ".join(missing))
    if HOOK_EXTRA:
        HOOK_EXTRA(W, order, outlines)

    fea = build_fea(char_to_glyph, base_of)
    results = {}
    for fmt in formats:
        ttf = fmt in ("ttf", "woff2")
        fb = FontBuilder(UPM, isTTF=ttf)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        metrics = {}
        if ttf:
            glyf = {}
            for gn in order:
                g, adv = outlines[gn]
                pen = TTGlyphPen(None)
                draw_into(pen, rings(g, True))
                glyf[gn] = pen.glyph()
                metrics[gn] = (round(adv), 0)
            fb.setupGlyf(glyf)
        else:
            cs = {}
            for gn in order:
                g, adv = outlines[gn]
                pen = T2CharStringPen(round(adv), None)
                draw_into(pen, rings(g, False))
                cs[gn] = pen.getCharString()
                metrics[gn] = (round(adv), 0)
            ps = psname(W)
            fb.setupCFF(ps, {"FullName": full_name(W), "Weight": W.name, "Copyright": COPYRIGHT,
                             "version": VERSION}, cs, {})
        # lsb from real bounds
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=TYPO_ASC, descent=TYPO_DESC, lineGap=0)
        fb.setupNameTable(name_strings(W), mac=False)
        fb.setupOS2(**os2_args(W))
        fb.setupPost(underlinePosition=-120, underlineThickness=round(W.t / 1.16))
        if ttf:
            fb.setupDummyDSIG() if False else None
        font = fb.font
        # recompute lsb + bounds
        font["head"].fontRevision = float(VERSION)
        font["head"].macStyle = 0x01 if W.name == "Bold" else 0
        if ttf:
            glyf = font["glyf"]
            for gn in order:
                gl = glyf[gn]
                gl.recalcBounds(glyf)
                adv = font["hmtx"][gn][0]
                font["hmtx"][gn] = (adv, getattr(gl, "xMin", 0) if gl.numberOfContours else 0)
        else:
            gs = font.getGlyphSet()
            from fontTools.pens.boundsPen import BoundsPen
            for gn in order:
                bp = BoundsPen(gs)
                gs[gn].draw(bp)
                adv = font["hmtx"][gn][0]
                font["hmtx"][gn] = (adv, round(bp.bounds[0]) if bp.bounds else 0)
        addOpenTypeFeaturesFromString(font, fea)
        os2 = font["OS/2"]
        os2.recalcUnicodeRanges(font)
        os2.recalcCodePageRanges(font)
        # win metrics cover every glyph so Windows never clips Vietnamese stacks
        ymax, ymin = 0, 0
        for gn in order:
            g, _ = outlines[gn]
            if not g.is_empty:
                ymax = max(ymax, g.bounds[3])
                ymin = min(ymin, g.bounds[1])
        os2.usWinAscent = int(round(ymax)) + 10
        os2.usWinDescent = int(round(-ymin)) + 10
        if HOOK_POST:
            HOOK_POST(W, font, order, outlines)
        stem = psname(W)
        if fmt == "ttf":
            path = os.path.join(outdir, "ttf", stem + ".ttf")
        elif fmt == "otf":
            path = os.path.join(outdir, "otf", stem + ".otf")
        else:
            font.flavor = "woff2"
            path = os.path.join(outdir, "webfonts", stem + ".woff2")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        font.save(path)
        results[fmt] = path
    return results, len(order), fea


def psname(W):
    return PS_PREFIX + "-" + W.name


def full_name(W):
    return f"{FAMILY} {W.name}" if W.name != "Regular" else f"{FAMILY} Regular"


def name_strings(W):
    ribbi = W.name in ("Regular", "Bold")
    d = {
        "copyright": COPYRIGHT,
        "familyName": FAMILY if ribbi else f"{FAMILY} {W.name}",
        "styleName": W.name if ribbi else "Regular",
        "uniqueFontIdentifier": f"{VERSION};{VENDOR};{psname(W)}",
        "fullName": full_name(W),
        "version": f"Version {VERSION}",
        "psName": psname(W),
        "manufacturer": "DiscoveryOpt",
        "designer": "DiscoveryOpt with Claude",
        "description": "Kovra Ridge: a rugged outdoor sans for Latin, European and Vietnamese text.",
        "vendorURL": "https://github.com/discoveryoptics/kovra-ridge",
        "licenseDescription": LICENSE,
        "licenseInfoURL": LICENSE_URL,
    }
    if not ribbi:
        d["typographicFamily"] = FAMILY
        d["typographicSubfamily"] = W.name
    return d


def os2_args(W):
    fs = 0x80  # USE_TYPO_METRICS
    fs |= 0x20 if W.name == "Bold" else 0x40
    return dict(
        usWeightClass=W.wght, usWidthClass=5, fsType=0, achVendID=VENDOR, fsSelection=fs,
        sTypoAscender=TYPO_ASC, sTypoDescender=TYPO_DESC, sTypoLineGap=0,
        usWinAscent=1100, usWinDescent=300, sxHeight=X, sCapHeight=H,
        usDefaultChar=0, usBreakChar=32, usMaxContext=2, version=4,
        panose=None if False else _panose(W),
    )


def _panose(W):
    from fontTools.ttLib.tables.O_S_2f_2 import Panose
    p = Panose()
    p.bFamilyType = 2
    p.bSerifStyle = 11
    p.bWeight = {300: 4, 400: 5, 500: 6, 700: 8}[W.wght]
    p.bProportion = 3
    p.bContrast = 2
    p.bStrokeVariation = 2
    p.bArmStyle = 3
    p.bLetterForm = 2
    p.bMidline = 2
    p.bXHeight = 4
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", nargs="*", default=[w.name for w in WEIGHTS])
    ap.add_argument("--formats", nargs="*", default=["ttf", "otf", "woff2"])
    ap.add_argument("--out", default=os.path.join(ROOT, "fonts"))
    a = ap.parse_args()
    for W in WEIGHTS:
        if W.name not in a.weights:
            continue
        res, n, fea = build_weight(W, a.out, a.formats)
        print(f"{psname(W)}: {n} glyphs -> " + ", ".join(os.path.relpath(p, ROOT) for p in res.values()))
    with open(os.path.join(ROOT, "sources", "features.generated.fea"), "w") as f:
        f.write(fea)
    write_specimen()


def write_specimen():
    """Render index.html (the specimen / GitHub Pages site) from its template."""
    import json
    chars = "".join(chr(c) for c in repertoire()
                    if c > 0x20 and unicodedata.category(chr(c)) not in ("Zs", "Cf", "Mn"))
    with open(os.path.join(ROOT, "scripts", "specimen_template.html"), encoding="utf-8") as f:
        html = f.read()
    html = (html.replace("__CHARS__", json.dumps(chars, ensure_ascii=False))
                .replace("__COUNT__", str(len(chars))).replace("__VERSION__", VERSION))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    main()
