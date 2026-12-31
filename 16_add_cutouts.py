"""
16_add_cutouts.py
-----------------
Holes and an inner contour added to a generated part (MAP.md D101): an L
50 x 80, thickness 2, width 200. The positions are quoted on the bent part and
`FlatFlange.position()` carries them onto the development. At the end a hole
off the part, refused at once.
"""

from pathlib import Path

import topo

from snapbend import Bend, develop_from_external_flanges
from snapbend.flat import add_hole, add_inner

OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-24_snapbend_cutouts")


def bracket():
    return develop_from_external_flanges(
        [50, 80], [Bend(angle=90)], thickness=2, width=200, label="bracket")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    flat = bracket()
    small, large = flat.flanges
    # two holes 25 from the free edge of the 50 flange
    add_hole(flat, (small.position(25), 40), 9)
    add_hole(flat, (small.position(25), 160), 9)
    # a 40 x 10 slot on the 80 flange, its axis 45 from the outer face of the other
    add_inner(flat, topo.geometry.stadium(40, 10, center=(large.position(45), 100), angle=90))
    flat.to_dxf(str(OUT_DIR / "bracket_with_cutouts.dxf"))
    cluster = flat.clusters[0]
    print(f"Holes: {len(cluster.features('holes'))}, inner contours: {len(cluster.inners)}, "
          f"net area: {cluster.area:.2f} mm2")

    try:
        add_hole(bracket(), (500, 50), 9)
    except ValueError as error:
        print(f"Refused: {error}")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
