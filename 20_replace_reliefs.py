"""
20_replace_reliefs.py
---------------------
The corner reliefs of a flat pattern read from a DXF, found and replaced
(MAP.md D113). The input is a box with round reliefs written by snapbend
itself, then read back as any cutting file.
"""

from pathlib import Path

import topo_dxf

from snapbend import BentPanel, OblongRelief, RoundRelief
from snapbend.flat import detect_flat, find_reliefs, replace_reliefs

OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-28_snapbend_replace_reliefs")


def describe(flat) -> None:
    for corner in find_reliefs(flat):
        x, y = corner.crossing
        print(f"  ({x:7.2f}, {y:7.2f})  {corner.shape or 'sharp or another shape'}  "
              f"bends freed for {corner.zone or 0:.2f} mm  {corner.problem}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source = OUT_DIR / "1_as_read.dxf"
    BentPanel.box(length=300, width=200, height=50, thickness=3,
                  relief=RoundRelief()).develop().to_dxf(str(source), annotate=False)

    def read():
        return detect_flat(topo_dxf.load_dxf(str(source)), features="all", thickness=3)

    def write(flat, name: str) -> None:
        flat.to_dxf(str(OUT_DIR / name))

    flat = read()
    print("As read:")
    describe(flat)

    replace_reliefs(flat, OblongRelief())
    print("All torn, sizes from the old relief and the sheet:")
    describe(flat)
    write(flat, "2_all_torn.dxf")

    flat = read()
    replace_reliefs(flat, lambda corner: OblongRelief(width=3, depth=8) if corner.crossing[0] < 150 else None)
    print("A rule: only the corners on the left, 3 wide and 8 deep:")
    describe(flat)
    write(flat, "3_left_corners_only.dxf")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
