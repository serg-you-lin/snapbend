"""
18_edit_read_part.py
--------------------
Holes, an inner contour, chamfers and radii on a flat pattern read from a DXF
(MAP.md D103), the same operations a generated part has. The input is a plain
L written by snapbend itself, then read back as any cutting file.

Needs topo installed.
"""

from pathlib import Path

import topo
import topo_dxf

from snapbend import Bend, develop_from_external_flanges
from snapbend.flat import (
    LAYERS, ROLE_STYLES, add_hole, add_inner, chamfer_corners, detect_flat, round_corners,
)

WIDTH = 200.0
OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-24_snapbend_edit_read_part")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source = OUT_DIR / "1_as_read.dxf"
    develop_from_external_flanges(
        [50, 80], [Bend(angle=90)], thickness=2, width=WIDTH, label="bracket",
    ).to_dxf(str(source), annotate=False)

    result = detect_flat(topo_dxf.load_dxf(str(source)), features="all")
    part = result.clusters[0]
    x0, y0, x1, y1 = part.outer.bbox
    print(f"Read: area {part.area:.2f}, holes {len(part.features('holes'))}")

    chamfer_corners(result, 10, corners=[(x0, y0), (x0, y1)])
    round_corners(result, 30, corners=[(x1, y0), (x1, y1)])
    add_hole(result, (x0 + 25, 40), 9)
    add_hole(result, (x0 + 25, 160), 9)
    window = topo.geometry.polygon([(x1 - 50, 80), (x1 - 20, 80), (x1 - 20, 120), (x1 - 50, 120)])
    add_inner(result, window)
    print(f"Changed: area {part.area:.2f}, holes {len(part.features('holes'))}, "
          f"inner contours {len(part.inners)}")

    topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS,
                    allow_invalid=False).saveas(str(OUT_DIR / "2_changed.dxf"))
    try:
        add_hole(result, (x0 + 25, 44), 9)
    except ValueError as error:
        print(f"Refused: {error}")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
