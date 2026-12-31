"""
snapbend/flat/__init__.py
-------------------------
Lettura di processo di un pezzo piano (file di taglio / sviluppo) sopra
topo: fori, svasature, filettati, pieghe, incisioni; il tratteggio delle pieghe. Richiede topo
installato (il resto di snapbend no). Arrivato da topo, topo MAP.md D88.

    from snapbend.flat import detect_flat
    result = detect_flat(topo_dxf.load_dxf("pezzo.dxf"), features="all")
"""

from .roles import (
    HOLE, COUNTERSINK, THREADED_HOLE, BEND, ENGRAVE, MARKING, INVALID,
    LAYER_HOLE, LAYER_COUNTERSINK, LAYER_THREADED_HOLE, LAYER_BENDING,
    LAYER_ENGRAVE, LAYER_MARKING, LAYER_INVALID, ROLE_STYLES, LAYERS, is_structural,
)
from .thresholds import HOLE_DIAMETER_THRESHOLD
from .detect import detect_flat, describe_features, ALL_FEATURES
from .part_fields import part_fields
from .reliefs import CornerRelief, find_reliefs
from .edit import (
    AngledEnd, BendOpening, DashPattern, DashRule, NearCut, ReliefRule, add_hole, add_inner, add_tabs,
    chamfer_corners, change_length, clip_bending_lines, find_angled_ends, find_near_cuts,
    open_angled_ends, open_bends, replace_reliefs, round_corners, trim_bending_lines, widen_gaps,
)
from .model import (
    Hole, BendingLine, Engraving, ClassifiedEntity,
    HOLE_TYPE_PLAIN, HOLE_TYPE_COUNTERSINK, HOLE_TYPE_THREADED,
)

__all__ = [
    "HOLE", "COUNTERSINK", "THREADED_HOLE", "BEND", "ENGRAVE", "MARKING", "INVALID",
    "LAYER_HOLE", "LAYER_COUNTERSINK", "LAYER_THREADED_HOLE", "LAYER_BENDING",
    "LAYER_ENGRAVE", "LAYER_MARKING", "LAYER_INVALID", "ROLE_STYLES", "LAYERS", "is_structural",
    "HOLE_DIAMETER_THRESHOLD",
    "detect_flat", "describe_features", "ALL_FEATURES", "part_fields",
    "DashPattern", "DashRule", "clip_bending_lines", "trim_bending_lines", "widen_gaps", "add_tabs", "change_length",
    "add_hole", "add_inner", "chamfer_corners", "round_corners",
    "CornerRelief", "ReliefRule", "find_reliefs", "replace_reliefs",
    "BendOpening", "NearCut", "find_near_cuts", "open_bends",
    "AngledEnd", "find_angled_ends", "open_angled_ends",
    "Hole", "BendingLine", "Engraving", "ClassifiedEntity",
    "HOLE_TYPE_PLAIN", "HOLE_TYPE_COUNTERSINK", "HOLE_TYPE_THREADED",
]
