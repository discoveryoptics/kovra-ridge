#!/usr/bin/env python3
"""Verify every built font covers the target languages and Shopify symbols."""
import glob, os, sys
from fontTools.ttLib import TTFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LANGS = {
    # discoveryopt.eu storefront languages
    "en English": "", "pl Polski": "ĄąĆćĘęŁłŃńÓóŚśŹźŻż", "de Deutsch": "ÄäÖöÜüßẞ",
    "fr Français": "ÀàÂâÆæÇçÉéÈèÊêËëÎîÏïÔôŒœÙùÛûÜüŸÿ«»", "nl Nederlands": "ÉéËëÏïÓóÖöÜüĲĳ",
    "ro Română": "ĂăÂâÎîȘșȚțŞşŢţ„”", "it Italiano": "ÀàÈèÉéÌìÒòÙù", "es Español": "ÁáÉéÍíÑñÓóÚúÜü¿¡",
    "sv Svenska": "ÅåÄäÖöÉé", "da Dansk": "ÆæØøÅå",
    # Southeast Asian romanised scripts
    "vi Tiếng Việt": "ĂăÂâĐđÊêÔôƠơƯư" + "".join(chr(c) for c in range(0x1EA0, 0x1EFA)) + "₫",
    "id Bahasa Indonesia": "", "ms Bahasa Melayu": "", "tl Filipino": "Ññ₱",
}
SHOPIFY = "$€£¥₫₱฿¢%#&@*+−×÷=±<>°·•…–—‘’“”‚„‹›«»©®™§¶†№★☆✓✕→←↑↓↗½¼¾¹²³ªºµ  ­"
BASIC = "".join(chr(c) for c in range(0x20, 0x7F))

ok = True
for path in sorted(glob.glob(os.path.join(ROOT, "fonts", "**", "*.*"), recursive=True)):
    cmap = TTFont(path).getBestCmap()
    probs = []
    for name, extra in list(LANGS.items()) + [("Shopify symbols", SHOPIFY), ("ASCII", BASIC)]:
        miss = [c for c in extra + (BASIC if name in LANGS else "") if ord(c) not in cmap]
        if miss:
            probs.append(f"{name}: {''.join(sorted(set(miss)))}")
    print(("OK   " if not probs else "FAIL ") + os.path.relpath(path, ROOT) + f"  ({len(cmap)} codepoints)")
    for p in probs:
        print("     ", p)
        ok = False
sys.exit(0 if ok else 1)
