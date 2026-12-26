"""
snapbend/core/sheet.py
----------------------
`Sheet`: what every generated part has in common, because it is made of sheet
metal (MAP.md D104). The outline is not here: a `FlatSheet` is given one, a
`Cone` computes it.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional

from ..model.geometry import FlatGeometry, order_meta


@dataclass(kw_only=True)
class Sheet(ABC):
    """
    thickness:   sheet thickness (mm)
    material:    which row of `k_per_materiale` the calibration uses
                 ("acciaio", "inox", "alluminio")
    grade:       grade for the JSON, e.g. "S275JR" (MAP.md D96)
    quantity:    whole parts ordered (MAP.md D96)
    calibration: `Calibration` or its name: the shop's bending data (MAP.md D33)
    label:       name of the part
    """
    thickness: float
    material: str = "acciaio"
    grade: Optional[str] = None
    quantity: int = 1
    calibration: object = "default"
    label: str = "sheet"

    @abstractmethod
    def develop(self) -> FlatGeometry:
        """The flat pattern."""

    def _resolved_calibration(self):
        """The `Calibration` itself: loaded when given by name."""
        calibration = self.calibration if self.calibration is not None else "default"
        if isinstance(calibration, str):
            from ..rules.deduction import Calibration
            return Calibration.load(calibration)
        return calibration

    def _order_meta(self) -> Dict[str, Any]:
        return order_meta(self.grade, self.quantity)
