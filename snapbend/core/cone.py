"""
snapbend/core/cone.py
--------------------
Sviluppo piano del tronco di cono (settore anulare). Stessa matematica di
`cono.py` (dxf-forge), riscritta come motore parametrico puro — zero
dipendenze, zero DXF: `develop()` ritorna dati, non un file.

Convenzione: i diametri si danno ESTERNI (`top_outer_diameter`,
`bottom_outer_diameter`) oppure INTERNI (`top_inner_diameter`,
`bottom_inner_diameter`) — per ciascun lato uno solo dei due (MAP.md D81).
Lo sviluppo è calcolato sulla fibra media (D_medio = D_esterno - thickness).
L'altezza è quella fra i due cerchi, usata così com'è sulla fibra media.

Orientamento canonico: il settore è costruito simmetrico rispetto all'asse
X, con la bisettrice verso +X — nessuna trasformazione. orientation="vertical"
(default) lo ruota di 90° (bisettrice verso +Y). orientation="horizontal"
tiene la costruzione canonica.

Margine di saldatura (seam_margin): quantità TOTALE, tolta in parti uguali dai due
bordi radiali del settore (metà per lato) — es. seam_margin=2 accorcia lo
sviluppo di 1 mm per lato. È convertito in una riduzione d'angolo usando il
raggio esterno come riferimento (arco ≈ raggio × angolo in radianti): per un
raggio esterno molto più grande del margine — il caso normale — l'errore
introdotto da questa approssimazione è trascurabile.

Sviluppo sfaccettato (faceted=True): invece di un settore curvo da calandra,
approssima il cono con N facce PIANE trapezoidali unite da pieghe a
pressopiega — la stessa idea di un cono/tronco "a spicchi". I due raggi
sviluppati (r_outer/r_inner) restano IDENTICI a quelli della versione
liscia: si dimostra che il lato obliquo di ogni faccetta trapezoidale ha
sempre lunghezza pari alla generatrice, quindi r_outer - r_inner = slant
vale in entrambi i casi. Cambia solo il passo angolare fra i vertici, scelto
in modo che la corda dritta a ciascun raggio (non l'arco) coincida con il
lato reale del poligono inscritto nella circonferenza vera (non in quella
sviluppata) a quel diametro.

Settore parziale (sector_angle/split, MAP.md D46): a differenza di
`Cylinder` (dove 360° è un valore libero, non geometrico), lo sviluppo
"pieno" di un cono è FISSATO dalla sua geometria (`full_angle`,
calcolato da diametri/altezza) — non è un numero a scelta. `sector_angle`
qui è quindi un TETTO su quel valore naturale (deve stare in
`(0, full_angle]`), non un rimpiazzo. `split` è la scorciatoia per il
caso reale — "il cono è troppo grande per farlo da un pezzo solo, lo
facciamo in N pezzi uguali saldati insieme" — `split=2` sviluppa
`full_angle/2`, senza dover calcolare `full_angle` a mano prima.
Alternativo a `sector_angle` esplicito, non combinabile. `seam_margin`
continua a valere com'è, tolto ai due bordi radiali di QUESTO pezzo — è
la giunzione a saldatura fra i pezzi, non cambia parametro passando da
un pezzo intero a un pezzo diviso. Sfaccettato + parziale: `n_facets`
del prisma INTERO, la porzione ne prende una frazione proporzionale
rispetto a `full_angle` (deve tornare un intero, altrimenti errore
esplicito — stesso principio di `Cylinder`).

Raggio e K delle pieghe sfaccettate (MAP.md D45): dalla `calibration`
dell'officina, stessa scaletta di `BentProfile` (misurato -> K per
materiale -> stima DIN 6935) — un giunto sfaccettato è una piega vera,
fatta sulla stessa pressa. `facet_bend_radius`/`facet_k_factor` restano
override espliciti, come `Bend.radius`/`Bend.cava` in `BentProfile`, ma un
valore misurato vince anche su `facet_k_factor` (MAP.md D97).
`develop()` popola `flat.bends` (una `BendResult` per faccetta, tutte
identiche per un poligono regolare) — stessa cosa che fa `BentProfile`
per dire all'operatore come impostare la macchina.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from ..model.geometry import FlatGeometry, polar_point, swap_xy, _check_orientation, resolve_outer_diameter, resolve_seam_gap, check_end_trims, order_meta
from .bend import resolve_calibration, resolve_facet_bend

_TOL = 1e-9

# Quanto le linee di piega del cono sfaccettato si fermano prima del vero
# raggio interno/esterno — vedi commento in _develop_faceted().
_BEND_LINE_INSET = 0.5


def _sector_entities(r_inner: float, r_outer: float, angle: float, role: str = None) -> list:
    """Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi)."""
    a0, a1 = -angle / 2.0, angle / 2.0
    p_inner_1, p_outer_1 = polar_point(r_inner, a0), polar_point(r_outer, a0)
    p_inner_2, p_outer_2 = polar_point(r_inner, a1), polar_point(r_outer, a1)

    def _tag(d: dict) -> dict:
        if role is not None:
            d["role"] = role
        return d

    return [
        _tag({
            "type": "arc", "center": (0.0, 0.0), "radius": r_outer,
            "start_angle": a0, "end_angle": a1, "ccw": True,
        }),
        _tag({"type": "line", "start": p_outer_2, "end": p_inner_2}),
        _tag({
            "type": "arc", "center": (0.0, 0.0), "radius": r_inner,
            "start_angle": a1, "end_angle": a0, "ccw": False,
        }),
        _tag({"type": "line", "start": p_inner_1, "end": p_outer_1}),
    ]


def _faceted_sector_outline(r_inner: float, r_outer: float, vertex_angles: list, role: str) -> list:
    """
    Perimetro del settore sfaccettato fra i vertici dati: N corde esterne, un
    lato radiale, N corde interne (in verso opposto per richiudere il loop),
    l'altro lato radiale. Tutte con lo stesso `role` (bordo di taglio).
    """
    n = len(vertex_angles) - 1
    entities = []
    for i in range(n):
        entities.append({
            "type": "line",
            "start": polar_point(r_outer, vertex_angles[i]),
            "end": polar_point(r_outer, vertex_angles[i + 1]),
            "role": role,
        })
    entities.append({
        "type": "line",
        "start": polar_point(r_outer, vertex_angles[-1]),
        "end": polar_point(r_inner, vertex_angles[-1]),
        "role": role,
    })
    for i in range(n, 0, -1):
        entities.append({
            "type": "line",
            "start": polar_point(r_inner, vertex_angles[i]),
            "end": polar_point(r_inner, vertex_angles[i - 1]),
            "role": role,
        })
    entities.append({
        "type": "line",
        "start": polar_point(r_inner, vertex_angles[0]),
        "end": polar_point(r_outer, vertex_angles[0]),
        "role": role,
    })
    return entities


@dataclass(kw_only=True)
class Cone:
    height: float
    top_outer_diameter: Optional[float] = None      # per lato uno solo fra outer e inner (MAP.md D81)
    top_inner_diameter: Optional[float] = None
    bottom_outer_diameter: Optional[float] = None
    bottom_inner_diameter: Optional[float] = None
    thickness: float = 0.0
    seam_margin: float = 0.0
    seam_overlap: float = 0.0                        # sovrapposizione dei bordi radiali, l'opposto di seam_margin (MAP.md D84)
    top_trim: float = 0.0                       # mm tolti dall'altezza ASSIALE dal lato di top_*_diameter (MAP.md D85)
    bottom_trim: float = 0.0                    # idem dal lato di bottom_*_diameter
    sector_angle: Optional[float] = None        # tetto sullo sviluppo naturale (MAP.md D46); None -> pieno
    split: int = 1                              # scorciatoia per sector_angle=full_angle/split
    orientation: str = "vertical"
    faceted: bool = False
    n_facets: int = 8
    facet_bend_radius: Optional[float] = None   # esplicito -> batte la calibrazione
    facet_k_factor: Optional[float] = None      # esplicito -> batte la calibrazione, non un misurato (MAP.md D97)
    material: str = "acciaio"
    grade: Optional[str] = None                 # grado del materiale per il JSON, es. "S275JR" (MAP.md D96)
    quantity: int = 1                           # pezzi interi ordinati (MAP.md D96)
    calibration: object = "default"             # Calibration | nome str, come BentProfile (MAP.md D45)
    label: str = "cone"

    def develop(self) -> FlatGeometry:
        """Calcola il settore anulare (liscio o sfaccettato) e ritorna un FlatGeometry."""
        if self.thickness < 0:
            raise ValueError("thickness non può essere negativo.")
        top_outer = resolve_outer_diameter(
            "top_", self.top_outer_diameter, self.top_inner_diameter, self.thickness,
        )
        bottom_outer = resolve_outer_diameter(
            "bottom_", self.bottom_outer_diameter, self.bottom_inner_diameter, self.thickness,
        )
        if self.height <= 0:
            raise ValueError("height deve essere maggiore di zero.")
        check_end_trims(self.top_trim, self.bottom_trim, self.height)
        gap = resolve_seam_gap(self.seam_margin, self.seam_overlap)
        if self.split < 1:
            raise ValueError("split deve essere almeno 1.")
        if self.split != 1 and self.sector_angle is not None:
            raise ValueError(
                "sector_angle e split sono due modi di dire la stessa cosa — "
                "usane solo uno (sector_angle esplicito, o split per una "
                "frazione uguale dello sviluppo naturale)."
            )
        _check_orientation(self.orientation)
        if self.faceted and self.n_facets < 3:
            raise ValueError("n_facets deve essere almeno 3.")

        top_mean = top_outer - self.thickness
        bottom_mean = bottom_outer - self.thickness

        if top_mean <= 0:
            raise ValueError("thickness deve essere minore di top_outer_diameter.")
        if bottom_mean <= 0:
            raise ValueError("thickness deve essere minore di bottom_outer_diameter.")
        if abs(top_mean - bottom_mean) < _TOL:
            raise ValueError(
                "i due diametri coincidono sulla fibra media: "
                "usa Cylinder, non Cone."
            )

        big_d = max(top_mean, bottom_mean)
        small_d = min(top_mean, bottom_mean)
        big_r, small_r = big_d / 2.0, small_d / 2.0
        delta_r = big_r - small_r

        # Generatrice reale del tronco di cono — è anche la lunghezza del
        # lato obliquo di ogni faccetta nella versione sfaccettata (vedi
        # dimostrazione nel docstring del modulo).
        slant = math.hypot(self.height, delta_r)

        # Raggi dello sviluppo piano — identici per liscio e sfaccettato.
        r_outer = slant * big_r / delta_r
        r_inner = slant * small_r / delta_r

        # Trim assiali (D85) -> radiali sullo sviluppo: l'estremità col
        # diametro maggiore tocca r_outer, quella minore r_inner; la
        # generatrice sta all'altezza come slant sta a height.
        scale = slant / self.height
        top_is_big = top_mean > bottom_mean
        trim_outer = (self.top_trim if top_is_big else self.bottom_trim) * scale
        trim_inner = (self.bottom_trim if top_is_big else self.top_trim) * scale

        full_angle = 360.0 * big_r / r_outer
        if self.sector_angle is not None:
            if not (0.0 < self.sector_angle <= full_angle + 1e-9):
                raise ValueError(
                    f"sector_angle deve essere maggiore di zero e al massimo lo "
                    f"sviluppo naturale del cono ({full_angle:g}°)."
                )
            effective_angle = self.sector_angle
        else:
            effective_angle = full_angle / self.split

        bends = []
        if self.faceted:
            entities, reference_entities, extra_meta, bends = self._develop_faceted(
                r_inner, r_outer, big_r, small_r, full_angle, effective_angle, gap,
                trim_inner, trim_outer,
            )
        else:
            entities, reference_entities, extra_meta = self._develop_smooth(
                r_inner, r_outer, effective_angle, gap, trim_inner, trim_outer,
            )

        if self.orientation == "vertical":
            entities = swap_xy(entities)
            reference_entities = swap_xy(reference_entities)

        meta = {
            "top_outer_diameter": top_outer,
            "bottom_outer_diameter": bottom_outer,
            "height": self.height,
            "thickness": self.thickness,
            "seam_margin": self.seam_margin,
            "seam_overlap": self.seam_overlap,
            "top_trim": self.top_trim,
            "bottom_trim": self.bottom_trim,
            "top_diameter_mean": top_mean,
            "bottom_diameter_mean": bottom_mean,
            "slant_height": slant,
            "outer_radius": r_outer,
            "inner_radius": r_inner,
            "full_angle_deg": full_angle,
            "split": self.split,
            **extra_meta,
            **order_meta(self.grade, self.quantity),
        }

        return FlatGeometry(
            entities=entities, label=self.label, meta=meta,
            reference_entities=reference_entities, bends=bends,
        )

    # ------------------------------------------------------------------

    def _develop_smooth(self, r_inner: float, r_outer: float, effective_angle: float, gap: float,
                        trim_inner: float, trim_outer: float):
        # `gap` ha segno (D84): > 0 stringe il settore, < 0 lo allarga
        half_margin_angle = math.degrees(gap / 2.0 / r_outer)
        cut_angle = effective_angle - 2.0 * half_margin_angle
        if cut_angle <= 0:
            raise ValueError("seam_margin troppo grande rispetto allo sviluppo del cono.")

        entities = _sector_entities(r_inner + trim_inner, r_outer - trim_outer, cut_angle, role="outer")

        reference_entities = []
        if gap != 0 or trim_inner or trim_outer:
            reference_entities = _sector_entities(r_inner, r_outer, effective_angle)

        return entities, reference_entities, {"sector_angle_deg": cut_angle}

    def _develop_faceted(self, r_inner: float, r_outer: float, big_r: float, small_r: float,
                         full_angle: float, effective_angle: float, gap: float,
                         trim_inner: float, trim_outer: float):
        n_full = self.n_facets

        # Passo angolare tale che la corda dritta a r_outer coincida col
        # lato del poligono a N lati inscritto nella circonferenza VERA di
        # raggio big_r (non nella circonferenza sviluppata r_outer).
        angular_step_rad = 2.0 * math.asin(big_r * math.sin(math.pi / n_full) / r_outer)
        angular_step = math.degrees(angular_step_rad)

        # Quante faccette di QUESTO pezzo (MAP.md D46) — n_full resta il
        # conteggio del prisma INTERO, riferito allo sviluppo naturale
        # LISCIO (full_angle): la corda/l'angolo di piega non cambiano,
        # sono proprietà del poligono intero.
        if effective_angle >= full_angle - 1e-9:
            n = n_full
        else:
            raw_n = n_full * effective_angle / full_angle
            n = round(raw_n)
            if n < 1 or abs(raw_n - n) > 1e-6:
                raise ValueError(
                    f"sector_angle/split (effettivo {effective_angle:g}°) non taglia "
                    f"n_facets={n_full} su un confine di faccetta esatto "
                    f"({raw_n:g} faccette) — scegli una combinazione che torni intera."
                )
        full_span = n * angular_step

        if self.facet_bend_radius is not None and self.facet_bend_radius <= 0:
            raise ValueError("facet_bend_radius deve essere maggiore di zero.")
        calibration = resolve_calibration(self.calibration)
        bend_radius, k, bend_result = resolve_facet_bend(
            calibration, self.thickness, angular_step,
            self.facet_bend_radius, self.facet_k_factor, self.material,
        )
        bend_allowance = bend_result.bend_allowance
        # Tutte le N-1 faccette sono identiche (poligono regolare, stesso
        # angolo ovunque) - un solo BendResult calcolato, ripetuto.
        bends = [bend_result for _ in range(n - 1)]

        vertex_angles_full = [-full_span / 2.0 + i * angular_step for i in range(n + 1)]

        vertex_angles = list(vertex_angles_full)
        if gap != 0:
            half_margin_angle = math.degrees(gap / 2.0 / r_outer)
            vertex_angles[0] += half_margin_angle
            vertex_angles[-1] -= half_margin_angle
            if vertex_angles[0] >= vertex_angles[1] or vertex_angles[-1] <= vertex_angles[-2]:
                raise ValueError(
                    "seam_margin troppo grande rispetto alla faccetta estrema del cono sfaccettato."
                )

        cut_inner, cut_outer = r_inner + trim_inner, r_outer - trim_outer
        entities = _faceted_sector_outline(cut_inner, cut_outer, vertex_angles, role="outer")
        # Le linee di piega si fermano un filo prima del vero raggio interno/
        # esterno (_BEND_LINE_INSET): se toccassero esattamente lo stesso
        # nodo dei vertici del contorno, il grafo di topo le userebbe per
        # richiudere ogni singola faccetta come loop a sé — 1 parte diventa
        # N parti. Stesso principio per cui in BentProfile/Cylinder le linee
        # di piega non toccano mai gli angoli del rettangolo.
        for angle in vertex_angles[1:-1]:
            entities.append({
                "type": "line",
                "start": polar_point(cut_inner + _BEND_LINE_INSET, angle),
                "end": polar_point(cut_outer - _BEND_LINE_INSET, angle),
                "role": "bending",
            })

        reference_entities = []
        if gap != 0 or trim_inner or trim_outer:
            reference_entities = _faceted_sector_outline(r_inner, r_outer, vertex_angles_full, role=None)
            for e in reference_entities:
                e.pop("role", None)

        extra_meta = {
            "n_facets": n,
            "n_facets_full": n_full,
            "facet_angle_deg": angular_step,
            "facet_bend_radius": bend_radius,
            "facet_k_factor": k,
            "facet_bend_allowance": bend_allowance,
            # Corda del poligono INTERO (n_full lati) - proprietà del
            # poligono, non di quante faccette prende questo pezzo.
            "outer_facet_width": 2.0 * big_r * math.sin(math.pi / n_full),
            "inner_facet_width": 2.0 * small_r * math.sin(math.pi / n_full),
        }
        return entities, reference_entities, extra_meta, bends
