# API — una scheda per ogni nome pubblico di `snapbend`

Copre ogni nome in `snapbend.__all__` (26 nomi), più `snapbend.flat` in
fondo (richiede topo, non è in `__all__`). Non ripete il *perché*
(quello è `MAP.md`) né il flusso generale (quello è
`docs/ARCHITECTURE.md`) — qui solo: cosa prende, cosa ritorna, cosa
solleva, un esempio copiabile.

Organizzato per layer (stesso ordine di `docs/ARCHITECTURE.md`):
generatori (`core`) → calibrazione/accorciamento (`rules`) → lettura di
un disegno (`rules`) → modello a quote umane (`model`) → dati grezzi
dello sviluppo (`model`) → pipeline di comodo (`human_layer`).

---

## Generatori — `snapbend.core`

### `Sheet`, `FlatSheet`

```python
FlatSheet(*, outline: list[Point], thickness: float, material="acciaio", grade=None,
          quantity=1, calibration="default", label="flat_sheet")
```

`Sheet` is the abstract base of every generator (MAP.md D104): thickness,
material, grade, quantity, calibration, label, and `develop()`. All generators
take arguments by name only. `FlatSheet` is a sheet with no bends: `outline`
gives its corners in order. `.develop()` **mutates** nothing; **raises**
`ValueError` on a thickness ≤ 0 or an outline with no area.

### `BentPanel`, `PanelSide`

```python
BentPanel.box(*, length, width, height, thickness, lip=None, **options)      # outside dimensions
BentPanel.from_external(*, outline, sides, thickness, **options)             # outside dimensions
BentPanel(*, outline, sides, thickness, gap=0.0, short_margin=0.0,
          cover_margin=0.0, relief=RoundRelief(), ...)                       # centerline
PanelSide(*, flanges: list[float], bends=None, covers=False, lip="mitre")
```

A convex base with a wall, or a wall and a lip folded inwards, on each side
(MAP.md D105). `sides[k]` is on the side from point k to the next, `None` where
there is no wall. Bends at 90° only. `options`: `gap`, `short_margin`,
`cover_margin`, `relief` and the fields of `Sheet`.

| field | meaning |
|---|---|
| `gap` | between two walls that meet edge to edge, or two mitred lips |
| `short_margin` | how far a shortened wall stops from the one that covers it, and a `"short"` lip from the other lip |
| `cover_margin` | how far a wall that covers stops from the outer face of its neighbour; 0 is flush |
| `relief` | `RoundRelief`, `SquareRelief`, `OblongRelief`, or `None` for a sharp corner |
| `PanelSide.covers` | the wall runs over the thickness of its two neighbours |
| `PanelSide.lip` | `"mitre"` \| `"short"` (stops before the other lip) \| `"full"` |

- **`.develop() -> FlatGeometry`**, with `bends`, `sides: list[FlatSide]` and
  `warnings: list[str]`. The coordinates are those of the base.
  `flat.sides[i].point(x=, distance=, flange=0, measured_from="start")` carries a
  point of a wall or lip onto the flat, e.g. for `add_hole`.
- **Mutates** nothing. **Warns** (`UserWarning`, `flat.warnings`, notes of the DXF)
  when walls or lips overlap once folded. **Raises** `ValueError` on: no wall at
  all, a base not convex, a bend not at 90°, two walls that both cover, a relief
  too small to free the walls or as high as one, a lip too deep, `inside_sum`.

```python
from snapbend import BentPanel, OblongRelief
flat = BentPanel.box(length=300, width=200, height=50, lip=20, thickness=3,
                     gap=0.5, relief=OblongRelief()).develop()
flat.to_dxf("box.dxf")
```

### `Relief`, `RoundRelief`, `SquareRelief`, `OblongRelief`

```python
RoundRelief(*, diameter=None)
SquareRelief(*, side=None)
OblongRelief(*, width=None, depth=None)    # a parabola on the bisector: the torn corner
```

The corner relief of a `BentPanel`, on the crossing of two bend lines. A size left
at `None` is computed from the bend. `Relief` is abstract: a new shape defines
`contains`, `_exit` and `_border`. **Raises** `ValueError` on a size ≤ 0.

The oblong one is a true parabola (D112): an entity `{"type": "parabola", "vertex",
"focus", "start_param", "end_param"}` in `FlatGeometry.entities`, a `ParabolaSeg` in
the `Result`. DXF has no parabola: there it is a `SPLINE` of degree 2 with 3
control points, the same curve.

### `Cone`

```python
Cone(
    *, height: float,
    top_outer_diameter: float | None = None, top_inner_diameter: float | None = None,
    bottom_outer_diameter: float | None = None, bottom_inner_diameter: float | None = None,
    thickness: float = 0.0, seam_margin: float = 0.0,
    seam_overlap: float = 0.0,                    # l'opposto di seam_margin (MAP.md D84)
    top_trim: float = 0.0, bottom_trim: float = 0.0,   # mm tolti dall'altezza alle estremità (MAP.md D85)
    sector_angle: float | None = None,       # tetto sullo sviluppo naturale (MAP.md D46)
    split: int = 1,                          # scorciatoia: sector_angle = full_angle/split
    orientation: str = "vertical",           # "vertical" | "horizontal"
    faceted: bool = False, n_facets: int = 8,
    facet_bend_radius: float | None = None,  # esplicito -> batte la calibration
    facet_k_factor: float | None = None,     # esplicito -> batte la calibration, non un misurato (D97)
    material: str = "acciaio",
    grade: str | None = None,                # grado per il JSON, es. "S275JR" (MAP.md D96)
    quantity: int = 1,                       # pezzi interi ordinati (MAP.md D96)
    calibration: "Calibration | str" = "default",   # MAP.md D45
    label: str = "cone",
)
```

Tronco di cono (o cono intero se un diametro è ~0) come settore anulare
sviluppato — a calandra (`faceted=False`, un arco vero) o a spicchi
piani uniti da pieghe (`faceted=True`). Sfaccettato: raggio e K di ogni
giunto vengono dalla `calibration` dell'officina — stessa scaletta di
`BentProfile` (MAP.md D45), un giunto sfaccettato è una piega vera.
`sector_angle`/`split` (MAP.md D46, mai insieme): sviluppa solo una
porzione dello sviluppo naturale — tipicamente per farlo in pezzi
uguali saldati (`split=2` = due metà). A differenza di `Cylinder`, qui
"pieno" non è 360 ma un valore fissato dalla geometria del cono
(`meta["full_angle_deg"]`).

- **`.develop() -> FlatGeometry`** — calcola e ritorna lo sviluppo, con
  `flat.bends: list[BendResult]` popolato se `faceted=True` (una per
  giunto, `n_facets - 1`, tutte identiche per un poligono regolare —
  `bend_allowance` valorizzato, `deduction`/`setback` a 0: qui si
  aggiunge materiale, non se ne sottrae). **Mutates**: niente, `Cone` è
  immutabile in pratica (dataclass, ma `.develop()` non tocca `self`).
  **Raises**: `ValueError` se un diametro/altezza è ≤0, `seam_margin` e `seam_overlap` entrambi dati (o negativi), per un lato non
  c'è esattamente uno fra `*_outer_diameter` e `*_inner_diameter`,
  `thickness` ≥ un diametro, `top_outer_diameter` == `bottom_outer_diameter` sulla fibra media (usa
  `Cylinder`), `orientation` non valida, `n_facets < 3`.
- `meta` del risultato: `top_outer_diameter`, `bottom_outer_diameter`, `top_diameter_mean`, `bottom_diameter_mean`,
  `slant_height`, `outer_radius`, `inner_radius`, `sector_angle_deg`
  (liscio) o `n_facets`/`facet_angle_deg`/`facet_bend_radius`/
  `facet_k_factor`/`facet_bend_allowance`/... (sfaccettato).

```python
from snapbend import Cone
flat = Cone(top_outer_diameter=1600, bottom_outer_diameter=1016, height=1000, thickness=5).develop()
flat.to_dxf("cone.dxf")   # richiede topo installato a fianco
```

### `Cylinder`

```python
Cylinder(
    *, height: float,
    outer_diameter: float | None = None, inner_diameter: float | None = None,
    thickness: float = 0.0, seam_margin: float = 0.0,
    seam_overlap: float = 0.0,                    # l'opposto di seam_margin (MAP.md D84)
    top_trim: float = 0.0, bottom_trim: float = 0.0,   # mm tolti dall'altezza alle estremità (MAP.md D85)
    sector_angle: float = 360.0,             # < 360 = settore parziale (sella calandrata)
    split: int = 1,                          # scorciatoia: sector_angle = 360/split (MAP.md D46)
    orientation: str = "vertical",
    faceted: bool = False, n_facets: int = 8,
    facet_bend_radius: float | None = None,  # esplicito -> batte la calibration
    facet_k_factor: float | None = None,     # esplicito -> batte la calibration, non un misurato (D97)
    material: str = "acciaio",
    grade: str | None = None,                # grado per il JSON, es. "S275JR" (MAP.md D96)
    quantity: int = 1,                       # pezzi interi ordinati (MAP.md D96)
    calibration: "Calibration | str" = "default",   # MAP.md D45
    label: str = "cylinder",
)
```

Cilindro (tubo) sviluppato come rettangolo — a calandra o a prisma
sfaccettato. `sector_angle` (MAP.md D42): meno di 360° sviluppa solo un
settore del giro (es. una sella calandrata, o — con `faceted=True`,
supportato da MAP.md D46 — una metà da saldare, `split=2`). Sfaccettato:
raggio e K dalla `calibration` dell'officina (MAP.md D45), stesso
principio di `Cone`.

- **`.develop() -> FlatGeometry`**, con `flat.bends` popolato se
  `faceted=True` (vedi `Cone`). **Mutates**: niente. **Raises**:
  `ValueError` — stessa famiglia di `Cone` più `sector_angle` fuori
  `(0, 360]`, o `sector_angle != 360` con `faceted=True`.
- `meta`: `diameter_mean`, `width`, `width_cut`, `sector_angle_deg`, +
  campi sfaccettato se `faceted=True`.

```python
from snapbend import Cylinder
flat = Cylinder(outer_diameter=1016, height=3895, thickness=5).develop()
sella = Cylinder(outer_diameter=603, height=400, thickness=3, sector_angle=60).develop()
```

`seam_margin` (spazio di saldatura) e `seam_overlap` (sovrapposizione, per lamiere
sottili che si accavallano — MAP.md D84) sono lo stesso numero in verso
opposto, **mai insieme** (`ValueError`): `seam_margin` accorcia il foglio dai due
bordi della cucitura (metà per lato), `seam_overlap` lo allunga. Con `seam_overlap` il
contorno nominale resta in `reference_entities`.

`top_trim`/`bottom_trim` (MAP.md D85): mm **tolti dall'altezza** all'estremità
alta e bassa, per esempio una flangia che va in appoggio. Solo accorciamento:
negativo, o `top_trim + bottom_trim ≥ height`, solleva `ValueError`. Nel
`Cylinder` "alto" è il lato con Y maggiore dello sviluppo; nel `Cone` è il
lato di `top_*_diameter`, e il valore è sull'altezza **assiale** (lo sviluppo
lo converte sulla generatrice): l'estremità col diametro maggiore sposta
`r_outer`, quella minore `r_inner`. L'angolo del settore non cambia. Il
contorno nominale resta in `reference_entities`. Non è `seam_margin`: quello
lavora sulla cucitura (i bordi laterali), questo sull'altezza.

### `Bend`

```python
Bend(
    *,                               # solo per nome (MAP.md D104)
    angle: float,                    # gradi — rotazione da piatto, NON l'angolo incluso
    radius: float | None = None,     # raggio interno; eccezione in BentProfile
    k_factor: float | None = None,   # None -> dalla calibrazione (MAP.md D97)
    cava: float | None = None,       # override della cava di tabella, in BentProfile
)
Bend.from_included(
    angle_included: float,           # angolo fra i due lati finiti — quello del disegno
    radius: float | None = None, k_factor: float | None = None, cava: float | None = None,
) -> Bend
```

Una piega sola. Dentro `BentProfile` serve solo `angle` (+ `cava` se
diversa da quella di tabella) — l'accorciamento lo decide la
`Calibration` del profilo; un `k_factor` dato vince sul suo K, non su un
valore misurato (D97). `radius`/`k_factor` sono invece la via normale per le pieghe di un `Cone`/`Cylinder` sfaccettato, che li usano
direttamente (lì non c'è una cava).

`Bend.from_included()` (MAP.md D49): costruisce lo stesso `Bend` ma
dall'angolo INCLUSO fra le due flange — quello che si legge su un
disegno tecnico — invece che dalla rotazione da piatto che vuole `angle`.
`angle_included=120` → `angle=60` (`180 - angle_included`), non 120: è
il punto dove passare l'angolo del disegno diretto ad `angle` dà un
pezzo sbagliato, in silenzio. **Raises**: `ValueError` se
`angle_included` non è in `(0, 180)`.

| metodo | ritorna | usa |
|---|---|---|
| `.bend_allowance(thickness, k_factor) -> float` | lunghezza dell'asse neutro nella piega | `radius` |
| `.centerline_setback(thickness) -> float` | setback a mezzeria (CSS) | `radius` |
| `.outside_setback(thickness) -> float` | setback esterno (OSS) | `radius` |
| `.inside_setback(thickness) -> float` | setback interno (ISS) | `radius` |

Tutti e quattro sollevano `TypeError` se chiamati con `radius=None`
(nessun controllo esplicito — è aritmetica su `None`, non un `raise`
scritto a mano).

```python
from snapbend import Bend
b = Bend(angle=90, radius=4.0, k_factor=0.42)
allowance = b.bend_allowance(thickness=3.0, k_factor=0.42)

# stesso Bend, ma partendo dall'angolo del disegno (incluso 120°, non 90°)
b2 = Bend.from_included(120, radius=4.0)
assert b2.angle == 60.0
```

### `BentProfile`

```python
BentProfile(
    flanges: list[float],            # lunghezze A MEZZERIA, apice a apice
    bends: list[Bend],                # len(bends) == len(flanges) - 1
    thickness: float,
    width: float,
    material: str = "acciaio",
    grade: str | None = None,                # grado per il JSON, es. "S275JR" (MAP.md D96)
    quantity: int = 1,                       # pezzi interi ordinati (MAP.md D96)
    orientation: str = "horizontal",  # "horizontal" | "vertical"
    label: str = "bent_profile",
    calibration: "Calibration | str" = "default",
)
```

Il motore: N flange a mezzeria unite da N-1 pieghe. `calibration`
decide l'accorciamento di ogni piega dalla cava (MAP.md D33) —
`"default"` funziona senza configurare niente.

- **`.develop() -> FlatGeometry`** — con `flat.bends: list[BendResult]`
  (una per piega) e `flat.flanges: list[FlatFlange]` (una per flangia)
  popolati. **Mutates**: niente. **Raises**:
  `ValueError` — meno di 2 flange, `len(bends) != len(flanges)-1`, una
  flangia ≤0, `thickness`/`width` ≤0, `orientation` non valida, un
  `bend.angle` fuori `(0, 180)`, un `bend.radius` ≤0 se dato, o una
  flangia troppo corta per i raggi/angoli delle pieghe adiacenti (il
  setback mangia più della flangia).

```python
from snapbend import Bend, BentProfile
flat = BentProfile(
    flanges=[50, 80, 50],
    bends=[Bend(angle=90), Bend(angle=90)],
    thickness=2, width=300,
    calibration="default",
).develop()
flat.to_dxf("bent_profile.dxf")
for r in flat.bends:
    print(r.angle, r.rule, r.source)   # rule: misurato | k_materiale | din6935 | inside_sum
```

### `estimate_k_factor`

```python
estimate_k_factor(material: str, radius: float, thickness: float) -> float
```

Stima un K-factor di partenza da materiale + rapporto R/T (tabella
qualitativa, `COME_FUNZIONA.md`). **Orfana da MAP.md D45**: fino ad
allora era la via di default delle pieghe sfaccettate di `Cone`/
`Cylinder`; ora quelle passano dalla `calibration` dell'officina
(`k_din6935`, non questa tabella). Resta pubblica e chiamabile a mano
per chi vuole proprio questa stima per materiale, ma nessun codice di
`snapbend` la chiama più di default. **Raises**: `ValueError` se
`thickness <= 0`.

### `MATERIAL_K_FACTORS`

```python
MATERIAL_K_FACTORS: dict[str, float]
# {"mild_steel": 0.44, "stainless_steel": 0.39, "aluminum": 0.41}
```

Costante, punto di partenza per `estimate_k_factor` — stessa nota:
orfana dal percorso di default di `snapbend` (D45), resta pubblica.

### `bend_stretch`, `BendStretch`

```python
bend_stretch(angles_deg: Sequence[float], thickness: float, *,
             total: float | None = None,
             delta_k: Sequence[float] | None = None,
             k: Sequence[float | None] | None = None) -> list[BendStretch]

@dataclass(frozen=True)
class BendStretch:
    angle_deg: float
    by:        float      # mm the bend adds
    delta_k:   float      # K increment that gives it
    new_k:     float | None   # k + delta_k, None without k
```

How much each bend opens when its K is raised (MAP.md D98):
`by = angle_rad * thickness * delta_k`. `delta_k` gives one increment per
bend, each on its own; `total` alone is spread with the same ΔK on every
bend (`ΔK = total / (t * Σ angle_rad)`, so a 90° bend takes twice a 45°
one). `k` is the current K of each bend (the `K` of a press-brake text):
then `new_k = k + delta_k`, and a `UserWarning` for every bend whose new K
leaves [0, 0.5] (without `k`: whose ΔK alone is wider than that range) — the
numbers are still returned. Pure math: moving the geometry is
`snapbend.flat.change_length`. A K not known is `None`, never 0: `by` is right
all the same, `new_k` is `None`. A negative `total` / `delta_k` shortens.
**Raises** `ValueError` if not exactly one of `total` / `delta_k`, if
`thickness <= 0`, an angle outside (0, 180], no angle, or `delta_k` / `k`
not one per angle.

```python
from snapbend import bend_stretch
rows = bend_stretch([90, 90], thickness=0.8, total=2.0)   # 1 mm each, same ΔK
rows = bend_stretch([90, 90], thickness=6.0, delta_k=[0.1, 0.0], k=[0.40, 0.42])
rows[0].new_k   # 0.50; bend 2 untouched
```

---

## Calibrazione e accorciamento — `snapbend.rules.deduction`

### `Calibration`

```python
Calibration(data: dict)
Calibration.load(name: str, folder: str | Path | None = None) -> Calibration
```

I dati di calcolo di un'officina (tabella cave, K per materiale, righe
misurate) — un file JSON completo, nessuna ereditarietà fra calibrazioni.
Senza `folder`, `load` cerca nella cartella officina se ce n'è una
(facoltativa, MAP D60), poi nelle calibrazioni incluse nel pacchetto
(`snapbend/data/calibrations/`, MAP D61); `SheetThicknessTable.load()` fa lo stesso con
`sheet_thicknesses.json`. La cartella officina si sceglie con
`snapbend.set_officina(path)` dentro uno script (vale per quel programma;
`None` la toglie). `.load("din6935")`/`.load("inside_sum")`
funzionano anche senza un file (`BARE_CALIBRATIONS`). **Raises**
(`.load`): `FileNotFoundError` se il nome non è né un file né una
calibrazione nuda.

| metodo | ritorna |
|---|---|
| `.tipo_cliente` (property) | `str \| None` — uno di `TIPI_CLIENTE` |
| `.v_opening_for_thickness(thickness) -> float \| None` | cava per uno spessore (interpolata al più vicino se manca l'esatta) |
| `.k_for_material(material) -> float \| None` | il K di questa officina per quel materiale |
| `.centerline_deduction(thickness, angle_deg, cava=None, radius=None, material="acciaio") -> float` | solo il numero |
| `.deduction_detail(...) -> DeductionInfo` | il numero + provenienza |
| `.opening_width(thickness) -> float` | width of an opening on the bend line, table `varco_per_spessore`, in proportion between two rows (D115, D116) |
| `.min_cut_distance(thickness, angle_deg=90, material="acciaio") -> float` | how far a hole must be from the bend line: half the bent zone + 2t (D115) |

**Raises** (`.deduction_detail`/`.centerline_deduction`): `ValueError`
se la calibrazione non ha tabella cave e non è dato né `cava` né
`radius` per lo spessore richiesto.

```python
from snapbend import Calibration
cal = Calibration.load("default")
info = cal.deduction_detail(thickness=3.0, angle_deg=90.0)
print(info.rule, info.source, info.value)
```

### `DeductionInfo`, `bend_deduction`, `k_din6935`, `deduction_din6935`

```python
bend_deduction(radius: float, thickness: float, angle_deg: float, k: float,
               reference: str = "mezzeria") -> float          # "mezzeria" | "esterno"
k_din6935(radius: float, thickness: float) -> float           # stima K in [0, 0.5]
deduction_din6935(radius: float, thickness: float, angle_deg: float,
                  reference: str = "mezzeria") -> float        # bend_deduction + k_din6935
```

La formula della fibra neutra da sola, senza nessuna calibrazione —
per chi vuole solo la matematica. `DeductionInfo` è il tipo che
ritorna `Calibration.deduction_detail()`, vedi la tabella in fondo.
Nessuno di questi tre solleva eccezioni proprie (aritmetica pura;
`radius`/`thickness` ≤0 non sono validati qui).

### `TIPI_CLIENTE`, `tipo_cliente_coerente`

```python
TIPI_CLIENTE: tuple[str, ...]
# ("zero_config", "cava_propria", "somma_interna", "misurato")

tipo_cliente_coerente(calibration: Calibration) -> list[str]
```

I quattro casi di riferimento (MAP.md D36/D39) e il controllo che una
calibrazione mantenga la promessa del `tipo_cliente` dichiarato —
ritorna la lista dei problemi trovati (vuota = coerente, o se
`tipo_cliente` non è dichiarato: controllo opt-in).

```python
from snapbend import Calibration, tipo_cliente_coerente
problemi = tipo_cliente_coerente(Calibration.load("tipo_misurato"))
assert not problemi, problemi
```

---

## Leggere un disegno — `snapbend.rules.read_section`

### `read_section`

```python
read_section(
    entities: list[dict],                          # stesso schema di FlatGeometry.entities
    table: SheetThicknessTable | None = None,       # None -> sheet_thicknesses.json
    join_tol: float = 1e-4,
) -> SectionReading
```

Legge un contorno (linee/archi/cerchi) e decide se è lamiera piegata —
l'inverso di `Section`: da un contorno a spessore/segmenti/angoli
invece che il contrario. Zero dipendenze da topo (MAP.md D43/D44 —
provata e ritrattata un'integrazione nativa con topo). Non solleva
mai: un contorno non riconosciuto torna con `is_sheet_metal=False` e/o
`notes` che spiega perché, mai un'eccezione.

```python
from snapbend import read_section
reading = read_section(my_entities)
if reading.is_sheet_metal and reading.centerline_segments:
    # profilo a flange dritte -> BentProfile
    ...
elif reading.is_sheet_metal and reading.pure_arc_radius is not None:
    # arco puro, es. sella calandrata -> Cylinder(sector_angle=...)
    ...
```

`SectionReading`/`SheetThicknessTable`: vedi le tabelle in fondo.

---

## Modello a quote umane — `snapbend.model.section`

### `Section`

```python
Section(shape: str, segments: list[float], angles: list[float],
        thickness: float, inner_radius: float)
Section.default(shape, segments, angles, thickness) -> Section          # inner_radius = 1mm fisso
Section.from_external_flanges(shape, external_flanges: list[float],
                              angles: list[float], thickness: float,
                              inner_radius: float = 1.0) -> Section
```

Il disegno in SEZIONE di un pezzo piegato (a differenza di
`BentProfile`, che è cieco al verso): `angles` porta su/giù (schema
naming, piatto=180). `Section.default` prende segmenti a mezzeria
(come `BentProfile.flanges`); `.from_external_flanges` prende quote
ESTERNO-ESTERNO (come le dà un carpentiere) e converte da sola.
**Raises** (costruttore): `ValueError` se
`len(angles) != len(segments) - 1`.

| metodo/property | ritorna |
|---|---|
| `.centerline_radius` (property) | `inner_radius + thickness/2` |
| `.name() -> str` | nome nello schema di naming dei golden (`La114ab90b114s3`) |
| `.to_bent_profile(width, calibration=None, cava=None) -> BentProfile` | il motore sotto, cieco al verso |
| `.flange_faces() -> list[FlangeFace]` | per ogni flangia, la faccia esterna se coerente |
| `.flange_quotes() -> list[FlangeQuote]` | la quota da disegnare per ogni flangia |
| `.section() -> FlatGeometry` | il contorno pieno del pezzo piegato, un loop chiuso |
| `.to_dxf(path, quote_clearance=8.0)` | scrive la vista in sezione quotata su file (richiede topo) |

`.section()`/`._centerline_primitives()` sollevano `ValueError` se una
flangia è troppo corta per il raggio/angolo delle pieghe adiacenti
(stesso controllo di `BentProfile.develop()`, prima ancora di arrivare
alla calibrazione).

```python
from snapbend.model.section import Section
sec = Section.from_external_flanges("L", [100, 110], [90], thickness=3)
sec.to_dxf("sezione_L.dxf")
```

`FlangeFace`/`FlangeQuote`: vedi le tabelle in fondo.

---

## Dati grezzi dello sviluppo — `snapbend.model.geometry`

### `FlatGeometry`

```python
FlatGeometry(
    entities: list[dict], label: str = "", meta: dict = {},
    reference_entities: list[dict] = [], bends: list["BendResult"] = [],
    flanges: list["FlatFlange"] = [], cutouts: list[list[dict]] = [],
)
```

Il contratto neutro fra `snapbend` e chiunque a valle — output di ogni
`.develop()`/`.section()`. `entities` è nello stesso schema di
`topo.load_geometry()`, zero import di topo in questo modulo.

| metodo | ritorna | richiede |
|---|---|---|
| `.to_topo_result()` | `Result` di topo | topo installato |
| `.to_dxf(path, annotate=True, show_margin_reference=False)` | scrive un file DXF (con `annotate=True`, il blocco note include anche `.bends`, MAP.md D47) | topo installato |
| `.to_json(path, grade=None, quantity=None, extra=None)` | scrive il JSON del pezzo, con `"generator": "snapbend"` in testata (D109), dallo stesso `Result` in memoria di `to_dxf` (MAP.md D82): area, perimetri, bbox, `bend_count`, più i campi di `part_fields`. Spessore da `.meta` (N/D se 0); `grade` è il grado (es. "S275JR"; nel JSON il campo `grade`), se non dato `meta["grade"]` del generatore, poi N/D. `quantity` = pezzi interi, se non dato `meta["quantity"]`, poi 1; nel JSON × `meta["split"]` (D83, D96) | topo installato |

**Raises**: `ImportError` da entrambi i metodi se topo non è
installato (messaggio esplicito, `pip install "g-topo[dxf]>=1.2"`).

**Holes and inner contours of the caller** (MAP.md D101; no topo needed):

- **`.add_hole(center, diameter) -> FlatGeometry`** — a round hole, role
  `hole` at any diameter. **Raises** `ValueError` if `diameter` is not a
  positive finite number or `center` is not finite.
- **`.add_inner(entities) -> FlatGeometry`** — one closed contour, role
  `inner`, in the schema of `entities` (`line`, `arc`, `circle`, `polygon`,
  `spline`, `ellipse`); the dicts are copied. A circle given here stays an
  inner contour.
  **Raises** `ValueError` if the list is empty.

Both take the coordinates of `entities` (with `orientation="vertical"` the
development runs along Y), **mutate** the object (`entities` and `cutouts`)
and return it, so the calls can be chained.

They are applied, and the position checked, on export (by
`snapbend.flat.add_hole` / `add_inner`, the functions for a part read from a
file), by `to_topo_result()`, `to_dxf()` and
`to_json()`: **`ValueError`**, naming the index in `cutouts`, if a contour is
not one closed contour, is not wholly inside the part, or touches the edge or
another cutout. A hole on a bend line is accepted: the caller decides.
Entities appended to `entities` by hand are not checked.

```python
flat = develop_from_external_flanges([50, 80], [Bend(angle=90)], thickness=2, width=200)
u = flat.flanges[1].position(30)      # 30 from the outer face of flange 0
flat.add_hole((u, 60), 9).add_hole((u, 140), 9)
flat.to_dxf("bracket.dxf")
```

**Corners of the outer** (MAP.md D102; no topo needed):

- **`.chamfer_corners(size, corners=None) -> FlatGeometry`** — a chamfer,
  `size` mm along each of the two sides.
- **`.round_corners(radius, corners=None) -> FlatGeometry`** — an arc of
  `radius` tangent to the two sides.

`corners` are points in the coordinates of `entities` (within 0.01 mm);
`None` is every corner, and only on an outer still as generated. Both
**mutate** the object and return it. On a bent part they write in `meta`
`net_width_first` and `net_width_last`: the straight edge left at the free edge
of the first and of the last flange; `width` stays the full one.

**Raises** `ValueError`, leaving the object as it was: `size` not positive and
finite; a point that is not a corner between two straight sides (a smooth
cone has an arc at every corner); a cut longer than what is left of a side, or
that reaches a bend line.

```python
flat.chamfer_corners(10)                                   # all four
end = flat.meta["total_length"]
other.chamfer_corners(10, corners=[(0, 0), (0, 200)])      # first flange
other.round_corners(30, corners=[(end, 0), (end, 200)])    # last flange
```

### `polar_point`

```python
polar_point(radius: float, angle_deg: float,
            origin: tuple[float, float] = (0.0, 0.0)) -> tuple[float, float]
```

Punto a coordinate polari (angolo in gradi). Pura aritmetica, nessuna
eccezione propria.

---

## Pipeline di comodo — `snapbend.human_layer`

### `develop_from_external_flanges`

```python
develop_from_external_flanges(
    external_flanges: list[float], bends: list[Bend],
    thickness: float, width: float,
    calibration: object | None = None,   # None -> "default"
    material: str = "acciaio",
    orientation: str = "horizontal",
    label: str = "bent_profile",
) -> FlatGeometry
```

Come `BentProfile(...).develop()`, ma `external_flanges` sono quote
ESTERNO-ESTERNO — la SOLA API pubblica che fa la conversione da sola:
chi la chiama non vede mai la mezzeria. Stesse eccezioni di
`BentProfile.develop()` (la conversione stessa non solleva).

```python
from snapbend import Bend, develop_from_external_flanges
flat = develop_from_external_flanges(
    external_flanges=[100, 110], bends=[Bend(angle=90)],
    thickness=3, width=300,
)
```

### `export_part`

```python
export_part(
    section: Section, width: float, path: str,
    calibration: object | None = None,
    include_section: bool = False, include_header: bool = False,
    margin: float = 20.0,
)
```

Esporta un pezzo su un unico file DXF a livelli impilati in verticale:
taglio (sempre) + vista in sezione quotata (`include_section=True`) +
header con i valori di `meta` **e gli angoli di piega** (`flat.bends`,
una riga sola se sono tutti uguali — MAP.md D47) se `include_header=True`.
**Mutates**: scrive `path` su disco. **Raises**: richiede topo
installato (via `io.dxf.write_part_dxf`); propaga le eccezioni di
`section.to_bent_profile(width, calibration).develop()`.

```python
from snapbend.model.section import Section
from snapbend import export_part
sec = Section.from_external_flanges("L", [100, 110], [90], thickness=3)
export_part(sec, width=300, path="pezzo.dxf", include_section=True, include_header=True)
```

---

## Tipi di risultato, campo per campo

Non si costruiscono a mano (tranne per test) — sono quello che torna
indietro dalle chiamate sopra. Tutti dataclass interrogabili, niente
dict sparsi.

### `BendResult` — una riga di `BentProfile.develop().bends`, o di `Cone`/`Cylinder(faceted=True).develop().bends` (MAP.md D45)

| campo | tipo | significato |
|---|---|---|
| `angle` | `float` | gradi di rotazione da piatto |
| `cava` | `float \| None` | apertura V usata (data o da tabella) |
| `deduction` | `float` | accorciamento a mezzeria tolto per questa piega — **`BentProfile` solo**, sempre `0.0` per `Cone`/`Cylinder` |
| `setback` | `float` | `deduction / 2` — **`BentProfile` solo**, sempre `0.0` per `Cone`/`Cylinder` |
| `rule` | `str` | `"misurato"` \| `"k_materiale"` \| `"din6935"` \| `"inside_sum"` \| `"esplicito"` (`Bend.k_factor` o `facet_k_factor` dato a mano; un misurato vince comunque, D97) |
| `source` | `str` | provenienza del numero, in chiaro |
| `fallback` | `bool` | `True` se c'erano misurati per lo spessore ma non per questa combinazione |
| `k_factor` | `float \| None` | il K usato (`None` per `misurato`/`inside_sum`) |
| `bend_allowance` | `float` | materiale AGGIUNTO da questa piega — **`Cone`/`Cylinder` solo**, sempre `0.0` per `BentProfile` (lì la linea di piega è unica all'apice) |
| `position` | `float \| None` | dove sta la linea di piega lungo lo sviluppo (`u`, vedi `FlatFlange`) — **`BentProfile` solo**, `None` per `Cone`/`Cylinder` (MAP.md D72) |
| `radius` | `float \| None` | the inner radius used (`None` for `misurato`, and for `Cone`/`Cylinder`) |

`.to_dict()` per serializzare (usato da chi scrive metadati DXF).

### `FlatFlange` — una riga di `BentProfile.develop().flanges` (MAP.md D72)

Porta sullo sviluppo un punto di una flangia quotato sul pezzo piegato
(un foro, un'asola). `u` è la coordinata lungo lo sviluppo: `0` al bordo
libero della prima flangia, `total_length` a quello dell'ultima — la
stessa con `orientation="vertical"`, che scambia solo gli assi del
disegno. La direzione lungo la piega non cambia: la porta il chiamante.

| campo | tipo | significato |
|---|---|---|
| `index` | `int` | posizione nella lista delle flange |
| `start`, `end` | `float` | il tratto di sviluppo di questa flangia, fra le linee di piega adiacenti (o i bordi liberi) |
| `external` | `float` | quota esterno-esterno (apice virtuale delle facce esterne) |
| `origin` | `float` | `u` dell'apice esterno dal lato `start` (il bordo libero, se è la prima) |

- **`.position(distance, measured_from="start") -> float`** — `u` del
  punto a `distance` dalla faccia esterna della flangia precedente
  (`"start"`) o seguente (`"end"`); dal bordo libero se da quel lato non
  c'è piega. Una quota presa dalla flangia vicina paga l'accorciamento,
  una presa dal bordo libero no. **Raises**: `ValueError` — `measured_from`
  non valido, o il punto cade fuori da `[start, end]` (oltre la linea di
  piega). Un punto vicino alla piega si deforma: cosa farne lo decide il
  chiamante.

```python
flat = develop_from_external_flanges([25, 35], [Bend(angle=90)], thickness=3, width=420)
a, b = flat.flanges
b.position(25)                    # foro a 25 dalla faccia esterna di a
a.position(10, measured_from="end")
flat.bends[0].position            # la linea di piega
```

### `DeductionInfo` — ritorno di `Calibration.deduction_detail()`

| campo | tipo | significato |
|---|---|---|
| `value` | `float` | accorciamento a mezzeria (mm) |
| `rule` | `str` | stesso vocabolario di `BendResult.rule` |
| `source` | `str` | provenienza in chiaro |
| `k` | `float \| None` | K usato |
| `fallback` | `bool` | vedi sopra |
| `radius` | `float \| None` | raggio RISOLTO usato per `value` — `None` per `"misurato"` (un accorciamento misurato non deriva da un raggio), `0.0` per `"inside_sum"` (MAP.md D45) |

### `SectionReading` — ritorno di `read_section()`

| campo | tipo | significato |
|---|---|---|
| `is_sheet_metal` | `bool` | il cancello: spessore riconosciuto ed esistente in tabella |
| `is_bent` | `bool` | piegato/calandrato vs lamiera piatta |
| `thickness` | `float \| None` | spessore riconosciuto |
| `centerline_segments` | `list[float]` | **solo profilo a flange dritte** — vuoto altrimenti |
| `angles` | `list[float]` | idem, schema naming |
| `pure_arc_radius` | `float \| None` | **solo arco puro senza flange** (sella) — `None` altrimenti |
| `pure_arc_angle_deg` | `float \| None` | idem |
| `notes` | `list[str]` | perché il riconoscimento non è (del tutto) riuscito; `"profile read from one face …"` se la mezzeria viene da una faccia sola (MAP.md D74) |
| `bends` | `list[SectionBend]` | ogni piega che si legge da sola (coppia di archi concentrici a distanza `thickness`), **anche quando la mezzeria non si ricostruisce** (MAP.md D74) |

Mai più di uno fra i due gruppi di misure valorizzato insieme — vedi
`docs/ARCHITECTURE.md`.

**Un contorno con più della sezione** (MAP.md D74) — tipico: il moncherino
non piegato di un'ala, disegnato nello stesso contorno, copre lo spigolo e
aggiunge un terzo tappo. Se le due facce non si camminano insieme, la
mezzeria si legge da **una** faccia, quella che corre intera da un tappo
all'altro (retta-arco-retta, archi tangenti, ognuno col compagno
concentrico a distanza t, anche coperto in parte). Zero o più facce così:
mezzeria vuota e una nota — non si sceglie. Quale tratto del contorno sia il
moncherino non lo dice `read_section`: è lettura del foglio.

### `SectionBend` — una riga di `SectionReading.bends`

| campo | tipo | significato |
|---|---|---|
| `angle` | `float` | gradi di rotazione da piatto (come `Bend.angle`): lo sweep più lungo della coppia — un arco può essere coperto, mai allungato |
| `inner_radius` | `float` | il raggio minore della coppia |
| `center` | `tuple[float, float]` | il centro comune, nelle coordinate del contorno |

Uno spigolo vivo (nessun raggio disegnato) non dà nessuna `SectionBend`.

### `SheetThicknessTable`

```python
SheetThicknessTable(thicknesses_mm: list[float], tolerance_mm: float = 0.2)
SheetThicknessTable.load(path: str | Path | None = None) -> SheetThicknessTable  # None -> sheet_thicknesses.json
```

`.contains(thickness: float) -> bool` — entro `tolerance_mm` da un
valore della lista.

### `FlangeFace` / `FlangeQuote` — righe di `Section.flange_faces()`/`.flange_quotes()`

| campo | tipo | in `FlangeFace` | in `FlangeQuote` |
|---|---|---|---|
| `index` | `int` | ✓ | ✓ |
| `centerline_length` | `float` | ✓ | ✓ |
| `display_length` | `float` | — | ✓ — quota da mostrare |
| `display_kind` | `str` | — | ✓ `"esterno"` \| `"mezzeria"` |
| `face` | `str \| None` | ✓ `"left"` \| `"right"` \| `None` | ✓ |
| `p0`, `p1` | `tuple[float,float]` | ✓ punti di tangenza | ✓ estesi all'apice virtuale |

`face=None` (in entrambi) = nessuna faccia esterna coerente su questa
flangia — succede sull'anima di una Z/omega (MAP.md D1), mai su L/U.

---

## Lettura di un pezzo piano — `snapbend.flat` (richiede topo)

Arrivato da topo (topo MAP.md D88/D90, qui D51). Lavora sopra un
`topo.Result` (da `topo.heal(...).faces()`) e scrive su `cluster.overlay` (l'overlay di topo).
Presuppone un pezzo piano visto dalla faccia (file di taglio, sviluppo): mai
sull'output di `topo.heal(...).outlines()`.

```python
snapbend.flat.detect_flat(doc, features=None, *, max_gap=None,
                          label="", source_file="", max_drill_diameter=32.1,
                          bending_tolerance=1.0, engrave_tolerance=1.0,
                          min_inner_distance=None) -> Result
snapbend.flat.describe_features(cluster) -> dict
snapbend.flat.part_fields(*, grade="N/D", thickness_mm="N/D", quantity=1, extra=None) -> Callable
```

**Reading back a file written by `to_dxf`**: load it with
`topo_dxf.load_dxf(path, skip_layers=topo_dxf.SKIP_LAYERS)`. Dimensions and
texts are written as plain lines on the layer `Annotation`; read as geometry,
the lines that touch a part change its contour and its area.

- **`detect_flat`** — l'unico ingresso (D78). Prende il `topo.Document`, fa
  `topo.heal(doc, is_structural=snapbend.flat.is_structural).faces()` e poi le
  lane. `max_gap`, `label`, `source_file` sono le opzioni di
  `topo.heal`. Se il documento non dà parti valide torna il `Result` con
  `is_valid=False` e le lane non girano. Nudo: solo i ruoli assegnati al load
  (`role_rules` di topo). `features` (`"holes"`, `"bending"`, `"engrave"`, `"all"`):
  - fori: contorno interno circolare Ø < `max_drill_diameter` → `Hole`
    (`plain` / `countersink` / `threaded`); sopra soglia resta contorno.
    Svasatura: nel gruppo di cerchi concentrici (`topo.geometry.concentric_groups`,
    centri entro 1 mm) ogni cerchio prende come anello esterno il più
    piccolo dei più grandi ancora liberi; l'anello sparisce da `inners`,
    il suo Ø va in `outer_diameter`. Filettato: attorno al cerchio un arco
    (`topo.geometry.arcs_around`, centro entro 1 mm) a 270° ± 35° con rapporto dei
    raggi ≤ 1.6 — `snapbend.flat.holes.is_threaded_hole` (D55);
  - pieghe: una linea dritta che, prolungata di 1 mm, divide il pezzo in due
    (D52); tratti sulla stessa retta separati solo da un vuoto valgono come
    una piega (D53);
    Only lines without a role or with role `bending`: one the caller gave
    another role is no candidate (D108);
  - incisioni: le tracce con ruolo `engrave` dentro una parte.
  - **a hole drawn twice** (D108) is one `Hole`; the copy is not in `loose`
    nor in the DXF, and topo's `repeated-contour` warning says where.
  - **an open curve with a hole role** (D108) is no hole: it stays in `loose`,
    with an `open-hole` warning (not the arc of a thread).
  - **an unlabeled inner that touches the outer** (`topo.geometry.gap` <= 1e-6)
    depends on its sides, at every call (D76, D110). With a curved side (a hole
    on the edge) it is a fault of the drawing: `Invalid`, reason
    `inner-touches-outer`, layer `Invalid`, with a warning that says where. Of
    straight sides alone it is a ring of bends (the four around the base of a
    tray): its sides go back to `loose` and the bending lane reads them.
  - **a circle across the edge of a larger part** (D111) is a hole drawn wrong,
    not a part: `Invalid`, reason `inner-crosses-outer`, `void=False` (the area of
    the part does not change), with a warning that says where. At every call.
  - **un'isola è un pezzo** (D88): un inner senza ruolo a profondità pari
    (materiale dentro un foro) diventa l'outer di un cluster nuovo, in fondo a
    `result.clusters`, con i suoi discendenti come inner (profondità ricontata)
    e le curve sciolte che stanno tutte dentro di lui (`cluster_ref`). Resta
    dov'è il fondo di una svasatura: cerchio concentrico al foro padre con
    Ø < `max_drill_diameter`. Un'entità etichettata va al cluster più interno
    che la contiene. Sempre, prima delle lane.
  - **`min_inner_distance`** (mm, default `None` = nessun limite; **lo decide il
    chiamante**, snapbend non ne propone uno): un inner senza ruolo a meno di
    così dall'outer (misura `topo.geometry.gap`) prende il ruolo
    un `Invalid(reason="inner-too-close", distance=...)` in
    `cluster.overlay["invalid"]` e non diventa un foro; esce da `cluster.inners`
    come un foro promosso, resta un vuoto (area netta invariata) e nel DXF va sul
    layer `Invalid`. Un `Diagnostic` `inner-too-close` in `result.warnings` dice
    dove. Un inner con un ruolo deciso dal chiamante non si tocca. Solo inner di
    profondità 1.
    An invalid countersink is invalid whole: two `Invalid`, the ring with
    `void=False`, the bottom with `void=True`; no `Hole`.
  **Muta** `result` e lo ritorna; scrive `holes` / `bending_lines` /
  `engrave_lines` su `cluster.overlay`.
- **`part_fields`** — i dati di lamiera di ogni pezzo, per chi li manda a un
  gestionale o a un CAM (MAP.md D79). Non scrive JSON: restituisce la funzione
  `extra(cluster) -> dict` per `topo.to_json`/`save_json`
  (`topo.save_json(result, "p.json", extra=part_fields(grade="S275JR", thickness_mm=3.0))`).
  Dal chiamante: `grade` (il grado, es. "S275JR"), `thickness_mm`, `quantity` (default 1), un valore o
  `cluster -> valore`; se manca, `grade` e `thickness_mm` valgono "N/D" con un `UserWarning` (snapbend non
  propone materiale né spessore); un `None` esplicito non viene scritto; `extra`: altri campi suoi. Dal pezzo:
  `plain_holes_count`, `countersink_count`, `threaded_holes_count`, `holes_count`,
  `bend_count` (colpi di piega, non tratti), `engrave_length_mm`,
  `marking_length_mm`, `total_perimeter_mm`. Area, bbox, perimetri, `inner_count`
  e `label` li scrive già topo.
- **`describe_features`** — conteggi per tipo: `plain_holes_count`,
  `countersink_count`, `threaded_holes_count`, `bending_lines` (gruppi
  collineari), `total_engrave_length`, `total_marking_length`.
- Ruoli e layer: `HOLE`, `COUNTERSINK`, `THREADED_HOLE`, `BEND`, `ENGRAVE`,
  `MARKING`, `INVALID`, `LAYER_*`, `is_structural(role)`; `ROLE_STYLES` e `LAYERS`, le
  mappe ruolo → colore e ruolo → layer che chi esporta passa a topo
  (`topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS)`, anche
  `split`, `to_svg`, `to_view_model`): topo non tiene un registro (topo D128).
- Tipi: `Hole` (`is_void = True`: topo lo toglie dall'area), `BendingLine`,
  `Engraving`, `Invalid` (`reason`, `distance`, `void`: una cosa letta e giudicata
  non valida per il processo, con il motivo), `ClassifiedEntity`; `contours` dice a topo su che layer
  disegnarli (una svasatura sul suo layer, una piega come LINE). Nessun tipo
  shapely (D70): un `Hole` si costruisce da `segments`; una `BendingLine` ha
  `start`/`end` (l'asse intero); un'`Engraving` ha `closed: bool` (traccia già
  chiusa in origine); un `ClassifiedEntity` porta `curve`, la curva di topo da
  cui viene.

### `trim_bending_lines`, `DashPattern`

```python
snapbend.flat.DashPattern(head, tail, middle=0.0, n_middle=0)
snapbend.flat.trim_bending_lines(result, pattern: DashPattern | DashRule) -> Result
# DashRule = Callable[[BendingLine], DashPattern | None]
```

Tratteggia le pieghe (D63): un tratto `head` sul primo capo, uno `tail`
sull'ultimo, `n_middle` tratti `middle` in mezzo, vuoti uguali
(`topo.geometry.dash_line`). `pattern` è una misura per tutte le pieghe, o una
regola che la sceglie piega per piega; `None` dalla regola, o tratti che coprono
tutta la piega, la lasciano intera.

**Muta** `result`: scrive `BendingLine.dashes` (lista di `(start, end)`), che
`contours` disegna come una LINE per tratto e `to_dict()` riporta sotto
`"dashes"`. `start`/`end` e `length` restano l'asse intero e la piega resta una:
`describe_features` la conta come prima. Ripeterlo sostituisce i tratti.

```python
from snapbend.flat import DashPattern, trim_bending_lines
trim_bending_lines(result, DashPattern(head=20, tail=20, middle=20, n_middle=2))
trim_bending_lines(result, lambda bl: None if bl.length < 100 else DashPattern(25, 25))
```

### `clip_bending_lines`

```python
snapbend.flat.clip_bending_lines(result) -> Result
```

Accorcia le pieghe al bordo dopo che il chiamante ha tolto materiale
dall'outer di un cluster (una scantonatura a disco, un canale) e ha messo il
contorno nuovo in `cluster.outer` (D90). Ogni `BendingLine` diventa la sua
parte dentro l'outer attuale (`topo.geometry.cut_by(..., keep="inside")`):
più corta, divisa in un `BendingLine` per pezzo se il vuoto la attraversa, o
tolta se è tutta fuori. Una piega che corre lungo il bordo resta com'è.

**Muta** `result`: sostituisce `bending_lines` di ogni cluster; una piega
cambiata ha `start`, `end`, `length` nuovi e `dashes` vuoto (si rifà con
`trim_bending_lines`). Un `Diagnostic` in `result.warnings` per ogni piega
cambiata: `bend-shortened` (con i mm persi) o `bend-removed`.

```python
cluster.outer = topo.Contour.from_segments(
    topo.geometry.contour_minus(cluster.outer.segments, topo.geometry.circle(1.5, center=c))[0],
    role=cluster.outer.role, depth=cluster.outer.depth, parent=cluster.outer.parent)
clip_bending_lines(result)
```

### `widen_gaps`

```python
snapbend.flat.widen_gaps(result, min_gap: float) -> Result
```

For decorative panels with free-form cuts, called on purpose: `detect_flat`
never does. The gaps between the cuts (`topo.geometry.gaps`) are brought to at
least `min_gap` mm by deforming the curves (D92, D110). `min_gap` is a process
choice, no default.

Only inners made of clamped non-rational B-splines alone are deformed (the
control points of the span under each minimum, the smallest move: same knots,
same control-point count); two curves move half each. **The outer, holes,
slots, windows and everything in the overlay never move.** A curve with no
room, that would end with a narrower gap than it had or across another cut,
stays as drawn. Tips (sides converging to 0 with no minimum) are not looked at.

**Mutates** `result`: `cluster.inners`. One `gap-widened` `Diagnostic` per
deformed curve (its largest move), one `gap-too-narrow` per gap left under
`min_gap`, with its two points.
**Raises** `ValueError` if `min_gap` is not a finite number > 0.

```python
result = detect_flat(doc, "holes")
widen_gaps(result, 1.0)          # free-form cuts at least 1 mm from any other
```

### `change_length`

```python
snapbend.flat.change_length(result, start: tuple[float, float], end: tuple[float, float],
                            by: float) -> Result
```

The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across the infinite line through `start` →
`end` (D98, D100): everything on the left of the line (looking from `start` to
`end`) moves rigidly by `by` along the left normal; where a curve crosses
the line a straight bridge perpendicular to it joins the two sides (a slot
across the line gets `by` longer). A contour that only rests on the line with a
side moves, or stays, whole: a line along an edge of the part does not lengthen
it. An open curve lying on the line — a bend line, `BendingLine.start/end/dashes` included —
moves by `by / 2`, the middle of the bend zone. A hole or a text wholly
beyond the line moves whole and keeps its shape and its distance from the
bend. Every topo primitive (`topo.geometry.cut_and_shift`). Swap
`start`/`end` to move the other side; for several bends call it once per
bend, reading each next bend from the result. `snapbend.bend_stretch` gives
`by` from each bend's K.

With `by < 0` a strip `|by|` wide, centred on the line, is removed and the
left side closes the gap: the exact inverse of lengthening. Only straight
edges perpendicular to the line (within 0.01 mm over the strip, for drawings
with rounded coordinates) may be in the strip; a hole, a corner, an arc
or a slanted edge there is refused, and `result` is left untouched.

**Mutates** `result`: every cluster's outer and inners (inners re-linked to
the new parents), the overlay items, `result.loose`, `result.texts`
(position and drawn geometry; `measures` are not moved). A `Hole` crossed by
the line keeps its `diameter`, no longer true.
**Raises** `ValueError` if `by` is 0 or not finite, `start` and `end` are the
same point, or the strip to remove holds anything but perpendicular edges.

```python
from snapbend import bend_stretch
from snapbend.flat import detect_flat, change_length

result = detect_flat(doc, "all")
(bend,) = result.clusters[0].features("bending_lines")
(row,) = bend_stretch([90], thickness=2.0, total=1.5)
change_length(result, bend.start, bend.end, row.by)
```

### `add_hole`, `add_inner`

```python
snapbend.flat.add_hole(result, center: tuple[float, float], diameter: float) -> Result
snapbend.flat.add_inner(result, contour: list[dict] | list[segment]) -> Result
```

A round hole, or one closed inner contour, added to a part already read (D103).
`contour` is in the schema of `topo.load_geometry` (roles are ignored) or is a
list of topo primitives, as `topo.geometry.rectangle` returns. The part is the
one the shape lies in; an island before the part around its window. A hole is a
`Hole` at any diameter (`source="labeled"`), an inner stays an inner even if it
is a circle.

**Mutates** `result` (`overlay["holes"]`, `inners`) and returns it.
**Raises** `ValueError`, with `result` untouched: a diameter not finite or not
> 0, a contour not closed or more than one, a shape not wholly inside a part, or
one that touches or overlaps another cut (a countersink counts with its outer
diameter). A hole on a bend line is accepted.

### `chamfer_corners`, `round_corners`

```python
snapbend.flat.chamfer_corners(result, size: float, corners: list[tuple[float, float]]) -> Result
snapbend.flat.round_corners(result, radius: float, corners: list[tuple[float, float]]) -> Result
```

The corners at the given points (within 0.01 mm), of an outer or of an inner
contour, cut with a chamfer of `size` along each side or an arc of `radius`
(D103). `corners` is required: a drawing has many, which ones is the caller's.
A corner that points into the material is filled.

**Mutates** `result` (the contours; inners re-linked) and returns it.
**Raises** `ValueError`, with `result` untouched even when only one point is
wrong: not a corner between two straight sides, a cut longer than what is left
of a side, another cut, another edge or a bend line in the way.

```python
result = detect_flat(topo_dxf.load_dxf("part.dxf"), "all")
chamfer_corners(result, 10, corners=[(0, 0), (0, 200)])
add_hole(result, (25, 40), 9)
```

### `find_reliefs`, `CornerRelief`

```python
snapbend.flat.find_reliefs(result) -> list[CornerRelief]
```

Every corner of a read part where two bends meet, with the relief drawn there
(D113). The bends must have been read (`features="all"`). Changes nothing.

| field | |
|---|---|
| `crossing` | where the two bend lines meet |
| `shape` | the `RoundRelief`, `SquareRelief` or `OblongRelief` that draws the same cut, sizes included; `None` if there is none or it is another shape |
| `is_sharp` | no relief there |
| `depth`, `zone` | how deep it goes into the base; how far from its line each bend is freed (`None` if sharp) |
| `problem` | why it cannot be replaced, `""` if it can |
| `cluster`, `bend_a`, `bend_b` | the part and its two `BendingLine`, counter-clockwise |

### `replace_reliefs`

```python
snapbend.flat.replace_reliefs(result, relief, *, thickness=None) -> Result
# relief: Relief | Callable[[CornerRelief], Relief | None]   (ReliefRule; None: leave that corner)
```

The old relief taken out and the new one cut in, at every corner or where the
rule says; a sharp corner gets one too. Wall edges and bend lines are carried to
the new cut (the dashes of those bends are dropped). A size left at `None` comes
from the old relief, the width of an `OblongRelief` from `thickness`.

**Mutates** `result` and returns it. **Warns** in `result.warnings`:
`relief-smaller` (it frees the bends less than the old one), `relief-unchecked`
(the corner was sharp), `relief-kept` (a corner with a `problem`, left as it was).
**Raises** `ValueError`, with `result` untouched: a rule that gives a shape to a
corner with a `problem`, a size missing or too small, a whole wall edge taken, another
cut or part in the way.

```python
replace_reliefs(result, OblongRelief(), thickness=3)
replace_reliefs(result, lambda c: None if c.problem else OblongRelief(width=3, depth=8))
```

### `find_near_cuts`, `NearCut`

```python
snapbend.flat.find_near_cuts(result, *, thickness, calibration="default", angle_deg=90,
                             material="acciaio", min_distance=None) -> list[NearCut]
```

Every hole or inner contour whose border is nearer than `min_distance` to a bend
line of its part (D114, D115). `min_distance=None`:
`Calibration.min_cut_distance(thickness, angle_deg, material)`, half the bent zone
(radius and K of the calibration) plus 2t; 9.12 mm at 3 mm with the default one.
The thickness is asked for because a cutting file does not carry it, nor the
angle: 90° is assumed. The bends must have been read (`features="all"`). Changes
nothing.

Not listed: a cut that crosses the bend line or lies against it, one beside a stretch already open,
a notch of the outer.

| field | |
|---|---|
| `distance` | from the border of the cut to the bend line |
| `start`, `end` | the cut projected on the bend line, its whole width |
| `cluster`, `bend`, `cut` | the part, its `BendingLine`, the `Hole` or `Contour` |

**Raises** `ValueError` on a measure that is not valid.

### `open_bends`, `BendOpening`

```python
snapbend.flat.open_bends(result, opening=None, *, thickness, calibration="default", angle_deg=90,
                         material="acciaio", min_distance=None, at=None, move_touching=False) -> Result
snapbend.flat.BendOpening(shape="stadium", width=None, overhang=0.0)   # or "rectangle"
```

A small opening on the bend line beside each cut too near it, so the bend does
not pull it out of shape. **With `opening=None` nothing is cut**, each cut is only
reported. The straight sides are as long as the cut is wide along the bend, plus
`overhang` at each end; the round ends of a stadium come after them. `width=None`:
`Calibration.opening_width(thickness)`; in the default one 1.0 mm up to 3 mm of
sheet, then 0.2 more per mm (1.2 at 4, 2.0 at 8). `at`: only these, picked from `find_near_cuts` on the same `result`. Two
openings with less than their width between them become one. The bend line is cut at
the opening, one `BendingLine` per piece; they still count as one bend. The dashes
of a cut line are dropped: `trim_bending_lines` after, not before.

A cut so near that its own opening would touch it gets none, only a warning. With
`move_touching=True` it is moved instead, square to the bend, until its nearest
side lies on the bend line (D117); a straight side cuts the bend line too. Texts
and loose marks drawn on it stay where they are. To move only some, pass them in
`at`.

**Mutates** `result` (`inners`, the overlay) and returns it. **Warns** in `result.warnings`:
`cut-near-bend` (nothing was asked for), `cut-touches-opening` (left as it was, or
no room to move it), `cut-moved` (with the millimetres), `bend-opening-skipped` (it
would touch another cut or the border).
**Raises** `ValueError`, with `result` untouched, on a measure that is not valid.

```python
open_bends(result, BendOpening(), thickness=3)
open_bends(result, BendOpening("rectangle", width=1.5), thickness=3, min_distance=12)
```

### `find_angled_ends`, `AngledEnd`

```python
snapbend.flat.find_angled_ends(result, *, thickness, calibration="default", v_opening=None) -> list[AngledEnd]
```

Every end of a bend where the outline does not go straight across and a side comes
inwards over the die, `v_opening / 2` on each side of the bend line (D118): a
flange cut at 45° to be welded, as in a frame. `v_opening=None`:
the die of the calibration for the thickness; the default one knows none, and without
a die the answer is empty. The bends must have been read (`features="all"`). Changes nothing.

| field | |
|---|---|
| `at` | where the bend line meets the outline |
| `angle` | of the material there, in degrees; 180 (within 0.5) is straight across and not listed; a 45° mitre on one side is 135 |
| `length` | of the opening: how far the side comes in over the die, projected on the bend line |
| `end` | where it ends on the bend line |
| `cluster`, `bend` | the part and its `BendingLine` |

**Raises** `ValueError` on a measure not finite or not > 0.

### `open_angled_ends`

```python
snapbend.flat.open_angled_ends(result, opening=None, *, thickness, calibration="default",
                               v_opening=None, at=None) -> Result
```

A `BendOpening` cut from the outline along the bend at each of those ends, or only
at the ones in `at`. **With `opening=None` nothing is cut.** The straight sides stop
at `AngledEnd.end`; width as in `open_bends`. The bend line is cut there, its dashes
dropped.

**Mutates** `result` (`outer`, `bending_lines`) and returns it. **Warns**:
`bend-end-angled` (nothing was asked for), `bend-opening-skipped` (another cut in the
way, or the part would come apart), `die-unknown` (an opening asked for without a die:
nothing is cut). **Raises** `ValueError`, with `result` untouched,
on a measure that is not valid.

```python
ends = find_angled_ends(result, thickness=3, v_opening=24)
open_angled_ends(result, BendOpening(), thickness=3, at=[e for e in ends if e.angle < 150])
```

### `add_tabs`

```python
snapbend.flat.add_tabs(result, width: float = 2.0, count: int = 4,
                       min_size: float = 1.0,
                       points: Sequence[tuple[float, float]] | None = None,
                       small_to_loose: bool = False) -> Result
```

Tabs (micro-joints) that keep every island in its window (D93). An island is
a cluster `detect_flat` split off because it lies inside a hole of another
part (D88). The outer of a part never gets tabs. Each island gets `count`
tabs `width` mm wide, at rays equally spaced from its centroid; each goes to
the nearest facing boundary — the window, or a sibling island in the same
window when that one is nearer. The strips are `topo.tools.strips`: one that
would cross another cut or another tab is rejected and the next nearest
boundary is tried. An island whose smaller bbox side is under `min_size` mm
(default 1, D95) gets none and falls — it is still an obstacle, never a
tab's partner; with `small_to_loose=True` it is not a part either: its
cluster leaves `result.clusters` and its contours go to `result.loose` as
`unknown` closed curves of the host (`island-to-loose`); so does one that no chain of tabs joins to the part. Defaults
from smoother's prototype. Works on every topo primitive (lines, arcs,
ellipses, B-splines, parabolas, hyperbolas, formulas, clothoids). Run it
last: an opened cut is not closed again by `heal`.

`points` places the tabs by hand instead (D94): one tab per point, from the
boundary nearest to it — an island or a window, within `width` mm, else a
`tab-point-unused` warning — to the nearest other boundary facing it.
`count` and `min_size` are not used; an island with no point falls.

**Mutates** `result`: a tabbed island is merged into the part around it (its
inners, overlay, loose curves and texts go to the host, its cluster leaves
`result.clusters`, every `cluster_ref` is renumbered); the window and the
island's outer are replaced in `cluster.inners` by the closed cuts left
between the tabs. Deeper islands are merged first. `Diagnostic`s:
`island-tabbed` per window, `island-not-tabbed` per island that falls,
`tab-rejected` per tab topo refused on every boundary.
**Raises** `ValueError` if `width` is not a finite number > 0 or `count` is
not an int >= 1, or `min_size` is not a finite number >= 0.

```python
result = detect_flat(doc, "all")
add_tabs(result, width=1.5, count=3)
add_tabs(result, points=[(35, 0), (0, 40)])   # by hand: on the island, on the window
```

```python
import topo, topo_dxf
from snapbend.flat import detect_flat, describe_features

result = detect_flat(topo_dxf.load_dxf("pezzo.dxf"), features="all")
if result.is_valid:
    print(describe_features(result.clusters[0]))
    topo_dxf.to_dxf(result, allow_invalid=False).saveas("pezzo_letto.dxf")
```

---

## Sezioni in una tavola a viste — `snapbend.drawing` (richiede topo)

### `find_sections`

```python
snapbend.drawing.find_sections(
    result: topo.Result,                           # da topo.island()
    table: SheetThicknessTable | None = None,      # None -> sheet_thicknesses.json
) -> list[DrawnSection]
```

Quali contorni chiusi della tavola sono sezioni di lamiera (MAP.md D69).
Legge con `read_section()` ogni contorno da solo — outer di un'isola, suoi
`inners`, `ClosedCurve` in `loose` senza ruolo non strutturale. Uno alla
volta: i profili chiusi (tubi) non si cercano. Torna solo ciò che è
`is_sheet_metal`; piegata o no lo dice `reading.is_bent`. Non muta `result`,
non solleva. Contorni con spline o ellissi non si leggono.

`DrawnSection`: `contour` (outer, inner o `ClosedCurve` di `loose`),
`cluster_ref` (indice dell'isola in `result.clusters`, `None` fuori da
tutte), `reading` (`SectionReading`).

```python
import topo, topo_dxf
from snapbend.drawing import find_sections

result = topo.island(topo_dxf.load_dxf("tavola.dxf"), max_gap=0.5)
for s in find_sections(result):
    print(s.cluster_ref, s.reading.thickness, s.reading.centerline_segments, s.reading.angles)
```

---

## Il flusso completo, in ordine

```python
from snapbend import Bend, BentProfile, Calibration, read_section
from snapbend.model.section import Section

# 1. Generare uno sviluppo da parametri, zero disegno coinvolto
flat = BentProfile(
    flanges=[100, 110], bends=[Bend(angle=90)],
    thickness=3, width=300, calibration="default",
).develop()
flat.to_dxf("sviluppo.dxf")           # richiede topo

# 2. Le quote come le dà un carpentiere (esterno-esterno), non a mezzeria
sec = Section.from_external_flanges("L", [100, 110], [90], thickness=3)
sec.to_dxf("sezione_quotata.dxf")     # vista in sezione con le quote marcate

# 3. Leggere un contorno esistente (round-trip sullo stesso pezzo)
reading = read_section(sec.section().entities)
assert reading.is_sheet_metal and reading.is_bent
assert reading.centerline_segments and reading.thickness == 3

# 4. Dalla lettura, ricostruire e sviluppare
rebuilt = Section.default("L", reading.centerline_segments, reading.angles, reading.thickness)
flat2 = rebuilt.to_bent_profile(width=300, calibration="default").develop()
```
