"""
snapbend/flat/edit/trim.py
--------------------------
Tratteggio delle linee di piega: la piega si disegna a tratti invece che
intera — un tratto attaccato a ogni capo, tratti centrali, vuoti uguali. La
geometria del tratteggio è di topo (`topo.geometry.dash_line`, topo MAP.md
D115); qui c'è il significato: quali linee, con che misure (MAP.md D63).
E l'accorciamento delle pieghe al bordo, quando il chiamante toglie
materiale dall'outer (MAP.md D90).
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Union

import topo

from ..features import BendingLine
from ..sheet import FlatSheet


@dataclass(frozen=True)
class DashPattern:
    """Misure del tratteggio di una piega: `head` sul primo capo, `tail`
    sull'ultimo, `n_middle` tratti lunghi `middle` in mezzo."""
    head:     float
    tail:     float
    middle:   float = 0.0
    n_middle: int   = 0


# Regola del chiamante: dalla piega alle sue misure; None = la piega resta intera.
DashRule = Callable[[BendingLine], Optional[DashPattern]]


_MIN_PIECE = 1e-6   # mm — un pezzo più corto è rumore del taglio, non una piega


def cut_bend(bend: BendingLine, ring: list, keep: str) -> List[BendingLine]:
    """The pieces of `bend` "inside" or "outside" the closed `ring`, one
    `BendingLine` each, without dashes (they were measured on the old axis). The
    same object, alone, if nothing is cut or the bend runs along the border."""
    axis = topo.primitives.LineSeg(start=bend.start, end=bend.end)
    try:
        pieces = topo.geometry.cut_by(axis, ring, keep=keep)
    except ValueError:
        return [bend]
    pieces = [p for p in pieces if math.dist(p.start, p.end) > _MIN_PIECE]
    if len(pieces) == 1 and pieces[0].start == bend.start and pieces[0].end == bend.end:
        return [bend]
    return [dataclasses.replace(bend, start=tuple(p.start), end=tuple(p.end),
                                length=math.dist(p.start, p.end), dashes=[]) for p in pieces]


def clip_bending_lines(flat: FlatSheet) -> FlatSheet:
    """
    Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del
    suo cluster: dopo che il chiamante ha tolto materiale dall'outer (una
    scantonatura a disco, un canale), una piega non attraversa il vuoto
    nuovo (MAP.md D90). Il taglio è di topo (`topo.geometry.cut_by`). Una
    piega che esce più corta diventa la parte rimasta, una che il vuoto
    divide diventa un `BendingLine` per pezzo, una tutta fuori sparisce;
    ognuna con un avviso in `result.warnings` (`bend-shortened`, con i mm
    persi, o `bend-removed`). I tratteggi (`dashes`) di una piega cambiata si
    azzerano: si rifanno con `trim_bending_lines`.

    Muta `flat` in-place (`bending_lines` dei cluster) e lo ritorna.
    """
    result = flat.result
    for cluster in result.clusters:
        lines = cluster.features("bending_lines")
        if not lines:
            continue
        kept = []
        for bl in lines:
            pieces = cut_bend(bl, cluster.outer.segments, "inside")
            kept += pieces
            if len(pieces) == 1 and pieces[0] is bl:
                continue
            lost = bl.length - sum(p.length for p in pieces)
            if pieces:
                result.warnings.append(topo.Diagnostic(
                    "bend-shortened",
                    f"bend of {cluster.label or 'part'} shortened by {lost:.2f} mm to the outer",
                    points=[bl.start, bl.end],
                ))
            else:
                result.warnings.append(topo.Diagnostic(
                    "bend-removed",
                    f"bend of {cluster.label or 'part'} wholly outside the outer, removed",
                    points=[bl.start, bl.end],
                ))
        cluster.overlay.attach("bending_lines", kept)
    return flat


def trim_bending_lines(flat: FlatSheet,
                       pattern: Union[DashPattern, DashRule]) -> FlatSheet:
    """
    Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure
    per tutte, o una regola che le sceglie piega per piega (per esempio dalla
    lunghezza). Il tratteggio parte sempre dall'asse intero (`start`-`end`), quindi
    ripeterlo lo sostituisce, non lo somma. Una piega che i tratti coprono
    tutta, o per cui la regola dà None, resta intera (`dashes` vuoto).

    Muta `flat` in-place (`BendingLine.dashes`) e lo ritorna.
    """
    result = flat.result
    rule = pattern if callable(pattern) else (lambda _bl: pattern)
    for cluster in result.clusters:
        for bl in cluster.features("bending_lines"):
            p = rule(bl)
            dashes = [] if p is None else topo.geometry.dash_line(bl.start, bl.end, p.head, p.tail,
                                                    middle=p.middle, n_middle=p.n_middle)
            bl.dashes = dashes if len(dashes) > 1 else []
    return flat
