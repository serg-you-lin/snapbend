"""
22_open_angled_ends.py
----------------------
A side of a frame: the flange is cut at an angle at both ends, to be welded to
the next one. An opening along the bend at each end keeps the bulge from coming
out (MAP.md D118). Nothing is cut unless it is asked for.

Needs topo installed.
"""

from pathlib import Path

import topo
import topo_dxf

from snapbend.flat import LAYERS, ROLE_STYLES, BendOpening, detect_flat, find_angled_ends, open_angled_ends

THICKNESS = 3.0
DIE = 18.0       # its V; without one nothing is cut
OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-31_snapbend_open_bends")


def side():
    """The bend at y = 40; the flange below comes in at 31° on the left, 45° on the right."""
    return detect_flat(topo.load_geometry([
        {"type": "polygon", "points": [(0, 40), (50, 10), (470, 10), (500, 40), (500, 80), (0, 80)]},
        {"type": "line", "start": (0, 40), "end": (500, 40), "role": "bending"},
    ]), features="all")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    def write(result, name: str) -> None:
        topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS,
                        allow_invalid=False).saveas(str(OUT_DIR / name))

    result = side()
    for end in find_angled_ends(result, thickness=THICKNESS, v_opening=DIE):
        print(f"  x {end.at[0]:.0f}: {end.angle:.1f}°, opening {end.length:.2f} mm long")

    write(open_angled_ends(side(), BendOpening(), thickness=THICKNESS, v_opening=DIE), "7_frame_both_ends.dxf")

    only_45 = [e for e in find_angled_ends(result, thickness=THICKNESS, v_opening=DIE) if abs(e.angle - 135) < 1]
    write(open_angled_ends(result, BendOpening(), thickness=THICKNESS, v_opening=DIE, at=only_45), "8_frame_only_45.dxf")

    write(open_angled_ends(side(), BendOpening("rectangle"), thickness=THICKNESS, v_opening=30),
          "9_frame_die_30_rectangle.dxf")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
