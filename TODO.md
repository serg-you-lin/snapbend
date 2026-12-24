# TODO — cosa manca, in ordine

Unico posto per il lavoro aperto. Le decisioni e il perché stanno in
`MAP.md`; qui non si ripetono, si rimanda con "vedi `MAP.md` D...".

## Session plan (2026-12-18, updated 2026-12-19)

Open work split into independent sessions, in the suggested order. Each one
starts from this list; details live in the section it points to. Delete it here
when done, together with the item in its section.

- [ ] **S10 — Boxes, bends on more axes** (section "Parcheggiato — Fase
  4/5"), with corner notches/reliefs on the D101 mechanism.
- [ ] **S11 — Stretch of a flat pattern** (section "Stretch of a flat
  pattern"): the consumer script on the real file, then the K items of
  "K-factor da script".
- [ ] **A title block read as a part (MAP.md D99).** `detect_flat` counts the
  frame of a title block as a cluster, and with topo 1.1.1 a logo inside it
  becomes inners and islands. Decide whether snapbend recognises it and
  leaves it out, and by which fact. Test case to build: an invented title
  block with a logo in a nested block, no real drawing.
- [ ] **Client logos in the git history (MAP.md D99).** Removed from the six
  drawings, still in the past commits, pushed. The history is rewritten
  later, not urgent (Federico, 23 Dec 2026); topo's side is already clean.
- [ ] **S12 — Flat length vs die width** (section of the same name): explain
  the press-brake numbers, answer for the operator.
  **Frozen** (Federico, 23 Dec 2026): no access to the CAM for about two
  weeks, resume around 6 Jan 2027.

## Trial of `Cluster.update_tree()`, branch `topo-update-tree` (MAP.md D106)

- [ ] **Merge into `main` only when topo 1.2 is out** and `update_tree()` takes
  the same contour twice ("Richieste a topo"): then the `expectedFailure` of
  `tests/flat/test_tree.py` becomes a plain test, and the `try` in `add_inner`
  goes if nothing can raise there any more.
- [ ] **A hole drawn on two layers** (holes and cut) is taken from the area
  twice, before D106 too: a labeled `Hole` and an inner that are one circle.
- [ ] **A hole tangent to the outer: Federico decides** (it would reopen D76).
  Measured: `_release_touching_rings` puts it in `loose` as one unknown
  circle, so it is not cut, the area keeps it as material, and the only trace
  is topo's `crossing` warning; a countersink becomes a plain hole; what lay
  in the circle rises to depth 1 and is counted as a void. The rule was made
  for a ring of bend lines, whose sides are all straight. Proposal: release
  only the rings made of straight sides alone; a ring with an arc stays an
  inner of the part, and is a hole or an `Invalid` like any other.
- [ ] **`widen_gaps` with a `min_gap` the part has no room for** pushes an inner
  out of the outer: a 40x40 window in an 80x80 part, `min_gap=45`. Before D106
  in silence, now `ValueError` from `update_tree()` with the part half
  changed. It should refuse, or stop with `gap-too-narrow`.
- [ ] **`topo_gaps.near`**: its way round the `gap` that never returned is no
  longer needed (topo 1.1.3, D380; checked, 45.0 in 5 ms).

## Isole e linguette (MAP.md D88, 30 novembre)

- [ ] **Testi dentro un'isola.** `_split_islands` sposta il `cluster_ref` delle curve
  sciolte, non quello di `result.texts`: oggi snapbend non chiama `anchor_texts`,
  da rivedere se lo farà. Non riguarda le linguette (`add_tabs` sposta già anche i testi).
- [ ] **Linguette su un file reale.** Provate solo su pezzi costruiti (D93–D95):
  la prova vera si fa in una sessione di smoother, che le usa. Real case
  (Federico, 23 Dec 2026): a text inside a frame, whose letter counters (the
  9s and 0s) become islands that fall out without tabs.

## JSON dei pezzi generati (MAP.md D82, D83, D96)

- [ ] Un campo in testata che dica "generato da snapbend" (oggi `source_format` è `geometry`,
  vocabolario di topo). `topo.save_json` non accetta campi in testata (`extra` è per
  cluster): chiesto a topo, vedi "Richieste a topo".

## Feature sul pezzo generato (Federico, 19 Dec 2026)

One mechanism, decided in MAP.md D101 and D103 (the same on a part read from a
file).

- [ ] **Box corner notches**: the item in "Parcheggiato — Fase 4/5" (S10).
- [ ] **Corners of the smooth cone** (MAP.md D102): a line meets an arc there,
  `chamfer_corners` / `round_corners` refuse it. To do when a real case asks.
- [ ] **`export_part` takes no features** (MAP.md D101, D102): it develops the
  part inside, so holes and corners cannot be added before it writes.

## K-factor da script (Federico, 19 Dec 2026)

- [ ] **One K concept for every bend (MAP.md D97).** Today `Bend(k_factor=...)`
  inside `BentProfile` is silently ignored: `Calibration.deduction_detail` takes
  no K, while faceted `Cone`/`Cylinder` honour `facet_k_factor` with
  `rule="esplicito"` (`resolve_facet_bend`). Make `BentProfile` honour
  `Bend.k_factor` the same way, one ladder: measured > explicit K > K per
  material > DIN 6935, as `resolve_facet_bend` does for the facets.
- [ ] **`inside_sum` on faceted `Cone`/`Cylinder` crashes** (`TypeError`: K is
  `None`), before D97 too. "Inside dimensions, radius 0" has no clear meaning
  for a facet chord: ask Federico what it should do (an error that says so,
  or a meaning).
- [ ] **Change K from a script when known.** Today: a `Calibration(data)` built
  in the script (`k_per_materiale`, measured rows) or a JSON in the officina
  folder (`set_officina`); `facet_k_factor` on faceted `Cone`/`Cylinder`.
- [ ] **Derive K from a measurement** (e.g. a measured flat length). Nothing in
  `docs/INDEX.md` does it today: a measured row (`_measured_row`) gives the
  deduction directly (`external_to_centerline_deduction`), no K comes out.
- [ ] **Reverse engineering of a flat pattern** (Federico, 23 Dec 2026): given
  a flat (its bend lines, passed by the caller) and the shape of the profile
  it bends into (a `Section` / `read_section` / external flanges), snapbend
  gives each bend's deduction and K — the inverse of
  `BentProfile.develop()`. Pieces already there: the flange lengths between
  bend lines on the flat, the profile's flanges, `bend_allowance_from_deduction`
  (deduction → allowance), `external_to_centerline_deduction`. Missing: the
  function that pairs flat flanges with profile flanges and returns one row
  per bend (deduction, K, warning outside [0, 0.5] as D98). Same item as the
  one above, from the geometry instead of a number.
- **Rule for every K/stretch API (Federico, 23 Dec 2026)**: snapbend never
  reads a layer or a press-brake text. Bend lines, angles, current K come
  from the caller (who may read layer `Bend` and the `BEND ... K BD` texts
  in its own script, as `_debug/2026-12-23_snapbend_stretch/stretch_examples.py`
  does).

## Stretch of a flat pattern (Federico, 23 Dec 2026)

"Lo stratch" (K-factor item above) is a stretch: lengthen a flat pattern by
a target amount, spread over its bend lines. The material is in a folder
outside the repo (`sb_stretch/`).

What the shop script `sb_stretch/stratch_2.py` does: reads `THICKNESS=` and
the `BEND ... A R K BD` texts on layer `Bend`; groups collinear bend lines;
raises every K by the same `delta_k = target / (t * sum(angles in rad))`;
shifts the geometry beyond each bend by `angle * t * delta_k`; rewrites K and
BD in the texts. Only bend lines parallel to X, stretch only in Y.

- [ ] **The stretcher prototype (MAP.md D100)** is written, outside git:
  `_debug/2026-12-24_snapbend_stretcher/stretcher.py`. It reads `THICKNESS=`
  and the `BEND ... A R K BD` texts (a K not written is `None`), takes one
  measure over all bends, mm on single bends or a new K on single bends, and
  rewrites K and BD. Open: Federico tries it on real parts; then K from the
  profile (section "K-factor da script").
- [ ] **A text lying on the line** is not moved by `change_length` when it
  makes the part longer, while the bend line goes by half (when shorter, both
  go by half). The prototype puts the BEND texts back by itself.
- [ ] **A `Hole` crossed by the line** keeps its `diameter`, no longer true
  (it is bridged into a slot). Decide what it becomes when a real case has
  one.
- [ ] **Two flavours**: stretch spread over the bend lines (the script) and
  stretch of a plain length, no bend involved. Test for both: the 0.8 mm
  part with two 90° bends Federico named in `sb_stretch/` (file name not
  written here: it carries a part code).
- **The outputs are trials, none is a reference** (Federico, 23 Dec 2026). `sb_stretch/output_dello_script/`
  holds outputs of the same 6 mm part: `_stratched` is 13 mm taller in Y
  with K unchanged; `_stretched`, `_2mm` and `.dxf_2mm` are 7.8 mm wider in
  X (and `_stretched` 2 mm taller in Y) with K raised by 0.0955.
  Check the new script by calculation, not against them.

## Flat length vs die width (Federico, 23 Dec 2026)

`sb_sviluppo_vs_cava/` (folder outside the repo): one part (6 mm St37, bends
160°, 90°, 90°) developed by the press-brake software with five dies (`.bnc`
program, `.fx`, flat `.dxf`). The operator expected a narrower die to give a
longer flat; it does the opposite. Measured from the `.bnc`
(`Biegeverkuerzung`, flat Y size in `BIEGETEILSTAMM`):

| die V | BD 160° | BD 90° | flat Y |
|------:|--------:|-------:|-------:|
| 12 | 1.801 | 10.500 | 240.20 |
| 16 | 1.682 | 10.323 | 240.67 |
| 20 | 1.606 | 10.241 | 240.91 |
| 24 | 1.539 | 10.232 | 241.00 |
| 30 | 1.239 | 10.259 | 241.24 |

The flat grows steadily with the die, 1.04 mm from V12 to V30; only the 90°
deduction turns back up at V30. The cause is not known.

Shop fact (Federico, 23 Dec 2026): a series of 6 mm plates had to be
lengthened by 2 mm because the flat did not come out right, whatever die was
set in the CAM. So the 2 mm is not explained by the die choice, at least not as
the CAM models it. For two 90° bends at 6 mm, 2 mm is ΔK = 2 / (6·π) ≈ 0.106
per bend: reachable by K (D98) only if the CAM's K is below ~0.39.

The part of `sb_sviluppo_vs_cava/` (23 Dec 2026, measured on the five flat
DXFs): three bends, 20° + 90° + 90° (the last drawn as two collinear
strokes); dies EV4/EV5/EV6/EV7/EV30 → R 2 / 2.667 / 3.333 / 5.07 / 6.14 at
the 90° bends, K 0.25 / 0.299 / 0.338 / 0.418 / 0.464, flat 240.199 /
240.672 / 240.911 / 240.996 / 241.243. The `BEND` texts are consistent with
the usual formula: BD = 2(R+t)·tan(θ/2) − θ(R+K·t) gives 10.237 and 1.539 for
EV7 (texts 10.232, 1.539). Shop story (Federico): EV30 first, a flange shorter
than half the die, part redone on EV7, the operator asks +2 mm. Measured:
EV7 is 0.247 mm *shorter* than EV30, not the 1.3 mm Federico recalls
(source of the 1.3 not found). +2 mm on EV7 spread with one ΔK = 0.0955
(the K increment of the `_stretched` outputs in `sb_stretch/`): the 90°
bends go to K 0.5135, past 0.5, so `bend_stretch` warns; the most K can
give within 0.5 is ≈ 1.9 mm. K = 0 does not give the profile's dimensions:
it gives the shortest flat (EV7, a 90° bend: BD 14.18 instead of 10.23).

Why the flat grows with the die here: per 90° bend, EV4 → EV30, R 2 → 6.14
alone adds +1.78 mm of deduction (shorter flat), K 0.25 → 0.464 alone takes
off 2.02 mm; net −0.24 mm, longer flat. With K fixed a wider die gives a
shorter flat, as Federico expects; the opposite comes from the CAM raising K
with R. Federico: "dipende dal punzone". Measured: the CAM's R is V/6 for
EV4/EV5/EV6 (2, 2.667, 3.333) but not for EV7 (5.07, V/6 = 4) nor EV30
(6.14, V/6 = 5). Federico: he used a punch with a larger radius (R4),
which made the flat shorter ("ha senso": with K fixed a larger R means a
larger deduction); the punch is not in the
DXFs (the `.fx`/`.bnc` may name it). snapbend takes R from V only and knows
no punch. Usual air-bending rule, not checked on these files: when the
punch radius is above the natural one, the part takes the punch's. A
candidate input for the deduction (who passes it: a D##). Federico's own EV30 parts were cut at 239.6, 1.64
mm shorter than this folder's EV30 (241.243): other inputs or another program.

- [ ] **Explain it.** Compare with snapbend's deduction for the same
  thickness, angles and dies (inner radius from V; DIN 6935 / measured rows)
  and with the `R`/`K` the software writes in the `BEND` texts of each flat
  DXF. V12 and V16 are 2–2.7 times the thickness, far below the usual ~8t:
  check whether the software extrapolates there. The `.fx` is a zip
  (`Data/BendTech` is binary, may hold the radius/K table).
- [ ] **Answer for the operator**: one paragraph with the numbers, in the
  `_debug` report of the session that closes this.

## Narrow gaps between cuts (MAP.md D92)

- [ ] **Tips.** `widen_gaps` widens the minima of `topo.geometry.gaps`; a
  tip (two sides converging to 0, no minimum) is not a minimum and is
  neither widened nor reported. Every corner has sides converging to 0, so
  reporting needs a rule saying which corner is a tip, and smoother's tips
  are splines with a 0.002 mm radius, not corners. Federico, 18 Dec: decided
  with a real case, not now.

## Richieste a topo

- [ ] **`Cluster.update_tree()` on the same contour twice: before 1.2.**
  Topo D387 keeps the `ValueError` because "no reading gives such a pair". One
  does: a hole drawn twice, once on the holes layer (role `hole`, structural)
  and once on the cut layer. `heal().faces()` gives both, one nested in the
  other (depths 1 and 2, warning `closed-touch`); `update_tree()` on that
  untouched cluster raises. So `detect_flat` stops on a part it read, if there
  is an island in it. What: no error, the tree of the reading. That tree is
  itself in doubt: the area is 40000, as if there were no hole. Test case: a
  200x200 square and a circle radius 10, plus the same circle with role
  `hole`, `heal(is_structural=...)`, `faces()`, `update_tree()`. In snapbend:
  the `expectedFailure` of `tests/flat/test_tree.py`.
- [ ] **Writing in the overlay of a `Cluster` that has none.** `cluster.overlay`
  is `None` until someone creates it, so every writer checks first. Who uses it:
  `detect_flat`, `add_hole`, `add_tabs`, today `topo_gaps.ensure_overlay`. Test
  case: a healed square, an item added under "holes" with one call →
  `cluster.features("holes")` has it.

- [ ] **Header fields in `to_json`/`save_json`.** Today the only hook is
  `extra(cluster) -> dict`, written inside each cluster; there is no way to
  add a field to the file header. Why: a JSON written by
  `snapbend.io.dxf.to_json` should say it was generated by snapbend (today
  `source_format` is `geometry`, topo's vocabulary), and that is a fact of
  the file, not of each part. Who uses it: `FlatGeometry.to_json` (D82, D96).
  Test case: `Cylinder(outer_diameter=150, height=500, thickness=2).develop()`
  → `to_json` with a header field `{"generator": "snapbend"}` → the field
  is in the top-level object, not in `clusters[0]`.

- [ ] **Closed rings from `open_boundaries`.** After `open_boundaries(links)`
  the opened chains and the strips' sides close into the cuts left between
  the strips, but topo gives no public join of open chains into rings (only
  the private `regions._chain`). Who uses it: `snapbend.flat.add_tabs`
  (D93), which has its own `_join_rings`; smoother re-heals its entities
  instead. Test case: `tests/flat/test_tabs.py`, a 120x80 window with a 70x40
  island and 4 tabs → 4 closed rings, total area 6620.
- [ ] **`gaps` is slow on a spline with a triple control point.** The
  hourglass of smoother's test panel (24 control points, a sharp tip made
  of one point written three times): `topo.geometry.gaps(curve, within=2)`
  takes 9.7 s; the same curve with the tip as one point takes 0.11 s. Same
  result (one minimum, 0.5 mm). Who uses it: `snapbend.flat.widen_gaps`,
  which measures each moved curve with itself every round. Test case: the
  `_hourglass` of `tests/flat/test_clearance.py` with the triple point put
  back (see its docstring).

- [ ] **Cut-and-shift across a line.** The ring (or open chain) cut along
  an infinite line, the pieces on one side translated by a vector, a
  straight bridge at each crossing so the ring stays closed. Why: a
  geometric construction with geometric parameters only (a line, a
  distance), true without sheet metal (topo D134/D142 pattern: topo the
  construction, the caller where and how much). Who uses it:
  `snapbend.flat.change_length` (D98), which builds it today on `cut_by` +
  `translated` (`_stretch_chain`). Test case: `tests/flat/test_change_length.py`,
  a 300x200 rectangle cut at y=100, shifted by (0, 2) → bbox
  (0, 0, 300, 202), area 60600; a 20x10 slot across the line → 20x12.

## Richieste dai consumer (MAP.md D71)

I consumer (pippo, …) non scrivono qui: mettono le richieste nel loro
`TODO.md`, sezione `## Richieste a snapbend` (cosa, perché, chi la usa, caso
di prova). Raccoglierle: `grep -n -A40 "## Richieste a snapbend" ../*/TODO.md`.
Ognuna si smista, mai in automatico:

- **significato di processo della lamiera** (sviluppo, piega, deduzione,
  sezione, foro da forare, svasatura) → nome pubblico con scheda in
  `docs/API.md`, test e un D##;
- **fatto geometrico** (vero anche senza lamiera) → `## Richieste a topo

Smistate (27 novembre), risposte di topo in D341 e D342:

- [x] `concentric_groups` accetta anche `Edge` — fatto in topo. Da usare
  prima di `heal()` se serve leggere le svasature sul documento grezzo.
- [x] `topo_dxf.to_dxf` HATCH `color=7` — corretto in topo, HATCH BYLAYER.
- [x] `concentric_pairs` — no: l'abbinamento svasatura resta ai consumer
  (snapbend `_promote_geometric_holes`, snapdraw `features.py`).
- [x] `merge_collinear_overlaps` non fonde i tratti con ruolo — voluto (topo
  D50), niente da sistemare: snapbend fonde i tratti d'incisione doppi con
  `merge_near_copies` prima di `heal()` (`_merge_engrave_copies`), topo
  conferma che va bene.

## Adeguamento a topo 0.41 — D87, 27 novembre

Rotto da tre cambi di topo, sistemati in D87. Il vecchio `tolerance` dei golden
(0.5) ora è `max_gap=0.5` (`GOLDEN_MAX_GAP`); il confronto di forma dei golden usa
la distanza di Hausdorff (0.05 mm) e non più l'area della differenza simmetrica,
che dipende da quanti punti ha il poligono (topo ora ne dà 634 dove il golden ne
ha 202: area più vicina al cerchio vero). Nessun golden rigenerato. Suite verde (468): l'HATCH `color=7` l'ha risolto topo;
il tratto d'incisione doppio (`polilinea_con_marcatura`, `test_cluster_summary`) lo
fonde `_merge_engrave_copies` con `topo.experimental.merge_near_copies` prima di
`heal()`, perché `heal()` non fonde gli archi con un ruolo (topo D210/D211) e
`merge_collinear_overlaps` li lascia doppi per scelta di topo (D50).

## Adeguamento a topo 0.21 — comportamenti cambiati, cause misurate (MAP.md D76, 13 novembre)

Suite verde (432). Non erano nomi rinominati ma comportamenti di topo cambiati:

- [x] **vaschetta** — `detect_flat` libera da `inners` un anello senza ruolo che
  tocca l'outer (`gap`, MAP.md D76); la richiesta a topo (l'anello non deve
  entrare in gerarchia) resta fatta nella sua sessione.
- [x] **limite inner–outer** — `detect_flat(min_inner_distance=None)`, ruolo
  `Invalid` nell'overlay, layer `Invalid` (MAP.md D77). Fatto.
- [x] **`detect_flat(doc, ...)` al posto di `heal_and_detect`** (MAP.md D78).
- [x] **`F6`** — un solo cluster è la lettura giusta (Federico, a occhio, 13
  novembre); golden rigenerato, solo quello (MAP.md D76).
- [ ] **topo 1.3 layer names.** `to_dxf(..., layers=LAYERS)` warns
  (`FutureWarning`, topo 1.1): `snapbend.flat.LAYERS` has no entry for
  `outer`/`inner`/`unknown`, so they fall on the deprecated defaults
  `OuterContour`/`InnerContour`/`Trash`, which become `outer`/`inner`/`unknown`
  in 1.3. Decide with Federico: keep the old names in `LAYERS` or move to the
  new ones (consumers that filter by layer — snapmark's `avoid_layers` — follow).

## Sezioni di lamiera in una tavola a viste (MAP.md D69)

- [x] `snapbend.drawing.find_sections(topo.island(doc, max_gap=...))`: quali
  contorni chiusi (outer, inners, `loose` chiusi) sono lamiera. Uno alla
  volta: niente tubi (D69).
- [ ] Provarlo su una tavola vera con le sezioni disegnate (con cornice e
  quote): le quote/assi che toccano la sezione la tengono nella stessa isola?
- [ ] Dalla sezione trovata allo sviluppo: `reading.centerline_segments`/
  `angles` → `BentProfile`, `pure_arc_radius` (sella) → `Cylinder` (vedi "`BentProfile`
  da un disegno letto" più sotto).
- [ ] Un pezzo con un ramo dentro la cornice (sezione + quota/asse attaccati)
  esce da `island()` come `OpenCurve` sciolte, non come contorno chiuso: `find_sections`
  non lo vede. Provare su una tavola vera.
- [ ] Sezione a spigolo vivo (raggio non disegnato): spessore letto,
  mezzeria no, con una nota. Da decidere: raggio di default (D62: raggio =
  spessore) e la si legge come piegata, o resta così.
- [ ] Un rettangolo sottile (una cava 20x3 in una vista in pianta) è lamiera
  non piegata per `read_section`: se dà fastidio, chi chiama filtra su
  `reading.is_bent`.

## Le forme di lamiera le costruisce e le riconosce snapbend (topo D136, 19 ottobre)

`topo.geometry.contour_shape` ha sei kind, elenco chiuso e stabile:
`circle`, `ellipse`, `stadium`, `rectangle`, `polygon`, `other`. topo non ne
aggiungerà altri. Ogni forma di lamiera oltre quelle è di snapbend: asola
raggiata o rettangolo raccordato, foro a D (cerchio con un piatto), asola ad
arco, foro quadro con gli spigoli raccordati, sede esagonale per un dado.

- **Costruirle**: con le primitive di topo (`LineSeg`, `ArcSeg`, …) passate a
  `topo.load_segments`, come fanno i builder di `topo.geometry` (D96). Mai
  chiedere a topo un builder per una forma di lamiera.
- **Riconoscerle**: in snapbend, partendo da un contorno che topo dà come
  `other` o `polygon` (i suoi segmenti dopo la ricomposizione). Mai chiedere
  a topo un kind nuovo.
- Quando topo darà la firma dei contorni (D121, in 1.x), il riconoscimento
  passa da lì invece che dalla ricomposizione fatta a mano.


## `snapbend.flat` — arrivato da topo (MAP.md D51-D53, 4 ottobre)

- [x] detection di un pezzo piano spostata da topo, con test e golden di
  processo (`tests/flat/`, `tests/data/flat/`).
- [x] una piega attraversa il pezzo (D52); interrotta da un vuoto resta una (D53).
- [ ] **Misura minima di una piega = regola di processo (Federico, 4
  ottobre).** Un righino di traverso in un angolo passa ancora come piega
  (D52). La soglia non è un numero fisso: dipende da spessore e cava — a 0.5
  mm anche un'aletta 3×3 si piega, a 5 mm no. Va derivata da spessore +
  calibrazione (che snapbend ha già, `rules/deduction.py`), ma un file di
  taglio non porta lo spessore: serve deciderne la sorgente (parametro del
  chiamante, cartiglio letto da snapdraw, ...). Stessa regola per una piega
  molto vicina al lato.
- [x] **Le due pieghe da 30 mm di `staffa_scarto_doppia`** (pezzi 2 e 3):
  confermate da Federico, il risultato atteso è "piega" — i golden ora le
  contano. Nel disegno sono uno smusso: riconoscerlo come tale è di snapdraw
  (lettura per viste, non ancora fatta), non di `detect_flat`.
- [ ] `_detect_engrave` resta un segnaposto (inferenza geometrica delle
  incisioni non fatta, era topo D13).
- [ ] **Lo script di produzione dello split** (ex `scripts/13_…` di topo, ora
  alla radice di snapbend, **non versionato**: ha un percorso con un codice
  pezzo; escluso con `.git/info/exclude`). È su API morte e non parte: importa
  `topo.io.text_utils` (sparito), spacchetta `load_dxf` in `(doc, msp)` (oggi
  ritorna solo il `Document`), chiama `topo.validate_msp` e
  `topo.detect` (spariti: la detection è `snapbend.flat.detect_flat`),
  `inject(texts=...)` (oggi `inject(result, data_injector, snap_distance)`,
  i testi da `result.annotations`), `split(msp, result, output_folder=...)`
  (oggi `split(result, source_doc, ...)`, e su disco `split_to_files`). Da
  riscrivere sulla API attuale e collaudare con l'overlay-check in SigmaNest
  prima di rimetterlo in produzione (Federico, 4 ottobre). Può servire da
  prototipo per vedere se la pipeline si rompe; lo script vero resta fuori da
  GitHub, sempre.

## Fatto stanotte, non ancora in cima al file (MAP.md D45/D46/D47/D49)

- [x] **`Bend.from_included()`** (MAP.md D49) — costruisce un `Bend`
  dall'angolo INCLUSO del disegno invece che dalla rotazione da piatto
  che vuole `angle` di default. `Bend(angle=120)` (l'incluso passato
  diretto, errore comune) e `Bend.from_included(120)` (giusto, dà
  `angle=60`) sviluppano lunghezze diverse — dimostrato in `04_bend.py`
  coi numeri a confronto. 6 test nuovi, 192/192.

- [x] **Angoli di piega nell'header DXF** (MAP.md D47) — `to_dxf(annotate=True)`
  e `export_part(include_header=True)` scrivevano solo `flat.meta`,
  `flat.bends` non ci arrivava mai. Ora sì: una riga sola se le pieghe
  sono tutte uguali (il caso normale per Cone/Cylinder sfaccettati), una
  riga per piega se sono diverse (BentProfile). Verificato leggendo il
  testo vero dal DXF generato, non solo stampato — 2 test nuovi, 186/186.

- [x] **`Cone`/`Cylinder` divisibili in pezzi uguali** (`split`, MAP.md
  D46) — soprattutto per lo sfaccettato: due metà saldate quando il
  pezzo è troppo grande per una lavorazione sola. `split=2` è la
  scorciatoia per `sector_angle=360/split` (`Cylinder`) o
  `full_angle/split` (`Cone`, che ora ha anche `sector_angle` — prima
  non esisteva nessun modo di limitare lo sviluppo naturale). Sfaccettato
  parziale ora supportato per entrambi (era esplicitamente "non ancora
  deciso" per `Cylinder` da D42) — deve tornare un numero intero di
  faccette, altrimenti errore esplicito. `seam_margin` funziona così com'è,
  zero codice nuovo per quello — era già generico. Trovato e corretto un
  bug vero nel farlo: la larghezza faccetta di `Cone` sfaccettato usava
  il conteggio del pezzo invece che del poligono intero. 11 test nuovi,
  184/184 verdi.
- [x] `Cone`/`Cylinder(faceted=True)` usano la `Calibration` dell'officina
  per raggio/K dei giunti (come `BentProfile`), non più una tabella per
  materiale a parte. `flat.bends` popolato anche lì (una `BendResult`
  per giunto). Cambia il default del raggio quando `facet_bend_radius`
  non è dato (prima `= thickness`, ora dalla calibrazione — 1mm fisso
  per chi usa `"default"`, MAP.md D36). 6 test nuovi, 173/173 verdi.
  `MATERIAL_K_FACTORS`/`estimate_k_factor` orfani dal percorso di
  default, ancora pubblici — da decidere se tenerli o ritirarli.

## Priorità di fondo (MAP.md D36/D39)

La formula generica è il prodotto; i dati misurati di un'officina sono un
bonus/banco di prova, mai un blocco. Ogni scelta di setup/default si
controlla contro questi quattro casi, sempre gli stessi — nome standard
`tipo_cliente` (campo verificato da codice, `tipo_cliente_coerente()`):

| `tipo_cliente` | Chi è | Cosa gli si chiede |
|---|---|---|
| `zero_config` | sconosciuto, scarica e basta, non legge nulla | niente — zero config, `calibration="default"` |
| `cava_propria` | carpenteria vicina, mi contatta, niente CAM | solo la tabella spessore→cava (5 minuti, mai una misura) |
| `somma_interna` | vuole solo somma quote interne, zero K-factor | niente — `calibration="inside_sum"` |
| `misurato` | ha il CAM, vuole avvicinarsi per preventivare | cava + tutti i dati misurati che il CAM tira fuori, **quando li ha** — mai un prerequisito per gli altri tre |

Una scelta che serve bene `misurato` ma appesantisce o blocca gli altri
tre è quasi sempre la scelta sbagliata. Niente viene più parcheggiato "in
attesa di altri `.bnc`": o si trova una via generica, o si dichiara il
limite e si va avanti (vedi MAP.md D36).

## Fatto (fasi 1-3.5)

1. ✅ Pulizie di impostazione, `MAP.md`, script numerati + `SCRIPTS.md`.
2. ✅ Fase 1 — `section_from_part`, giro chiuso su L/U/Z/omega entro 0.01 mm.
3. ✅ Fase 2 — motore a strati, `BendResult` interrogabile, rinomine EN.
4. ✅ Fase 3 — layer umano: quote esterne↔mezzeria, vista in sezione
   quotata, `export_part()` a livelli.
5. ✅ Fase 3.5 (D36) — priorità capovolta formula-generica-prima;
   `default.json` non indovina più cave (tutta a `null`); raggio fisso
   dichiarato (`DEFAULT_UNKNOWN_RADIUS_MM = 1.0`) quando cava e raggio
   sono entrambi ignoti.

## Prossimo

- [x] `COME_FUNZIONA.md` / `TUTORIAL.md` / `README.md` / `README_IT.md` —
  riallineati a D36 (raggio fisso dichiarato per il caso A, tabella dei
  4 casi A/B/C/D).
- [x] `docs/ARCHITECTURE.md` — scritto (11 set 2026): il flusso
  topo→pippo→snapbend, cosa riceve/manda pippo da/a `read_section()`,
  i layer e la regola di dipendenza, cosa non è ancora pulito.
- [x] `docs/API.md` — scritto (11 set 2026), D16 chiusa: una scheda per
  ognuno dei 24 nomi di `snapbend.__all__`, ogni esempio verificato
  girando davvero (non solo letto dal sorgente).

## Dati che arrivano quando arrivano — mai un blocco

- [ ] **`cava_per_spessore` VERA in `tipo_misurato.json`**: `CAVE_officina_1.txt`
  ha più V per lo stesso spessore (0,5 → V4/V6/V8; 4 → V20/V24; 6 →
  V30/V40; 8 → V40/V50; 10 → V50/V60; 12 → V60/V70; 15 → V70/V90). Serve
  che Federico dica la "standard" per ciascuno. Migliora solo il caso D
  su officina 1, non morde i test (ogni provino ha la sua combinazione
  esatta fra i `misurati`).
- [ ] **K per materiale (inox/allu)**: niente più placeholder (erano
  sbagliati, sotto ogni range pubblicato — tolti, MAP.md D37). Nessuna
  fonte generica di settore è affidabile per questo (verificato, D37): si
  scende alla stima DIN generica finché Federico non porta gli `.fx` con
  materiale cambiato. Non blocca nulla.
- [ ] **Prossimo giro di provini**, solo se/quando Federico li porta:
  spessori grossi (8–20 mm, dove la formula sbaglia di più) e non-90°
  aperti (120°/150°) a s2/s5/s8.

## Angolo non a 90° — fatto per gli aperti a una piega (MAP.md D38)

- [x] **1. Angolo incluso vero nel giro dei golden**, dal `Sollwinkel` del
  `.bnc` gemello — il layer DXF resta solo per il verso su/giù.
- [x] **2. Sei golden non-90° aperti**, `La114ab{120,150}b114s{1,3,10}`,
  nel giro golden + `tipo_misurato.json` (`misurati`). Chiuso entro 0.005 mm.
- [x] **3. Match misurato sull'angolo** — verificato: `rule="misurato"`
  su tutti e 6, non il fallback DIN.
- [ ] **4. Z/omega non a 90°.** Restano fuori. Causa capita (Federico,
  11 set): la seconda piega di una Z non va in appoggio — dopo la prima
  piega il pezzo non è più piatto, quella flangia non si posiziona più
  contro il riscontro nel ciclo automatico, quindi TruBend non la misura
  come un colpo normale e il `.bnc` non ha un `Biegeverkuerzung` pulito
  per lei (confermato su `Za60ab50b100bc250c50s10`: un solo `Biegenummer`
  registrato invece di due). Non è un dato mancante da noi, è un dato che
  non esiste alla fonte in forma misurata automatica. Serve un'altra via
  per quel numero (es. misura a mano sul pezzo finito) — non altro scavo
  nei `.bnc`.

## Piega chiusa / coniatura — limite dichiarato, non un buco da tappare

Un interprete che legge solo un disegno non può sapere se una piega verrà
coniata o piegata in aria — è una scelta di processo dell'officina,
invisibile nella vista. La risposta corretta è **assumere aria** (il caso
dominante, vedi `PIEGA_IN_ARIA_E_CONIATURA.md`) e dichiararlo, non
inseguire dati di coniatura all'infinito.

- [x] Confermato con dati veri (11 set, `La114ab{50,70}b114s{1,3,10}`):
  trattati come piega in aria, lo sviluppo ricostruito sbaglia di 2–5 mm.
  `reconstruct.is_reconstructable_name()` li esclude di proposito dai
  golden — non è un buco, è il limite dichiarato.
- [ ] Se Federico porta un punzone di coniatura + angolo di montaggio,
  quei golden si chiavano a parte (spessore, angolo, punzone) — bonus,
  non prerequisito.
- [ ] `Za60ab{50,70}...s{1,3,10}`: stessa famiglia (chiusi), dopo Z aperti.

## Lettura disegno → Cone/Cylinder/BentProfile (MAP.md D42)

`read_section()` (la "dima": rileva spessore da facce parallele/
archi concentrici) resta l'unico rilevatore — instrada verso una classe
esistente o l'altra, nessuna classe geometrica nuova. Ordine consigliato,
ogni pezzo piccolo e verificabile da solo:

- [x] **1. `Cylinder`: angolo di settore opzionale** (default 360°) —
  `width = radians(angle) × raggio_medio` invece di sempre `π×diametro`,
  stessa famiglia di formula del settore di `Cone`. Sblocca lo sviluppo
  di una sella calandrata (R300, 60°) senza nessuna lettura di disegno,
  solo passando l'angolo a mano — primo pezzo utile da solo. Fatto:
  parametro `sector_angle` (default 360, invariato per chi non lo tocca),
  `faceted=True` + settore parziale rifiutato esplicito (non deciso). 5
  test nuovi, 163/163 verdi.
- [x] **2. `read_section()`: gestire `type: "circle"`** — oggi le
  entity `circle` (es. le due circonferenze concentriche di un tubo
  visto dall'alto) sono scartate in silenzio dal filtro `type in
  ("line", "arc")`. Fatto: `_Edge` legge `circle` come giro chiuso
  (lunghezza = 2πr diretta, non passa dal calcolo sweep che a 360°
  darebbe 0 per il modulo), spessore e `is_bent` lo vedono. La
  ricostruzione della centerline resta esplicitamente non fatta per
  questo caso (si degrada a nota, non crasha) — è il punto 3. 3 test
  nuovi, 166/166 verdi.
- [x] ~~3. percorso per profilo ad arco puro~~ e ~~4. `BentProfile.from_section_reading()`~~
  — non più su questa base: `read_section()` stesso passa a topo
  nativo (MAP.md D43). Si fanno lì, una volta sola, non due (vedi sotto).

## `read_section()` su topo — provato e ritrattato per intero (MAP.md D43, CHIUSA)

`rules/read_section.py` ha importato topo per una notte (prima gli interni
`topo.core.topology.*`, poi la superficie pubblica
`load_geometry`+`heal_and_detect`, allora di topo, entrambe verificate funzionanti) ed è
tornato al loop-walker fatto a mano — non perché rotto, ma perché non
c'è ancora un consumatore vero (`pippo`) per cui decidere quel
contratto. `snapbend` oggi importa topo SOLO in `io/dxf.py` e in `flat/` (D51).
Restano dal giro di stanotte: il rilevamento delle coppie di cerchi e
l'instradamento dell'arco puro (sella) verso `Cylinder`/`Cone`, portati
sul loop-walker originale — 167/167 verdi. Storico delle fasi valutate:

- [x] **0. Decisione + `pyproject.toml`** — dipendenza `topo` ora
  richiesta (non più opzionale), descrizione riscritta.
- [x] **1. `read_section()` su `topo/core/topology/graph.py` +
  `loop_finder.py`** — sostituisce `_Edge`/`_split_into_sides`/
  `_order_chain` fatti a mano. Assorbe qui il caso "profilo ad arco puro
  → `Cylinder`/`Cone`" (ex punto 3 sopra) direttamente sulla base nuova.
  Fatto: `topo.load_geometry()` costruisce il `Document`,
  `build_node_graph()`+`LoopFinder()` camminano il loop chiuso già
  ordinato. **Ritrattato lo stesso giorno** (vedi sotto): tornato al
  loop-walker fatto a mano, `snapbend` non importa più topo da
  `rules/read_section.py`. Sopravvive il risultato buono: caso arco puro
  (sella, cap→arco→cap, zero flange) riconosciuto, `centerline_segments`/
  `angles` vuoti per quel caso, campi `pure_arc_radius`/
  `pure_arc_angle_deg` su `SectionReading` — portati sul walker
  originale. 1 test nuovo (sella R300/60°/s3), **167/167 verdi**.
- [x] ~~2. `Cone`/`Cylinder`/`BentProfile.develop()` costruiscono `Edge`~~,
  ~~3. `io/dxf.py` via `to_topo_result()`~~, ~~4. test → `Edge`~~ —
  **ritrattate (MAP.md D43), non si fanno.** `topo.load_geometry()` è
  già il modo con cui topo vuole ricevere geometria da un generatore
  (il suo stesso docstring usa un settore di cono come esempio) —
  costruire `Edge` a mano rifarebbe peggio quello che fa già lui.
  `FlatGeometry` non è ridondante con `Document`: porta `meta`
  (i numeri leggibili da un piegatore) e `reference_entities` (il
  margine tratteggiato), roba di dominio `snapbend` che `Document`
  non ha. D43 resta chiusa alla fase 0-1 sopra.

## `BentProfile` da un disegno letto — resta da fare, indipendente da D43

`BentProfile.from_section_reading(reading: SectionReading, calibration=...)`
per il caso a flange dritte vere (L/U/Z lette da un disegno) — non
dipende in nessun modo dalla questione Edge/dict sopra, prende in
ingresso `read_section()`'s `centerline_segments`/`angles`/
`thickness`, stesso formato di oggi.

## Parcheggiato — Fase 4/5

- [ ] Scatole / pieghe su più assi (modello "a stella" — logica nuova
  per l'incrocio delle flange agli spigoli; usa la stessa formula
  generica già in `bend.py`/`deduction.py`, `calibration="default"`,
  zero dati misurati richiesti per partire — vedi MAP.md
  "formula generica prima" D36/D39).
- [ ] Info di piega (angolo ≠ 90°) nei DXF TruBend — dove sta quando si
  reimporta.

## Futuribili — qui dentro snapbend, non un altro progetto (11 set 2026)

Deciso da Federico: senza un pippo anche rudimentale, `snapbend` come
generatore+lettore è già in uno stato completo per quello che è (173
test verdi, calibrazione unificata D45, `docs/API.md`/`ARCHITECTURE.md`
scritti) — non è bloccato in attesa di pippo, pippo è un consumatore a
parte. Questi restano lavoro VERO di `snapbend`, non rimandati a un
altro repo, perché modificano/estendono la geometria che `snapbend` stesso
genera — diverso dal caso "foro nella posizione che dice il cliente"
(quello sì resta di topo/pippo a valle, vedi sotto):

- [ ] **Convertitore da profilo strutturale standard (angolare/U) a
  `Section`** — quando un angolare o un U a catalogo nella misura giusta
  non si trova/non si compra, l'officina lo piega da lamiera invece —
  stessa forma (L/U) che `snapbend` già sa sviluppare. Serve una tabella
  dati VERA (dimensioni standard angolari/profilati UNI/EN) prima di
  scrivere il convertitore — non va inventata a memoria (stesso principio
  di "verificare prima di asserire" già in altre note). Nome di lavoro:
  `Section.from_structural_profile(...)`, un'altra via d'ingresso come
  `from_external_flanges()`.
- [ ] **Posizione di ogni flangia nello sviluppo PIATTO** (non nella
  vista in sezione) — oggi `BentProfile.develop()` calcola internamente
  le posizioni delle linee di piega ma non le espone in `meta` come
  range per-flangia. Senza quello, pippo (o chiunque) non sa DOVE su un
  cut file piazzare una feature con `topo.inject()` — questo è il pezzo
  che manca perché `snapbend` continui a dire "le coordinate", non "la
  feature" (vedi sotto).

### Feature di tracciatura.
  Il caso: un disegno (quello dei segni tracciati stretti, oggi non più su disco)
  ha una serie di dentelli che partono da una linea orizzontale, che sono considerati parte del grafo giustamnete. vorrei aggiungere un parametro che sotto una certa distanza queste linee siano considerate solo dei segni di marcatura, completando il grafo solo con la linea orizzontale. Anche se ho degli inner che hanno distanza inferiore alla tolleranza di cui sopra, devono essere detectati come segni di incisione e posti sul layer 'Engrave'. probabilmente questa cosa va implementata nel modulo detect e può essere individuato il tutto solo passando detect_flat() come facciamo con le bl che hanno la loro tolleranza.
  (roba per snapbend)

## Fuori scope (di un altro layer, non "non deciso")

- [ ] Choosing which holes a part needs and where, from the customer's
  drawing: the caller's job (pippo). Putting them on the development is
  snapbend's, `add_hole` / `add_inner` (MAP.md D101).
- [ ] Traduttore quote INTERNE ↔ mezzeria — proposto e ritirato da
  Federico stesso, resta qui solo perché banale da aggiungere se serve.
- [x] ~~Reverse engineering pieghe da un DXF cliente senza `.bnc`~~ —
  non più fuori scope, diventato un piano concreto: vedi sezione
  "Lettura disegno → Cone/Cylinder/BentProfile" sopra (MAP.md D42).
- [ ] Cosa esportare per il generatore di file di taglio a valle
  (`develop_from_external_flanges()` e i dati di `flange_quotes()` sono i
  candidati, non `to_dxf()` — vedi MAP.md D30/D31). Non ancora discusso
  nel dettaglio.
