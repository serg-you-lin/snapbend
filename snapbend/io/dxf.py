"""
snapbend/io/dxf.py
------------------
Writing: a `FlatSheet` to DXF and JSON, from a drawing or from a recipe alike;
the section view of a bent part, and both on one sheet.
"""

from __future__ import annotations

import json
import math
from dataclasses import replace
from typing import Any, Dict, List, Optional, TYPE_CHECKING

import topo
import topo_dxf

from ..flat.part_fields import NOT_AVAILABLE, part_fields
from ..flat.roles import LAYERS, ROLE_STYLES

if TYPE_CHECKING:
    from ..flat.sheet import FlatSheet
    from ..model.section import FlangeQuote, Section


def to_dxf(flat: "FlatSheet", path, annotate: bool = True, show_margin_reference: bool = False):
    """See `FlatSheet.to_dxf()`. Returns the document written."""
    doc_out = topo_dxf.to_dxf(flat.result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False)
    if annotate:
        boxes = [cluster.outer.bbox for cluster in flat.clusters] or [(0.0, 0.0, 0.0, 0.0)]
        _write_text_lines(doc_out, _header(flat), max(b[2] for b in boxes) + 30.0, max(b[3] for b in boxes))
    if show_margin_reference and flat.reference:
        _write_reference(doc_out, flat.reference)
    doc_out.saveas(path)
    return doc_out


def to_json(flat: "FlatSheet", path, grade: Optional[str] = None, quantity: Optional[int] = None, extra=None):
    """
    Writes the JSON of the piece: `topo.to_json` with `part_fields`.

    Thickness, grade and quantity are those of the sheet, "N/D" when nobody said
    them; `grade` and `quantity` given here win. `quantity` counts WHOLE parts and
    is written times `meta["split"]` (MAP.md D83): a cone in two equal halves is
    two pieces to cut for each cone. `extra`: more fields for each part, as in
    `part_fields`.

    The header opens with `"generator": "snapbend"` (MAP.md D109): who wrote
    the file is snapbend's to say, `source_format` stays topo's.
    """
    flat.check_quantity()
    grade = grade if grade is not None else flat.grade
    fields = part_fields(
        grade=grade if grade is not None else NOT_AVAILABLE,
        thickness_mm=flat.thickness if flat.thickness is not None else NOT_AVAILABLE,
        quantity=(quantity if quantity is not None else flat.quantity) * (flat.meta.get("split") or 1),
        extra=extra,
    )
    data = {"generator": "snapbend", **json.loads(topo.to_json(flat.result, extra=fields))}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def write_section_dxf(
    section: "Section",
    quotes: List["FlangeQuote"],
    path: str,
    quote_clearance: float = 8.0,
    annotate: bool = True,
):
    """
    Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno
    reale del pezzo PIEGATO (`section.section()`) più una quota per
    flangia — chiamata da `Section.to_dxf()`, non pensata per essere usata
    da sola.

    Ogni quota in `quotes` (`Section.flange_quotes()`) diventa una
    DIMENSION `ezdxf` vera (frecce + linee di richiamo), non solo testo:
    se la flangia ha una faccia esterna coerente, la quota è disegnata
    fuori dal pezzo sul lato di quella faccia col testo "... (esterno)";
    se non ce l'ha (l'anima di una Z/omega, MAP.md D1), resta sulla
    mezzeria col testo che lo dice esplicitamente — è la 3.4: non è mai
    ambiguo da che faccia è presa una quota, perché quando non lo è si
    vede scritto.
    """
    # a view, not a flat piece: read by topo alone
    result = topo.heal(topo.load_segments(section.section()), label=section.name()).faces()
    doc_out = topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False)

    _write_flange_quotes(doc_out, quotes, section.thickness, quote_clearance)

    if annotate:
        box = result.clusters[0].outer.bbox
        _write_text_lines(doc_out, _text_lines(section.name(), section.meta), box[2] + 30.0, box[3])

    doc_out.saveas(path)
    return doc_out


def write_part_dxf(
    flat: "FlatSheet",
    path: str,
    section: Optional[list] = None,
    quotes: Optional[List["FlangeQuote"]] = None,
    thickness: Optional[float] = None,
    include_header: bool = False,
    quote_clearance: float = 8.0,
    margin: float = 20.0,
):
    """
    Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE
    (Fase 3, MAP.md D32) — mai affiancati, un solo asse di offset (Y) da
    gestire per qualunque combinazione di livelli:

      1. taglio          (`flat`, sempre — via topo, come `to_dxf()`)
      2. vista in sezione (se `section` è dato — SOLO riferimento:
                           linee/archi disegnati diretti, non passa da
                           topo/snapbend.flat.detect_flat, per non farla scambiare
                           per una seconda parte da tagliare)
      3. header           (se `include_header`: il blocco note di `to_dxf` — gli angoli di piega, una riga
                           sola se sono tutti uguali)

    Ogni livello incluso si piazza sotto al precedente di
    `bbox_height + margin`; tutti allineati a sinistra sullo stesso x0
    del taglio — chiamata da `human_layer.export_part()`, non pensata per
    essere usata da sola.
    """
    result = flat.result
    # Verde SCURO per il layer "SectionView", deliberatamente diverso dal
    # verde di OuterContour (color 3, la sagoma da tagliare): la vista in
    # sezione è solo riferimento, non va scambiata per la parte vera.
    # Un RoleStyle (topo D37, D128) fa creare/colorare il layer a
    # topo_dxf.to_dxf() stesso — non serve farlo a mano dopo su doc_out.
    role_styles = dict(ROLE_STYLES)
    if section is not None:
        role_styles["SectionView"] = topo.RoleStyle(color=(0, 100, 0))
    doc_out = topo_dxf.to_dxf(result, role_styles=role_styles, layers=LAYERS, allow_invalid=False)

    cut_bbox = result.clusters[0].outer.bbox if result.clusters else (0.0, 0.0, 0.0, 0.0)
    x0 = cut_bbox[0]
    y_cursor = cut_bbox[1] - margin

    if section is not None:
        sec_bbox = topo.Contour.from_segments(section, topo.model.ContourRole.OUTER).bbox
        dx = x0 - sec_bbox[0]
        dy = y_cursor - sec_bbox[3]
        # drawn straight on its layer, not a second part to cut; `role_styles` made it
        _draw(doc_out, [s.translated(dx, dy) for s in section], {"layer": "SectionView"})
        if quotes:
            if thickness is None:
                raise ValueError("thickness richiesto per disegnare le quote della sezione")
            shifted = [
                replace(q, p0=(q.p0[0] + dx, q.p0[1] + dy), p1=(q.p1[0] + dx, q.p1[1] + dy))
                for q in quotes
            ]
            _write_flange_quotes(doc_out, shifted, thickness, quote_clearance)
        y_cursor = (sec_bbox[1] + dy) - margin

    if include_header:
        _write_text_lines(doc_out, _header(flat), x0, y_cursor)

    doc_out.saveas(path)
    return doc_out


def _draw(doc_out, segments: list, attribs: Dict[str, Any]) -> None:
    """Lines and arcs drawn as they are, for reference: never a part to cut."""
    msp = doc_out.modelspace()
    for s in segments:
        if isinstance(s, topo.primitives.LineSeg):
            msp.add_line(s.start, s.end, dxfattribs=attribs)
            continue
        start, end = math.degrees(s.start_angle), math.degrees(s.end_angle)
        if not s.ccw:
            start, end = end, start
        msp.add_arc(center=s.center, radius=s.radius, start_angle=start, end_angle=end, dxfattribs=attribs)


def _write_flange_quotes(doc_out, quotes: List["FlangeQuote"], thickness: float, clearance: float) -> None:
    msp = doc_out.modelspace()
    if "Quotes" not in doc_out.layers:
        doc_out.layers.new("Quotes", dxfattribs={"color": 5})

    for q in quotes:
        p0, p1 = q.p0, q.p1
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        length = math.hypot(dx, dy)
        if length < 1e-9:
            continue

        if q.display_kind == "esterno":
            # p0/p1 sono già sulla faccia esterna: basta un margine di
            # rispetto per non sovrapporre la linea di quota al pezzo.
            nx, ny = -dy / length, dx / length      # normale a sinistra di p0->p1
            sign = 1.0 if q.face == "left" else -1.0
            distance = sign * clearance
            text = f"{q.display_length:.2f} (esterno)"
        else:
            # p0/p1 sono sulla mezzeria: sposta la quota fuori dal
            # materiale (spessore/2) più il margine, da un lato qualunque
            # — non è una faccia, il testo lo dice.
            distance = thickness / 2.0 + clearance
            text = f"{q.display_length:.2f} (a mezzeria — nessuna faccia esterna coerente)"

        dim = msp.add_aligned_dim(
            p1=p0, p2=p1, distance=distance, text=text,
            dxfattribs={"layer": "Quotes"},
        )
        dim.render()


# ---------------------------------------------------------------------------
# Annotazione — solo testo/linee di riferimento, mai geometria di taglio
# ---------------------------------------------------------------------------

def _header(flat: "FlatSheet") -> List[str]:
    """What is known of the piece; nothing at all if nobody said anything."""
    drawn = {id(line.bend) for line in flat.bending_lines}
    bends = [b for b in flat.bends if id(b) in drawn]
    data = {**flat.sheet_data(), **flat.meta}
    return _text_lines(flat.label, data) + (_bend_lines(bends) if bends else []) if data or bends else []


def _text_lines(label: str, data: Dict[str, Any]) -> List[str]:
    return [label.upper() or "SVILUPPO"] + [
        f"{key} = {value:.3f}" if isinstance(value, float) else f"{key} = {value}"
        for key, value in data.items()
    ]


def _bend_lines(bends: List[Any]) -> List[str]:
    """
    Una riga per piega nell'header — gli stessi numeri che dice
    `flat.bends[i]` (angolo, cava, regola), quelli che servono per
    impostare la macchina (MAP.md D45/D46: vale per BentProfile e per
    Cone/Cylinder sfaccettati, stesso BendResult).

    Se tutte le pieghe sono identiche (poligono regolare — il caso
    normale per Cone/Cylinder sfaccettati) esce UNA riga con il
    conteggio, non N righe ripetute uguali.
    """
    def _signature(b):
        return (round(b.angle, 4), b.rule, b.cava, b.k_factor)

    def _describe(b) -> str:
        cava_txt = f", cava {b.cava:g}" if b.cava is not None else ""
        return f"{b.angle:.2f} gradi ({b.rule}{cava_txt})"

    if len({_signature(b) for b in bends}) == 1:
        return [f"{len(bends)} pieghe x {_describe(bends[0])}"]
    return [f"piega {i + 1}: {_describe(b)}" for i, b in enumerate(bends)]


def _write_text_lines(doc_out, lines: List[str], x0: float, y0: float, layer: str = "Notes") -> None:
    if not lines:
        return
    msp = doc_out.modelspace()
    if layer not in doc_out.layers:
        doc_out.layers.new(layer)

    for i, text in enumerate(lines):
        entity = msp.add_text(
            text,
            dxfattribs={
                "height": 5.0 if i == 0 else 3.5,
                "layer": layer,
            },
        )
        entity.set_placement((x0, y0 - i * 8.0))


def _write_reference(doc_out, segments: list) -> None:
    """The whole outline before the margin, dashed around the one to cut."""
    layer = "MarginReference"
    if "DASHED" not in doc_out.linetypes:
        doc_out.linetypes.new("DASHED", dxfattribs={
            "description": "Dashed __ __ __", "pattern": "A,.5,-.25",
        })
    if layer not in doc_out.layers:
        doc_out.layers.new(layer, dxfattribs={"color": 8, "linetype": "DASHED"})
    _draw(doc_out, segments, {"layer": layer, "linetype": "DASHED", "color": 8})
