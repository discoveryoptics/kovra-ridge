#!/usr/bin/env python3
"""Gate: every letter's top and bottom sit on the reference lines (no wobble)."""
import glob, os, sys
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, H, ASC, DESC, TOL = 520, 700, 750, -200, 3
X_LC = "acemnorsuvwxzıæœŋĸ"          # top on x-height
ASC_LC = "bdhkl"                      # top on ascender
BASE_LC = "abcdefhiklmnorstuvwxzæœßıĸ"   # bottom on baseline (letters without descender)
DESC_LC = "gjpqyŋþ"
CAPS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒÞĐ"
ok = True
for path in sorted(glob.glob(os.path.join(ROOT, "fonts", "ttf", "*.ttf"))):
    f = TTFont(path); cm = f.getBestCmap(); gl = f["glyf"]
    bad = []
    def chk(ch, lo=None, hi=None):
        g = gl[cm[ord(ch)]]; g.recalcBounds(gl)
        if hi is not None and abs(g.yMax - hi) > TOL: bad.append(f"{ch} top {g.yMax}≠{hi}")
        if lo is not None and abs(g.yMin - lo) > TOL: bad.append(f"{ch} bottom {g.yMin}≠{lo}")
    for c in X_LC: chk(c, hi=X)
    for c in ASC_LC: chk(c, hi=ASC)
    for c in BASE_LC: chk(c, lo=0)
    for c in DESC_LC: chk(c, lo=DESC)
    for c in CAPS: chk(c, lo=None if c in "JQ" else 0, hi=H)
    print(("OK   " if not bad else "FAIL ") + os.path.basename(path), "; ".join(bad))
    ok &= not bad
sys.exit(0 if ok else 1)
