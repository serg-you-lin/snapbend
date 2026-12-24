"""
16_add_cutouts.py
-----------------
Holes and an inner contour added to a generated part (MAP.md D101): an L
50 x 80, thickness 2, width 200. The positions are quoted on the bent part and
`FlatFlange.position()` carries them onto the development. At the end a hole
off the part, refused on export.

Needs topo installed.
"""

from pathlib import Path

from snapbend import Bend, develop_from_external_flanges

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
    flat.add_hole((small.position(25), 40), 9).add_hole((small.position(25), 160), 9)
    # a 40 x 10 slot on the 80 flange, its axis 45 from the outer face of the other
    u, half, radius = large.position(45), 15.0, 5.0
    flat.add_inner([
        {"type": "line", "start": (u + radius, 100 - half), "end": (u + radius, 100 + half)},
        {"type": "arc", "center": (u, 100 + half), "radius": radius, "start_angle": 0, "end_angle": 180},
        {"type": "line", "start": (u - radius, 100 + half), "end": (u - radius, 100 - half)},
        {"type": "arc", "center": (u, 100 - half), "radius": radius, "start_angle": 180, "end_angle": 360},
    ])
    flat.to_dxf(str(OUT_DIR / "bracket_with_cutouts.dxf"))
    cluster = flat.to_topo_result().clusters[0]
    print(f"Holes: {len(cluster.features('holes'))}, inner contours: {len(cluster.inners)}, "
          f"net area: {cluster.area:.2f} mm2")

    try:
        bracket().add_hole((500, 50), 9).to_dxf(str(OUT_DIR / "never_written.dxf"))
    except ValueError as error:
        print(f"Refused: {error}")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
