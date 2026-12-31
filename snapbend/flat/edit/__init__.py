"""
snapbend/flat/edit/__init__.py
------------------------------
Operations that change a flat piece, read or generated: they take a `FlatSheet`,
mutate it and return it. The reading (`detect.py` and the rest of `snapbend.flat`) never
imports from here (`tests/test_index.py`). Public names: `snapbend.flat`.
"""

from .angled_ends import AngledEnd, find_angled_ends, open_angled_ends
from .bend_openings import BendOpening, NearCut, find_near_cuts, open_bends
from .change_length import change_length
from .clearance import widen_gaps
from .corners import chamfer_corners, round_corners
from .cutouts import add_hole, add_inner
from .reliefs import ReliefRule, replace_reliefs
from .tabs import add_tabs
from .trim import DashPattern, DashRule, clip_bending_lines, trim_bending_lines
