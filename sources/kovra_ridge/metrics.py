"""Vertical metrics and weight masters."""
from dataclasses import dataclass

UPM = 1000
H = 700      # cap height / lining figures
X = 520      # x-height
ASC = 750    # ascender
DESC = -200  # descender
MATH = 300   # math axis (centre of + − = × etc.)

REF_T = 96   # stem width the base glyph widths are designed for


@dataclass
class Weight:
    name: str        # style name
    wght: int        # usWeightClass
    t: float         # vertical stem width

    @property
    def dot(self):
        return round(self.t * 1.12 + 6)

    @property
    def idot_gap(self):
        """gap between x-height and the i/j dot."""
        return 70 + (self.t - REF_T) * 0.25

    def grow(self, k=1.0):
        """extra outer width a glyph needs at this weight (k ≈ number of stems)."""
        return (self.t - REF_T) * k * 0.9

    def sb(self, kind):
        t = self.t
        if isinstance(kind, (int, float)):
            return kind
        return {
            "S": 24 + 0.40 * t,   # straight vertical side
            "R": 14 + 0.30 * t,   # round side
            "D": 4 + 0.06 * t,    # diagonal side
            "P": 30 + 0.25 * t,   # punctuation
            "Z": 0,
        }[kind]


WEIGHTS = [
    Weight("Light", 300, 64),
    Weight("Regular", 400, 96),
    Weight("Medium", 500, 118),
    Weight("Bold", 700, 154),
]
