"""
snapbend/model/bend_result.py
-----------------------------
What is known about one bend: computed by a recipe, or said by the caller for a
bend read from a drawing, which shows only the line.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(eq=False)
class BendResult:
    """
    angle:          degrees of rotation from flat
    cava:           opening of the V die, given or from the calibration
    deduction:      shortening at centerline taken for this bend (0 on the
                    facets of `Cone`/`Cylinder`, which add `bend_allowance`)
    setback:        what each flange beside it loses, `deduction / 2`
    rule:           "misurato" | "k_materiale" | "din6935" | "inside_sum" |
                    "esplicito" | "given" (said by the caller) | "changed" (the
                    flat was made longer or shorter on this bend)
    source:         where the number comes from, in words
    fallback:       there were measured values for the thickness, none for this case
    k_factor:       None for "misurato", "inside_sum", and when not known
    bend_allowance: material added by a facet; 0 on a `BentProfile`
    position:       of the bend line along the development, from the free edge
                    of the first flange; None where that has no meaning
    radius:         inner radius; None when not known (a measured value has none)
    """
    angle:          float
    cava:           Optional[float] = None
    deduction:      Optional[float] = None
    setback:        Optional[float] = None
    rule:           str = "given"
    source:         str = ""
    fallback:       bool = False
    k_factor:       Optional[float] = None
    bend_allowance: float = 0.0
    position:       Optional[float] = None
    radius:         Optional[float] = None

    def __post_init__(self):
        if not 0.0 < self.angle < 180.0:
            raise ValueError(f"the angle of a bend must be between 0 and 180 degrees, got {self.angle!r}.")

    def to_dict(self) -> dict:
        def rounded(value):
            return None if value is None else round(value, 4)
        return {
            "angle": self.angle,
            "cava": self.cava,
            "deduction": rounded(self.deduction),
            "setback": rounded(self.setback),
            "rule": self.rule,
            "source": self.source,
            "fallback": self.fallback,
            "k_factor": self.k_factor,
        }
