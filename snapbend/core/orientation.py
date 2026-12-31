"""
snapbend/core/orientation.py
----------------------------
A development along X or along Y: the `orientation` of the recipes.
"""

from __future__ import annotations

import math


def check_orientation(orientation: str) -> None:
    if orientation not in ("horizontal", "vertical"):
        raise ValueError(
            f"orientation deve essere 'horizontal' o 'vertical', ricevuto {orientation!r}."
        )


def swap_xy(segments: list) -> list:
    """The same curves mirrored on the line y = x: X and Y exchanged, still in
    the positive quadrant."""
    return [s.mirrored(angle=math.pi / 4.0) for s in segments]
