<img src="docs/images/banner.svg" alt="Kovra Ridge: rugged outdoor sans for Latin, European languages and Vietnamese" width="100%">

# Kovra Ridge

A rugged outdoor sans-serif for DiscoveryOpt. It has machined, squared curves, a scope-reticle O, straight-cut corners (h n u d q g p a b e D P R 5 6 9), a slashed zero, chisel-cut terminals, a flat-topped A and square dots. Every ascender carries a slanted **ridge cut**. It is designed to replace Kovra in the DiscoveryOpt VI.

户外、硬朗、野性风格的无衬线字体，覆盖英文、欧洲语言与越南语等东南亚罗马化文字，用于取代 VI 中现有的 Kovra 字体。

## Weights

<img src="docs/images/weights.svg" alt="Light, Regular, Medium and Bold set in Kovra Ridge" width="100%">

| Style   | `font-weight` | Files |
|---------|---------------|-------|
| Light   | 300 | `KovraRidge-Light.{otf,ttf,woff2}` |
| Regular | 400 | `KovraRidge-Regular.{otf,ttf,woff2}` |
| Medium  | 500 | `KovraRidge-Medium.{otf,ttf,woff2}` |
| Bold    | 700 | `KovraRidge-Bold.{otf,ttf,woff2}` |

These match the Kovra weights in VI v0.7.8. Figures are tabular by default, so prices and spec readouts line up in columns.

## Signature details

<img src="docs/images/details.svg" alt="Scope o and O, slashed zero, straight-cut corners and ridge-cut ascenders" width="100%">

- **Ridge cut:** ascender tops (b d h k l t…) are cut on a slant.
- **Straight signature corners:** some characters have one curved corner cut by a short straight line, half the full diagonal, and their accented forms follow:
  - h and n on the right side;
  - u, d and q on the lower left;
  - g on the middle left (its bowl's lower-left corner);
  - p, a, D, P, R, e and 9 on the upper right;
  - b, 5 and 6 on the middle right (the bowl's upper-right corner).

  Every other character keeps normal curves. Tops and bottoms stay exactly on the x-height, cap height and baseline, and `scripts/check_alignment.py` checks this.
- **Slashed zero:** 0 carries a slash from top right to bottom left, so it never reads as O or o.
- **Scope o/O:** two concentric true circles, so the counter is perfectly round as well. The plain English o and O carry a hairline crosshair reticle. Every other-language o (ó ö ô õ ơ ø º …) is the plain ring with no reticle.

## Kovra Ridge Worn

<img src="docs/images/worn.svg" alt="SEE BEYOND set in Kovra Ridge Worn Bold with battle-worn scratches" width="100%">

Kovra Ridge Worn is Medium and Bold with battle-worn scratches cut into the letters. It is for headlines and posters at 48 px and up.

Each glyph gets its own damage from a fixed seed:

- at most **3 scratches** per character, and only 1 on small glyphs;
- the scratches run **mostly vertical**, each glyph leaning its blow a little left or right;
- the first is a long gouge and the others are short nicks, each turning slightly to follow its stroke;
- a very few speckles (0–3 tiny pits) and 0–2 small chipped edges.

Scratches are clipped to an inset of the outline, so no stroke is ever cut through and the silhouette stays legible. Files are in `fonts/worn/` (OTF, TTF and WOFF2), with family name `Kovra Ridge Worn`.

## Coverage

<img src="docs/images/languages.svg" alt="Sample lines in English, Polish, German, French, Romanian, Spanish, Swedish, Danish and Vietnamese, plus shop prices" width="100%">

- **Latin:** Basic Latin, Latin-1, Latin Extended-A, plus Ș ș Ț ț, ẞ, Ơ ơ Ư ư and every Vietnamese letter (U+1EA0–1EF9).
- **Languages checked:** English, Polish, German, French, Dutch, Romanian, Italian, Spanish, Swedish, Danish, Vietnamese, Indonesian, Malay and Filipino.
- **Store symbols:** `$ € £ ¥ ₫ ₱ ฿ ¢ % # & @ − × ÷ ± ° · • … – — ‘ ’ “ ” „ ‹ › « » © ® ™ § ¶ † № ★ ☆ ✓ ✕ → ← ↑ ↓ ↗ ½ ¼ ¾ ¹ ² ³ µ`, plus no-break, narrow no-break, thin and figure spaces.
- **Features:** class kerning (`kern`), and `locl` for Romanian/Moldavian that maps ş ţ to ș ț.

## Character set

Every encoded character in Kovra Ridge Regular, from basic Latin to Vietnamese stacked tones and shop symbols.

<img src="docs/images/charset.svg" alt="Full Kovra Ridge character set: uppercase, lowercase, figures, accented Latin, Vietnamese, punctuation, currency and symbols" width="100%">

## Web use

```css
@font-face{font-family:"Kovra Ridge";src:url("KovraRidge-Regular.woff2") format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Kovra Ridge";src:url("KovraRidge-Bold.woff2") format("woff2");font-weight:700;font-display:swap}
--do-font-sans:"Kovra Ridge","Inter","Source Han Sans SC","PingFang SC","Roboto",system-ui,sans-serif;
```

Kovra Ridge covers Vietnamese, so Vietnamese pages no longer need the Inter fallback.

## Building

Every glyph is generated from code. The drawings in `sources/kovra_ridge/` are centre-line skeletons: straight lines and superellipse arcs. They are stroked with flat caps and mitre joins, and contrast comes from stroking in a vertically stretched space. Accented letters are composed automatically from Unicode decompositions.

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py            # fonts/{ttf,otf,webfonts} + index.html specimen
.venv/bin/python scripts/build_worn.py        # fonts/worn (scratched Medium/Bold)
.venv/bin/python scripts/check_coverage.py   # language / symbol coverage gate
.venv/bin/python scripts/check_alignment.py  # tops/bottoms on x-height, cap height, baseline
.venv/bin/python scripts/proof.py            # proofs/proof-<Weight>.png
.venv/bin/python scripts/zoom.py out.png "text"   # large close-up in every weight
.venv/bin/python scripts/readme_images.py    # docs/images/*.svg for this README (outlined vector text)
```

| Path | Contents |
|------|----------|
| `sources/kovra_ridge/metrics.py` | vertical metrics, weight masters (stem widths), spacing |
| `sources/kovra_ridge/geometry.py` | stroke engine, superellipse arcs |
| `sources/kovra_ridge/glyphs.py` | base glyph drawings |
| `sources/kovra_ridge/marks.py` | accents and composition, including Vietnamese stacking |
| `sources/kovra_ridge/features.py` | kerning groups and pairs, `locl` |
| `scripts/build_worn.py` | battle-worn scratch generator |

## License

Kovra Ridge is licensed under the SIL Open Font License 1.1. See [OFL.txt](OFL.txt).
