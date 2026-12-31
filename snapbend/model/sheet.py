"""
snapbend/model/sheet.py
-----------------------
`Sheet`: what everything made of sheet metal has in common, the flat piece
(`snapbend.flat.FlatSheet`) and the recipes that develop into one (`Cone`,
`BentProfile`, ...). The outline is not here: a cone computes it, a flat has it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional, Union

from ..rules.deduction import Calibration


@dataclass(kw_only=True)
class Sheet:
    """
    Every value is the caller's to give and None when nobody said it: nothing is
    guessed, and what needs one to compute asks for it.

    thickness:   sheet thickness (mm)
    material:    which row of `k_per_materiale` the calibration uses
                 ("acciaio", "inox", "alluminio")
    grade:       grade for the JSON, e.g. "S275JR"
    quantity:    whole parts ordered
    calibration: `Calibration` or its name: the shop's bending data
    label:       name of the part
    """
    thickness: Optional[float] = None
    material: Optional[str] = None
    grade: Optional[str] = None
    quantity: int = 1
    calibration: Union[Calibration, str, None] = "default"
    label: str = "sheet"

    def known_thickness(self, what: str) -> float:
        """The thickness, for `what` needs it; ValueError if it is not known."""
        if self.thickness is None:
            raise ValueError(f"{what}: the thickness is not known, set `thickness` on the sheet.")
        if not (math.isfinite(self.thickness) and self.thickness > 0):
            raise ValueError(f"{what}: thickness must be a finite number > 0, got {self.thickness!r}.")
        return self.thickness

    def resolved_calibration(self) -> Calibration:
        """The `Calibration` itself: loaded when given by name."""
        calibration = self.calibration if self.calibration is not None else "default"
        return Calibration.load(calibration) if isinstance(calibration, str) else calibration

    def check_quantity(self) -> None:
        if self.quantity < 1:
            raise ValueError("quantity deve essere almeno 1.")

    def sheet_data(self) -> Dict[str, Any]:
        """What was said about the sheet, for the header of a drawing."""
        self.check_quantity()
        data = {name: getattr(self, name) for name in ("thickness", "material", "grade")
                if getattr(self, name) is not None}
        if self.quantity != 1:
            data["quantity"] = self.quantity
        return data
