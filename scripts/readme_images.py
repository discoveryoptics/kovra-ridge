#!/usr/bin/env python3
"""Render the README / GitHub page images in Kovra Ridge into docs/images/ as SVG.

GitHub strips custom fonts from README markup and SVG images cannot load web
fonts, so every line of text is shaped with HarfBuzz (kerning, marks) and
written as outlined vector paths. Each distinct glyph is defined once in <defs>
and placed with <use>, which keeps the files small. The result is sharp at any
zoom and needs no font on the viewer's side.
"""
import os

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "images")
FONTS = os.path.join(ROOT, "fonts")

BG, PANEL, LINE = "#0B0D10", "#171B21", "#2A3038"
INK, BODY, MUTE, SAND = "#F4F2EE", "#D7DBE0", "#8A929C", "#C6A664"
W = 1200   # README column width in CSS px
PAD = 55


class Face:
    """One font file: HarfBuzz shaping plus glyph outlines as SVG path data."""
    _cache = {}

    def __new__(cls, weight, worn=False):
        key = (weight, worn)
        if key not in cls._cache:
            self = super().__new__(cls)
            path = (os.path.join(FONTS, "worn", "ttf", f"KovraRidgeWorn-{weight}.ttf") if worn
                    else os.path.join(FONTS, "ttf", f"KovraRidge-{weight}.ttf"))
            self.id = ("w" if worn else "k") + weight[:2]
            with open(path, "rb") as fh:
                self.hbfont = hb.Font(hb.Face(fh.read()))
            self.tt = TTFont(path)
            self.order = self.tt.getGlyphOrder()
            self.gs = self.tt.getGlyphSet()
            self.upm = self.tt["head"].unitsPerEm
            self.asc, self.dsc = self.tt["hhea"].ascent, -self.tt["hhea"].descent
            cls._cache[key] = self
        return cls._cache[key]

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {"kern": True})
        out, x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((info.codepoint, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        return out, x

    def path(self, gid):
        pen = SVGPathPen(self.gs, ntos=lambda v: ("%d" % v) if v == int(v) else ("%.1f" % v))
        self.gs[self.order[gid]].draw(pen)
        return pen.getCommands()


class Canvas:
    def __init__(self, h):
        self.h = h
        self.body = []
        self.defs = {}

    def rect(self, x0, y0, x1, y1, fill):
        self.body.append(f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" fill="{fill}"/>')

    def text(self, xy, s, face, size, fill, anchor="la"):
        """PIL-like anchors: 'la' = left / ascender top, 'mm' = centre / middle."""
        glyphs, adv = face.shape(s)
        k = size / face.upm
        x, y = xy
        if anchor == "mm":
            x -= adv * k / 2
            base = y - (face.asc + face.dsc) * k / 2 + face.asc * k
        else:
            base = y + face.asc * k
        uses = []
        for g, gx, gy in glyphs:
            ref = f"{face.id}-{g}"
            if ref not in self.defs:
                d = face.path(g)
                self.defs[ref] = f'<path id="{ref}" d="{d}"/>' if d else None
            if self.defs[ref]:
                uses.append(f'<use href="#{ref}" x="{gx}" y="{-gy}"/>')
        if uses:
            self.body.append(f'<g fill="{fill}" transform="translate({x:.1f} {base:.1f}) scale({k:.5f} {-k:.5f})">'
                             + "".join(uses) + "</g>")

    def save(self, name, title):
        defs = "".join(v for v in self.defs.values() if v)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
               f'role="img" aria-label="{title}"><title>{title}</title><defs>{defs}</defs>'
               f'<rect width="{W}" height="{self.h}" fill="{BG}"/>' + "".join(self.body) + "</svg>\n")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(svg)


def F(weight, worn=False):
    return Face(weight, worn)


def label(c, xy, text, size=17, fill=MUTE, weight="Medium"):
    c.text(xy, text, F(weight), size, fill)


def banner():
    c = Canvas(500)
    horizon = 310
    c.rect(0, horizon - 1, W, horizon + 1, SAND)
    c.text((PAD, 75), "Kovra Ridge", F("Bold"), 150, INK)
    c.text((PAD, horizon + 30), "Rugged outdoor sans · Latin · Europe · Vietnamese", F("Regular"), 32, BODY)
    label(c, (PAD, horizon + 90), "4 WEIGHTS  ·  WORN EDITION  ·  SIL OPEN FONT LICENSE 1.1", 20, SAND)
    c.save("banner.svg", "Kovra Ridge: rugged outdoor sans for Latin, European languages and Vietnamese")


def weights():
    rows = [("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)]
    c = Canvas(PAD + len(rows) * 125 + 20)
    y = PAD - 20
    for name, wght in rows:
        label(c, (PAD, y + 47), f"{name} {wght}", 18)
        c.text((PAD + 200, y + 7), "Ridge 5–30×56 Ấn", F(name), 84, INK)
        y += 125
        c.rect(PAD, y - 10, W - PAD, y - 9, LINE)
    c.save("weights.svg", "Light, Regular, Medium and Bold set in Kovra Ridge")


def details():
    c = Canvas(625)
    cols = [
        ("Scope o / O", "Oo", "true circles, hairline reticle"),
        ("Slashed zero", "0O", "0 never reads as O"),
        ("Straight cuts", "hnudqgp", "one cut corner per letter"),
        ("Ridge cut", "bdhkl", "slanted ascender tops"),
    ]
    x0, y0, cw, ch = PAD, PAD - 15, (W - 2 * PAD) // 2, 270
    for i, (title, sample, note) in enumerate(cols):
        x = x0 + (i % 2) * cw
        y = y0 + (i // 2) * ch
        c.rect(x + 5, y, x + cw - 10, y + ch - 20, PANEL)
        label(c, (x + 30, y + 20), title.upper(), 17, SAND)
        c.text((x + 30, y + 55), sample, F("Bold"), 90 if len(sample) > 5 else (100 if len(sample) > 4 else 125), INK)
        label(c, (x + 30, y + ch - 60), note, 20, BODY, "Regular")
    c.save("details.svg", "Scope o and O, slashed zero, straight-cut corners and ridge-cut ascenders")


def languages():
    lines = [
        ("EN", "Precision you can verify."),
        ("PL", "Zażółć gęślą jaźń · Lornetka"),
        ("DE", "Größe wählen: Fernglas für die Straße"),
        ("FR", "Voir au-delà : l’optique conçue pour l’œil"),
        ("RO", "Vedere de noapte în pădure și munți"),
        ("ES", "¿Ves más allá? Óptica para la montaña"),
        ("SV / DA", "Kikare för älg · Kikkert til Ærø"),
        ("VI", "Ống nhòm quang học chất lượng cao"),
        ("SHOP", "€1.299,00  ₫7.490.000  ★★★★★  −20% →"),
    ]
    c = Canvas(PAD + len(lines) * 66 + 20)
    y = PAD - 15
    for code, text in lines:
        label(c, (PAD, y + 17), code, 17, SAND)
        c.text((PAD + 130, y), text, F("Regular"), 44, INK)
        y += 66
    c.save("languages.svg", "Sample lines in English, Polish, German, French, Romanian, Spanish, "
                            "Swedish, Danish and Vietnamese, plus shop prices")


def worn():
    c = Canvas(410)
    label(c, (PAD, 35), "KOVRA RIDGE WORN · BOLD", 18, SAND)
    c.text((PAD, 75), "SEE BEYOND", F("Bold", True), 145, INK)
    c.text((PAD, 260), "Battle-worn scratches, at most 3 per character", F("Medium", True), 42, BODY)
    c.save("worn.svg", "SEE BEYOND set in Kovra Ridge Worn Bold with battle-worn scratches")


def charset():
    """Every encoded, visible character of the font, grouped and drawn in a grid."""
    import unicodedata
    cmap = F("Regular").tt.getBestCmap()
    chars = [chr(u) for u in sorted(cmap)
             if unicodedata.category(chr(u))[0] not in "CZ" and unicodedata.category(chr(u)) != "Mn"]
    misc = set("ªºµμ") | {ch for ch in chars if unicodedata.category(ch) == "Lm"}
    viet = set(chr(u) for u in range(0x1EA0, 0x1EFA)) | set("ƠơƯư")
    groups = [
        ("Uppercase", [ch for ch in chars if "A" <= ch <= "Z"]),
        ("Lowercase", [ch for ch in chars if "a" <= ch <= "z"]),
        ("Figures", [ch for ch in chars if "0" <= ch <= "9"]),
        ("Accented Latin · Europe", [ch for ch in chars if ord(ch) > 0x7F and ch.isalpha() and ch not in viet | misc]),
        ("Vietnamese", [ch for ch in chars if ch in viet]),
        ("Punctuation · currency · symbols", [ch for ch in chars if not ch.isalnum() or ch in misc]),
    ]
    cell, head = 66, 55
    cols = (W - 2 * PAD) // cell
    h = PAD + sum(head + -(-len(g) // cols) * cell + 25 for _, g in groups)
    c = Canvas(h + 20)
    y = PAD - 20
    for title, g in groups:
        label(c, (PAD, y + 20), f"{title.upper()}  ·  {len(g)}", 17, SAND)
        y += head
        for i, ch in enumerate(g):
            x = PAD + (i % cols) * cell
            yy = y + (i // cols) * cell
            c.rect(x + 2, yy + 2, x + cell - 2, yy + cell - 2, PANEL)
            c.text((x + cell / 2, yy + cell * 0.56), ch, F("Regular"), 42, INK, anchor="mm")
        y += -(-len(g) // cols) * cell + 25
    c.save("charset.svg", "Full Kovra Ridge character set: uppercase, lowercase, figures, accented Latin, "
                          "Vietnamese, punctuation, currency and symbols")


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith(".png"):
            os.remove(os.path.join(OUT, old))
    for fn in (banner, weights, details, languages, worn, charset):
        fn()
    for n in sorted(os.listdir(OUT)):
        print(f"{n}  {os.path.getsize(os.path.join(OUT, n)) // 1024} KB")


if __name__ == "__main__":
    main()
