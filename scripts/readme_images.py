#!/usr/bin/env python3
"""Render the README / GitHub page images in Kovra Ridge into docs/images/.

GitHub strips custom fonts from README markup, so the repository page shows the
typeface through these images. Rendered at 2x for sharp display.
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "images")
FONTS = os.path.join(ROOT, "fonts")

BG, PANEL, LINE = (11, 13, 16), (23, 27, 33), (42, 48, 56)
INK, BODY, MUTE, SAND = (244, 242, 238), (215, 219, 224), (138, 146, 156), (198, 166, 100)
W = 2400   # 2x of a 1200 px README column
PAD = 110


def font(weight, size, worn=False):
    if worn:
        return ImageFont.truetype(os.path.join(FONTS, "worn", "ttf", f"KovraRidgeWorn-{weight}.ttf"), size)
    return ImageFont.truetype(os.path.join(FONTS, "ttf", f"KovraRidge-{weight}.ttf"), size)


def canvas(h):
    img = Image.new("RGB", (W, h), BG)
    return img, ImageDraw.Draw(img)


def label(d, xy, text, size=34, fill=MUTE, weight="Medium"):
    d.text(xy, text, font=font(weight, size), fill=fill)


def banner():
    img, d = canvas(1000)
    horizon = int(1000 * 0.62)
    d.rectangle([0, horizon - 2, W, horizon + 2], fill=SAND)
    d.text((PAD, 150), "Kovra Ridge", font=font("Bold", 300), fill=INK)
    d.text((PAD, horizon + 60), "Rugged outdoor sans · Latin · Europe · Vietnamese",
           font=font("Regular", 64), fill=BODY)
    label(d, (PAD, horizon + 180), "4 WEIGHTS  ·  WORN EDITION  ·  SIL OPEN FONT LICENSE 1.1", 40, SAND)
    img.save(os.path.join(OUT, "banner.png"))


def weights():
    rows = [("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)]
    img, d = canvas(PAD + len(rows) * 250 + 40)
    y = PAD - 40
    for name, wght in rows:
        label(d, (PAD, y + 95), f"{name} {wght}", 36)
        d.text((PAD + 400, y + 15), "Ridge 5–30×56 Ấn", font=font(name, 168), fill=INK)
        y += 250
        d.line([(PAD, y - 18), (W - PAD, y - 18)], fill=LINE, width=2)
    img.save(os.path.join(OUT, "weights.png"))


def details():
    img, d = canvas(1250)
    cols = [
        ("Scope o / O", "Oo", "true circles, hairline reticle"),
        ("Slashed zero", "0O", "0 never reads as O"),
        ("Straight cuts", "hnudgp", "one cut corner per letter"),
        ("Ridge cut", "bdhkl", "slanted ascender tops"),
    ]
    x0, y0, cw, ch = PAD, PAD - 30, (W - 2 * PAD) // 2, 540
    for i, (title, sample, note) in enumerate(cols):
        x = x0 + (i % 2) * cw
        y = y0 + (i // 2) * ch
        d.rectangle([x + 10, y, x + cw - 20, y + ch - 40], fill=PANEL)
        label(d, (x + 60, y + 40), title.upper(), 34, SAND)
        d.text((x + 60, y + 110), sample, font=font("Bold", 200 if len(sample) > 4 else 250), fill=INK)
        label(d, (x + 60, y + ch - 120), note, 40, BODY, "Regular")
    img.save(os.path.join(OUT, "details.png"))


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
    img, d = canvas(PAD + len(lines) * 132 + 40)
    y = PAD - 30
    for code, text in lines:
        label(d, (PAD, y + 34), code, 34, SAND)
        d.text((PAD + 260, y), text, font=font("Regular", 88), fill=INK)
        y += 132
    img.save(os.path.join(OUT, "languages.png"))


def worn():
    img, d = canvas(820)
    label(d, (PAD, 70), "KOVRA RIDGE WORN · BOLD", 36, SAND)
    d.text((PAD, 150), "SEE BEYOND", font=font("Bold", 290, worn=True), fill=INK)
    d.text((PAD, 520), "Battle-worn scratches, at most 3 per character",
           font=font("Medium", 84, worn=True), fill=BODY)
    img.save(os.path.join(OUT, "worn.png"))


def charset():
    """Every encoded, visible character of the font, grouped and drawn in a grid."""
    import unicodedata
    from fontTools.ttLib import TTFont
    cmap = TTFont(os.path.join(FONTS, "ttf", "KovraRidge-Regular.ttf")).getBestCmap()
    chars = [chr(c) for c in sorted(cmap)
             if unicodedata.category(chr(c))[0] not in "CZ" and unicodedata.category(chr(c)) != "Mn"]
    misc = set("ªºµμ") | {c for c in chars if unicodedata.category(c) == "Lm"}
    viet = set(chr(c) for c in range(0x1EA0, 0x1EFA)) | set("ƠơƯư")
    groups = [
        ("Uppercase", [c for c in chars if "A" <= c <= "Z"]),
        ("Lowercase", [c for c in chars if "a" <= c <= "z"]),
        ("Figures", [c for c in chars if "0" <= c <= "9"]),
        ("Accented Latin · Europe", [c for c in chars if ord(c) > 0x7F and c.isalpha() and c not in viet | misc]),
        ("Vietnamese", [c for c in chars if c in viet]),
        ("Punctuation · currency · symbols",
         [c for c in chars if not c.isalnum() or c in misc]),
    ]
    cell, cols = 132, (W - 2 * PAD) // 132
    head = 110
    h = PAD
    for _, g in groups:
        h += head + -(-len(g) // cols) * cell + 50
    img, d = canvas(h + 40)
    f = font("Regular", 84)
    y = PAD - 40
    total = sum(len(g) for _, g in groups)
    for title, g in groups:
        label(d, (PAD, y + 40), f"{title.upper()}  ·  {len(g)}", 34, SAND)
        y += head
        for i, c in enumerate(g):
            x = PAD + (i % cols) * cell
            yy = y + (i // cols) * cell
            d.rectangle([x + 4, yy + 4, x + cell - 4, yy + cell - 4], fill=PANEL)
            d.text((x + cell / 2, yy + cell * 0.56), c, font=f, fill=INK, anchor="mm")
        y += -(-len(g) // cols) * cell + 50
    img.save(os.path.join(OUT, "charset.png"))
    return total


def main():
    os.makedirs(OUT, exist_ok=True)
    for fn in (banner, weights, details, languages, worn, charset):
        fn()
    print("\n".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()
