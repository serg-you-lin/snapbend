# SCRIPTS — script di esplorazione dell'API

Script standalone alla **radice del repo** (numerati), uno per area
dell'API pubblica di `snapbend`. Girano senza argomenti
(`python 00_cone_cylinder.py`) e scrivono in `output/` (ignorata da git).
Sono la palestra per capire e collaudare l'API, non codice di libreria.

Gli script che usano la calibrazione `tipo_misurato` (04, 05, 07, 08, 10)
la leggono dalla cartella officina scelta con `set_officina` (MAP D60, D62);
`05` la prende come argomento.

Quelli che generano il DXF richiedono topo
(`pip install "g-topo[dxf]>=1.2"`); il resto gira liscio.

| script | area API | cosa mostra |
|---|---|---|
| `00_cone_cylinder.py` | `Cone`, `Cylinder` | sviluppo liscio da calandra di un cono e di un cilindro → due DXF |
| `01_faceted.py` | `Cone(faceted=…)`, `Cylinder(faceted=…)` | sviluppo sfaccettato (N facce piane + pieghe) per chi non ha la calandra; 8 vs 12 facce |
| `02_compare_cone.py` | `Cone` liscio vs `Cone(faceted=…)` | stesso cono nei due modi, confronto numerico (angolo, area, bbox) fianco a fianco |
| `03_margin_orientation.py` | `Cone`/`Cylinder` — `orientation`, `seam_margin` | i due parametri di layout: quale asse è il lato lungo, margine di saldatura tolto in parti uguali; `show_margin_reference=True` |
| `04_bend.py` | `Bend`, `BentProfile`, `Bend.from_included()` | lo stesso pezzo (squadra a L "L3" di officina 1) sviluppato con le due calibrazioni incluse (`default` / `inside_sum`) fianco a fianco, confrontate con lo sviluppo vero del `.bnc`. Ogni riga dice cosa ha usato (misurato / stima DIN) e con che cava. Docstring lunga, per un piegatore: la formula, da dove vengono `r` e `K`, la scaletta del `K`, perché non serve impostare niente per partire (`MAP.md` D33). Chiude con `Bend.from_included()` (MAP.md D49): stesso angolo incluso passato a mano/via `from_included`/sbagliato diretto, tre sviluppi a confronto |
| `05_compare_calibrations.py` | `BentProfile(calibration=…)`, `Calibration` | per ogni DXF di officina nelle cartelle L/U/Z/O della cartella officina passata come argomento (`python 05_compare_calibrations.py <cartella>`): lunghezza sviluppo REALE (TruBend) vs calibrazione `default` (DIN 6935) vs calibrazione `tipo_misurato` (misurati). Richiede la cartella officina con i pezzi. |
| `06_external_quotes.py` | `external_flanges_to_centerline()`, `centerline_to_external_flange()` | layer umano (Fase 3.1, MAP.md D28): quote esterno-esterno di una L → quote a mezzeria → `BentProfile` → DXF, e ritorno per verifica |
| `07_compare_calibrations_external.py` | come sopra + `BentProfile(calibration=…)` | la stessa L 100×110s3 (quote esterne) con tre calibrazioni — `tipo_misurato` (misurati), `default` (DIN 6935), `inside_sum` — tre DXF a confronto |
| `08_human_layer.py` | `develop_from_external_flanges()` | l'API pubblica di Fase 3.2 (MAP.md D30): stessa L 100×110s3, ma senza vedere la mezzeria — quote esterne + `Bend` dentro, `FlatGeometry` fuori |
| `09_section_view.py` | `Section.from_external_flanges()`, `flange_quotes()`, `to_dxf()` | vista in sezione del pezzo PIEGATO con le quote marcate (Fase 3.3/3.4, MAP.md D31): L 100×110s3 (quote tutte esterne) e una Z (l'anima esce dichiarata "a mezzeria", nessuna faccia esterna coerente) |
| `10_export_part.py` | `export_part()` | export a livelli impilati in verticale (MAP.md D32): stessa L 100×110s3, un file solo taglio e uno taglio+sezione quotata+header, per vedere lo stacking |
| `11_split_pieces.py` | `Cone`/`Cylinder` — `split`, `calibration` | cono/cilindro divisi in N pezzi uguali saldati (`split=2`, liscio e sfaccettato — MAP.md D46), raggio/K sfaccettato dalla calibrazione dell'officina (MAP.md D45). Lo sfaccettato esportato CON e SENZA la vista in sezione quotata (costruita da una `Section` equivalente, come una L — MAP.md D48: non passa da `export_part()`, che ricalcolerebbe lo sviluppo con la formula sbagliata) |
| `12_selle.py` | `Cylinder(sector_angle=…)` | una mezzaluna — settore LIBERO, non una frazione del giro (sella calandrata, MAP.md D42) — liscia e sfaccettata, quest'ultima anche lei con/senza vista in sezione |
| `14_invalid_inner.py` | `snapbend.flat.detect_flat(min_inner_distance=…)`, `Invalid` | contorni interni che non vanno bene (MAP.md D76, D77): un inner a meno di N mm dall'outer (soglia del chiamante, default `None`) diventa un `Invalid` sul layer `Invalid`, non un foro, area netta invariata; un anello che tocca l'outer (la vaschetta con le sue quattro pieghe) non è un inner e le pieghe tornano lette. Pezzo costruito con `topo.geometry`, scrive `output/14_invalid_inner.dxf` e `output/14_vaschetta.dxf` |
| `15_cono_a_settori_json.py` | `Cone(split=2, faceted=True)`, `FlatGeometry.to_dxf`, `.to_json` | cono in due metà a settori piani: scrive DXF di taglio e JSON dei metadati (D82); la `quantity` del JSON esce `× split` da sola (D83). Scrive in `_debug/`, fuori dal repo |
| `16_add_cutouts.py` | `FlatGeometry.add_hole`, `.add_inner` | holes and a slot added to a generated L (D101): positions quoted on the bent part, carried onto the development by `FlatFlange.position()`; then a hole off the part, refused. Writes to `_debug/`, outside the repo |
| `17_corners.py` | `FlatGeometry.chamfer_corners`, `.round_corners` | the corners of an L chamfered, rounded, or one flange each way (D102), with the net width of the two free edges. Writes to `_debug/`, outside the repo |
| `18_edit_read_part.py` | `snapbend.flat.add_hole`, `.add_inner`, `.chamfer_corners`, `.round_corners` | the same operations on a flat pattern read from a DXF (D103): before and after in two files, then a hole over another, refused. Writes to `_debug/`, outside the repo |
| `19_panel.py` | `FlatSheet`, `BentPanel`, `PanelSide`, the reliefs | the same box with a round, square and oblong relief, walls that cover, mitred and short lips, an octagon, a sheet with no bends, and a wrong design that gives warnings (D104, D105). Writes to `_debug/`, outside the repo |
| `20_replace_reliefs.py` | `snapbend.flat.find_reliefs`, `.replace_reliefs` | the round reliefs of a box read from a DXF turned into torn ones, all, then only those a rule picks (D113). Writes to `_debug/`, outside the repo |
| `21_open_bends.py` | `snapbend.flat.find_near_cuts`, `.open_bends` | openings on the bend line beside the holes too near it: none by default, stadiums, rectangles, a thicker sheet, a hole that touches the opening moved onto the bend (D114–D117). Writes to `_debug/`, outside the repo |
| `22_open_angled_ends.py` | `snapbend.flat.find_angled_ends`, `.open_angled_ends` | the side of a frame, flange cut at an angle: an opening at both ends of the bend, only at the 45° one, with a wider die (D118). Writes to `_debug/`, outside the repo |

## Generatori — non sono script di esplorazione

Vivono in `tests/` perché producono artefatti (fixture / calibrazioni), non
esplorano l'API — spostati lì dal vecchio `scripts/` nel refactor a strati
(`MAP.md` D26).

| script | cosa produce |
|---|---|
| `tests/generate_section.py` | le 12 sezioni golden (L/U/Z/O × sp 1/3/10) in `output/sections/` (ignorata da git), `.dxf` + `.json` |

La calibrazione misurata e la ricostruzione da `.bnc` + DXF stanno fuori dal
repo, in uno strumento privato di officina: i `.bnc` sono dati del CAM (MAP D59).
