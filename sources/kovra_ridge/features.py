"""OpenType feature code: class kerning + Romanian/Moldavian locl."""

# groups keyed by base letter; accented letters inherit their base's group.
LEFT = {   # first glyph of a pair, grouped by its right-hand side
    "A": "AÆ", "T": "TŦ", "V": "VW", "Y": "Y", "L": "LŁ", "P": "PÞ", "F": "F", "R": "R",
    "K": "KX", "O": "ODQ", "quote": "'\"’”‘“", "r": "r", "f": "f", "v": "vwy", "k": "kxĸ",
    "o": "obpeþ", "period": ".,…",
}
RIGHT = {  # second glyph, grouped by its left-hand side
    "A": "AÆ", "T": "TŦ", "V": "VW", "Y": "Y", "O": "OCGQŒ", "J": "J", "o": "ocdeqgæœø",
    "a": "a", "u": "u", "n": "nmrpŋ", "v": "vwy", "x": "x", "z": "z", "s": "s",
    "period": ".,…", "hyphen": "-–—", "quote": "'\"’”‘“", "colon": ":;",
}

PAIRS = {
    "A": {"T": -75, "V": -60, "Y": -75, "O": -20, "v": -35, "quote": -70, "u": -10},
    "T": {"A": -75, "o": -95, "a": -90, "u": -70, "n": -70, "v": -60, "x": -60, "z": -60,
          "s": -80, "period": -100, "hyphen": -60, "colon": -40, "O": -20, "J": -60},
    "V": {"A": -60, "o": -70, "a": -65, "u": -35, "n": -35, "period": -90, "hyphen": -40,
          "O": -15, "s": -50},
    "Y": {"A": -75, "o": -90, "a": -85, "u": -55, "n": -55, "period": -100, "hyphen": -60,
          "O": -25, "s": -70, "v": -40},
    "L": {"T": -90, "V": -75, "Y": -90, "quote": -110, "v": -45, "O": -25, "hyphen": -40},
    "P": {"A": -65, "period": -130, "o": -30, "a": -30, "J": -60},
    "F": {"A": -55, "period": -110, "o": -30, "a": -30, "J": -50},
    "R": {"T": -20, "V": -20, "Y": -30, "o": -15},
    "K": {"O": -30, "o": -30, "v": -40, "hyphen": -60},
    "O": {"A": -25, "T": -20, "V": -15, "Y": -25, "period": -35},
    "quote": {"A": -70, "o": -40, "J": -60},
    "r": {"period": -80, "a": -15, "hyphen": -30},
    "f": {"period": -60, "quote": 40, "o": -15},
    "v": {"period": -80, "o": -20, "a": -20, "A": -35},
    "k": {"o": -25, "hyphen": -40},
    "period": {"quote": -100, "T": -100, "V": -90, "Y": -100, "v": -60},
}


def build_fea(char_to_glyph, base_of):
    """char_to_glyph: {char: glyphname}; base_of: {char: base char} for accented chars."""
    def members(chars):
        names = []
        for ch, gn in char_to_glyph.items():
            b = base_of.get(ch, ch)
            if b in chars and gn not in names:
                names.append(gn)
        return names

    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;",
             "languagesystem latn ROM;", "languagesystem latn MOL;", ""]
    lclass, rclass = {}, {}
    for k, chars in LEFT.items():
        m = members(chars)
        if m:
            lclass[k] = m
            lines.append(f"@L_{k} = [{' '.join(m)}];")
    for k, chars in RIGHT.items():
        m = members(chars)
        if m:
            rclass[k] = m
            lines.append(f"@R_{k} = [{' '.join(m)}];")
    lines += ["", "feature kern {"]
    for lk, row in PAIRS.items():
        for rk, v in row.items():
            if lk in lclass and rk in rclass:
                lines.append(f"    pos @L_{lk} @R_{rk} {v};")
    lines += ["} kern;", ""]

    sub = []
    for a, b in (("ş", "ș"), ("Ş", "Ș"), ("ţ", "ț"), ("Ţ", "Ț")):
        if a in char_to_glyph and b in char_to_glyph:
            sub.append(f"        sub {char_to_glyph[a]} by {char_to_glyph[b]};")
    if sub:
        lines += ["feature locl {", "    script latn;", "    language ROM exclude_dflt;"] + sub
        lines += ["    language MOL exclude_dflt;"] + sub + ["} locl;", ""]
    return "\n".join(lines)
