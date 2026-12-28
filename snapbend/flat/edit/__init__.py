"""
snapbend/flat/edit/__init__.py
------------------------------
Operations that change a part already read: they take a `Result`, mutate it
and return it. The reading (`detect.py` and the rest of `snapbend.flat`) never
imports from here (`tests/test_index.py`). Public names: `snapbend.flat`.
"""

from .change_length import change_length
from .clearance import widen_gaps
from .corners import chamfer_corners, round_corners
from .cutouts import add_hole, add_inner
from .reliefs import ReliefRule, replace_reliefs
from .tabs import add_tabs
from .trim import DashPattern, DashRule, clip_bending_lines, trim_bending_lines
