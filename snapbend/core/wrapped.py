"""
snapbend/core/wrapped.py
------------------------
What `Cone` and `Cylinder` ask of their parameters: diameters, seam, trims.
"""

from __future__ import annotations

from typing import Optional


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
