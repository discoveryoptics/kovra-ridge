#!/usr/bin/env python3
"""zoom.py OUT.png "line1" "line2" ... — render lines in every built weight, large."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out, lines = sys.argv[1], sys.argv[2:]
weights = [w for w in ["Light", "Regular", "Medium", "Bold"] if os.path.exists(f"{ROOT}/fonts/ttf/KovraRidge-{w}.ttf")]
size = int(os.environ.get("SIZE", 120))
img = Image.new("RGB", (2400, 60 + len(weights) * len(lines) * int(size * 1.45)), (11, 13, 16))
d = ImageDraw.Draw(img)
y = 30
for w in weights:
    f = ImageFont.truetype(f"{ROOT}/fonts/ttf/KovraRidge-{w}.ttf", size)
    for ln in lines:
        d.text((40, y), ln, fill=(244, 242, 238), font=f)
        y += int(size * 1.45)
img.save(out)
