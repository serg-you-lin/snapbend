"""
snapbend
------
Motore matematico puro per sviluppi piani di forme sviluppabili: forme
avvolte (cono, cilindro) e profili piegati a pressopiega (BentProfile).
Zero dipendenze per il calcolo — la lettura di un disegno
(`read_section`) compresa: MAP.md D43 ha provato e ritrattato
un'integrazione nativa con topo, non ancora giustificata finché "pippo"
(il futuro interprete di disegno, `docs/ARCHITECTURE.md`) non esiste
davvero. `.develop()` ritorna sempre un FlatGeometry — dati puri, nessun
import di topo.

    from snapbend import Cone, Cylinder, Bend, BentProfile

    flat = Cone(top_outer_diameter=1600, bottom_outer_diameter=1016, height=1000, thickness=5).develop()
    flat.to_dxf("cone.dxf")   # richiede topo installato a fianco

    flat = Cylinder(outer_diameter=1016, height=3895, thickness=5).develop()
    flat.to_dxf("cylinder.dxf")

    flat = BentProfile(
        flanges=[50, 80, 50],
        bends=[Bend(angle=90), Bend(angle=90)],
        thickness=2, width=300,
        calibration="default",        # decide l'accorciamento dalla cava (spessore->cava)
    ).develop()
    flat.to_dxf("bent_profile.dxf")   # rettangolo + linee di piega (role="bending")

`FlatGeometry.entities` è nello stesso schema accettato da
`topo.load_geometry()` — è il contratto neutro fra i due progetti — più
"parabola", che `snapbend.io.dxf` traduce (MAP.md D112).
"""

from importlib.metadata import version, PackageNotFoundError

# La versione vive SOLO in pyproject.toml: qui si legge a runtime dai
# metadati del pacchetto installato. In sviluppo senza install (`pip
# install -e .` non ancora dato) si ripiega su un segnaposto.
try:
    __version__ = version("snapbend")
except PackageNotFoundError:
    __version__ = "0.0.0+dev"

from .model.geometry import FlatGeometry, polar_point
from .core.sheet import Sheet
from .core.panel import BentPanel, FlatSheet, FlatSide, PanelSide
from .core.relief import OblongRelief, Relief, RoundRelief, SquareRelief
from .core.cone import Cone
from .core.cylinder import Cylinder
from .core.bend import Bend, BendResult, BentProfile, FlatFlange, estimate_k_factor, MATERIAL_K_FACTORS
from .core.stretch import BendStretch, bend_stretch
from .rules.deduction import (
    Calibration, DeductionInfo, bend_deduction, k_din6935, deduction_din6935,
    TIPI_CLIENTE, tipo_cliente_coerente,
)
from .model.section import Section, FlangeFace, FlangeQuote
from .rules.read_section import SectionBend, SectionReading, SheetThicknessTable, read_section
from .rules.officina import set_officina
from .human_layer import develop_from_external_flanges, export_part

__all__ = [
    "Cone", "Cylinder", "FlatGeometry", "polar_point",
    "Sheet", "FlatSheet", "BentPanel", "PanelSide", "FlatSide",
    "Relief", "RoundRelief", "SquareRelief", "OblongRelief",
    "Bend", "BendResult", "BentProfile", "FlatFlange", "estimate_k_factor", "MATERIAL_K_FACTORS",
    "BendStretch", "bend_stretch",
    "Calibration", "DeductionInfo", "bend_deduction", "k_din6935", "deduction_din6935",
    "TIPI_CLIENTE", "tipo_cliente_coerente",
    "Section", "FlangeFace", "FlangeQuote", "read_section", "SectionReading", "SectionBend", "SheetThicknessTable", "set_officina",
    "develop_from_external_flanges", "export_part",
]
