"""
snapbend/flat/detect.py
-----------------------
`detect_flat()`: la lettura di processo di un pezzo piano visto dalla sua
faccia (file di taglio / sviluppo) — fori, pieghe, incisioni, sopra il
risultato di `topo.heal()`. Arrivato da topo (topo MAP.md D88).
"""

from __future__ import annotations

import dataclasses
import math

from typing import List, Optional

import topo
from .roles import HOLE, COUNTERSINK, THREADED_HOLE, BEND, ENGRAVE, MARKING, INVALID, is_structural
from .features import (
    BendingLine,
    ClassifiedEntity,
    Engraving,
    HOLE_TYPE_PLAIN,
    HOLE_TYPE_COUNTERSINK,
    HOLE_TYPE_THREADED,
)
from .holes import is_threaded_hole
from .sheet import FlatSheet
from .thresholds import HOLE_DIAMETER_THRESHOLD
from .topo_gaps import TOUCH, drop_clusters, near

# Tolleranza per raggruppare le bending line collineari in un'unica piega
# logica. Era `_BENDING_GROUP_TOLERANCE` su `Cluster.summary` prima del
# refactor detect-overlay — `describe_features()` ha preso il posto di quella
# property (MAP.md D8, D44).
_BENDING_GROUP_TOLERANCE = 0.1


# Ruoli che detect_flat() sa collocare come feature di un cluster. Un proxy con un
# ruolo deciso ma fuori da qui — frame, title_block, o uno slug di un
# consumatore — è arredo del disegno: heal() l'ha messo in `loose` e detect_flat() ce
# lo lascia, geometria e ruolo intatti (D27, D30). Prima detect_flat() ne faceva un
# ClassifiedEntity scollegato che l'exporter non riscriveva → geometria persa.
_DETECT_KNOWN_ROLES = frozenset({
    HOLE,
    COUNTERSINK,
    THREADED_HOLE,
    ENGRAVE,
    BEND,
    MARKING,
})


# Lane geometriche attivabili da detect_flat(). `detect_flat(result)` nudo non ne esegue
# nessuna: fa solo la lane dei ruoli assegnati al load (role_rules) + la pulizia topologia.
ALL_FEATURES = frozenset({"holes", "bending", "engrave"})


def _normalize_features(features) -> frozenset:
    """
    Normalizza l'argomento `features` di detect_flat() in un set di stringhe.

    Accetta: None/() → nessuna lane; True o "all"/"*" → tutte;
    una stringa singola ("holes"); un iterabile di stringhe.
    """
    if features is None:
        return frozenset()
    if features is True:
        return ALL_FEATURES
    if isinstance(features, str):
        f = features.strip().lower()
        return ALL_FEATURES if f in ("all", "*") else frozenset({f})
    return frozenset(str(f).strip().lower() for f in features)


def _proxy_pts(proxy) -> list:
    """Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi."""
    return topo.geometry.track_points(getattr(proxy, "segments", []) or [])


def _chord_angle_deg(start, end) -> float:
    """Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso)."""
    return math.degrees(math.atan2(end[1] - start[1], end[0] - start[0])) % 180.0


def _track_length(pts: list) -> float:
    """Lunghezza di una spezzata: somma delle corde."""
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))

_ROLE_TO_HOLE_TYPE = {
    COUNTERSINK:   HOLE_TYPE_COUNTERSINK,
    THREADED_HOLE: HOLE_TYPE_THREADED,
}


def _release_touching_rings(result: topo.Result) -> None:
    """
    An unlabeled `inner` made of straight sides alone that touches the outer is
    no inner contour: it is a ring of non-contour strokes that topo closed by
    itself (a tray: the four bends around the base). It leaves
    `cluster.inners` and its sides go back to `result.loose`, one `OpenCurve`
    each, where the lanes find them like any other loose curve. What lies in it
    rises by one level (`update_tree`). A ring with a curved side is no ring of
    bends: `_mark_invalid_inners` takes it (MAP.md D110). An inner with a role
    of its own (a labeled hole) is not touched.
    """
    for index, cluster in enumerate(result.clusters):
        for ring in list(cluster.inners):
            if ring.depth != 1 or ring.role != topo.model.ContourRole.INNER:
                continue
            if not all(isinstance(s, topo.primitives.LineSeg) for s in ring.segments):
                continue
            if near(ring, cluster.outer) is None:
                continue
            cluster.inners.remove(ring)
            cluster.update_tree()
            result.loose += [
                topo.model.OpenCurve(role=topo.model.ContourRole.UNKNOWN,
                                     segments=[seg], cluster_ref=index)
                for seg in ring.segments
            ]


def _mark_crossing_holes(result: topo.Result) -> None:
    """
    A circle across the edge of a larger part, half in and half out, is a hole
    drawn wrong, not a part: topo reads it as a cluster of its own, being inside
    nothing. It becomes an `Invalid` of that part, reason `inner-crosses-outer`,
    with what lies in it (the bottom of a countersink), and its cluster goes
    away (MAP.md D111). It is no void: how much material it was meant to take
    is unknown, so the area of the part stays the one of its outer. A circle
    that touches the part from outside is a part.
    """
    from .features import Invalid, REASON_INNER_CROSSES_OUTER
    outers = [topo.to_shapely(c.outer) for c in result.clusters]
    hosts = {}       # index of the circle -> index of the part it crosses
    points = []
    for k, cluster in enumerate(result.clusters):
        diameter, center = _circle(cluster.outer)
        if diameter is None:
            continue
        crossed = [h for h, other in enumerate(result.clusters)
                   if h != k and other.outer.area > cluster.outer.area
                   and (outers[h].overlaps(outers[k])
                        or (other.outer.contains(center) and near(cluster.outer, other.outer) is not None))]
        if crossed:
            hosts[k] = max(crossed, key=lambda h: outers[h].intersection(outers[k]).area)
            points.append(center)
    for k, host in hosts.items():
        while host in hosts:        # a circle across a circle across a part
            host = hosts[host]
        for contour in [result.clusters[k].outer, *result.clusters[k].inners]:
            result.clusters[host].add_feature("invalid", Invalid(
                role=INVALID, segments=list(contour.segments), styles=list(contour.styles or []),
                reason=REASON_INNER_CROSSES_OUTER, distance=0.0, void=False,
            ))
        for thing in [*result.loose, *result.texts]:
            if getattr(thing, "cluster_ref", None) == k:
                thing.cluster_ref = host
    if hosts:
        drop_clusters(result, set(hosts))
        result.warnings.append(topo.Diagnostic(
            REASON_INNER_CROSSES_OUTER,
            f"{len(points)} hole(s) across the edge of the part, in the overlay as 'invalid'",
            points=points,
            help="move it inside the part in the drawing, or make it a notch of the outer",
        ))


def _is_countersink_bottom(inner, max_drill_diameter: float) -> bool:
    """
    L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al
    suo padre circolare (entro `_CONCENTRIC_TOLERANCE`) e forabile
    (Ø < `max_drill_diameter`). Un disco più grande nel suo foro tondo è un
    pezzo, non una svasatura: la geometria è la stessa, decide la misura.
    """
    dia, _ = _circle(inner)
    if dia is None or dia >= max_drill_diameter or inner.parent is None:
        return False
    if _circle(inner.parent)[0] is None:
        return False
    groups = topo.geometry.concentric_groups([inner, inner.parent], tolerance=_CONCENTRIC_TOLERANCE)
    return any(len(g.items) == 2 for g in groups)


def _split_islands(result: topo.Result, max_drill_diameter: float) -> None:
    """
    Un inner a profondità pari dentro un foro è materiale staccato: tagliato
    il foro, cade. Diventa l'outer di un cluster nuovo, in fondo a
    `result.clusters`, con i suoi discendenti come inner. topo dà la
    profondità (`update_tree`); "è un pezzo" lo dice snapbend.
    Il fondo di una svasatura resta dov'è (`_is_countersink_bottom`): lo
    legge la lane dei fori. Le curve sciolte tutte dentro l'isola passano al
    suo cluster (`cluster_ref`), come farebbe topo per un outer.
    """
    accepted = (topo.model.ContourRole.UNKNOWN, topo.model.ContourRole.INNER)
    for index in range(len(result.clusters)):
        cluster = result.clusters[index]
        islands = [i for i in cluster.inners
                   if i.depth >= 2 and i.depth % 2 == 0 and i.role in accepted
                   and not _is_countersink_bottom(i, max_drill_diameter)]
        if not islands:
            continue
        island_ids = {id(i) for i in islands}

        def owner(contour):
            # l'isola più vicina che contiene il contorno (lui stesso compreso)
            node = contour
            while node is not None and id(node) not in island_ids:
                node = node.parent
            return node

        owned = {id(i): [] for i in islands}
        kept = []
        for inner in cluster.inners:
            root = owner(inner)
            if root is None:
                kept.append(inner)
            elif root is not inner:
                owned[id(root)].append(inner)
        cluster.inners = kept
        cluster.update_tree()

        # dalla più profonda: una curva dentro due isole annidate va alla più interna
        for island in sorted(islands, key=lambda i: -i.depth):
            island.role = topo.model.ContourRole.OUTER
            result.clusters.append(topo.model.Cluster(island, inners=owned[id(island)]))
            result.clusters[-1].update_tree()
            new_index = len(result.clusters) - 1
            shape = topo.to_shapely(island).buffer(_LABEL_COVER_EPS)
            for curve in result.loose:
                if curve.cluster_ref == index and shape.covers(topo.to_shapely(curve)):
                    curve.cluster_ref = new_index


def _mark_invalid_inners(result: topo.Result, min_distance: Optional[float]) -> None:
    """
    An unlabeled `inner` that touches the outer, or is closer to it than
    `min_distance` mm (`topo.geometry.gap`; None = no limit, the caller's
    choice), becomes an `Invalid` in `cluster.overlay["invalid"]`, reason
    `inner-touches-outer` or `inner-too-close`, and leaves `cluster.inners`: it
    is no hole candidate and is written on the layer `Invalid`. It stays a void
    (`is_void`): the net area does not change. An inner with a role given by
    the caller is not touched. One `Diagnostic` per reason says where.

    The unlabeled contours nested in it (the bottom of a countersink: islands
    are already parts of their own) go with it, on the same layer, and are no
    hole candidates. The void is the innermost one, as in a countersink read as
    a `Hole`: the net area is the same with or without the limit.
    """
    from .features import Invalid, REASON_INNER_TOO_CLOSE, REASON_INNER_TOUCHES_OUTER
    limit = max(min_distance or 0.0, TOUCH)
    points = {REASON_INNER_TOUCHES_OUTER: [], REASON_INNER_TOO_CLOSE: []}
    for cluster in result.clusters:
        close = {}       # id(contour) -> (reason, its distance from the outer)
        for inner in cluster.inners:
            if inner.depth == 1 and inner.role == topo.model.ContourRole.INNER:
                gap = near(inner, cluster.outer, limit)
                if gap is None:
                    continue
                if gap.distance <= TOUCH:
                    reason = REASON_INNER_TOUCHES_OUTER
                elif gap.distance < limit:
                    reason = REASON_INNER_TOO_CLOSE
                else:
                    continue
                close[id(inner)] = (reason, gap.distance)
                points[reason].append(gap.on_a)
        unlabeled = (topo.model.ContourRole.UNKNOWN, topo.model.ContourRole.INNER)
        holders = {id(i.parent) for i in cluster.inners if i.role in unlabeled}
        kept = []
        for inner in cluster.inners:
            ring = inner
            while ring is not None and id(ring) not in close:
                ring = ring.parent
            if ring is None or inner.role not in unlabeled:
                kept.append(inner)
                continue
            reason, distance = close[id(ring)]
            cluster.add_feature("invalid", Invalid(
                role=INVALID, segments=list(inner.segments), styles=list(inner.styles or []),
                reason=reason, distance=distance, void=id(inner) not in holders,
            ))
        cluster.inners = kept
    touching, too_close = points[REASON_INNER_TOUCHES_OUTER], points[REASON_INNER_TOO_CLOSE]
    if touching:
        result.warnings.append(topo.Diagnostic(
            REASON_INNER_TOUCHES_OUTER,
            f"{len(touching)} inner contour(s) on the edge of the part, in the overlay as 'invalid'",
            points=touching,
            help="move it inside the part in the drawing, or make it a notch of the outer",
        ))
    if too_close:
        result.warnings.append(topo.Diagnostic(
            REASON_INNER_TOO_CLOSE,
            f"{len(too_close)} inner contour(s) closer than {min_distance} mm to the outer, "
            f"in the overlay as 'invalid'",
            points=too_close,
            help="detect_flat(result, min_inner_distance=...) with a smaller limit",
        ))


# ---------------------------------------------------------------------------
# API pubblica
# ---------------------------------------------------------------------------

def detect_flat(
    doc:               topo.Document,
    features=None,
    *,
    max_gap:           Optional[float] = None,
    label:             str = "",
    source_file:       str = "",
    max_drill_diameter: float = HOLE_DIAMETER_THRESHOLD,
    bending_tolerance: float = 1.0,
    engrave_tolerance: float = 1.0,
    min_inner_distance: Optional[float] = None,
    thickness:         Optional[float] = None,
    material:          Optional[str] = None,
    grade:             Optional[str] = None,
    quantity:          int = 1,
    calibration="default",
) -> FlatSheet:
    """
    Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo:
    `topo.heal(doc, is_structural=snapbend.flat.is_structural).faces()` e poi
    la classificazione delle feature dentro le parti trovate. L'unico
    ingresso: il predicato strutturale di processo (un foro è un contorno di
    pezzo) lo passa lei, nessuno può dimenticarlo (MAP.md D78).

    Returns a `FlatSheet`; topo's `Result` is its `.result`. A drawing says
    neither `thickness`, `material`, `grade`, `quantity` nor the shop's
    `calibration`: they are the caller's, here or later on the object. So is
    how the bends are made: `FlatSheet.set_bends()`.

    `max_gap`, `label`, `source_file` sono le opzioni di
    `topo.heal` (stessi default). Se il documento non dà parti valide il
    foglio torna comunque, con `is_valid=False`, e le lane non girano.

    `detect_flat(doc)` nudo esegue solo la lane dei ruoli assegnati al load (`role_rules`) e la
    pulizia della topologia: i contorni circolari restano `inners`, nessun
    `Hole`. È il default per il taglio laser (`laser-cutting-default`).

    Le lane geometriche sono opt-in via `features`:
        detect_flat(doc, "holes")           → promozione fori (Ø < max_drill_diameter)
        detect_flat(doc, "all")             → fori + pieghe + incisioni
        detect_flat(doc, {"holes", "bending"})

    `max_drill_diameter` (default `HOLE_DIAMETER_THRESHOLD`, 32.1 mm) è un
    parametro di processo: sotto soglia il contorno circolare è un foro da
    punta, sopra resta un contorno interno.

    `min_inner_distance` (mm, default `None` = nessun limite): un contorno
    interno senza ruolo più vicino di così all'outer diventa un
    `Invalid` in `cluster.overlay["invalid"]` (layer `Invalid`) e non un foro. È la scelta
    del chiamante, snapbend non ne propone una: nessun valore, nessun
    controllo.

    An unlabeled inner that touches the outer needs no limit: with a curved side
    it is always `Invalid`, reason `inner-touches-outer`; made of straight
    sides alone it is read as a ring of bends, back in `loose` (MAP.md D110).
    A circle across the edge is always `Invalid` too, reason
    `inner-crosses-outer`, and no part of its own (MAP.md D111).
    """
    result = topo.heal(_merge_engrave_copies(doc), max_gap=max_gap, label=label,
                       source_file=source_file, is_structural=is_structural).faces()
    if result.is_valid and result.clusters:
        _detect_in_result(
            result, features,
            max_drill_diameter=max_drill_diameter, bending_tolerance=bending_tolerance,
            engrave_tolerance=engrave_tolerance, min_inner_distance=min_inner_distance,
        )
    return FlatSheet(result=result, label=label, thickness=thickness, material=material,
                     grade=grade, quantity=quantity, calibration=calibration)


def _merge_engrave_copies(doc: topo.Document) -> topo.Document:
    """
    Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno
    (`topo.experimental.merge_near_copies`). `heal()` tiene fuori dalla rete
    gli archi con un ruolo e non li fonde (topo D210, D211): senza questo un
    tratto doppio nel file verrebbe inciso e misurato due volte. Gli altri
    archi passano invariati e `doc` non si tocca.
    """
    engrave = [e for e in doc.edges if e.role == ENGRAVE]
    if len(engrave) < 2:
        return doc
    rest = [e for e in doc.edges if e.role != ENGRAVE]
    merged = topo.experimental.merge_near_copies(engrave, distance=topo.precision.SAME_POINT)
    return dataclasses.replace(doc, edges=rest + merged)


def _detect_in_result(
    result:             topo.Result,
    features,
    *,
    max_drill_diameter: float = HOLE_DIAMETER_THRESHOLD,
    bending_tolerance:  float = 1.0,
    engrave_tolerance:  float = 1.0,
    min_inner_distance: Optional[float] = None,
) -> topo.Result:
    """Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna."""
    feats = _normalize_features(features)

    _release_touching_rings(result)
    _mark_crossing_holes(result)
    _split_islands(result, max_drill_diameter)
    _detect_labeled(result)
    _mark_invalid_inners(result, min_inner_distance)
    if "bending" in feats:
        _detect_bending(result, bending_tolerance=bending_tolerance)
    if "engrave" in feats:
        _detect_engrave(result, engrave_tolerance=engrave_tolerance)
    if "holes" in feats:
        _detect_holes(result, max_drill_diameter=max_drill_diameter)
    _drop_hole_copies(result)
    return result


def _drop_hole_copies(result: topo.Result) -> None:
    """
    A circle given twice is one contour in `faces()`, with the copy in
    `loose` (topo D391). When the one kept is a `Hole` the copy leaves
    `loose`, or it would be written beside the hole and cut twice; topo's
    `repeated-contour` warning stays. The ring of a countersink counts too.
    Only copies without a role or with a structural one: an engraving on the
    edge of a hole is an engraving.
    """
    holes = [(h.center, d) for c in result.clusters for h in c.features("holes")
             for d in (h.diameter, h.outer_diameter) if d]

    def is_copy(curve) -> bool:
        if not isinstance(curve, topo.model.ClosedCurve) or not (
                curve.role == topo.model.ContourRole.UNKNOWN or is_structural(curve.role)):
            return False
        dia, center = _circle(curve)
        return dia is not None and any(
            math.dist(center, c) + abs(dia - d) / 2 <= topo.precision.SAME_POINT for c, d in holes)

    result.loose = [curve for curve in result.loose if not is_copy(curve)]


def _in_void(cluster: topo.Cluster, point) -> bool:
    """
    Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio,
    una scantonatura, il vano fra due ali, MAP.md D91), in un foro o un
    invalido (tolti dagli `inners` dalle lane), o in un inner il cui più
    interno che lo contiene ha profondità dispari.
    """
    if not cluster.outer.contains(point):
        return True
    if any(v.contains(point) for v in cluster.overlay_voids):
        return True
    depths = [i.depth for i in cluster.inners if i.contains(point)]
    return bool(depths) and max(depths) % 2 == 1


def bend_groups(cluster: topo.Cluster, bending_lines: list) -> List[list]:
    """
    The strokes of each press stroke. Two on the same straight line are ONE bend
    if there is no material between them: they touch, or a void separates them (a
    hole, MAP.md D53) or the outside of the part (MAP.md D91): the press does them
    in one go. With material between them they are two (MAP.md D80).
    """
    bends: List[list] = []
    for group in topo.geometry.group_collinear_lines(bending_lines, tolerance=_BENDING_GROUP_TOLERANCE):
        ax, ay = group[0].start
        bx, by = group[0].end
        norm = math.hypot(bx - ax, by - ay) or 1.0
        ux, uy = (bx - ax) / norm, (by - ay) / norm
        spans = sorted(
            ((*sorted(((l.start[0] - ax) * ux + (l.start[1] - ay) * uy,
                       (l.end[0] - ax) * ux + (l.end[1] - ay) * uy)), l) for l in group),
            key=lambda span: span[:2])
        bends.append([spans[0][2]])
        reach = spans[0][1]
        for lo, hi, line in spans[1:]:
            mid = (reach + lo) / 2
            if (lo - reach > _BENDING_GROUP_TOLERANCE
                    and not _in_void(cluster, (ax + ux * mid, ay + uy * mid))):
                bends.append([])
            bends[-1].append(line)
            reach = max(reach, hi)
    return bends


def describe_features(cluster: topo.Cluster) -> dict:
    """
    Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe
    raggruppate, lunghezza incisioni/marcature. Era `Cluster.summary`
    per intero prima del refactor detect-overlay (MAP.md D8, D44): si è
    spostato qui perché serve le costanti `HOLE_TYPE_*`, che `model/` non può
    importare da `tools/`.

    Non sostituisce `cluster.summary` (property, generica, sempre
    disponibile anche con solo `heal()`): è un livello in più sopra, per chi
    vuole il dettaglio dei tipi che solo topo sa riconoscere. Un tool
    esterno che attacca un suo nome custom a `cluster.overlay` non compare
    qui — compare già in `cluster.summary` come conteggio grezzo.
    """
    holes         = cluster.features("holes")
    bending_lines = cluster.features("bending_lines")
    engrave_lines = cluster.features("engrave_lines")

    from collections import Counter
    htypes = Counter(h.hole_type for h in holes)

    bending_groups = len(bend_groups(cluster, bending_lines))

    marking = cluster.features("marking_entities")

    return {
        "plain_holes_count":    htypes.get(HOLE_TYPE_PLAIN, 0),
        "countersink_count":    htypes.get(HOLE_TYPE_COUNTERSINK, 0),
        "threaded_holes_count": htypes.get(HOLE_TYPE_THREADED, 0),
        "bending_lines":        bending_groups,
        "total_engrave_length": round(
            sum(e.length or 0.0 for e in engrave_lines), 4
        ),
        "total_marking_length": round(
            sum(m.get("length") or 0.0 for m in marking), 4
        ),
    }


# ---------------------------------------------------------------------------
# Step 1 — labeled shapes
# ---------------------------------------------------------------------------

def _bend_strokes(proxy, result: topo.Result) -> list:
    """
    Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento:
    una piega è una retta. `heal` unisce le linee di piega che si toccano agli
    estremi (le quattro pieghe attorno alla base di una vaschetta diventano
    una `ClosedCurve`), una polilinea ne porta più d'uno. Come i lati di un
    anello in `_release_touching_rings` (D76); i tratti sulla stessa retta che
    si toccano restano una piega in `describe_features` (D80). Un segmento non
    dritto non è una piega: resta in `loose`, con un avviso. Le altre curve
    tornano com'erano.
    """
    if proxy.role != BEND:
        return [proxy]
    segments = list(proxy.segments)
    if isinstance(proxy, topo.model.OpenCurve) and len(segments) == 1 \
            and isinstance(segments[0], topo.primitives.LineSeg):
        return [proxy]
    strokes = []
    for seg in segments:
        if not isinstance(seg, topo.primitives.LineSeg):
            result.warnings.append(topo.Diagnostic(
                "bend-not-straight",
                f"bend piece {type(seg).__name__} is not straight, left in result.loose",
                points=topo.geometry.track_points([seg])[:1],
            ))
        strokes.append(topo.model.OpenCurve(BEND, [seg], styles=list(proxy.styles[:1]),
                                            cluster_ref=proxy.cluster_ref))
    return strokes


def _warn_open_hole(curve, result: topo.Result) -> None:
    """An open curve with a hole role is no hole: it stays in `loose`, with a
    warning. Not the arc of a thread, which is open by nature."""
    if isinstance(curve, topo.model.ClosedCurve):
        return
    if curve.role == THREADED_HOLE and all(
            isinstance(s, topo.primitives.CircleSeg) for s in curve.segments):
        return
    result.warnings.append(topo.Diagnostic(
        "open-hole",
        f"open curve with role {topo.model.role_str(curve.role)}, left in result.loose",
        points=_proxy_pts(curve)[:1],
    ))


def _detect_labeled(result: topo.Result) -> None:
    classified_ids = set()

    result.loose = [s for p in result.loose for s in _bend_strokes(p, result)]
    for proxy in result.loose:
        if proxy.role == topo.model.ContourRole.UNKNOWN:
            continue
        if proxy.role not in _DETECT_KNOWN_ROLES:
            # Arredo del disegno o ruolo di un consumatore: resta in `loose`,
            # geometria e ruolo intatti, riscritto in output (D27, D30).
            continue
        if is_structural(proxy.role):
            # a hole is a contour of a cluster, read below: here there are
            # only open curves and copies (topo D391, D392)
            _warn_open_hole(proxy, result)
            continue

        is_closed = isinstance(proxy, topo.model.ClosedCurve)

        if proxy.role == ENGRAVE:
            placed = (
                _handle_engrave_closed_loose(proxy, result) if is_closed
                else _handle_engrave_open(proxy, result)
            )
            if placed:
                classified_ids.add(id(proxy))
            continue

        if is_closed:
            work_type = topo.model.role_str(proxy.role)
            data = _extract_data_from_source(work_type, proxy)
            rep  = data.pop("representative_point", None)
            ce = ClassifiedEntity(
                work_type=work_type,
                confidence=1.0,
                source="labeled",
                data=data,
                representative_point=rep,
                curve=proxy,
            )
            if _assign_to_part(ce, result):
                classified_ids.add(id(proxy))
            continue

        work_type = topo.model.role_str(proxy.role)
        data = _extract_data(proxy, work_type)
        if proxy.role == BEND and "start" not in data:
            continue   # non dritta: avvisata da `_bend_strokes`, resta in loose
        rep  = data.pop("representative_point", None)
        ce   = ClassifiedEntity(
            work_type=work_type,
            confidence=1.0,
            source="labeled",
            data=data,
            representative_point=rep,
            curve=proxy if len(_proxy_pts(proxy)) >= 2 else None,
        )
        if _assign_to_part(ce, result):
            classified_ids.add(id(proxy))

    result.loose = [
        p for p in result.loose if id(p) not in classified_ids
    ]

    _LABELED_HOLE_ROLES = (
        HOLE, COUNTERSINK, THREADED_HOLE,
    )

    for cluster in result.clusters:
        remaining = []
        for inner in cluster.inners:
            # Lane dei ruoli assegnati al load: un contorno con ruolo foro
            # assegnato da role_rules diventa un Hole a prescindere dai
            # `features` richiesti (D15).
            if inner.role in _LABELED_HOLE_ROLES:
                cluster.add_feature("holes", _labeled_hole_from_contour(inner))
                continue

            if inner.role == topo.model.ContourRole.UNKNOWN or topo.model.is_structural_role(inner.role):
                remaining.append(inner)
                continue

            if inner.role not in _DETECT_KNOWN_ROLES:
                # Ruolo di un consumatore su un loop interno: topo non lo
                # classifica, resta un inner del cluster (D27, D30).
                remaining.append(inner)
                continue

            if inner.role == ENGRAVE:
                _handle_engrave_closed(inner, cluster)
                continue

            work_type = topo.model.role_str(inner.role)
            data = _extract_data_from_source(work_type, inner)
            rep  = data.pop("representative_point", None)
            ce = ClassifiedEntity(
                work_type=work_type,
                confidence=1.0,
                source="labeled",
                data=data,
                representative_point=rep,
                curve=inner,
            )
            if not _assign_to_part(ce, result):
                remaining.append(inner)
        cluster.inners = remaining


# ---------------------------------------------------------------------------
# Step 2 — bending geometrico
# ---------------------------------------------------------------------------

# Di quanto si prolunga una candidata piega ai due capi prima di vedere se
# taglia il pezzo (snapbend MAP.md D52).
_BEND_REACH = 1.0

# Due tratti stanno sulla stessa retta se la distanza fra le rette è meno di
# _BEND_LINE_OFFSET (mm); l'angolo lo decide topo.
_BEND_LINE_OFFSET = 0.1


def _bending_line(cluster, start, end, length, source="geometric"):
    return BendingLine(
        role=BEND,
        start=tuple(start[:2]),
        end=tuple(end[:2]),
        length=length,
        angle_deg=_chord_angle_deg(start, end),
        cluster_label=cluster.label,
        source=source,
        confidence=0.9,
    )


def _detect_bending(result: topo.Result, bending_tolerance: float = 1.0) -> None:
    """
    Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di
    `_BEND_REACH`). Se un vuoto la interrompe,
    i tratti sulla stessa retta separati solo da vuoti valgono come una
    piega: la retta che li unisce deve attraversare il pezzo, e sul layer
    vanno i tratti disegnati (snapbend MAP.md D53).

    A line with another role assigned by the caller is no candidate (D108).
    """
    leftovers: dict = {}   # id(cluster) -> [(start, end, proxy)]

    for proxy in list(result.loose):
        if proxy.cluster_ref is None or proxy.role not in (topo.model.ContourRole.UNKNOWN, BEND):
            continue
        pts = _proxy_pts(proxy)
        if len(pts) != 2:   # una retta ha due punti (topo D176)
            continue
        length = _track_length(pts)
        if length < bending_tolerance:
            continue

        cluster = result.clusters[proxy.cluster_ref]
        if topo.geometry.splits_contour(cluster.outer, pts[0], pts[-1], reach=_BEND_REACH):
            result.promote(proxy, cluster, "bending_lines",
                           item=_bending_line(cluster, pts[0], pts[-1], length))
        else:
            leftovers.setdefault(id(cluster), []).append((pts[0], pts[-1], proxy))

    for cluster in result.clusters:
        pieces = leftovers.get(id(cluster))
        if not pieces or not cluster.inners:
            continue
        voids = [i for i in cluster.inners if i.depth % 2]
        runs = topo.geometry.bridged_runs([p[:2] for p in pieces], voids,
                            tolerance=_BEND_LINE_OFFSET)
        for run in runs:
            if not topo.geometry.splits_contour(cluster.outer, run.start, run.end, reach=_BEND_REACH):
                continue
            for proxy in (pieces[j][2] for j in run.members):
                pts = _proxy_pts(proxy)
                # `promote` toglie la linea da `loose`: to_dxf non la scrive
                # due volte (una come piega, una come curva sciolta)
                result.promote(proxy, cluster, "bending_lines", item=_bending_line(
                    cluster, pts[0], pts[-1], _track_length(pts)))


# ---------------------------------------------------------------------------
# Step 3 — promozione fori
# ---------------------------------------------------------------------------

_CONCENTRIC_TOLERANCE = 1.0   # mm — distanza max fra i centri per un countersink


def _detect_holes(result: topo.Result, max_drill_diameter: float = HOLE_DIAMETER_THRESHOLD) -> None:
    """
    Lane geometrica: promuove a `Hole` i contorni interni circolari.

    heal() non produce più `Hole` (D15): consegna solo l'albero di contenimento
    con `cluster.inners` piatto. Qui:
      - coppie concentriche (cerchio piccolo dentro cerchio grande) → countersink
        (il piccolo diventa `Hole`, l'anello grande viene assorbito);
      - contorni circolari con Ø < `max_drill_diameter` → foro (plain / threaded);
      - Ø >= `max_drill_diameter` → restano `Contour` in `cluster.inners`.
    """
    arcs = _result_arcs(result)
    for cluster in result.clusters:
        _promote_geometric_holes(cluster, arcs, max_drill_diameter)


def _result_arcs(result: topo.Result) -> list[topo.primitives.CircleSeg]:
    """
    Ogni arco del risultato: ogni curva è contorno di un cluster o sta in
    `loose` (topo D137), quindi gli archi sono tutti lì. Le creste dei
    filetti, archi aperti, stanno in `loose`.
    """
    curves = [c.outer for c in result.clusters]
    curves += [i for c in result.clusters for i in c.inners]
    curves += result.loose
    return [s for cv in curves for s in cv.segments
            if isinstance(s, topo.primitives.CircleSeg) and not s.full]


def _circle(contour) -> tuple[Optional[float], Optional[tuple]]:
    """(diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`,
    altrimenti (None, None). Misura esatta dalle primitive, non dal bounding box
    del poligono discretizzato (MAP.md D66)."""
    shape = topo.geometry.contour_shape(contour)
    if shape is None or shape.kind != "circle":
        return None, None
    return shape.diameter, shape.center


def _circular_inners(cluster: topo.Cluster) -> list:
    """(contour, diameter, center) per ogni inner geometricamente circolare."""
    out = []
    for c in cluster.inners:
        if c.role not in (topo.model.ContourRole.UNKNOWN, topo.model.ContourRole.INNER):
            continue
        dia, ctr = _circle(c)
        if dia is not None:
            out.append((c, dia, ctr))
    return out


def _promote_geometric_holes(cluster: topo.Cluster,
                             arcs: list[topo.primitives.CircleSeg],
                             max_drill_diameter: float) -> None:
    circ = _circular_inners(cluster)
    if not circ:
        return

    swallowed: set = set()      # id(contour) degli anelli esterni di countersink
    promoted:  dict = {}        # id(contour) -> Hole

    # --- countersink: nel gruppo concentrico (topo D91) ogni cerchio si
    #     accoppia col più piccolo dei cerchi più grandi ancora liberi ---
    by_id = {id(c): (c, d, ctr) for c, d, ctr in circ}
    for group in topo.geometry.concentric_groups([c for c, _, _ in circ], tolerance=_CONCENTRIC_TOLERANCE):
        members = [by_id[id(c)] for c in group.items]
        for i, (inner_c, inner_d, inner_ctr) in enumerate(members):
            if id(inner_c) in swallowed:
                continue
            outer = next((m for m in members[i + 1:]
                          if m[1] > inner_d and id(m[0]) not in swallowed
                          and topo.to_shapely(m[0]).contains(topo.to_shapely(inner_c))), None)
            if outer is None:
                continue
            swallowed.add(id(outer[0]))
            promoted[id(inner_c)] = _hole_from_contour(
                inner_c, inner_d, inner_ctr,
                hole_type=HOLE_TYPE_COUNTERSINK, confidence=0.85,
                geometric_hint="countersink", outer_diameter=outer[1],
            )

    # --- fori piatti / filettati ---
    for c, dia, ctr in circ:
        if id(c) in promoted or id(c) in swallowed:
            continue
        if dia >= max_drill_diameter:
            continue    # sopra la capacità di foratura → resta contorno interno
        threaded = is_threaded_hole(
            center=ctr, radius=dia / 2, all_arcs=arcs,
        )
        promoted[id(c)] = _hole_from_contour(
            c, dia, ctr,
            hole_type=HOLE_TYPE_THREADED if threaded else HOLE_TYPE_PLAIN,
            confidence=0.80 if threaded else 1.0,
        )

    if not promoted and not swallowed:
        return

    new_inners = []
    for c in cluster.inners:
        if id(c) in swallowed:
            continue
        hole = promoted.get(id(c))
        if hole is not None:
            cluster.add_feature("holes", hole)
        else:
            new_inners.append(c)
    cluster.inners = new_inners


def _hole_from_contour(contour, diameter, center, *, hole_type, confidence,
                       geometric_hint="", outer_diameter=None):
    from .features import Hole
    return Hole(
        role=HOLE,
        segments=list(getattr(contour, "segments", []) or []),
        styles=list(getattr(contour, "styles", []) or []),
        diameter=diameter,
        center=center,
        hole_type=hole_type,
        geometric_hint=geometric_hint,
        confidence=confidence,
        source="geometric",
        outer_diameter=outer_diameter,
    )


def _labeled_hole_from_contour(contour):
    """`Contour` con ruolo foro da role_rules → `Hole(source="labeled")`."""
    from .features import Hole

    dia, ctr = _circle(contour)
    hole_type = _ROLE_TO_HOLE_TYPE.get(contour.role, HOLE_TYPE_PLAIN)
    return Hole(
        role=contour.role,
        segments=list(getattr(contour, "segments", []) or []),
        styles=list(getattr(contour, "styles", []) or []),
        diameter=dia or 0.0,
        center=ctr or (0.0, 0.0),
        hole_type=hole_type,
        confidence=1.0,
        source="labeled",
    )


# ---------------------------------------------------------------------------
# Step — inferenza engrave (PLACEHOLDER)
# ---------------------------------------------------------------------------

def _detect_engrave(result: topo.Result, engrave_tolerance: float = 1.0) -> None:
    """
    Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA.

    Stesso pattern di `_detect_holes` / `_detect_bending`: le incisioni con
    ruolo esplicito (role_rules) sono già state promosse da `_detect_labeled`
    con `source="labeled"`. Qui si guarda ciò che è rimasto non etichettato —
    `cluster.inners` con role UNKNOWN e `result.loose` — e si promuove a
    `Engraving(source="geometric")` quello che geometricamente È un'incisione,
    es.:
      - inner contour costituito da due polilinee ~parallele a distanza
        < engrave_tolerance → traccia di incisione, non un inner/foro
      - coppie di segmenti aperti ravvicinati e paralleli in `loose`

    Finché è un placeholder non muta nulla.
    """
    return


# ---------------------------------------------------------------------------
# Engrave handlers
# ---------------------------------------------------------------------------

def _engraving_from_open(proxy, cluster_label: str = "",
                         source: str = "labeled", confidence: float = 1.0) -> Engraving:
    pts = _proxy_pts(proxy)
    return Engraving(
        role=ENGRAVE,
        segments=list(getattr(proxy, "segments", []) or []),
        styles=list(getattr(proxy, "styles", []) or []),
        length=round(_track_length(pts), 4),
        pts=pts,
        cluster_label=cluster_label,
        source=source,
        confidence=confidence,
    )


def _engraving_from_closed(curve, cluster_label: str = "",
                           source: str = "labeled", confidence: float = 1.0) -> Engraving:
    return Engraving(
        role=ENGRAVE,
        segments=list(curve.segments or []),
        styles=list(curve.styles or []),
        length=round(_perimeter(curve), 4),
        pts=curve.points(),
        closed=True,
        cluster_label=cluster_label,
        source=source,
        confidence=confidence,
    )


def _handle_engrave_open(proxy: topo.model.OpenCurve, result: topo.Result) -> bool:
    """
    Una traccia engrave aperta va al cluster che la contiene
    (`proxy.cluster_ref`, topo D137) → cluster.engrave_lines (ritorna True).
    Fuori da ogni cluster → resta in `loose`: è geometria orfana come ogni
    altra entità che non sta dentro un outer (ritorna False).
    """
    if proxy.cluster_ref is None:
        return False
    cluster = result.clusters[proxy.cluster_ref]
    cluster.add_feature(
        "engrave_lines", _engraving_from_open(proxy, cluster_label=cluster.label)
    )
    return True


def _handle_engrave_closed_loose(proxy, result: topo.Result) -> bool:
    """
    Come _handle_engrave_open ma per una traccia engrave già chiusa
    (CIRCLE / SPLINE chiusa su layer engrave).
    """
    if proxy.cluster_ref is None:
        return False
    cluster = result.clusters[proxy.cluster_ref]
    cluster.add_feature("engrave_lines", _engraving_from_closed(
        proxy, cluster_label=cluster.label))
    return True


def _handle_engrave_closed(inner, cluster: topo.Cluster) -> None:
    cluster.add_feature("engrave_lines", _engraving_from_closed(
        inner, cluster_label=cluster.label))


# ---------------------------------------------------------------------------
# Assegnazione al cluster contenitore
# ---------------------------------------------------------------------------

_LABEL_COVER_EPS = 1e-3  # mm — precisione geometrica, non tolleranza utente (v. MAP.md D54)


def _belongs_to_cluster(ce: ClassifiedEntity, cluster: topo.Cluster) -> bool:
    """
    Un'entità aperta (marking/bending) appartiene al cluster se la sua
    geometria INTERA è coperta dal contorno outer — non solo un punto
    rappresentativo: quello fallisce per costruzione su un'entità che giace
    esattamente sul bordo, il caso comune di una piega o una marcatura
    tracciata proprio sul lato del pezzo. Il buffer è una domanda fra due
    geometrie: passa da `topo.to_shapely` (topo D168).
    """
    if isinstance(ce.curve, topo.model.OpenCurve):
        return topo.to_shapely(cluster.outer).buffer(_LABEL_COVER_EPS).covers(topo.to_shapely(ce.curve))
    probe = _probe_point(ce)
    return probe is not None and cluster.outer.contains(probe)


def _assign_to_part(ce: ClassifiedEntity, result: topo.Result) -> bool:
    """
    Scrive `ce` nel cluster che la contiene; False se nessuno la contiene:
    allora la curva da cui viene resta dov'era in `result` (loose o inner),
    così niente sparisce dal risultato di topo (topo D137).
    """
    work_type = ce.work_type.lower()

    # il più interno che la contiene: un'isola sta dentro l'outer della
    # piastra da cui è stata staccata (`_split_islands`)
    owners = [c for c in result.clusters if _belongs_to_cluster(ce, c)]
    for cluster in sorted(owners, key=lambda c: topo.to_shapely(c.outer).area)[:1]:
        if work_type == "bending":
            cluster.add_feature(
                "bending_lines", _bending_line_from_data(ce.data, cluster.label)
            )

        _write_entity(ce, cluster)
        return True

    result.warnings.append(topo.Diagnostic(
        "shape-outside-clusters",
        f"{ce.work_type} shape (source={ce.source}) is in no cluster, left in result.loose",
        points=[ce.representative_point] if ce.representative_point else (),
    ))
    return False


def _write_entity(ce: ClassifiedEntity, cluster: topo.Cluster) -> None:
    """
    I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è
    già un `BendingLine` in `bending_lines` (scritto da `_assign_to_part`).
    `Cluster.custom` non esiste più in topo: l'overlay è il posto.
    """
    work_type = ce.work_type.lower()
    if work_type == "bending":
        return
    cluster.add_feature(f"{work_type}_entities", {
        **ce.data,
        "confidence": ce.confidence,
        "source":     ce.source,
    })


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _probe_point(ce: ClassifiedEntity) -> Optional[tuple]:
    if ce.representative_point is not None:
        return ce.representative_point
    return _centroid(ce.curve) if isinstance(ce.curve, topo.model.ClosedCurve) else None


def _centroid(curve) -> Optional[tuple]:
    """Baricentro esatto della curva chiusa; None se non racchiude area."""
    try:
        return curve.centroid
    except ValueError:
        return None


def _perimeter(curve) -> float:
    return sum(topo.geometry.segment_length(s) for s in curve.segments)


def _extract_data(proxy: topo.model.OpenCurve, work_type: str) -> dict:
    work_type = work_type.lower()
    pts = _proxy_pts(proxy)
    length = _track_length(pts)

    if len(pts) >= 2:
        rep = (
            sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts),
        )
    else:
        rep = pts[0] if pts else None

    if work_type == "bending" and len(pts) == 2:
        start = pts[0]
        end   = pts[-1]
        return {
            "start":                start,
            "end":                  end,
            "length":               round(length, 4),
            "angle_deg":            round(_chord_angle_deg(start, end), 4),
            "representative_point": rep,
        }

    if work_type == "marking":
        return {
            "length":               round(length, 4),
            "representative_point": rep,
        }

    return {"representative_point": rep}


def _extract_data_from_source(work_type: str, curve) -> dict:
    """Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti."""
    work_type = work_type.lower()
    rep = _centroid(curve)

    if work_type == "marking":
        length = round(_perimeter(curve), 4)
        return {
            "length":               length,
            "representative_point": rep,
        }

    return {"representative_point": rep}


def _bending_line_from_data(data: dict, cluster_label: str) -> BendingLine:
    start = data["start"]
    end   = data["end"]
    return BendingLine(
        role=BEND,
        start=tuple(start[:2]),
        end=tuple(end[:2]),
        length=data["length"],
        angle_deg=data["angle_deg"],
        cluster_label=cluster_label,
        source="labeled",
        confidence=1.0,
    )