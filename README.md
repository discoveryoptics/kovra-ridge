# Kovra Ridge

A rugged outdoor sans-serif for DiscoveryOpt. It has squared curves, chisel-cut terminals, a flat-topped A and square dots. Every ascender carries a slanted **ridge cut**. It is designed to replace Kovra in the DiscoveryOpt VI.

户外、硬朗、野性风格的无衬线字体，覆盖英文、欧洲语言与越南语等东南亚罗马化文字，用于取代 VI 中现有的 Kovra 字体。

![Kovra Ridge Regular proof](proofs/proof-Regular.png)

## Weights

| Style   | `font-weight` | Files |
|---------|---------------|-------|
| Light   | 300 | `KovraRidge-Light.{otf,ttf,woff2}` |
| Regular | 400 | `KovraRidge-Regular.{otf,ttf,woff2}` |
| Medium  | 500 | `KovraRidge-Medium.{otf,ttf,woff2}` |
| Bold    | 700 | `KovraRidge-Bold.{otf,ttf,woff2}` |

These match the Kovra weights in VI v0.7.8. Figures are tabular by default, so prices and spec readouts line up in columns.

## Coverage

- **Latin:** Basic Latin, Latin-1, Latin Extended-A, plus Ș ș Ț ț, ẞ, Ơ ơ Ư ư and every Vietnamese letter (U+1EA0–1EF9).
- **Languages checked:** English, Polish, German, French, Dutch, Romanian, Italian, Spanish, Swedish, Danish, Vietnamese, Indonesian, Malay and Filipino.
- **Store symbols:** `$ € £ ¥ ₫ ₱ ฿ ¢ % # & @ − × ÷ ± ° · • … – — ‘ ’ “ ” „ ‹ › « » © ® ™ § ¶ † № ★ ☆ ✓ ✕ → ← ↑ ↓ ↗ ½ ¼ ¾ ¹ ² ³ µ`, plus no-break, narrow no-break, thin and figure spaces.
- **Features:** class kerning (`kern`), and `locl` for Romanian/Moldavian that maps ş ţ to ș ț.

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
.venv/bin/python scripts/check_coverage.py   # language / symbol coverage gate
.venv/bin/python scripts/proof.py            # proofs/proof-<Weight>.png
.venv/bin/python scripts/zoom.py out.png "text"   # large close-up in every weight
```

| Path | Contents |
|------|----------|
| `sources/kovra_ridge/metrics.py` | vertical metrics, weight masters (stem widths), spacing |
| `sources/kovra_ridge/geometry.py` | stroke engine, superellipse arcs |
| `sources/kovra_ridge/glyphs.py` | base glyph drawings |
| `sources/kovra_ridge/marks.py` | accents and composition, including Vietnamese stacking |
| `sources/kovra_ridge/features.py` | kerning groups and pairs, `locl` |

## License

Kovra Ridge is licensed under the SIL Open Font License 1.1. See [OFL.txt](OFL.txt).
