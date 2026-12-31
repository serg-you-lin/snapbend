"""
snapbend/flat/sheet.py
----------------------
`FlatSheet`: the flat piece, the one object of the library. `detect_flat()`
gives it from a drawing, `develop()` from a recipe; the operations of
`snapbend.flat` change it, `to_dxf()` and `to_json()` write it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import topo

from ..model.bend_result import BendResult
from ..model.sheet import Sheet
from .features import BendingLine


@dataclass(kw_only=True, eq=False)
class FlatSheet(Sheet):
    """
    result:     the geometry, a `topo.Result`: outlines, cuts, bend lines
    bends:      what is known of each bend, one per stroke of the press; each
                `BendingLine.bend` is one of these. Empty on a drawing until
                `set_bends()`
    flanges:    one `FlatFlange` per flange, only from `BentProfile`
    sides:      one `FlatSide` per wall, only from `BentPanel`
    meta:       numbers of the recipe (mean diameters, sector angle, ...)
    reference:  curves drawn for reference only, never cut: the whole sheet
                before the seam margin

    `change_length()` empties `flanges` and `sides`: their positions are no
    longer true.
    """
    result: topo.Result
    bends: List[BendResult] = field(default_factory=list)
    flanges: List[Any] = field(default_factory=list)
    sides: List[Any] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)
    reference: list = field(default_factory=list)
    label: str = "flat_sheet"
    # the outer as a recipe made it: while it is still this one, "every corner" is clear
    generated_outer: Optional[topo.Contour] = field(default=None, repr=False)

    @classmethod
    def from_outline(cls, outline: Sequence[Tuple[float, float]], **sheet) -> "FlatSheet":
        """A sheet with no bends from its corners in order, either way round;
        `sheet` are the fields of `Sheet`."""
        from .build import flat_from_outline
        return flat_from_outline(outline, **sheet)

    # what is asked for most often, straight from `result`
    @property
    def clusters(self) -> List[topo.Cluster]:
        return self.result.clusters

    @property
    def loose(self) -> list:
        return self.result.loose

    @property
    def texts(self) -> list:
        return self.result.texts

    @property
    def is_valid(self) -> bool:
        return self.result.is_valid

    @property
    def errors(self) -> list:
        return self.result.errors

    @property
    def warnings(self) -> list:
        return self.result.warnings

    @property
    def bending_lines(self) -> List[BendingLine]:
        return [line for cluster in self.clusters for line in cluster.features("bending_lines")]

    def set_bends(self, angle: float, *, radius: Optional[float] = None, k_factor: Optional[float] = None,
                  cava: Optional[float] = None, lines: Optional[Sequence[BendingLine]] = None) -> "FlatSheet":
        """
        Says what a drawing does not: how the bends of `lines` are made, all
        those of the sheet if None. Strokes that are one bend share one
        `BendResult`. Returns this object.
        """
        from .detect import bend_groups
        wanted = None if lines is None else {id(line) for line in lines}
        for cluster in self.clusters:
            for group in bend_groups(cluster, cluster.features("bending_lines")):
                if wanted is None or any(id(line) in wanted for line in group):
                    bend = BendResult(angle=angle, radius=radius, k_factor=k_factor, cava=cava)
                    for line in group:
                        line.bend = bend
        there = {id(line.bend): line.bend for line in self.bending_lines if line.bend is not None}
        self.bends = list(there.values())
        return self

    def to_dxf(self, path, annotate: bool = True, show_margin_reference: bool = False):
        """
        Writes the piece with snapbend's layers and colours.

        annotate: a block of text with what is known of the sheet, `meta` and the
            bends, on the layer "Notes"; not written if nothing is known
        show_margin_reference: draws `reference` dashed, on "MarginReference"
        """
        from ..io.dxf import to_dxf
        return to_dxf(self, path, annotate=annotate, show_margin_reference=show_margin_reference)

    def to_json(self, path, grade: Optional[str] = None, quantity: Optional[int] = None, extra=None):
        """
        Writes the JSON of the piece. `grade` and `quantity` win over those of
        the sheet; `quantity` counts whole parts, multiplied by
        `meta["split"]`. See `snapbend.io.dxf.to_json`.
        """
        from ..io.dxf import to_json
        return to_json(self, path, grade=grade, quantity=quantity, extra=extra)
