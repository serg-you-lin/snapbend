"""
snapbend/model/geometry.py
-------------------------
FlatGeometry — il contratto neutro tra il motore matematico di Unfold e
qualsiasi consumatore a valle. Puri dati Python (dataclass + dict), zero
import di topo: ogni entità in `.entities` è nello stesso schema accettato
da `topo.load_geometry()` — {"type": "line"|"arc"|"circle"|"polygon", ...,
"role": ...}, plus "parabola" (vertex, focus, start_param, end_param: the
fields of topo's `ParabolaSeg`), which `snapbend.io.dxf` translates (MAP.md
D112) — così Unfold non deve conoscere alcun tipo interno di topo, e
topo non deve conoscere nulla di Unfold.

topo entra in gioco SOLO in `snapbend/io/dxf.py` (`to_topo_result()`/
`to_dxf()`), con import lazy: se topo non è installato, `Cone(...).develop()`
funziona comunque e i dati grezzi restano leggibili/utilizzabili da
`.entities`/`.meta` — solo il salvataggio DXF richiede topo installato a
fianco (`pip install "g-topo[dxf]>=1.2"`). `FlatGeometry.to_dxf()`/
`.to_topo_result()` restano metodi comodi da chiamare, ma il loro corpo
vive in `snapbend/io/dxf.py`: questo modulo non importa mai topo, nemmeno
lazy — lo strato `model` resta pulito, lo strato `io` fa da ponte.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

VALID_ORIENTATIONS = frozenset({"horizontal", "vertical"})


def polar_point(
    radius: float,
    angle_deg: float,
    origin: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[float, float]:
    """Punto a coordinate polari (angolo in gradi)."""
    rad = math.radians(angle_deg)
    return (origin[0] + radius * math.cos(rad), origin[1] + radius * math.sin(rad))


def _check_orientation(orientation: str) -> None:
    if orientation not in VALID_ORIENTATIONS:
        raise ValueError(
            f"orientation deve essere 'horizontal' o 'vertical', ricevuto {orientation!r}."
        )


def resolve_outer_diameter(
    prefix: str, outer: Optional[float], inner: Optional[float], thickness: float,
) -> float:
    """
    Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81).

    `prefix` ("", "top_", "bottom_") serve solo a nominare i parametri negli
    errori. Ne va dato esattamente uno fra `outer` e `inner`; l'interno si
    porta a esterno con `+ 2 * thickness`.
    """
    if (outer is None) == (inner is None):
        raise ValueError(
            f"dai {prefix}outer_diameter oppure {prefix}inner_diameter, uno solo dei due."
        )
    value = outer if outer is not None else inner + 2.0 * thickness
    name = f"{prefix}outer_diameter" if outer is not None else f"{prefix}inner_diameter"
    if (outer if outer is not None else inner) <= 0:
        raise ValueError(f"{name} deve essere maggiore di zero.")
    return value


def resolve_seam_gap(seam_margin: float, seam_overlap: float) -> float:
    """
    Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo =
    spazio di saldatura (`seam_margin`), negativo = sovrapposizione (`seam_overlap`,
    per lamiere sottili che si accavallano). Zero = bordi a contatto.

    `seam_margin` e `seam_overlap` non si danno insieme (lo stesso schema "mai
    entrambi" di `sector_angle`/`split`): sono lo stesso numero in verso opposto.
    """
    if seam_margin < 0:
        raise ValueError("seam_margin non può essere negativo.")
    if seam_overlap < 0:
        raise ValueError("seam_overlap non può essere negativo (per accavallare usa seam_overlap positivo, non seam_margin negativo).")
    if seam_margin and seam_overlap:
        raise ValueError(
            "seam_margin (spazio di saldatura) e seam_overlap (sovrapposizione) sono "
            "l'uno il contrario dell'altro — usane solo uno."
        )
    return seam_margin - seam_overlap


def check_end_trims(top_trim: float, bottom_trim: float, height: float) -> None:
    """
    Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo
    positivi o zero, e insieme devono lasciare del materiale.
    """
    for name, value in (("top_trim", top_trim), ("bottom_trim", bottom_trim)):
        if value < 0:
            raise ValueError(f"{name} non può essere negativo.")
    if top_trim + bottom_trim >= height:
        raise ValueError("top_trim + bottom_trim devono restare minori di height.")


def order_meta(grade: Optional[str], quantity: int) -> Dict[str, Any]:
    """
    I dati d'ordine di un generatore per `.meta` (MAP.md D96): il grado del
    materiale ("S275JR", non la chiave di calibrazione `material`) e i pezzi
    interi. Entrano solo se dati, così l'intestazione del DXF non cambia.
    """
    if quantity < 1:
        raise ValueError("quantity deve essere almeno 1.")
    meta: Dict[str, Any] = {}
    if grade is not None:
        meta["grade"] = grade
    if quantity != 1:
        meta["quantity"] = quantity
    return meta


def swap_xy(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Riflette la geometria lungo la diagonale y=x (scambia gli assi X/Y) — il
    modo più semplice per ruotare di 90° uno sviluppo canonico senza dover
    ritraslare in seguito per tenerlo in quadrante positivo (una vera
    rotazione attorno all'origine porterebbe metà coordinate in negativo).

    È una riflessione, non una rotazione pura: inverte il verso di
    percorrenza degli archi (ccw <-> cw) e mappa l'angolo polare
    theta -> 90 - theta. Per un rettangolo o un settore simmetrico rispetto
    a un asse — gli unici casi che Cone/Cylinder producono — il risultato è
    geometricamente identico a una rotazione di 90° a fini di orientamento.
    """
    swapped: List[Dict[str, Any]] = []
    for entity in entities:
        e = dict(entity)
        kind = e.get("type")
        if kind == "line":
            e["start"] = (e["start"][1], e["start"][0])
            e["end"] = (e["end"][1], e["end"][0])
        elif kind == "polygon":
            e["points"] = [(p[1], p[0]) for p in e["points"]]
        elif kind == "circle":
            e["center"] = (e["center"][1], e["center"][0])
        elif kind == "arc":
            e["center"] = (e["center"][1], e["center"][0])
            e["start_angle"] = 90.0 - e["start_angle"]
            e["end_angle"] = 90.0 - e["end_angle"]
            e["ccw"] = not e.get("ccw", True)
        swapped.append(e)
    return swapped


@dataclass
class FlatGeometry:
    """
    Sviluppo piano di una forma sviluppabile — output di Cone.develop() /
    Cylinder.develop().

    entities:           geometria di taglio, schema di topo.load_geometry()
    label:               nome della parte
    meta:                 valori calcolati (diametri medi, generatrice, ...)
    reference_entities:    geometria SOLO di riferimento (es. i due bordi del
                           foglio pieno prima del margine di saldatura) — mai
                           passata a topo.load_geometry(), disegnata solo in
                           to_dxf() su un layer separato, tratteggiato
    bends:                 una BendResult per piega (solo da
                           BentProfile.develop()); dice per ogni piega
                           l'accorciamento usato e da dove viene
    flanges:               una FlatFlange per flangia (solo da
                           BentProfile.develop()): il suo tratto sullo
                           sviluppo e `position()`, che ci porta un punto
                           del pezzo piegato (MAP.md D72)
    cutouts:               one list of entities per closed contour added with
                           `add_hole()`/`add_inner()` (MAP.md D101): the same
                           dicts that are in `entities`
    sides:                 one FlatSide per wall (only from BentPanel.develop()):
                           `point()` carries a point of the folded part here
    warnings:              design errors found while developing, e.g. two lips
                           that overlap once folded (MAP.md D105)
    """
    entities: List[Dict[str, Any]]
    label: str = ""
    meta: Dict[str, Any] = field(default_factory=dict)
    reference_entities: List[Dict[str, Any]] = field(default_factory=list)
    # una BendResult per piega — popolata solo da BentProfile.develop(),
    # vuota per Cone / Cylinder (vedi snapbend/core/bend.py)
    bends: List[Any] = field(default_factory=list)
    # una FlatFlange per flangia — come `bends`, solo da BentProfile.develop()
    flanges: List[Any] = field(default_factory=list)
    cutouts: List[List[Dict[str, Any]]] = field(default_factory=list)
    sides: List[Any] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Features added by the caller (MAP.md D101): snapbend applies them,
    # which ones and where is the caller's choice
    # ------------------------------------------------------------------

    def add_hole(self, center: Tuple[float, float], diameter: float) -> "FlatGeometry":
        """
        Adds a round hole (role "hole") at `center`, in the coordinates of
        `entities`; on a bent part `flanges[i].position()` gives the one
        along the development. Mutates and returns this object.

        It stays a hole at any diameter: the caller said so. That it lies in
        the material is checked on export, see `to_topo_result()`.
        """
        if not (math.isfinite(diameter) and diameter > 0):
            raise ValueError(f"diameter must be a positive number, got {diameter!r}.")
        x, y = float(center[0]), float(center[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f"center must be finite, got {center!r}.")
        return self._add_cutout(
            [{"type": "circle", "center": (x, y), "radius": diameter / 2.0}], "hole")

    def add_inner(self, entities: List[Dict[str, Any]]) -> "FlatGeometry":
        """
        Adds one closed inner contour (role "inner"), in the schema and the
        coordinates of `entities`; a role already in the dicts is replaced.
        The dicts are copied. Mutates and returns this object.

        That it is closed and lies in the material is checked on export, see
        `to_topo_result()`.
        """
        if not entities:
            raise ValueError("an inner contour needs at least one entity.")
        return self._add_cutout(entities, "inner")

    def chamfer_corners(
        self, size: float, corners: Optional[List[Tuple[float, float]]] = None,
    ) -> "FlatGeometry":
        """
        Chamfers corners of the outer, `size` mm along each side (MAP.md
        D102). `corners` are points in the coordinates of `entities`; `None`
        is every corner, and only on an outer still as generated. Mutates and
        returns this object; on a bent part writes `net_width_first` and
        `net_width_last` in `meta`.

        Raises ValueError, and changes nothing, if a point is not a corner
        between two straight sides, or the cut is longer than a side or
        reaches a bend line.
        """
        from .corners import cut_flat_geometry
        cut_flat_geometry(self, size, corners, rounded=False)
        return self

    def round_corners(
        self, radius: float, corners: Optional[List[Tuple[float, float]]] = None,
    ) -> "FlatGeometry":
        """Like `chamfer_corners()`, with an arc of `radius` tangent to the
        two sides."""
        from .corners import cut_flat_geometry
        cut_flat_geometry(self, radius, corners, rounded=True)
        return self

    def _add_cutout(self, entities: List[Dict[str, Any]], role: str) -> "FlatGeometry":
        cutout = [{**entity, "role": role} for entity in entities]
        self.entities.extend(cutout)
        self.cutouts.append(cutout)
        return self

    # ------------------------------------------------------------------
    # Integrazione con topo — deleghe sottili a snapbend/io/dxf.py, che è
    # l'unico modulo a importare topo (lazy). Questo file resta pulito.
    # ------------------------------------------------------------------

    def to_topo_result(self):
        """
        Traduce questo sviluppo in un Result passando da
        topo.load_geometry() + snapbend.flat.detect_flat() — stesso contratto
        di qualsiasi altra sorgente topo (DXF, PDF, ...).

        The `cutouts` are applied by `snapbend.flat.add_hole` / `add_inner`:
        ValueError if one is not a closed contour, is not wholly inside the
        part, or touches the edge or another cut (MAP.md D101, D103). `to_dxf`
        and `to_json` go through here.
        """
        from ..io.dxf import to_topo_result
        return to_topo_result(self)

    def to_json(
        self,
        path: str,
        grade: Optional[str] = None,
        quantity: Optional[int] = None,
        extra=None,
    ):
        """
        Scrive il JSON del pezzo dallo stesso Result in memoria di `to_dxf`
        (MAP.md D82). Spessore da `.meta`; `grade` è il grado (es.
        "S275JR"), se non dato `meta["grade"]`, poi "N/D". `quantity` = pezzi
        interi (se non dato `meta["quantity"]`, poi 1), nel JSON moltiplicata
        per `meta["split"]` (D83, D96). Vedi `snapbend.io.dxf.to_json`.
        """
        from ..io.dxf import to_json
        return to_json(self, path, grade=grade, quantity=quantity, extra=extra)

    def to_dxf(
        self,
        path: str,
        annotate: bool = True,
        show_margin_reference: bool = False,
    ):
        """
        Scrive lo sviluppo su file DXF via topo_dxf.to_dxf() — layer/colori
        coerenti col resto dell'output topo.

        annotate:               blocco di testo con i valori di `.meta`,
                                 layer "Notes" — riferimento in officina, non
                                 fa parte della geometria di taglio
        show_margin_reference:   default False (opt-in). Se True e c'è un
                                 margine di saldatura, disegna il contorno
                                 completo del foglio pieno (prima del
                                 margine) tratteggiato sul layer
                                 "MarginReference" — solo riferimento, mai
                                 geometria di taglio
        """
        from ..io.dxf import to_dxf
        return to_dxf(
            self, path, annotate=annotate,
            show_margin_reference=show_margin_reference,
        )
