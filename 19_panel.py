"""
19_panel.py
-----------
Sheets with walls on their sides (MAP.md D104, D105): the same box with each corner
relief, a wall that covers its neighbours, lips, an octagon, a flat sheet with
no bends; then a design error, two lips that end up in the same place.

Needs topo installed.
"""

import math
import warnings
from pathlib import Path

from snapbend import BentPanel, FlatSheet, OblongRelief, PanelSide, RoundRelief, SquareRelief

OUT_DIR = (Path(__file__).resolve().parent.parent.parent
           / "_debug" / "2026-12-24_snapbend_panel")
BOX = dict(length=300, width=200, height=50, thickness=3)
BASE = [(0, 0), (300, 0), (300, 200), (0, 200)]


def octagon(across: float):
    radius = across / 2 / math.cos(math.pi / 8)
    return [(radius * math.cos(math.pi / 8 + k * math.pi / 4),
             radius * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def panels():
    yield FlatSheet(outline=BASE, thickness=3, label="01_flat_sheet")
    yield BentPanel.box(**BOX, relief=RoundRelief(), label="02_box_round")
    yield BentPanel.box(**BOX, relief=SquareRelief(), label="03_box_square")
    yield BentPanel.box(**BOX, relief=OblongRelief(), label="04_box_oblong")
    yield BentPanel.from_external(
        outline=BASE, thickness=3, short_margin=0.5, relief=OblongRelief(), label="05_box_two_walls_cover",
        sides=[PanelSide(flanges=[50], covers=k % 2 == 0) for k in range(4)])
    yield BentPanel.box(**BOX, lip=20, gap=0.5, relief=OblongRelief(), label="06_box_mitred_lips")
    yield BentPanel.from_external(
        outline=BASE, thickness=3, short_margin=0.5, relief=OblongRelief(), label="07_box_short_lips",
        sides=[PanelSide(flanges=[50, 20], lip="full" if k % 2 == 0 else "short") for k in range(4)])
    yield BentPanel.from_external(
        outline=octagon(300), thickness=3, gap=0.5, relief=OblongRelief(), label="08_octagon",
        sides=[PanelSide(flanges=[40, 20]) for _ in range(8)])
    yield BentPanel.from_external(
        outline=BASE, thickness=3, relief=OblongRelief(), label="09_WRONG_lips_overlap",
        sides=[PanelSide(flanges=[50, 20], lip="full") for _ in range(4)])


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    warnings.simplefilter("ignore")       # the design errors are printed from flat.warnings
    for sheet in panels():
        flat = sheet.develop()
        flat.to_dxf(str(OUT_DIR / f"{flat.label}.dxf"))
        print(f"{flat.label}: {flat.meta['flat_length']:.2f} x {flat.meta['flat_width']:.2f}, "
              f"{len(flat.bends)} bends")
        for text in flat.warnings:
            print(f"    WARNING: {text}")
    print(f"Files in: {OUT_DIR}")


if __name__ == "__main__":
    main()
