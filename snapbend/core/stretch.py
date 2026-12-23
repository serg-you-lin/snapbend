"""
snapbend/core/stretch.py
------------------------
How much each bend line of a flat pattern opens when its K-factor is raised
(MAP.md D98). The neutral fibre in a bend is `angle_rad * (r + K * t)` long:
raising K by ΔK adds `angle_rad * t * ΔK` of material, all inside the bend.
Pure math; moving the geometry is `snapbend.flat.change_length`.
"""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass
from typing import List, Optional, Sequence

# K lives in [0, 0.5]: the neutral fibre lies between the inner face and the
# middle of the sheet (rules/deduction.py). Outside, K is a correction, not a
# bend: a warning, never a refusal (MAP.md D100).
_K_RANGE = (0.0, 0.5)


@dataclass(frozen=True)
class BendStretch:
    """One bend of a stretch: its angle, the length it adds (mm), the K
    increment that gives that length and the new K (`None` when the caller
    gave no current K)."""
    angle_deg: float
    by:        float
    delta_k:   float
    new_k:     Optional[float] = None


def bend_stretch(
    angles_deg: Sequence[float],
    thickness: float,
    *,
    total: Optional[float] = None,
    delta_k: Optional[Sequence[float]] = None,
    k: Optional[Sequence[Optional[float]]] = None,
) -> List[BendStretch]:
    """
    The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98).

    `delta_k` gives one K increment per bend, each on its own:
    `by = angle_rad * thickness * delta_k`. `total` alone is spread with the
    same ΔK on every bend, `ΔK = total / (thickness * sum(angle_rad))`, so a
    90° bend takes twice the length of a 45° one.

    `k` is the current K of each bend (e.g. the `K` of the press-brake
    text), `None` for a bend whose K is not known: then `new_k = k + delta_k`,
    or `None`. A negative `total` / `delta_k` shortens. A `UserWarning` (not an error: the
    numbers are still returned) for every bend whose new K falls outside
    [0, 0.5], or, without `k`, whose ΔK alone is wider than that range: the
    stretch asked is not reachable by K.

    Raises `ValueError` if not exactly one of `total` / `delta_k` is given,
    if `thickness` is not > 0, if an angle is outside (0, 180], if `delta_k`
    or `k` has not one value per angle, or if there is no bend.
    """
    if (total is None) == (delta_k is None):
        raise ValueError("bend_stretch(): give exactly one of total / delta_k")
    if not thickness > 0:
        raise ValueError(f"bend_stretch(): thickness must be > 0, got {thickness!r}")
    angles = [float(a) for a in angles_deg]
    if not angles:
        raise ValueError("bend_stretch(): no bend to stretch")
    for a in angles:
        if not 0 < a <= 180:
            raise ValueError(f"bend_stretch(): bend angle {a!r} outside (0, 180]")
    if delta_k is None:
        dk = total / (thickness * sum(math.radians(a) for a in angles))
        ks = [dk] * len(angles)
    else:
        ks = [float(k) for k in delta_k]
        if len(ks) != len(angles):
            raise ValueError(f"bend_stretch(): {len(ks)} delta_k for {len(angles)} bends")
    if k is not None and len(k) != len(angles):
        raise ValueError(f"bend_stretch(): {len(k)} k for {len(angles)} bends")
    rows = [BendStretch(a, math.radians(a) * thickness * dk, dk,
                        None if k is None or k[i] is None else float(k[i]) + dk)
            for i, (a, dk) in enumerate(zip(angles, ks))]
    lo, hi = _K_RANGE
    for i, row in enumerate(rows):
        if row.new_k is not None and not lo <= row.new_k <= hi:
            reason = f"K {float(k[i]):.4f} + {row.delta_k:.4f} = {row.new_k:.4f}, outside [{lo:g}, {hi:g}]"
        elif row.new_k is None and abs(row.delta_k) > hi - lo:
            reason = f"K unknown, but ΔK {row.delta_k:+.4f} leaves [{lo:g}, {hi:g}] from any starting K"
        else:
            continue
        warnings.warn(f"bend_stretch: bend {i + 1} ({row.angle_deg:g}°): {reason}; "
                      f"{row.by:.3f} mm is not reachable by K at {thickness:g} mm",
                      UserWarning, stacklevel=2)
    return rows
