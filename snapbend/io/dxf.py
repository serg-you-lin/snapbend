"""
snapbend/io/dxf.py
-----------------
Export di un FlatGeometry (snapbend.model.geometry) su file DXF, via topo.
Unico modulo di `snapbend` che importa topo — e lo fa lazy: se topo non è
installato, il resto del pacchetto (calcolo dello sviluppo) funziona
comunque; solo queste funzioni sollevano ImportError.

`FlatGeometry.to_topo_result()`/`.to_dxf()` sono deleghe sottili a queste
due funzioni: da fuori si continua a chiamare `flat.to_dxf(...)`, il corpo
vive qui per tenere lo strato `model` pulito da topo.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any, Dict, List, Optional, TYPE_CHECKING
import topo_dxf

if TYPE_CHECKING:
    from ..model.geometry import FlatGeometry
    from ..model.section import FlangeQuote, Section


def _load_entities(entities: list, source_path: str):
    """
    `topo.load_geometry(entities)`, and the entities of type "parabola" it does
    not know: they go in as `topo.primitives.ParabolaSeg` (MAP.md D112).
    """
    import topo

    doc = topo.load_geometry([e for e in entities if e["type"] != "parabola"], source_path=source_path)
    edges = [edge for e in entities if e["type"] == "parabola"
             for edge in topo.load_segments(
                 [topo.primitives.ParabolaSeg(e["vertex"], e["focus"], e["start_param"], e["end_param"])],
                 role=e.get("role") or "unknown").edges]
    return replace(doc, edges=[*doc.edges, *edges]) if edges else doc


def to_topo_result(flat: "FlatGeometry"):
    """
    Traduce `flat` in un Result passando da topo.load_geometry() +
    snapbend.flat.detect_flat() — stesso contratto di qualsiasi altra
    sorgente topo (DXF, PDF, ...).

    The role "outer" is not passed on: topo gives an inner the explicit role
    of the contour around it, so an inner would come out as "outer"; without
    it the outermost contour is the outer by position (MAP.md D101). The
    `cutouts` are not read back but added to the result, like on any part
    (`snapbend.flat.add_hole` / `add_inner`, MAP.md D103).
    """
    try:
        import topo
    except ImportError as exc:
        raise ImportError(
            "FlatGeometry.to_topo_result()/.to_dxf() richiedono il "
            "pacchetto 'topo' installato a fianco "
            '(pip install "g-topo[dxf]>=1.2").'
        ) from exc

    added = {id(e) for cutout in flat.cutouts for e in cutout}
    doc = _load_entities(
        [{**e, "role": None} if e.get("role") == "outer" else e
         for e in flat.entities if id(e) not in added],
        source_path=flat.label,
    )
    from ..flat import add_hole, add_inner, detect_flat
    result = detect_flat(doc, features="all", label=flat.label)
    if not result.is_valid:
        raise ValueError(
            f"FlatGeometry '{flat.label}' non valido dopo heal(): "
            + " ".join(result.errors)
        )
    for i, cutout in enumerate(flat.cutouts):
        try:
            if cutout[0]["role"] == "hole":
                add_hole(result, cutout[0]["center"], 2.0 * cutout[0]["radius"])
            else:
                add_inner(result, cutout)
        except ValueError as exc:
            raise ValueError(f"FlatGeometry '{flat.label}': cutouts[{i}]: {exc}") from exc
    return result


def to_dxf(
    flat: "FlatGeometry",
    path: str,
    annotate: bool = True,
    show_margin_reference: bool = False,
):
    """
    Scrive `flat` su file DXF via topo_dxf.to_dxf() — layer/colori coerenti
    col resto dell'output topo.

    annotate:               blocco di testo con i valori di `flat.meta`,
                             layer "Notes" — riferimento in officina, non
                             fa parte della geometria di taglio
    show_margin_reference:   default False (opt-in). Se True e c'è un
                             margine di saldatura, disegna il contorno
                             completo del foglio pieno (prima del margine)
                             tratteggiato sul layer "MarginReference" —
                             solo riferimento, mai geometria di taglio
    """
    import topo
    from ..flat.roles import LAYERS, ROLE_STYLES

    result = to_topo_result(flat)
    doc_out = topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False)

    if annotate and flat.meta:
        _write_meta_block(doc_out, result, flat.label, flat.meta, flat.bends)

    if show_margin_reference and flat.reference_entities:
        _write_reference_lines(doc_out, flat.reference_entities)

    doc_out.saveas(path)
    return doc_out


def to_json(
    flat: "FlatGeometry",
    path: str,
    grade: Optional[str] = None,
    quantity: Optional[int] = None,
    extra=None,
):
    """
    Scrive su file il JSON del pezzo, dallo stesso Result in memoria che
    usa `to_dxf` (MAP.md D82) — stesso contenuto di `detect_flat` +
    `topo.to_json` + `part_fields`.

    Lo spessore viene da `flat.meta["thickness"]` (se > 0, altrimenti resta
    "N/D"); `grade` è il grado (es. "S275JR"), non la chiave di
    calibrazione `material="acciaio"` del generatore, che qui non c'entra.
    `quantity` è il numero di pezzi INTERI; il JSON scrive `quantity * split`
    (MAP.md D83): un cono in due metà uguali sono due pezzi da tagliare per
    ogni cono. Senza `split` in `.meta` (profili, selle) vale 1.
    `grade` e `quantity` non dati si prendono da `meta["grade"]` e
    `meta["quantity"]` del generatore (MAP.md D96); dati qui, vincono.
    `extra`: come in `part_fields`, campi in più per pezzo.

    The header opens with `"generator": "snapbend"` (MAP.md D109): who wrote
    the file is snapbend's to say, `source_format` stays topo's.
    """
    import json

    import topo
    from ..flat.part_fields import NOT_AVAILABLE, part_fields

    meta = flat.meta or {}
    if grade is None:
        grade = meta.get("grade")
    if quantity is None:
        quantity = meta.get("quantity", 1)
    result = to_topo_result(flat)
    thickness = meta.get("thickness") or 0.0
    fields = part_fields(
        grade=grade if grade is not None else NOT_AVAILABLE,
        thickness_mm=thickness if thickness > 0 else NOT_AVAILABLE,
        quantity=quantity * (meta.get("split") or 1), extra=extra,
    )
    data = {"generator": "snapbend", **json.loads(topo.to_json(result, extra=fields))}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return result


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
    import topo
    from ..flat.roles import LAYERS, ROLE_STYLES

    flat = section.section()
    result = to_topo_result(flat)
    doc_out = topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS, allow_invalid=False)

    _write_flange_quotes(doc_out, quotes, section.thickness, quote_clearance)

    if annotate and flat.meta:
        _write_meta_block(doc_out, result, flat.label, flat.meta, flat.bends)

    doc_out.saveas(path)
    return doc_out


def write_part_dxf(
    flat: "FlatGeometry",
    path: str,
    section_flat: Optional["FlatGeometry"] = None,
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
      2. vista in sezione (se `section_flat` è dato — SOLO riferimento:
                           linee/archi disegnati diretti, non passa da
                           topo/snapbend.flat.detect_flat, per non farla scambiare
                           per una seconda parte da tagliare)
      3. header           (se `include_header`: il blocco note di `flat.meta`
                           + `flat.bends` — gli angoli di piega, una riga
                           sola se sono tutti uguali)

    Ogni livello incluso si piazza sotto al precedente di
    `bbox_height + margin`; tutti allineati a sinistra sullo stesso x0
    del taglio — chiamata da `human_layer.export_part()`, non pensata per
    essere usata da sola.
    """
    import topo
    from ..flat.roles import LAYERS, ROLE_STYLES

    result = to_topo_result(flat)
    # Verde SCURO per il layer "SectionView", deliberatamente diverso dal
    # verde di OuterContour (color 3, la sagoma da tagliare): la vista in
    # sezione è solo riferimento, non va scambiata per la parte vera.
    # Un RoleStyle (topo D37, D128) fa creare/colorare il layer a
    # topo_dxf.to_dxf() stesso — non serve farlo a mano dopo su doc_out.
    role_styles = dict(ROLE_STYLES)
    if section_flat is not None:
        role_styles["SectionView"] = topo.RoleStyle(color=(0, 100, 0))
    doc_out = topo_dxf.to_dxf(result, role_styles=role_styles, layers=LAYERS, allow_invalid=False)

    cut_bbox = result.clusters[0].outer.bbox if result.clusters else (0.0, 0.0, 0.0, 0.0)
    x0 = cut_bbox[0]
    y_cursor = cut_bbox[1] - margin

    if section_flat is not None:
        sec_bbox = _entities_bbox(section_flat.entities)
        dx = x0 - sec_bbox[0]
        dy = y_cursor - sec_bbox[3]
        _write_section_view_entities(doc_out, section_flat.entities, dx, dy)
        if quotes:
            if thickness is None:
                raise ValueError("thickness richiesto per disegnare le quote della sezione")
            shifted = [
                replace(q, p0=(q.p0[0] + dx, q.p0[1] + dy), p1=(q.p1[0] + dx, q.p1[1] + dy))
                for q in quotes
            ]
            _write_flange_quotes(doc_out, shifted, thickness, quote_clearance)
        y_cursor = (sec_bbox[1] + dy) - margin

    if include_header and flat.meta:
        _write_text_lines(doc_out, _meta_lines(flat.label, flat.meta, flat.bends), x0, y_cursor)

    doc_out.saveas(path)
    return doc_out


def _entities_bbox(entities: List[Dict[str, Any]]):
    """Bbox degli entity grezzi (linee/archi, schema `FlatGeometry.entities`)
    senza passare da topo. Per gli archi usa il cerchio completo
    (centro±raggio) invece del solo arco spazzato — conservativo (mai
    sottostima), sufficiente per non sovrapporsi nello stacking."""
    xs: List[float] = []
    ys: List[float] = []
    for e in entities:
        if e.get("type") == "line":
            for p in (e["start"], e["end"]):
                xs.append(p[0])
                ys.append(p[1])
        elif e.get("type") == "arc":
            cx, cy = e["center"]
            r = e["radius"]
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def _write_section_view_entities(doc_out, entities: List[Dict[str, Any]], dx: float, dy: float,
                                 layer: str = "SectionView") -> None:
    """Disegna la vista in sezione come linee/archi diretti, traslati di
    (dx, dy) — SOLO riferimento, non passa da topo/snapbend.flat.detect_flat: se lo
    facesse, verrebbe rilevata come una seconda parte da tagliare, che non
    è (stesso principio di `_write_reference_lines`, qui su un layer
    pieno invece che tratteggiato perché non è un fantasma del foglio ma
    un disegno vero da leggere).

    Il layer (verde scuro) è già creato e colorato da `topo_dxf.to_dxf()`
    via `role_styles` (vedi `write_part_dxf`) — qui si scrive solo la
    geometria."""
    msp = doc_out.modelspace()
    attribs = {"layer": layer}
    for entity in entities:
        kind = entity.get("type")
        if kind == "line":
            msp.add_line(
                (entity["start"][0] + dx, entity["start"][1] + dy),
                (entity["end"][0] + dx, entity["end"][1] + dy),
                dxfattribs=attribs,
            )
        elif kind == "arc":
            ccw = entity.get("ccw", True)
            start, end = entity["start_angle"], entity["end_angle"]
            if not ccw:
                start, end = end, start
            cx, cy = entity["center"]
            msp.add_arc(
                center=(cx + dx, cy + dy), radius=entity["radius"],
                start_angle=start, end_angle=end, dxfattribs=attribs,
            )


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

def _meta_lines(label: str, meta: Dict[str, Any], bends: Optional[List[Any]] = None) -> List[str]:
    lines = [label.upper() or "SVILUPPO"] + [
        f"{key} = {value:.3f}" if isinstance(value, float) else f"{key} = {value}"
        for key, value in meta.items()
    ]
    if bends:
        lines += _bend_lines(bends)
    return lines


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


def _write_meta_block(doc_out, result, label: str, meta: Dict[str, Any],
                      bends: Optional[List[Any]] = None) -> None:
    bbox = result.clusters[0].outer.bbox if result.clusters else (0.0, 0.0, 0.0, 0.0)
    x0 = bbox[2] + 30.0
    y0 = bbox[3]
    _write_text_lines(doc_out, _meta_lines(label, meta, bends), x0, y0)


def _write_reference_lines(doc_out, reference_entities: List[Dict[str, Any]]) -> None:
    """
    Disegna il contorno PIENO (prima del margine) — non solo due lati
    sciolti: linee, polilinee e archi, così il contorno tratteggiato si
    richiude/collega intorno alla geometria di taglio reale, invece di
    lasciare due segmenti staccati.
    """
    msp = doc_out.modelspace()
    layer = "MarginReference"

    if "DASHED" not in doc_out.linetypes:
        doc_out.linetypes.new("DASHED", dxfattribs={
            "description": "Dashed __ __ __", "pattern": "A,.5,-.25",
        })
    if layer not in doc_out.layers:
        doc_out.layers.new(layer, dxfattribs={"color": 8, "linetype": "DASHED"})

    attribs = {"layer": layer, "linetype": "DASHED", "color": 8}

    for entity in reference_entities:
        kind = entity.get("type")
        if kind == "line":
            msp.add_line(entity["start"], entity["end"], dxfattribs=attribs)
        elif kind == "polygon":
            msp.add_lwpolyline(entity["points"], close=True, dxfattribs=attribs)
        elif kind == "circle":
            msp.add_circle(entity["center"], entity["radius"], dxfattribs=attribs)
        elif kind == "arc":
            ccw = entity.get("ccw", True)
            start, end = entity["start_angle"], entity["end_angle"]
            if not ccw:
                start, end = end, start
            msp.add_arc(
                center=entity["center"], radius=entity["radius"],
                start_angle=start, end_angle=end, dxfattribs=attribs,
            )
