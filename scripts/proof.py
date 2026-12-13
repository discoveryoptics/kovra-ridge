#!/usr/bin/env python3
"""Render PNG proof sheets of the built TTFs into proofs/."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG, FG, ACC = (11, 13, 16), (244, 242, 238), (198, 166, 100)

LINES = [
    (110, "ABCDEFGHIJKLM"),
    (110, "NOPQRSTUVWXYZ"),
    (110, "abcdefghijklm"),
    (110, "nopqrstuvwxyz"),
    (110, "0123456789 &@#%"),
    (72, "!?¡¿.,:;'\"‘’“”‚„‹›«»-–—_()[]{}/\\|*"),
    (72, "$€£¥₫₱฿¢¤ ©®™°§¶†‡•…+−±×÷=≠≈<>≤≥"),
    (72, "→←↑↓↗ ✓✕ ★★★★☆ № ½¼¾ ¹²³ ªº µ ∞ ‰"),
    (72, "ÀÁÂÃÄÅĀĂĄÇĆČĎĐÉÊËĚĘĞÍÎÏİŁŃŇÑÓÔÕÖŐØŒ"),
    (72, "àáâãäåāăąçćčďđéêëěęğíîïıłńňñóôõöőøœ"),
    (72, "ŘŚŠŞȘŢȚŤÚÛÜŮŰŲÝŸŹŻŽÞßẞæÆðĦħĸŋ"),
    (72, "ẤẦẨẪẬẮẰẲẴẶỆỄỒỚỜỞỠỢỨỪỬỮỰƠƯ"),
    (72, "ấầẩẫậắằẳẵặệễồớờởỡợứừửữựơưỹỵ"),
    (56, "Kovra Ridge — Redefine Precision. 5–30×56 · 0.1 MRAD"),
    (56, "Zażółć gęślą jaźń · Größe Straße · Țară și știință"),
    (56, "Tiếng Việt: Ống nhòm quang học chất lượng cao"),
    (56, "€1.299,00 EUR  $249.99  ★★★★★ (128)  −20% → Shop"),
]


def render(path, out, title):
    W = 2400
    pad = 60
    y = pad
    heights = [int(s * 1.35) for s, _ in LINES]
    Hh = sum(heights) + pad * 2 + 70
    img = Image.new("RGB", (W, Hh), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, 20), title, fill=ACC, font=ImageFont.truetype(path, 36))
    y = 80
    for (size, txt), h in zip(LINES, heights):
        f = ImageFont.truetype(path, size)
        d.text((pad, y), txt, fill=FG, font=f)
        y += h
    img.save(out)


def main():
    weights = sys.argv[1:] or ["Light", "Regular", "Medium", "Bold"]
    os.makedirs(os.path.join(ROOT, "proofs"), exist_ok=True)
    for w in weights:
        p = os.path.join(ROOT, "fonts", "ttf", f"KovraRidge-{w}.ttf")
        if not os.path.exists(p):
            continue
        out = os.path.join(ROOT, "proofs", f"proof-{w}.png")
        render(p, out, f"Kovra Ridge {w}")
        print(out)


if __name__ == "__main__":
    main()
