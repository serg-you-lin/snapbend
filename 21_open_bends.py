"""
21_open_bends.py
----------------
Holes and a window too near a bend line: found, then a small opening cut on the
bend beside each one (MAP.md D114). Nothing is cut unless it is asked for.

Needs topo installed.
"""

from pathlib import Path

import topo
import topo_dxf

from snapbend.flat import LAYERS, ROLE_STYLES, BendOpening, detect_flat, find_near_cuts, open_bends

THICKNESS = 3.0
OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-31_snapbend_open_bends")


def part():
    """A 300 × 120 plate, 3 mm, with one bend in the middle."""
    return detect_flat(topo.load_geometry([
        {"type": "polygon", "points": [(0, 0), (300, 0), (300, 120), (0, 120)]},
        {"type": "line", "start": (0, 60), "end": (300, 60), "role": "bending"},
        {"type": "circle", "center": (40, 70), "radius": 5},      # 5 mm from the bend
        {"type": "circle", "center": (90, 80), "radius": 5},      # 15 mm: far enough
        {"type": "circle", "center": (130, 50), "radius": 5},     # two neighbours, one opening
        {"type": "circle", "center": (144, 50), "radius": 5},
        {"type": "polygon", "points": [(190, 66), (260, 66), (260, 100), (190, 100)]},
    ]), features="all")


def touching_part():
    """A hole and a window 0.4 mm from the bend: an opening would touch them."""
    return detect_flat(topo.load_geometry([
        {"type": "polygon", "points": [(0, 0), (300, 0), (300, 120), (0, 120)]},
        {"type": "line", "start": (0, 60), "end": (300, 60), "role": "bending"},
        {"type": "circle", "center": (40, 65.4), "radius": 5},
        {"type": "polygon", "points": [(90, 60.4), (140, 60.4), (140, 80), (90, 80)]},
    ]), features="all")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    def write(result, name: str) -> None:
        topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS,
                        allow_invalid=False).saveas(str(OUT_DIR / name))
        print(f"{name}: {[w.message for w in result.warnings if 'bend' in w.code or w.code.startswith('cut-')]}")

    for near in find_near_cuts(part(), thickness=THICKNESS):
        print(f"  x {near.start[0]:.1f}..{near.end[0]:.1f}: {near.distance:.2f} mm from the bend")

    write(open_bends(part(), thickness=THICKNESS), "1_nothing_asked.dxf")
    write(open_bends(part(), BendOpening(), thickness=THICKNESS), "2_stadium_3mm_sheet.dxf")
    write(open_bends(part(), BendOpening("rectangle"), thickness=THICKNESS), "3_rectangle_3mm_sheet.dxf")
    write(open_bends(part(), BendOpening(), thickness=8.0), "4_stadium_8mm_sheet.dxf")
    write(open_bends(touching_part(), BendOpening(), thickness=THICKNESS), "5_touching_only_said.dxf")
    write(open_bends(touching_part(), BendOpening(), thickness=THICKNESS, move_touching=True),
          "6_touching_moved.dxf")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
