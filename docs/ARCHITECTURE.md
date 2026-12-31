# ARCHITECTURE — come è fatto `snapbend`, e come si incastra col resto

Questo file spiega il flusso e i confini fra i pezzi (topo, snapdraw,
snapbend, pippo) — non ripete l'API (quella è `docs/API.md`)
e non ripete le decisioni (quelle sono `MAP.md`). Se riapri il codice fra
un mese e non si capisce più niente, il punto di partenza è questo file,
non il codice.

---

## I quattro pezzi, in una frase ciascuno

- **topo** — motore 2D generico: legge un file CAD (DXF/DWG), lo ripara
  (`heal`), trova i contorni chiusi e li raggruppa in cluster con
  gerarchia esterno/interno. Non sa cosa sia la lamiera, un foro, una
  piega — vede geometria (`contour_shape`, `concentric_groups`,
  `arcs_around`: "cerchio", mai "foro") e ruoli (`outer`, `inner`, più
  quelli che un consumatore registra).
- **snapdraw** — repo sorella (cartella locale `framer/`, package
  `snapdraw`). Capisce in un disegno dov'è la cornice e il cartiglio
  (altrimenti `heal` la vede come un `outer` normale e falsa tutto quello
  che viene dopo), legge il cartiglio, le viste (con `topo.island()`) e i
  fori sulle viste come notazione del disegno.
- **snapbend** (questo repo) — sa cosa sia la lamiera piegata. Tre lavori:
  **calcolare** uno sviluppo da parametri (`Cone`, `Cylinder`,
  `BentProfile`, `BentPanel`: tutti `Sheet`), **leggere** un contorno per capire se è lamiera
  piegata e con che misure (`read_section`), e **leggere un file di
  taglio** sopra `topo.heal()` — fori, svasature, filettati, pieghe,
  incisioni (`snapbend.flat`).
- **pippo** — non ancora scritto, vive fuori da questo repo.
  L'interprete di disegno: prende un file CAD intero, usa snapdraw per
  togliere la cornice dal conto e topo per trovare i cluster, e per
  ciascuno decide cosa fare — fra cui chiedere a
  `snapbend.read_section()` "in questo cluster c'è lamiera piegata?".
  Il nome è deciso l'11 set 2026 (prima non ne avevamo uno, e infatti
  confondeva).

```
file CAD (DXF/PDF)
      |
      v
  topo_dxf.load_dxf() / topo_pdf.load_pdf()
      |
      v
  snapdraw -- toglie cornice/cartiglio dal conto, PRIMA di heal --
      |     (snapdraw legge il disegno grezzo: una cornice ha una firma
      |     sua — un rettangolo enorme rispetto al resto, spesso su un
      |     layer/blocco a parte — che va riconosciuta prima che heal la
      |     tratti come un outer normale, non dopo su un risultato che
      |     l'ha già mischiata dentro. Se snapdraw sbagliasse questo
      |     ordine, andrebbe deciso lì, non qui)
      |
      v
  topo.heal()  ->  Result { clusters: [...] }   (+ snapbend.flat per fori/pieghe)
      |                             ognuno con .outer (Contour,
      |                             .segments ordinati) e .inners
      v
   PIPPO   -- per ogni cluster che sembra una vista di lamiera --
      |
      v
  snapbend.read_section(...)  ->  SectionReading
      |                             is_sheet_metal, is_bent, thickness,
      |                             centerline_segments/angles OPPURE
      |                             pure_arc_radius/pure_arc_angle_deg
      v
   PIPPO decide: costruisce un BentProfile/Cylinder/Cone con quei
   numeri, o scarta il cluster (non è lamiera), o segnala "non capito"
   (reading.notes)
```

**Pippo è una pipeline o un oggetto?** Una pipeline, per come è disegnato
sopra — un flusso file→topo→pippo→snapbend, non uno stato che vive a
lungo. Ma "pipeline" non vuol dire "funzione unica": dentro, cammina i
cluster e per ciascuno costruisce un piccolo referto (candidato lamiera,
scartato, non capito) — quello sì può essere un oggetto per cluster,
accumulato in un risultato finale interrogabile (stesso principio di
`SectionReading`: un oggetto tipizzato, non un dict sparso). Non è ancora
deciso per davvero — pippo non esiste — ma se dovessi scommettere è
questa la forma: pipeline all'esterno, oggetti-risultato all'interno.

---

## Cosa riceve pippo da snapbend, oggi

`read_section()` ritorna un `SectionReading` — un dataclass
interrogabile, non un dict sparso (vedi `python-code-style`: i risultati
sono oggetti tipizzati). Pippo lo legge così, in ordine:

| campo | pippo lo usa per |
|---|---|
| `is_sheet_metal` | **il cancello**: se `False`, questo cluster non è lamiera, pippo passa oltre. |
| `is_bent` | `True` = profilo piegato o arco calandrato; `False` = lamiera piatta (taglio, non piega). |
| `thickness` | lo spessore riconosciuto (o `None` se il segnale non c'è). |
| `centerline_segments` + `angles` | **solo se è un profilo a flange dritte** (L/U/Z/omega) — stesso formato che `BentProfile(segments=..., angles=..., thickness=...)` già accetta. Vuoti se non è questo il caso. |
| `pure_arc_radius` + `pure_arc_angle_deg` | **solo se è un arco puro senza flange** (sella calandrata, MAP.md D42) — pippo li passa a `Cylinder(sector_angle=...)`/`Cone`, non a `BentProfile`. `None` se non è questo il caso. |
| `notes` | perché il riconoscimento non è riuscito del tutto (spessore fuori tabella, centerline non ricostruita, ...) — diagnostica per un umano o per pippo che decide di scartare/segnalare. |

Regola pratica per pippo: **mai più di uno fra i due gruppi di misure
valorizzato insieme** — o è un profilo a flange (primo gruppo), o è un
arco puro (secondo gruppo), o nessuno dei due (`notes` dice perché).

## Cosa manda pippo a snapbend, oggi

`read_section(segments, ...)` takes topo primitives in any order, so pippo passes
`cluster.outer.segments` as it is; `snapbend.drawing.find_sections(result)` does it
for a whole sheet of views. Until D119 it took dicts, for the reasons in D43.

---

## The layers of `snapbend`

```
   recipes                          drawings
   core/: Cone, Cylinder,           DXF -> topo Document
   BentProfile, BentPanel                |
        |  develop()                     |  detect_flat()
        v                                v
        +---------> FlatSheet <----------+      flat/sheet.py
                        |  ^
                        |  |  flat/edit/: holes, corners, reliefs, openings,
                        |  +- tabs, longer flanges: same functions for both
                        v
                 to_dxf(), to_json()            io/
```

There is one flat piece (MAP.md D119). A recipe draws its outline with topo
primitives and hands it to the same reading a drawing goes through
(`flat/build.py`), then adds what only a recipe knows: each `BendResult` on its line, the
flanges, the numbers in `meta`.

| layer | what | must not import |
|---|---|---|
| `rules/` | bend formulas, calibrations, officina folder | topo, and any other layer |
| `model/` | what is true without a flat piece: `Sheet`, `BendResult`, the reliefs | every layer above, topo_dxf |
| `flat/` | `FlatSheet`, the reading, `features/` (`Hole`, `BendingLine`, `Engraving`, `Invalid`), `edit/` | `core/`, `drawing/`: it knows no recipe |
| `core/` | the recipes, and `Section`, the bent part seen from the side | `drawing/`, topo_dxf |
| `drawing/` | sheets with views: `read_section`, `find_sections` (D69) | `flat/`, `core/`, `io/` |
| `io/` | writing DXF | |
| `human_layer` | outside dimensions, stacked export | |

The reading never imports `flat/edit/`. What nobody said is `None` in `Sheet`, and
whoever needs it asks for it with a `ValueError`. Two methods import `io/` inside
their body: `FlatSheet.to_dxf()` / `.to_json()` and `Section.to_dxf()`. The rule is in
`pyproject.toml`, checked by `tests/gen_index.py --check` (in `tests/test_index.py`).

## Cosa espone `snapbend`, per chi ci costruisce sopra

Non solo una pipeline chiusa (`develop_from_external_flanges()`,
`export_part()`) — anche i pezzi sciolti, per chi vuole comporli da sé
(stesso spirito di `ezdxf`/`shapely`: oggetti tipizzati in mano al
chiamante, non solo funzioni-scatola-nera). Già veri oggi, non solo
un'intenzione — `Cone` stesso li usa così internamente, non solo un
esterno ipotetico:

- `Bend` — una piega sola, riusabile senza `BentProfile` attorno
  (`Cone`/`Cylinder` sfaccettati già lo fanno per le proprie pieghe).
- `Calibration`, `k_din6935`, `deduction_din6935` — la matematica del
  K-factor da sola, per chi vuole solo quella.
- `Section`, `FlangeFace`, `FlangeQuote` — il layer a quote umane, senza
  passare per forza da `develop_from_external_flanges()`.
- `read_section()` → `SectionReading` — leggere un contorno senza
  costruire nessuna forma.
- `snapbend.flat` — `detect_flat()` (dal `Document`, un solo ingresso),
  `describe_features()`, i ruoli e i tipi (`Hole`, `BendingLine`,
  `Engraving`): la lettura di un file di taglio sopra `topo.heal()`.
  `trim_bending_lines()` tratteggia le pieghe (D63).
  `clip_bending_lines()` le accorcia all'outer dopo che il chiamante gli ha
  tolto materiale (D90).
  Una piega è una linea che attraversa il pezzo (D52), anche se un vuoto la
  interrompe (D53).
- `FlatSheet.result`: the `topo.Result`, for whoever goes on with topo.

---

## Cosa non è ancora pulito (onesto, non nascosto)

- Dove snapdraw entra nel flusso rispetto a `heal()` (sopra, nel
  diagramma): snapdraw assegna i ruoli di cornice e cartiglio agli edge
  prima della lettura di topo (`heal` o `island`, scelta del chiamante).
  Il diagramma lo mette prima di `heal` perché è il caso di snapbend; per
  le viste snapdraw usa `island`, che snapbend non tocca.
- `pippo` è un nome, non un repo: il suo posto nel diagramma è
  un'ipotesi, da correggere sui fatti quando esisterà.
