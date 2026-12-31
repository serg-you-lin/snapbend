"""
snapbend/flat/features/__init__.py
-------------------------------
Tipi prodotti da `detect_flat()`: la lettura di processo di un pezzo piano.
Si attaccano a `cluster.overlay` di topo (l'overlay aperto, topo D44).
"""
from .hole import (
    Hole,
    HOLE_TYPE_UNKNOWN,
    HOLE_TYPE_PLAIN,
    HOLE_TYPE_COUNTERSINK,
    HOLE_TYPE_THREADED,
    VALID_HOLE_TYPES,
)
from .bending_line import BendingLine
from .engraving import Engraving
from .invalid import Invalid, REASON_INNER_CROSSES_OUTER, REASON_INNER_TOO_CLOSE, REASON_INNER_TOUCHES_OUTER
from .classified import ClassifiedEntity
from .render import RenderContour

__all__ = [
    "Hole",
    "HOLE_TYPE_UNKNOWN",
    "HOLE_TYPE_PLAIN",
    "HOLE_TYPE_COUNTERSINK",
    "HOLE_TYPE_THREADED",
    "VALID_HOLE_TYPES",
    "BendingLine",
    "Engraving",
    "Invalid",
    "REASON_INNER_TOO_CLOSE",
    "REASON_INNER_TOUCHES_OUTER",
    "REASON_INNER_CROSSES_OUTER",
    "ClassifiedEntity",
    "RenderContour",
]
