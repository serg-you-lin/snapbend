"""
17_corners.py
-------------
Chamfers and radii on the corners of a generated development (MAP.md D102):
an L 50 x 80, thickness 2, width 200, in three versions: four chamfers, four
radii, and chamfers on one flange with a radius on the other. Prints what is
left of the width at the two free edges.
"""

from pathlib import Path

from snapbend import Bend, develop_from_external_flanges
from snapbend.flat import chamfer_corners, round_corners

WIDTH = 200.0
OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-24_snapbend_corners")


def bracket(label: str):
    return develop_from_external_flanges(
        [50, 80], [Bend(angle=90)], thickness=2, width=WIDTH, label=label)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    chamfered = chamfer_corners(bracket("chamfer_10"), 10)
    rounded = round_corners(bracket("radius_15"), 15)
    mixed = bracket("chamfer_10_radius_30")
    end = mixed.meta["total_length"]
    chamfer_corners(mixed, 10, corners=[(0, 0), (0, WIDTH)])
    round_corners(mixed, 30, corners=[(end, 0), (end, WIDTH)])

    for flat in (chamfered, rounded, mixed):
        flat.to_dxf(str(OUT_DIR / f"{flat.label}.dxf"))
        print(f"{flat.label}: net width {flat.meta['net_width_first']:.1f} on the first flange, "
              f"{flat.meta['net_width_last']:.1f} on the last (full {flat.meta['width']:.1f})")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
