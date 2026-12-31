# MAP — decision log di `snapbend` (ex `bendly`, D54)

La **memoria delle decisioni**: cosa è stato deciso e soprattutto *perché*.
Non è documentazione (quella andrà in `docs/`), non è un log di sessione
(quello è il git log, quando il repo sarà su git).

**Regola: una decisione chiusa non si re-decide da capo.** Se va rimessa in
discussione si dice esplicitamente "stiamo riaprendo la decisione N".

---

## Regole del gioco (non si cambiano in corsa)

- Prima si concorda il modello a parole, poi si scrive il codice.
- Ogni fase è piccola e si chiude con **una verifica numerica** (un numero
  che deve tornare).
- Il core (calcolo dello sviluppo **a mezzeria**) è già deciso: non si
  tocca. Tutto il nuovo lavoro gli sta intorno.
- Una cosa alla volta. Se un concetto non è chiaro, ci si ferma lì.
- Il codice nuovo è in **inglese** (funzioni, classi, test), come su
  forge (D15). I documenti (`TODO.md`, `COME_FUNZIONA.md`, `SECTIONS.md`)
  restano in italiano. **Eccezione (D36, 11 set 2026):** le decisioni
  chiuse qui sotto e "Closed questions" sono in inglese e il più brevi
  possibile — è lo storico, si legge come un changelog, non un verbale.
  Il resto di questo file (regole del gioco, stato corrente, appunti di
  Federico) resta in italiano.

---

## Dove sta cosa (5 set 2026 — riordino)

Un posto solo per tipo di informazione, per non fare più confusione fra
piano/todo/map:

- **`MAP.md`** (questo file) — le decisioni chiuse e il perché, le regole
  del gioco sopra, lo stato corrente qui sotto, le note grezze di Federico
  in fondo. L'unico posto per "cosa abbiamo deciso".
- **`TODO.md`** — l'unico posto per "cosa manca", in ordine: la roadmap
  delle fasi aperte + il lavoro concreto a breve termine.
- **`COME_FUNZIONA.md`**, **`SECTIONS.md`**, **`PIEGA_IN_ARIA_E_CONIATURA.md`**
  — documenti di dominio (spiegano un concetto), non fanno parte di questo
  riordino. `PIEGA_IN_ARIA_E_CONIATURA.md` (9 set 2026): differenza fra
  piega in aria / sul fondo / coniatura, glosario IT/EN/DE/JA e perché la
  formula DIN 6935 vale per l'aria a ~90° — serve al ragionamento sul
  non-90° (D34).
- **`TUTORIAL.md`** (aggiunto 5 set 2026) — non è un'informazione nuova,
  è solo un ORDINE consigliato per attraversare gli script numerati +
  `SCRIPTS.md`/`MAP.md`/`TODO.md`/documenti di dominio già esistenti, per
  chi deve (ri)imparare la libreria da capo.
- **`PIANO.md`** e **`appunti.md`** sono stati ritirati: il loro contenuto
  ancora valido è confluito qui e in `TODO.md`; il resto era storia già
  chiusa da una decisione (es. il bug quota-esterna-ambigua → D1, la
  convenzione di naming → D7, la regola matrice/spessore → D20). Copia di
  cortesia in `_pre_reorg_backup_5set/` (il repo non ha ancora git).

---

## Stato corrente (agg. 11 set 2026)

- **Repo git:** inizializzato l'11 set 2026, primo commit fatto (era in
  giro non tracciato fino ad ora). Trovato e chiuso PRIMA del commit un
  buco reale nel `.gitignore`: il pattern `calibrations/officina_*.json`
  non beccava più `tipo_misurato.json` dopo il rename D40 — dati veri
  misurati che stavano per finire tracciati. Nessun repo GitHub remoto
  ancora — decisione di Federico, non ancora presa.
- **Test:** 192 passati + 132 subtest, **tutti verdi** (`python -m pytest -q`).
- **Documentazione:** `README.md` (EN) + `README_IT.md` (IT),
  `COME_FUNZIONA.md`, `TUTORIAL.md`, `docs/API.md`, `docs/ARCHITECTURE.md`
  — tutti scritti (D16 chiusa).
- **API pubblica** (`bendly.__all__`):
  `Cone`, `Cylinder`, `FlatGeometry`, `polar_point`, `Bend`, `BendResult`,
  `BentProfile`, `estimate_k_factor`, `MATERIAL_K_FACTORS`, `Calibration`,
  `DeductionInfo`, `bend_deduction`, `k_din6935`, `deduction_din6935`,
  `Section`, `FlangeFace`, `FlangeQuote`, `read_section` (D44, ex
  `interpret_section`),
  `SectionReading`, `SheetThicknessTable`, `develop_from_external_flanges`,
  `export_part`, più `__version__`.
- **Contratto con forge — invariato (D43 provata e ritrattata per intero,
  11 set 2026):** `bendly` non importa mai forge per il calcolo o per la
  lettura di un disegno — solo `io/dxf.py` lo fa, per scrivere, come
  sempre. `rules/interpret.py` ha importato forge per una notte intera
  (fase 1 di D43) e poi è tornato al loop-walker fatto a mano — non
  perché quella versione fosse rotta (167/167 verdi anche lì), ma perché
  non c'era ancora un consumatore vero (`pippo`, non ancora scritto) per
  cui decidere quel contratto. Vedi `docs/ARCHITECTURE.md`.
- **Priorità di fondo (D36, 11 set 2026):** la formula generica è il
  prodotto; i dati misurati di una singola officina sono un bonus/banco di
  prova, mai un blocco. Ogni scelta di default si controlla contro i
  quattro casi A/B/C/D (vedi `TODO.md`).

### Cosa manca, in ordine (vedi `TODO.md`)

1. ✅ Pulizie di impostazione: versione via `importlib` · `MAP.md`
   (questo file) · script di esplorazione numerati `00_*`…`05_*` alla
   radice + `SCRIPTS.md`.
2. ✅ Fase 1 — ricostruzione dai `.bnc`/DXF reali, giro chiuso su tutti e
   20 i provini L / U / Z / omega × spessori, entro 0.01 mm.
3. ✅ Fase 2 — lettura guidata del motore, `BendResult` interrogabile,
   rinomine in inglese.
4. ✅ Fase 3 — layer umano (quote esterne, vista in sezione, export a
   livelli).
5. ✅ Fase 3.5 — priorità capovolta: formula generica prima della
   calibrazione per officina (D36).
6. Fase 4 — scatole e pieghe su più assi: fatta (D105). Fase 5, info di
   piega nei DXF: parcheggiata.

---

## Decisions

### D1 — Core computes at CENTERLINE, not outer quotes ✅

`BentProfile.flanges` are centerline-to-centerline lengths. A flange shared
between two opposite-direction bends (a Z web, an omega web) has no
consistent "outer" face — the two adjacent bends see opposite faces as
outer, so an outer-quote model was off by `s·tan(angle/2)` per ambiguous
flange (−2mm on a 90°/2mm Z, −4mm on an omega). Centerline removes the
ambiguity at the root (verified against an independent geometry script,
diff 0.0000) and matches how Federico models parts in CAD.

### D2 — Development is linear: Σ segments − Σ deductions ✅

Proven on 20 real officina_1 DXFs (L/U/Z/omega × 3 thicknesses): bend
deduction is a pure constant of (thickness, V-opening, angle), identical
across shapes within 0.00005mm. No shape effect, no arc region to model —
plain sum and subtraction.

### D3 — SUPERSEDED by D33

Originally: three separate bend-deduction "rules" (din6935 / misurati /
inside_sum). D33 replaced this with one formula and a two-input ladder
(r, K) — those were never different calculations, just different sources
for r and K.

### D4 — Configuration = one calibration file per shop. Partially SUPERSEDED by D33/D36

Originally introduced "profiles" (later renamed `calibrations`, D23) and a
"manual mode vs calibration mode" split with no default. D33 removed
manual mode; D36 gave `default` a real zero-config path. Still valid: one
shop = one self-contained file (D5).

### D5 — No inheritance between calibration files ✅

A calibration used to inherit its die table from `default`
(`"eredita": "default"`); dropped — reading one file meant opening two and
merging them mentally. Every calibration now carries everything it needs.
Federico: "flatten it, so we stop thinking about it."

### D6 — Federico's surname is never used as a scattered reference ✅ (permanent, refined 5 Sep 2026)

Not to address him in chat, not in folder/module/config names or code
comments. His shop is `officina_1`. Exception: legitimate, isolated
authorship (e.g. `pyproject.toml`'s `authors` field) — package paternity,
not "labelling" code with his name.

### D7 — Naming scheme for test pieces / sections ✅

`SHAPE` + `segment`/`angle` pairs + `s<thickness>` (e.g.
`Ua60ab90b110bc90c60s3`). Segments are centerline lengths, the same
numbers passed to `BentProfile.flanges`. Angles: flat=180, up=90, down=270.
No radius in the name (die/punch-dependent, a production detail).

### D8 — A section fixture holds only the full-thickness outline ✅

No drawn centerline — it's derived by offsetting both faces inward by
half the thickness.

### D9 — Section fixtures have no mathematical role ✅

The triple signal (D10) is enough to recognize bent sheet metal; fixtures
exist only for the eye and the viewer. Not versioned, regenerable.

### D10 — "This is bent sheet metal" = a triple signal ✅

Parallel faces at a constant distance (= candidate thickness) that also
appears in the known-thickness table, plus rounded corners as
concentric-arc pairs whose radius difference exactly equals that
thickness. Implemented in `interpret_section`, which also runs the
reverse direction (section → thickness/segments/angles). Verified on 12
fixtures, segments within 0.05mm.

### D11 — Fixed 1mm symbolic inner radius for TEST FIXTURES only ✅

Same for every thickness, used purely so the recognition pattern (D10) has
a radius to look for — it never enters the real bend-deduction formula.
Not to be confused with D36's fixed fallback radius, a different constant
for a different purpose.

### D12 — The internal reconstruction tool is NOT public API ✅

Anyone with a real `.bnc` + flat DXF already has the development — no need
to recompute it. Exists only to build our own golden tests, never in
`unfold.__all__`.

### D21 — Bend direction is read from the flat DXF's layer ✅

`Bend` layer = upward (90 in the naming scheme), `MBend` = downward (270).
Lets reconstruction recover both segments and direction from the flat DXF
alone; the `.bnc` is only needed for the deduction and reference length.

### D22 — Phase 1 covers single-axis bending; press-stroke count is irrelevant ✅

Reconstruction works on the finished geometry; a pre-bend stroke (a
different angle than the final one) is discarded. All 20 real test pieces
close within 0.01mm. Boxes / multi-axis bending stay out of scope
(→ Phase 4).

### D13 — Golden tolerance: 0.01mm for `officina_1`, 0.1mm for `din6935` ✅

`officina_1` goldens use the exact measured deduction, so the round trip
must land at rounding precision. The 0.1mm margin is only for `din6935`
goldens, a formula with an honestly-declared residual error.

### D14 — Never regenerate a golden just to make a test pass ✅ (permanent)

Prove the code is right first; only then regenerate the fixture, one at a
time, diff checked by hand.

### D15 — New code in English, documents in Italian ✅ (from Sep 2026)

Function/class/variable/test names in English, like `forge`. Existing
Italian code stays as-is until touched. Documents stay Italian.
**Narrowed by D36**: this log's closed decisions and "Closed questions"
are the one exception, English and short.

### D16 — Big layered refactor deferred until after Phase 2 ✅ (4 Sep 2026)

Moving many modules quickly is what made `unfold` stop feeling like
Federico's own project. Done later (D26), together with the double
README (`README.md`/`README_IT.md`, 6 Sep 2026). `docs/API.md`/
`docs/ARCHITECTURE.md` still to write.

### D17 — Version lives only in `pyproject.toml` ✅ (4 Sep 2026)

Read at runtime via `importlib.metadata.version("unfold")`, falls back to
`"0.0.0+dev"` if not installed. No duplicated version number in code.

### D18 — Customer data stays out of GitHub ✅

`.bnc`, TruBend DXFs, all of `data_4_cloude/` are officina_1's real data,
excluded via `.gitignore` — right for that shop, not a universal truth.

### D19 — Cone/Cylinder: outer diameters in, development on the mean fiber ✅

Diameters passed to `Cone`/`Cylinder` are outer; development uses
`D_mean = D_outer − thickness`.

### D20 — Goldens only within realistic die/thickness ranges ✅

Air-bending rule of thumb: V-opening ≈ 6–10× thickness. Out-of-range
samples (e.g. a 10mm L bent with V16, physically unrealistic) are kept as
"doesn't match, and shouldn't" references, not calibration data.
`tooling.json` carries the real die set; die OW308-T (0° punch angle)
behaves like coining, not air bending — its radius comes from the punch,
not V/6 (ties into `PIEGA_IN_ARIA_E_CONIATURA.md`, D34).

### D24 — Each bend's calculation is a queryable object: `BendResult` ✅

Replaced scattered parallel lists (`k_factors`, `bend_allowances`, …) with
one `BendResult` per bend in `flat.bends`, carrying `angle`, `cava`,
`deduction`, `setback`, `rule`, `source` (plain text — a `.bnc` path, or
"DIN 6935 …"), `fallback`. General principle saved in the
`python-code-style` skill ("queryable for understanding"). *The rule
values shown here (`misurati`/`din6935`/`inside_sum`/`manuale`) are the
pre-D33 names — D33 renamed them (`misurato`/`k_materiale`/`din6935`/
`inside_sum`, no more `manuale`).*

### D23 — Batch rename package ✅ (4 Sep 2026)

`profiles`/`Profilo` → `calibrations`/`Calibration`; `Dima` → `Section` (a
fixture is the *section* of a bent part). Full before/after list: git
log. Confirmed architecture note: bend **direction** (up/down) lives in
`Section`, not in `Bend` — the core engine stays blind to it (D1).

### D26 — Layered structure applied: `model/core/rules/adapters/io` ✅ (5 Sep 2026)

`model/` = pure dataclasses (`FlatGeometry`, `Section`); `core/` = the
calculation engine, zero I/O (`Cone`, `Cylinder`, `Bend`, `BentProfile`);
`rules/` = domain rules/thresholds (`deduction.py`, `interpret.py`);
`adapters/` = the one module that knows an external CAM format
(`trubend.py`); `io/` = the one module that imports `forge` (`dxf.py`).
Public API unchanged, clean break, no compatibility aliases. 102 tests
green, unchanged from pre-refactor.

### D25 — `Cylinder.margin` cuts the circumference, not the height ✅ (5 Sep 2026)

Federico uses `margin` for the roll's longitudinal seam (the two edges
that meet when you roll the flat sheet), not an axial cut — aligned with
`Cone.margin`. `Cylinder.orientation` default also switched
`"horizontal"` → `"vertical"`: the old default silently swapped X/Y
regardless of which dimension was actually larger.

### D30 — Human-layer public API: `develop_from_external_flanges()` ✅ (5 Sep 2026, Phase 3.2)

Same as `BentProfile.develop()` but flanges are outer-to-outer quotes, not
centerline — glues `external_flanges_to_centerline()` (rules) to
`BentProfile` (core). Doesn't fit any of the 5 existing layers, a
deliberate one-file "human layer" (`unfold/human_layer.py`) rather than a
full `pipeline/` package for one function. In `unfold.__all__`: meant to
be called from outside `unfold` (e.g. a downstream cutting/nesting
generator).

### D31 — Section view with quotes ✅ (5 Sep 2026, Phase 3.3+3.4)

A flange has a coherent "outer face" only when its two adjacent bends turn
the same way (L, U) — not when they turn opposite ways (a Z/omega web,
same ambiguity as D1). `Section.flange_faces()`/`flange_quotes()` compute
this per flange and return the outer quote when coherent, the centerline
quote with an explicit `display_kind` flag otherwise — never a
silently-wrong number. `Section.to_dxf()` stays an internal
verification/demo tool only, not the integration point for downstream
consumers (that's the data: `flange_quotes()`/`flange_faces()`).

### D32 — Layered DXF export, stacked vertically: `export_part()` ✅ (5 Sep 2026)

One DXF with selectable layers (cut only / +header / +section view / all
three), always stacked vertically and left-aligned — avoids a full
page-layout problem. The section view is drawn as raw lines/arcs, never
through `forge.heal_and_detect()` — otherwise it would be detected as a
second cuttable part, which it isn't.

### D29 — Reopens D23: renamed the remaining Italian method names on `Calibration` ✅ (5 Sep 2026)

D23 had deliberately left `Calibration`'s Italian method names alone;
done now, one pass, no behavior change. Deliberately NOT touched: the
JSON **keys** inside `calibrations/*.json` — a data format on disk, not
Python identifiers; nor `adapters/trubend.py`'s Italian dataclasses, for
when that module is next touched anyway.

### D28 — Outer↔centerline translator for ONE flange's length ✅ (5 Sep 2026, Phase 3.1)

Different from `external_to_centerline_deduction()` (a whole bend's total
deduction): converts a single flange's outer-to-outer length, the way a
carpenter reads a drawing, to the centerline length `BentProfile.flanges`
wants. Proven algebraically that the outer↔centerline offset is
radius-independent — always `(thickness/2)·tan(angle/2)` per adjacent
bend (the radius term cancels).

### D27 — No geometry package shared across projects, for now ✅ (5 Sep 2026)

Considered a `geometry` package shared between `forge`/`snapmark`/
`unfold`, decided against: one more project to version and install, and a
shared library risks bending to compromises that suit none of the three
if their needs diverge. Revisit only if real duplication becomes painful.

### D33 — ONE formula for bend deduction; calibration supplies r and K; no more "manual mode" ✅ (6 Sep 2026)

After D32, deduction had two silently-competing user-facing "modes"
(manual radius+K, calibration+rule enum) — wrong the moment both were
given. Settled model: **one formula** (neutral-fiber method,
`BD = 2·(r + s/2)·tan(β/2) − β·(r + K·s)`), fed by two independently
sourced ladders:

- **r**: from the calibration's die table (`r ≈ cava/6`), an explicit
  per-bend `Bend(cava=...)`, or an explicit `Bend(radius=...)` override
  when the radius is known directly (crowned, coined) — an exception, not
  a mode.
- **K**: (1) a measured value for that exact (thickness, cava, angle) if
  the calibration has one — ground truth from a real `.bnc`; (2) the
  calibration's `k_per_materiale` for the given material — what TruBend
  itself keeps in its material database; (3) a DIN 6935 estimate from r/s
  alone, material-blind, steel-tuned.
- `inside_sum` stays a separate escape hatch: `BD = s·tan(β/2)`, r and K
  ignored entirely — the "I don't want your math" shortcut many shops
  actually use.
- `calibration` defaults to `"default"` — `BentProfile(...).develop()`
  works with zero configuration, always declared in `BendResult.source`,
  never silent.

`BendResult.rule` ∈ {`misurato`, `k_materiale`, `din6935`, `inside_sum`}.
Named presets: `default` (zero-config), `din6935` (pure norm, caller
supplies cava per bend), `esempio_din_3cave` (die-table-only template),
`inside_sum`, `officina_1` (real measured rows). 131 tests green at the
time; on officina_1 data `default`'s DIN estimate was within ~0.1mm at
1mm stock, ~0.45mm at 3mm, worse at 10mm — `officina_1` (measured) exact
everywhere.

### D34 — 9 Sep 2026 TruBend samples: officina_1 `misurati` from 5 to 19 rows ✅

New real samples across the full 0.5–20mm thickness range (still S235;
inox/aluminium held back for a later `.fx` re-export), plus the real die
table (`CAVE_officina_1.txt`) and tooling geometry. Confirmed: deduction
stays a pure (thickness, cava, angle) constant across shapes; **the
V-opening genuinely matters** — same thickness, different die, 0.3–1mm
shift (sp4: V20→6.869 vs V24→7.132; sp8: V40→14.043 vs V60→15.043).
`default`'s DIN estimate error across the range: ~0.1–0.4mm up to 3mm,
~1mm mid-range, **−3.2mm at 20mm/V90**. Added merge-in-place to
`tests/generate_calibration.py` (refreshes only `misurati`, keeps the
rest of the file). Two unrelated test-discovery regressions from the new
file-naming scheme fixed.

Left open at the time (folded into D36's persona framing and `TODO.md`):
non-90° samples not yet in the golden set; inox/aluminium
`k_per_materiale` still placeholder; `officina_1.json`'s die table not
yet reconciled against `CAVE_officina_1.txt`'s multiple V-options per
thickness; 10 pre-existing `to_dxf` test failures from unrelated `forge`
API drift (`ForgeResult.part_count`), left as-is.

### D35 — `inside_sum` = raw interior-quote sum, zero deduction ✅ (10 Sep 2026)

A real customer drawing (8mm steel bracket) declares its flat length as
the exact sum of the two **interior** dimensions, radius 0, no correction
— "at least in Italy this is standard practice, full stop" (Federico).
The previous `inside_sum` was a *deduction rule* applied to centerline
flanges, giving the wrong number to anyone actually holding interior
quotes. Redefined: `inside_sum` means working entirely in interior
quotes — the flanges passed in already are interior-to-interior, and the
development is their exact sum. The one calibration where
`BentProfile.flanges` are interior quotes, not centerline.

Tried and rejected in the same pass: loading the `PARAMETRI DI PIEGA_*`
manufacturer tables as a data source or middle rung. On the 10 points
with measured+table+formula, the table was less accurate against real
officina_1 values than the formula (median error 0.65mm vs 0.24mm).
Deduction stays a two-rung ladder: measured → formula.

### D36 — Generic formula is the product; shop calibration is a bonus, never a gate; declared fixed radius replaces silent guessing ✅ (11 Sep 2026)

Engineering effort had drifted toward treating officina_1's measured
`.bnc` data as *the* path to reliability, roadmap organized around
"waiting for more samples from Federico". Corrected hard: `unfold`'s
purpose is a layer for a future generic interpreter — reads any drawing
via `forge`, produces a laser-cuttable development — that must work for
**any** shop, cold, with zero shop-specific data, because no future shop
will spend a day measuring bends just to make this tool trust them; a
tool that only works well for officina_1 isn't worth building.

Decided:

- The generic formula (neutral-fiber method — the one every CAD uses)
  **is** the product. Shop-measured data (`misurati`) is downgraded from
  "the path to reliability" to a validation/improvement dataset for the
  generic formula, plus an optional per-shop override — never a blocking
  dependency. Roadmap items stop being parked on "waiting for the next
  `.bnc` drop" (see `TODO.md`).
- Four reference personas to check every setup/default decision against:
  **A** unknown user, zero config, zero questions asked; **B** nearby
  shop, gives *only* a thickness→die table, never measures anything;
  **C** shop that wants raw interior-sum only, refuses to hear about
  K-factor; **D** shop with CAM, willing to spend real hours producing
  measured data for quoting accuracy. A choice that only serves D and
  burdens A/B/C is usually the wrong one here.
- Fixed a real bug found while working this: `default.json`'s die table
  was a byte-for-byte, unlabeled copy of officina_1's own (itself still
  unverified against `CAVE_officina_1.txt`). Case A was silently
  inheriting one shop's guesses disguised as "generic". `default.json`
  now lists common thicknesses mapped to `null` — an honest "I don't
  know your die, fill it in" template, not an invented one.
- Closed a gap: a 6 Sep rule ("never derive a missing physical quantity
  by scaling another one — `r = thickness` was explicitly rejected") had
  only ever been recorded in an assistant memory file, never in this
  log, so the code kept silently violating it (`bend_allowance_din()`'s
  fallback was `r = thickness`). Formalized here instead:
  **`DEFAULT_UNKNOWN_RADIUS_MM = 1.0`**, a fixed constant (never scaled
  from thickness), used only when neither an explicit radius nor a known
  die exists for that thickness, always declared in `BendResult.source`.
  Distinct from D11's 1mm, a symbolic radius for test-fixture pattern
  recognition that never enters a real deduction.
- A calibration with no die table at all (the bare `din6935` preset)
  keeps raising an error demanding `cava=`/`radius=` per bend — a
  deliberate strict mode, untouched by the fallback above.
- `unfold/rules/deduction.py`, `calibrations/default.json`,
  `tests/test_deduction.py`, `tests/test_bend.py`. 139 tests green (same
  10 pre-existing `forge`-drift reds as D34, untouched).
- Documentation policy narrowed for this file only (amends D15): from
  here on this log's closed decisions and "Closed questions" are English
  and short — everything else (`TODO.md`, `COME_FUNZIONA.md`, chat)
  stays Italian.

Open, deliberately not solved here (see `TODO.md`): `default.json`'s
thickness list is itself an unvalidated guess at "common sizes"; the K
ladder's middle rung (`k_per_materiale`) still has no source beyond
officina_1's own unverified placeholders.

### D37 — No trustworthy generic K-factor-by-material source exists; removed officina_1's invented inox/aluminium placeholders ✅ (11 Sep 2026)

Checked whether a published, citable K-factor-by-material table could
populate the calibration ladder's middle rung generically (for cases A/B,
who have no press database) instead of leaving it empty. Searched
published sources (thefabricator.com/Steve Benson — already this
project's trusted reference for air-bending practice, plus several vendor
technical pages) for mild steel / stainless / aluminium K-factor ranges.

Found: no single authoritative table exists. Every source gives a wide,
partly contradictory range — stainless steel alone is cited anywhere from
0.30 to 0.50 depending on source and bend regime (air vs. bottoming,
tight vs. large radius); aluminium and mild steel ranges overlap
similarly (~0.33–0.45). This matches what D35 already found for steel
specifically: a generic manufacturer table was *less* accurate than the
material-blind DIN r/s estimate on real measured data. A real,
trustworthy material K comes only from actual measurement on a real
press — which is exactly what a shop's own material database (TruBend's
`.fx` export) is, and exactly why it's shop-specific, not withheld out of
caution.

Consequence: `k_per_materiale`'s middle rung stays legitimately empty for
anyone without real press data — that's the honest state of the art, not
a gap `unfold` is missing something to fill. Found a related bug while
checking: `officina_1.json`'s inox (0.2) / aluminium (0.15) placeholders
were *below every published range found* (0.3–0.5) — not a rough
estimate, an actively wrong number, worse than falling back to DIN.
Removed; falls back to the DIN r/s estimate now, same as any
unconfigured material. `k_per_materiale` returns when Federico's `.fx`
re-export (D34) gives real values.

### D38 — Real included angle from the `.bnc`'s Sollwinkel; 6 open non-90° L goldens closed ✅ (11 Sep 2026)

TODO.md items 1–3. `tests/reconstruct.py` always assumed 90°/270° from the
flat DXF's `Bend`/`MBend` layer (direction only). Now: direction still
from that layer, magnitude from the paired `.bnc`'s `Sollwinkel` per bend
(`unfold/adapters/trubend.py` already parsed it, just wasn't used).
Verified on a real file before trusting it: `La114ab120b114s1.bnc`'s
Sollwinkel reads exactly `120.0`, matching the `ab120` filename token.

Two real bugs found and fixed on the way:

- **Angle-convention mismatch.** `Calibration._measured_row()` matches
  against `Bend.angle` (rotation from flat, flat=0° — what the core
  formula uses), not the Sollwinkel/naming-scheme value (included angle,
  flat=180°). `tests/generate_calibration.py` was about to store
  Sollwinkel directly into `misurati.angolo` — wrong for anything but 90°
  (only case where the two conventions coincide). Fixed: stores
  `|180 − Sollwinkel|`.
- **Pre-bend contamination risk.** Naively trusting every `.bnc` row's
  Sollwinkel would have pulled pre-bend strokes into `misurati` as if
  they were real finishing bends (confirmed on `O10.bnc`: 5 recorded
  strokes for 4 geometric bends, first one a 120° pre-bend of corner 1 —
  exactly the pattern D22 already knew about, just never seen from this
  angle). `misurati_da_bnc()` now only trusts a multi-stroke `.bnc` for
  its 90° rows (pre-bends essentially never land exactly on 90°); a
  single-stroke `.bnc` is trusted for any angle, but only when the
  filename doesn't promise more bends than it recorded — found a real
  case of that too: `Za60ab50b100bc250c50s10.bnc`'s name promises 2 bends
  but `TEIL_BIEGEN`/`BIEGESCHRITTDATEN` only ever recorded one
  (`Biegenummer` never reaches 2). Cause (Federico): the Z's second bend
  doesn't sit against the back gauge — after the first bend the part
  isn't flat any more, so that flange never goes through the machine's
  normal automatic-positioning cycle and gets no clean measured
  `Biegeverkuerzung` at all, not a parsing gap. Both Z files affected are
  excluded; not a bug to chase further, a different data source is
  needed for that number (e.g. measuring the finished part by hand).

**Closed** (`reconstruct.is_reconstructable_name()`, TODO.md items 1–3):
the 6 `La114ab{120,150}b114s{1,3,10}` samples — all **open** angles
(included ≥ 90°, still plain air bending) — are now real goldens in
`officina_1.json` (`misurati`, angle-matched, `rule="misurato"`, not a
DIN fallback) and in `test_reconstruct_officina.py`'s loop. Round trip
within 0.005mm (well under the 0.01mm bar, D13); reconstructed centerline
segments land on the nominal 114mm sketch within 0.0003mm.

**Deliberately still out**, same file naming, same session — not a
regression, a documented limit: `La114ab{50,70}...` (**closed** angles,
included < 90°) reconstruct to the wrong nominal length (off by
2–5mm) when treated as plain air bending — confirms D34/
`PIEGA_IN_ARIA_E_CONIATURA.md`: that regime is coining, a different
process, and `Biegeverkuerzung` there isn't the number this formula
expects. `is_reconstructable_name()` excludes them on purpose. Z/omega at
non-90° stay out too (multi-bend, plus the export-completeness problem
above). 145 tests green (same 10 pre-existing `forge`-drift reds,
untouched).

### D39 — `tipo_cliente`: the four reference personas become a checked field, not a letter ✅ (11 Sep 2026)

Federico: every calibration needs a self-declared pointer to which of the
four reference personas (D36) it is, in standard naming, not the A/B/C/D
shorthand this log had been using. Named them `zero_config` /
`cava_propria` / `somma_interna` / `misurato` (`TIPI_CLIENTE`,
`unfold/rules/deduction.py`), added to all 4 shipped calibration files.

Made it more than a label: `tipo_cliente_coerente(calibration)` checks
the file's actual content against what its `tipo_cliente` promises
(`zero_config` can't carry real dies or measured rows; `cava_propria`
must have at least one; `somma_interna` must set `metodo: "inside_sum"`;
`misurato` must have measured rows) — optional (skipped when a
calibration doesn't declare `tipo_cliente` at all), but a test now runs
it over every file in `calibrations/` on every `pytest`. Built to catch
exactly the bug D36 found by hand: `default.json` silently carrying
officina_1's real dies while claiming to be generic. Both new names in
`unfold.__all__` (`TIPI_CLIENTE`, `tipo_cliente_coerente`). 149 tests
green (same 10 pre-existing `forge`-drift reds, untouched).

### D40 — `officina_1` renamed to `tipo_misurato`; the `misurato` tier should carry its own die table too ✅ (11 Sep 2026)

Federico: `officina_1` must not appear in the codebase as if it were the
canonical example of the `misurato` tier — it's one real shop's name, not
a standard. Renamed the calibration file and every code/test/script
reference: `calibrations/officina_1.json` → `calibrations/tipo_misurato.json`,
`Calibration.load("officina_1")` / `calibration="officina_1"` →
`"tipo_misurato"` everywhere (04/05/07/08/10 scripts, `tests/test_bend.py`,
`test_deduction.py`, `test_golden_officina.py`, `test_human_layer.py`,
`test_reconstruct_officina.py`, `tests/generate_calibration.py`). Content
unchanged (still officina_1's real measured rows — that's legitimate
ground truth, D36 already reframed it as a validation dataset, not a
branding problem). Left alone on purpose: mentions of "officina 1" as
*provenance* of real test data (`data_4_cloude/`, D18's already-established
gitignored real-data zone, docstrings explaining where a golden DXF came
from) — that's a fact about the data's origin, not the calibration's
public name, and D18 already keeps the raw files out of git.

Checked whether the other three tiers need a dedicated example file too:
no — `esempio_din_3cave.json` already *is* the `cava_propria` template,
`default.json` and `inside_sum.json` already cover `zero_config` and
`somma_interna`. Nothing new to create there.

Separate, real question raised in the same message: should a `misurato`
calibration be required to also carry a real `cava_per_spessore`? Yes —
anyone with a CAM/press almost certainly already knows their own dies
too, so asking costs nothing, and without it every (thickness, cava,
angle) combination outside the measured rows falls all the way to
`zero_config`'s crude fixed-radius fallback instead of a real cava.
`tipo_cliente_coerente()` now flags a `misurato` calibration with no real
`cava_per_spessore` value as incoherent (soft check, same mechanism as
D39 — never blocks `develop()`, only caught by the test that runs it over
every file in `calibrations/`). 149 tests green, unchanged.

### D41 — Forge API drift fixed: `ForgeResult.parts`/`.part_count` → `.clusters`/`.cluster_count` ✅ (11 Sep 2026)

The 10 tests left red since before D34 (`forge` in motion, `unfold` not
touched) had one single cause: forge renamed its part model (`Part` →
`ForgeCluster`) and `ForgeResult.parts`/`.part_count` along with it, as
part of Federico's work making forge's entity roles extensible for
subclassing consumers. `unfold/io/dxf.py` is the only module that reads
`ForgeResult` (D26) — two call sites (`export_part`'s cut-position lookup,
`_write_meta_block`'s note placement), both `result.parts[0].outer.bbox`
→ `result.clusters[0].outer.bbox`. `tests/test_to_dxf_integration.py`'s
assertions renamed the same way. Nothing else in forge's public surface
moved (`load_geometry`, `heal_and_detect`, `to_dxf` unchanged). **All 159
tests green, zero red** — first time this session the suite has been
fully clean.

---

### D42 — Drawing-reading architecture: `interpret_section()` is the one router, no new geometry classes

Question raised by Federico: with `Cone`/`Cylinder`/`BentProfile` (manual
values) and `interpret_section()` (the "dima" detector — reads a section
outline, decides if it's bent sheet metal, recovers thickness/centerline)
already existing, can the three generator classes take drawing data
straight from what the detector already finds, without new classes?

**Yes for `BentProfile`, no as-is for `Cone`/`Cylinder` — same detector,
two different landing classes, decided by shape:**

- `interpret_section()`'s signal (parallel faces / concentric-arc pairs
  differing by exactly the thickness) is generic — it already fires
  correctly for a tube's top view (two full concentric circles, radii
  differing by wall thickness) and for a calandrata "sella" in section
  (two concentric *partial* arcs, e.g. R300 over 60°, closed by two
  thickness-wide cap edges) — not just for a bent L/U/Z profile. Same
  code, no changes needed for detection itself.
- Where the detector's chain-recovery (`_recover_centerline`) finds an
  **open profile with real straight flanges** framing each bend →
  destination is `BentProfile` (`Section.from_external_flanges`-style
  constructor, the parked `from_flat_segments` idea in `TODO.md`).
- Where it finds a **closed or partial arc with no straight flange**
  (full tube, or a sella's pure curve) → destination is `Cylinder`/`Cone`,
  **not** `BentProfile`. Verified in `section.py`: `BentProfile`'s
  `_centerline_primitives()` computes `straight = segment - setback_before
  - setback_after` per flange and raises ("too short") whenever that's
  <= 0 — the model hard-requires non-zero straight length on both sides
  of every bend. A pure roll (no flat flange before/after the curve) has
  none, so it structurally cannot go through `BentProfile`; forcing it
  through breaks, it isn't a data problem.
- `Cylinder.develop()` today always develops the full 360°
  (`width = π × diameter_mean`). It needs one generalization — an
  optional sector angle, defaulting to 360° — so a partial roll (the
  sella case) becomes `width = radians(angle) × mean_radius`, same
  formula family `Cone`'s annular sector already uses. Still `Cylinder`,
  no new class.

**Two concrete gaps in `interpret_section()` to close before any of this
reads a real drawing** (not yet done, tracked in `TODO.md`):
1. it filters entities to `type in ("line", "arc")` — a full circle in
   the `FlatGeometry` entity schema is `type: "circle"`, a different tag,
   and is silently dropped today (needs explicit circle handling, e.g.
   treat as a 360° arc).
2. the cap/chain recovery assumes at least one straight-flange segment
   in the walked chain; a pure-arc profile (cap → arc → cap, zero
   flanges) needs its own short-circuit path that hands the recovered
   radius/angle straight to `Cylinder`/`Cone`'s sector math, instead of
   trying to force it through the flange-based `segments`/`angles` shape
   `BentProfile` expects.

Real motivating case from the shop: "selle" (saddle brackets) — rolled
sheet with slots (asole) cut in, e.g. R300 over a 60° arc. The slots are
a feature layered on top of the shape, out of scope for this decision.

---

### D43 — `unfold` moves onto `ForgeDocument`/`Edge` natively; reopens the "no forge in calculation" boundary (Stato corrente, line 76-78)

Reopening, explicitly: the standing rule "`unfold` never imports forge
for the calculation, only `io/dxf.py` does, optionally" is superseded.
Reason: building D42 surfaced real, unnecessary duplication —
`interpret.py`'s hand-rolled `_Edge`/`_split_into_sides`/`_order_chain`
reimplement in miniature, for one narrow case (2 caps + 2 face chains),
what forge's own topology engine (`forge/core/topology/graph.py`,
`loop_finder.py`) already does in general. The D41 test breakage
(`ForgeResult.parts` → `.clusters`) was also a symptom of the same
seam: a translation boundary between two geometry schemas that drifts
when either side changes. And the forward direction of this project
(read a real drawing, D42) needs exactly forge's strength — genuine
loop-finding on noisy real geometry — not a bespoke reader that only
handles the shapes we thought to test.

**The split that stays true regardless — pure math is not what's
moving.** `core/bend.py` (`Bend`, `bend_allowance`, `estimate_k_factor`,
`k_din6935`) takes and returns plain floats/lists — no geometry object
of any kind. That layer stays dependency-free; nothing about this
decision touches it. What moves is the **geometry representation and
reading layer**: `FlatGeometry`'s entities today are plain dicts
(`{"type": "line", ...}`), a schema `unfold` invented to stay
forge-neutral. Going forward that layer speaks forge's own domain
object directly — `ForgeDocument`/`Edge`
(`forge/model/document.py`/`forge/core/topology/edge.py`) — not a
lookalike.

**Why now, not "slim library + adapter later" when `unfold` plugs into
a bigger interpreter**: Federico's own framing settles it — if
`ForgeDocument` is meant to be the shared arena a CAD-reading agent
operates in, a second incompatible schema on unfold's side is pure
translation cost paid at every call, with a proven failure mode (D41)
and no offsetting benefit. The "keep the library dependency-free"
instinct is sound in general, but it already only ever applied to the
math (see above) — the geometry-representation layer was never truly
independent, it was already declared "same schema as `forge.load_geometry()`"
(line 76-78), just duplicated by hand instead of imported.

**Cost, stated plainly:** forge becomes a hard dependency of `unfold`
core, not an optional one for `to_dxf()` only — `unfold`'s pitch of
"zero dependencies for the calculation" (`pyproject.toml` description)
goes away. Checked what that actually pulls in: forge's own
dependencies are `ezdxf>=1.1`, `shapely>=2.0`, `numpy>=1.24` — a
standard, stable 2D-geometry stack, not heavy (no compiled ML/graphics
toolchains). forge itself stays an unpublished local sibling package
(`pip install -e ../dxf-forge`), same install story as today, just
required instead of optional.

**Phased migration (each phase closes with the test suite green before
the next starts — this is a multi-session migration, not one phase):**

0. ✅ This decision + `pyproject.toml` updated (dependency comment,
   description no longer claims zero dependencies).
1. ✅ `interpret_section()` rebuilt on forge's `Edge`/`graph.py`/
   `loop_finder.py` instead of `_Edge`/`_split_into_sides`/
   `_order_chain` — folds in D42's step 3 (pure-arc routing) directly
   on the new foundation instead of building it twice. `forge.load_geometry()`
   builds the `ForgeDocument` (same dict schema `io/dxf.py` already fed
   it the other way); `build_node_graph()` + `LoopFinder()` return the
   closed loop already ordered, so splitting it into the two face
   chains is index slicing between the two end-cap positions, not a
   hand-rolled walk. A bare calandra arc (cap→arc→cap, zero flange —
   the sella case) is recognized directly: `SectionReading` gained
   `pure_arc_radius`/`pure_arc_angle_deg`, left `centerline_segments`/
   `angles` empty for that shape instead of forcing it into
   `BentProfile`'s. `unfold` now imports forge starting at
   `rules/interpret.py` (`unfold/__init__.py` docstring updated to
   match). 167/167 tests green.
2. ~~`Cone`/`Cylinder`/`BentProfile.develop()` build forge `Edge`
   objects; `FlatGeometry` retired.~~ **Retracted (11 Sep 2026, before
   writing any code for it)** — re-read
   `forge/adapters/geometry/loader.py` while starting this phase:
   `forge.load_geometry()` (already used by `io/dxf.py`) is not a
   workaround, it is forge's own documented, intended entry point for
   "geometry computed elsewhere" — its own docstring example is a cone
   sector. Hand-building `Edge`/`LineSeg`/`ArcSeg` in the generators
   would redo, worse, exactly what `load_geometry()` already does
   (node rounding, role assignment, degrees→radians) — the same
   duplication class this decision exists to remove, just inverted.
   `FlatGeometry` is also not redundant with `ForgeDocument`: it carries
   `meta` (the officina-readable numbers — radius, K, sector angle) and
   `reference_entities` (the dashed welding-margin outline) — domain
   data `ForgeDocument`/`heal_and_detect()` has no slot for and no
   reason to compute. Dict-emitting generators + `FlatGeometry` were
   never the problem; kept as they are.
3. ~~`io/dxf.py` drops `to_forge_result()`.~~ **Retracted with step 2** —
   `to_forge_result()` is the correct minimal use of `load_geometry()` +
   `heal_and_detect()`, and `heal_and_detect()` does real work beyond
   translation (gap-closing, role detection, clustering) regardless of
   whether the input started as a dict or a hand-built `Edge`.
4. ~~Tests: raw dicts → `Edge`.~~ **Retracted** — depended on 2-3.

**Naming, 11 Sep 2026**: the not-yet-built drawing interpreter (reads a
whole CAD file, uses forge to find clusters, decides per-cluster what to
do — including calling `unfold.interpret_section()` to check for sheet
metal) now has a name, "pippo" — it had none before, which was part of
why these conversations kept getting confusing. Lives outside this repo.
See `docs/ARCHITECTURE.md` for the flow and the forge → pippo → unfold
boundary.

**Update, same day — phase 0-1 retracted too.** Once phases 2-4 fell,
Federico asked the question that closes this decision: forge itself
already exposes its useful pieces publicly for exactly this reason
(`forge.__all__`: `load_geometry`, `heal_and_detect`,
`ForgeResult`/`ForgeCluster`/`ForgeContour` — confirmed working end to
end on both the flanged-profile and the two-circles case, verified with
real calls, not just reading the source). So phase 1's problem — reading
via `forge.core.topology.*` internals instead of forge's stable surface
— had a real, working fix available. But building *either* version of
that contract now means guessing what `pippo` (the actual future
consumer, not yet written) will need. That guess is exactly what phases
2-4 already got wrong once tonight. Decided: **`interpret_section()`
goes back to zero forge dependency**, keeping the two real improvements
from tonight (circle-pair detection, bare-arc routing to Cylinder/Cone)
ported onto the original hand-rolled walker — see `docs/ARCHITECTURE.md`
for the forge → pippo → unfold contract this revisits once `pippo`
exists. `unfold`'s "forge only in `io/dxf.py`" boundary (line 76-78) is
unchanged from before this decision ever opened. 167/167 tests green.

D43 leaves exactly one artifact behind: `docs/ARCHITECTURE.md`, and the
name "pippo" for the not-yet-built drawing interpreter this was all
in service of.

---

### D44 — `interpret_section` renamed to `read_section` (11 Sep 2026)

Federico's call: "interpret" was doing three different jobs under one
word — forge's own public `interpret_annotations`, this function, and
"pippo" colloquially being "l'interprete di disegno" — and that overlap
was actively confusing, on top of everything else tonight. Renamed
throughout: `unfold/rules/interpret.py` → `read_section.py`,
`interpret_section()` → `read_section()`, test file and every doc
mention updated to match (`TODO.md`, `docs/ARCHITECTURE.md`,
`SECTIONS.md`, `unfold/__init__.py`, `unfold/rules/__init__.py`). Picked
`read_section` over the other options on the table (`find_section`,
`get_section`) because it matches the return type already in place,
`SectionReading` — `read_section() -> SectionReading` reads as one
sentence. Earlier decisions above (D42/D43) keep the old name in their
own prose — they describe what was true when written, not corrected
after the fact; the code and every current doc use the new name.
Historical entries elsewhere in this file that still say
`interpret_section` are exactly that: history, not stale docs.

---

### D45 — Faceted `Cone`/`Cylinder` bends use the shop's `Calibration` too, not a separate material table (11 Sep 2026)

Federico's call: a facet joint on a faceted cone/cylinder is a real
press-brake bend, made on the same machine as every `BentProfile` bend
— an officina of any `tipo_cliente` (zero_config, cava_propria,
misurato, MAP.md D36/D39) should get consistent math whether it develops
a bent profile or a faceted cone/cylinder, one configuration for both.
Explicitly out of scope, his call: `tipo_cliente == somma_interna`
("inside_sum") doesn't need to work well here — those customers already
handle their own edge cases by experience.

**What changed**: `Cone`/`Cylinder` gained a `calibration: object =
"default"` field, same contract as `BentProfile`. `facet_bend_radius`/
`facet_k_factor` stay explicit overrides on top of it (same pattern as
`Bend.radius` in `BentProfile`) — new here: `facet_k_factor` alone now
reports `rule="esplicito"` on the resulting `BendResult`, honest about
not coming from the calibration ladder (`BentProfile` has no equivalent
since it never let K be overridden directly).

**The geometric mismatch, resolved without merging the two formulas**:
`BentProfile` computes a *deduction* to subtract from an apex-to-apex
flange; a facet joint *adds* a `bend_allowance` between two facet
chords — different geometry, can't share one formula. New shared helper
`core/bend.py::resolve_facet_bend()` pulls radius+K from the calibration
(`Calibration.deduction_detail()`, using only `.k`/`.radius`, never
`.value`) and separately calls `Bend.bend_allowance()` for the faceted
math. `DeductionInfo` gained a `radius` field (the resolved radius —
`None` for `"misurato"`, since a measured accorciamento is a direct
value with no radius behind it; `0.0` for `"inside_sum"`) so this
resolution didn't need to duplicate `deduction_detail()`'s own cava→radius
lookup.

**Second part of the ask**: `flat.bends` (a `BendResult` per bend,
already how `BentProfile` tells the operator how to set the machine —
angle, cava, rule, source) was empty for `Cone`/`Cylinder` before this.
Now populated for the faceted case too — one `BendResult` per facet
joint (`n_facets - 1`), all identical for a regular polygon, reporting
`bend_allowance` instead of `deduction`/`setback` (nothing is subtracted
here, see above).

**Real, visible consequence**: the *default* facet radius (no
`facet_bend_radius` given) changes. It used to be `= thickness` — an
undeclared, thickness-scaled guess, exactly what D36 already forbids for
`BentProfile` ("niente quantità inventate per scala"). It is now
whatever the calibration resolves to — for `"default"` (no cava known
for any thickness), that is the same fixed `DEFAULT_UNKNOWN_RADIUS_MM =
1.0` `BentProfile` already falls back to, not scaled by thickness
either. Existing callers relying on the old `= thickness` default get a
different number now; `facet_bend_radius=` still overrides explicitly
for anyone who wants the old value back on purpose. 6 new tests (default
radius from calibration, explicit override still wins, `bends`
populated, explicit K reports `"esplicito"` — both `Cone` and
`Cylinder`), **173/173 green**.

`MATERIAL_K_FACTORS`/`estimate_k_factor()` (`core/bend.py`) are no
longer used by any code path in `unfold` — `Cone`/`Cylinder` faceted now
go through the calibration ladder, which already ends at `k_din6935()`
(a different, DIN-based estimate), not `estimate_k_factor()`'s
material-bucket table. Both stay public (still in `unfold.__all__`,
still importable, still documented in `docs/API.md`) for anyone who
wants that specific rough-material estimate standalone — orphaned from
`unfold`'s own default path, not deleted. Left as is, not raised with
Federico yet — worth a explicit "keep or retire" call, not assumed.

---

### D46 — `Cone`/`Cylinder` developable in equal pieces (`split`), faceted included (11 Sep 2026)

Federico's call: especially when a cone/cylinder is made from bent
(faceted) sheet rather than rolled, it is often built as 2 (or more)
equal pieces welded together — too big for one press-brake run in one
piece. Those pieces need the same shortening parameter the full
development already has for its weld seam (`margin`) — not a new,
separate parameter.

**`Cylinder`** already had `sector_angle` (D42) for an arbitrary partial
development (e.g. a sella's 60°) — that alone already covers "split in
half" (`sector_angle=180`), just requires the caller to do the angle
math. Added `split: int = 1` as a convenience — `split=2` means
`sector_angle=360/split` — mutually exclusive with an explicit
`sector_angle` (both non-default raises, no silent precedence). The gap
`faceted=True` + partial `sector_angle` left explicitly open in D42
("not yet decided") is closed here: `n_facets` now means the count for
the FULL 360° prism; a partial piece takes `n_facets × angle/360` of
them, required to land on a whole facet (raises a clear error
otherwise, same "explicit over silently wrong" rule as everywhere else
tonight). Chord/bend-angle are properties of the full polygon, unchanged
by how much of it this piece covers — verified equal between a full
`Cylinder` and its `split=2` half in a new test.

**`Cone`** had no partial-development concept at all before this — its
"full" angle is fixed by geometry (`full_angle_deg`, now reported in
`meta`), not a free value like the cylinder's 360°. Added
`sector_angle: Optional[float] | None = None` (a cap on that natural
value, must be `<= full_angle_deg`) and the same `split` convenience
(`split=2` → `full_angle/2`), same mutual-exclusion rule. Faceted+partial
resolves proportionally against the smooth `full_angle` (the faceted
model's own natural span differs from it by the same small
approximation the existing convergence test already documents) — same
"must land on a whole facet" requirement.

Found and fixed one real bug while wiring this: `Cone`'s faceted
`outer_facet_width`/`inner_facet_width` were computed from `n` (this
piece's facet count) instead of `n_full` (the whole polygon's) — chord
width is a property of the full inscribed polygon, not of how many of
its facets a given piece happens to cover; using the reduced count would
have reported the wrong chord width for any non-full piece. Caught by
building the split feature itself, before it shipped with the bug — not
found by a pre-existing test.

`margin` needed zero new code for any of this — it already trims a
fixed amount off whatever span gets built (`width`/`vertex_angles`),
regardless of where that span came from. That was the actual ask
("stessi parametri di accorciamento che prendono ora gli sviluppi
completi") and it is satisfied by construction, not by adding anything.
11 new tests (6 `Cylinder`, 5 `Cone` — matching `sector_angle`, mutual
exclusion, faceted facet-count halving, margin still working, indivisible
split raising), **184/184 green**.

---

### D47 — bend angles in the DXF header (11 Sep 2026)

Federico's ask, after seeing `flat.bends` printed to the console in
tonight's scripts: it should be in the DXF header too — an operator
reading the drawing needs the bend angles, not just someone reading
Python output. `flat.bends` (`BendResult`, populated for `BentProfile`
and, since D45, for faceted `Cone`/`Cylinder` too) was computed but never
reached either header path (`to_dxf(annotate=True)`'s note block,
`export_part(include_header=True)`'s header level, D32) — both only ever
read `flat.meta`.

`_meta_lines()` now takes `bends` too and appends one line per bend
(angle, rule, cava) via a new `_bend_lines()` — collapsed to a single
`"N pieghe x angle gradi (rule)"` line when every bend is identical (the
regular-polygon case, most of the time for faceted `Cone`/`Cylinder`),
listed individually (`"piega 1: ...", "piega 2: ...`) when they differ
(the general `BentProfile` case). Verified on both: a 5-facet faceted arc
(4 identical bends → one line) and a `BentProfile` with two different
angles (two distinct lines) — read back from the actual generated DXF
text entities, not just printed. 184/184 unaffected (no test asserted on
the old header text).

---

### D48 — real trap found: `export_part()` on a facet-derived `Section` silently gives the wrong cut length

Federico noticed the sella section-view DXF from script 11 had no
development in it, and asked since when a "DXF without a development"
was a thing — it never was: `Section.to_dxf()` has always drawn the
folded section alone (same as `09_section_view.py`), the script had just
called it directly instead of stacking it with the real cut.

Checking how to stack them properly (development + section + header, the
`export_part()` picture) surfaced a real correctness trap, caught before
it shipped as advice: `export_part()`/`Section.to_bent_profile().develop()`
recomputes the development using `BentProfile`'s DEDUCTION formula
(subtract accorciamento from an apex-to-apex flange) — not the ADDITION
formula the faceted `Cone`/`Cylinder` math actually uses (`bend_allowance`
summed between exact facet chords, D45's whole reason for
`resolve_facet_bend()` bypassing `deduction_detail()`'s `.value`).
Verified numerically on the faceted sella: feeding the same chord/angle
data through `Section.to_bent_profile("default").develop()` gives
`total_length` off by ~2mm from the real one — not rounding, a different
formula for a different geometry, silently wrong if used.

Fix: don't rebuild the development at all for a faceted piece — combine
the ALREADY-CORRECT `flat` (from `Cylinder`/`Cone.develop()`) with the
`Section`'s folded view via `write_part_dxf()` directly (the layer
underneath `export_part()`, `unfold.io.dxf.write_part_dxf` — not
re-exported in `unfold.__all__`, imported explicitly where needed).
Script 11 rewritten to do this; both bonus files now correctly stack
the real cut + section + header (verified: `OuterContour`+`Bending` from
the real development, `SectionView`+`Quotes`+`Notes` layered on top,
read back from the generated DXF). 186/186 unaffected.

---

### D49 — `Bend.from_included()`: construct from the drawing's included angle (11 Sep 2026)

From an outside review Federico asked for my read on (`Parere_di_DeepSeek.md`,
gitignored — a personal note, not project documentation): `Bend.angle`
being the rotation-from-flat (not the included angle a technical drawing
quotes) is a real "silent bug" trap — correct only by numeric coincidence
at 90°, wrong everywhere else, and nothing stopped someone from passing
the drawing's angle straight into `angle`. Agreed with the suggestion,
implemented it.

`Bend.from_included(angle_included, radius=None, k_factor=None,
cava=None) -> Bend` — same object, built from `angle = 180 -
angle_included` instead of asking for that arithmetic by hand.
**Raises** `ValueError` if `angle_included` is not in `(0, 180)` (the
same valid range as `angle`, checked at the friendlier boundary instead
of letting a bad value surface later as a confusing `angle` error).
Documented in the module's own angle-convention warning (top of
`core/bend.py`), `docs/API.md`, `TUTORIAL.md` (tappa 2), and demonstrated
in `04_bend.py` with the exact failure mode made visible: the same 120°
included angle developed three ways — by hand (`Bend(angle=60)`),
`from_included(120)`, and the common mistake `Bend(angle=120)` — the
first two match, the third gives a measurably different, silently wrong,
development length. 6 new tests, **192/192 green**.

---

### D50 — package renamed `unfold` → `bendly` (11 Sep 2026)

Federico's call, following the repo/project rename to "bendly" a few
turns earlier (GitHub remote `serg-you-lin/bendly`) — this time the
Python package itself, not just the README title. A clean break (per
`python-project-setup`'s own rule: no compatibility shim, no old name
kept importable "just in case"):

- `unfold/` → `bendly/` via `git mv` (history preserved).
- `pyproject.toml`: `name`, `packages.find.include`, `keywords`.
- Every `from unfold import ...` / `from unfold.X import ...` across the
  package, all 13 numbered scripts, and every test file → `from bendly`.
  Relative imports inside the package (`from ..model...`) untouched —
  they never named the package. Each module's own docstring header
  (`unfold/core/bend.py` etc.) → `bendly/...`. Three test method names
  that embedded "unfold" inside an identifier (`test_e_in_unfold_all`,
  underscore-bounded so the word-boundary rename missed them) renamed by
  hand to `test_e_in_bendly_all`.
- `unfold.egg-info/` (stale, still reporting version 0.1.0 — predates
  every bump tonight) removed; package uninstalled and reinstalled as
  `bendly` (`pip install -e .`) — `bendly.__version__` now resolves
  correctly via `importlib.metadata`.
- All current-state docs (`README.md`/`README_IT.md`, `docs/API.md`,
  `docs/ARCHITECTURE.md`, `TUTORIAL.md`, `SCRIPTS.md`, `TODO.md`,
  `SECTIONS.md`, `COME_FUNZIONA.md`, `PIEGA_IN_ARIA_E_CONIATURA.md`,
  this file's own "Stato corrente" header) updated to `bendly`.

**What did NOT change, on purpose**: decisions D1-D49 above keep saying
`unfold` in their own bodies — same policy as D44 (the `read_section`
rename): they describe what was true when written, not corrected after
the fact. A path like `unfold/rules/deduction.py` inside an old decision
is that decision's own historical record, not a live navigation link —
the file lives at `bendly/rules/deduction.py` now. The local working
directory (`.../GitHub/unfold_generator`) was also left alone — a
filesystem path outside git's reach, not part of this rename, not asked
for. 192/192 green, verified by reinstalling and running the full suite
against the renamed import, not just editing text.

## Closed questions (history)

- *Outer, interior, or centerline quotes?* → core at centerline (D1);
  `inside_sum` works entirely in interior quotes (D35).
- *Does a carpentry customer give interior or centerline quotes?* →
  interior, raw sum (D35).
- *Is the fixed k-factor a bend rule of its own?* → no, din6935
  generalizes it (D3, content superseded by D33).
- *How is a bend's deduction chosen — radius or calibration?* → always
  the calibration ladder; "manual mode" no longer exists, an explicit
  radius is one rung of it (D33); `default` needs zero setup (D36).
- *Do test fixtures matter for the calculation?* → no, the triple signal
  is enough (D9/D10).
- *Does the radius enter a fixture's name or the calculation?* → no and
  no (D11 — unrelated to D36's fallback radius).
- *Is the internal reconstruction tool part of the public product?* →
  no, an internal fixture-generation tool (D12).
- *How is bend direction read from a flat DXF?* → from the `Bend`/
  `MBend` layer (D21).
- *Golden tolerance for officina_1?* → 0.01mm (D13); Phase 1 lands
  within ~0.005mm on all valid cases.
- *Layered refactor right away?* → no, after Phase 2 (D16).

---

## Appunti Federico (grezzi, da sciogliere in decisioni)

- **Nomi progetto (11 set 2026, idea grezza, non decisa)**: "pippo" come
  nome del progetto/repo dell'interprete di disegno (non solo un nome
  interno di comodo) — piace perché è simpatico, chi arriva non se
  l'aspetta, dà l'idea di parlare con un collega. Forse questo repo
  (`unfold`) diventa "bendly". Non deciso, non rinominato: resta qui
  finché non si torna sopra con la testa fresca.
- **`misurati` non ha il campo `materiale`, e sembra sbagliato (6 set 2026).**
  Un accorciamento misurato da un `.bnc` è specifico del materiale di quel
  job (viene dal database materiale di TruBend). Oggi `_measured_row` lo
  userebbe per qualunque materiale. Va aggiunto `materiale` alla riga e al
  match — ma solo quando si rimette mano al modello: per ora officina 1
  misura solo acciaio, quindi non morde.
- **Lo schema della calibrazione ha troppi campi (Federico, 6 set 2026):**
  `cava_per_spessore` + `k_per_materiale` + `misurati` (5 campi per riga) +
  `metodo`. Da rivedere se si può ridurre. Non ora.
- **Tabella cava → spessore VERA di officina 1** — `CAVE_officina_1.txt`
  c'è (D34), ma ha più V per lo stesso spessore: serve che Federico dica
  la "standard" per ognuno. Vedi `TODO.md`.
- **Reverse engineering delle pieghe da un DXF esistente** — fatto per il
  caso "DXF piatto TruBend + `.bnc`" (Fase 1). Resta aperto il caso "DXF
  già fatto da un cliente, senza `.bnc`": capire quale convenzione di
  sviluppo ha usato chi l'ha disegnato.
- **Info di piega nei DXF TruBend** (Fase 5): il verso di ogni piega è nel
  layer `Bend` / `MBend` (D21). Manca l'angolo quando non è 90° —
  indagare dove sta (xdata?) quando c'è un DXF reimportabile con angoli
  diversi da 90.
- **Allineamento viste**: va calcolato ESTERNAMENTE a forge; probabilmente
  non fa parte nemmeno di questo layer di unfolding, vive di vita propria.
- **`COME_FUNZIONA.md`** è una bozza scritta da Claude, riallineata a D36
  l'11 set 2026 — poi confluirà in `docs/ARCHITECTURE.md`.


### D51 — flat-part detection arrives from forge: `snapbend.flat` (4 Oct 2026)
forge's `detect_flat()` and its whole process vocabulary (hole, countersink,
threaded hole, bend, engraving, marking; the 32.1 mm drill threshold) moved
here — forge MAP.md D88/D90: forge reads structure, the process reading is
snapbend's. It lives in `snapbend/flat/`, a subpackage that requires forge;
the rest of snapbend still imports nothing from it (D43 stands). The process
goldens and their tests came along (`tests/flat/`, `tests/data/flat/`,
`generate_golden_process.py`); the geometry half of the same goldens stays in
forge. `to_forge_result()` now calls `snapbend.flat.heal_and_detect`. How a
snapbend type is drawn by forge is decided here (`flat/model/render.py`): a
countersink goes on its own layer, a bend is a LINE, an engraving N
primitives, a hole is a void of the part (`is_void`).


### D52 — a bend line crosses the part (4 Oct 2026)
The geometric bend rule inherited from forge accepted any straight trace whose
two ends lay less than 1 mm from the outer contour, in any direction, with the
midpoint inside. A letter stroke running parallel to the edge 1 mm inside it
(`quattro_sviluppi_un_foglio`, 8.5 mm, on `MARK`) became a bend — and only by
float noise: its ends were at 0.99999999999995 mm. Federico: a short stroke near
the outer, parallel or slanted, is never a bend.

The rule now says what a bend is: a straight trace that, extended by 1 mm at
both ends, splits the part in two (`_cuts_part`), midpoint inside. A stroke
along an edge touches it at most once and splits nothing. Checked on all 52
bends the old rule found in the goldens: 51 split the part, the 8.5 mm stroke
does not — no approved value moves. Two rules tried first and dropped: "each
end reaches the edge along the line" (real bends in `Linee_piegatura` overshoot
the contour slightly) and "no end touches another trace" (real bends in
`linee_di_piegatura_interne` meet each other).

**Open (Federico):** a short stroke laid across a corner still splits off a
small triangle and passes. Rejecting it takes a minimum — bend length, or width
of the piece it cuts off — which is a process number, his to choose. Smallest
pieces cut off by the bends in today's goldens: 0.3 % of the part
(`due_viste_un_foglio`, 1 mm lines), 0.5–0.8 % (`staffa_scarto_doppia`,
`piega_cazzuta`).


### D53 — a bend interrupted by a void is still one bend (4 Oct 2026)
`senza_linea_piega`, first part: two bends run across a large window in the
middle of the part. Each is drawn as two 35.5 mm strokes, edge → window and
window → edge; neither stroke alone splits the part (D52), so both stayed in
trash. Federico's diagnosis: the inner interrupts the bend line.

Of his two options — treat inner contours as edges too, or join the collinear
strokes into a virtual line — the second, with one condition: strokes on the
same line join only when the whole gap between them lies inside a void of the
part (an odd-depth inner). The bend axis crosses the part even where a hole has
removed the material; where there is material and no stroke, nothing is
invented. The joined line must split the part (D52); the strokes actually drawn
go on the bend layer, and `describe_features` already counts collinear strokes
as one bend. The first option was set aside: a stroke from the edge to a hole
is also what an axis line or any mark reaching a hole looks like.

Result on the goldens: only `senza_linea_piega` changes (four strokes, trash
empty). Two unit tests (joined across a window: bend; same strokes with
material between: not). The process goldens of `senza_linea_piega` (single and
multi) wait for Federico's look at the DXF before being updated.


### D54 — package renamed `bendly` → `snapbend`; version 0.2.0 (4 Oct 2026)
The rename that sat on disk uncommitted is in (`720fa8b`): package folder,
imports, and now the distribution too — `pyproject.toml` still said
`name = "bendly"` / `include = ["bendly*"]`, so an install shipped no
`snapbend` package and `__version__` read the wrong metadata. Docs, module
headers, scripts and tests say `snapbend`; the entries above keep the name
they had when written (a log is not rewritten). The GitHub repository is
`serg-you-lin/snapbend` (renamed there; the local remote now points to it).

Version **0.1.4 → 0.2.0**: a new name and a new subpackage (`snapbend.flat`,
D51-D53) — more than a patch; nothing in `snapbend.__all__` changed.

### D55 — hole patterns read on forge's geometric facts (4 Oct 2026)

forge D91 made "concentric circles" and "arcs around a circle" forge facts
(`forge.concentric_groups`, `forge.arcs_around`), so the same algorithm serves
snapbend and snapdraw. What stays here is the meaning: the countersink pairing
in `flat/detect.py` (each circle takes the smallest larger free circle of its
concentric group as its outer ring, which is swallowed) and the thread test in
`flat/holes.py` (~270° ± 35°, radius ratio ≤ `THREADED_ARC_MAX_RADIUS_RATIO`,
center within 1 mm). `is_countersink_outer`, unused since D51, is gone with
its tests. Goldens unchanged (461 passed).

Version **0.2.0 → 0.2.1**: a patch — `is_countersink_outer` was never in
`snapbend.__all__`, the rest is the same reading on shared code. Needs forge
≥ 0.9.1 (`concentric_groups`, `arcs_around`).

### D56 — bend geometry on forge's line facts (4 Oct 2026)

forge D93 moved the geometry of the bend reading to `forge.core.lines`:
`splits_polygon` (was `_cuts_part`) and `bridged_runs` (was `_bridged_runs`),
with `are_collinear` / `point_line_distance` replacing the private copies
`_same_line` / `_point_line_distance`. `flat/detect.py` keeps the meaning and
the numbers: `_BEND_REACH` = 1 mm (D52), `_BEND_LINE_OFFSET` = 0.1 mm and
`_BEND_ANGLE_TOL` = 1e-3 rad (D53), passed as parameters. Goldens unchanged
(462 passed). Version **0.2.2**; needs forge ≥ 0.9.2.

### D57 — forge's geometry imported from `forge.core.geometry` (4 Oct 2026)

forge D95 moved its geometry into the `forge/core/geometry/` package and took
the facts off the top level: snapbend imports `concentric_groups`,
`arcs_around`, `splits_polygon`, `bridged_runs` and the track helpers from
`forge.core.geometry` (and its submodules). No behaviour change (462 passed).
Version **0.2.3**; needs forge ≥ 0.10.0.

### D58 — the neutral entities say `polygon`, not `polyline` (4 Oct 2026)

forge D96 renamed the dict-schema entity `polyline` to `polygon` (always
closed: every use here was), because `polyline` is a DXF word, not a forge one.
`FlatGeometry.entities` and `reference_entities` from `BentProfile` and
`Cylinder` now carry `{"type": "polygon", "points": [...]}` with no `closed`
key; `io/dxf.py` writes it as a closed outline. Arc angles in the schema are
still degrees (forge TODO). Version **0.3.0** — a consumer reading `.entities`
sees a different type name; needs forge ≥ 0.11.0.

### D59 — `.bnc` files and their reader leave snapbend (4 Oct 2026)

Federico: "i files bnc e il parser bnc sono roba che deve stare fuori dalla
repo". A `.bnc` is a TruBend program from officina 1's CAM — it carries the
CAM's network path and the shop's machine data — and the reader exists only to
read that format. Both leave: `snapbend/adapters/trubend.py` (the whole
`adapters/` layer), `tests/reconstruct.py`, `tests/generate_calibration.py`,
`tests/test_trubend.py`, `tests/test_reconstruct_officina.py` now live in a
private officina tool outside this repo, which depends on snapbend; snapbend
does not know it exists. Nothing in snapbend imported them.

Tests no longer point at local data either. `tests/data/officina/` holds the
20 officina DXFs whose name states thickness and die (`La114ab90b114s3-EV5`,
...) and a copy of the measured calibration (`tipo_misurato.json`); the
golden, `test_bend`, `test_deduction` and `test_human_layer` load from there
instead of `data_4_cloude/` and `calibrations/`, so a clean clone runs them
all (before: 4 failures and 5 skips without the local files). The golden reads
thickness and die from the file name only. Suite: 418 passed.

`data_4_cloude/` itself left too, the same day: script `05` now compares the
calibrations on `tests/data/officina/`, `tests/generate_section.py` writes to
`output/sections/`, and nothing in snapbend reads the folder any more. The real
shop data moved, untracked, next to the private officina tool that reads it.

### D60 — every shop has its own officina folder; officina 1's data leaves the repo (4 Oct 2026)

Federico: "possiamo fare in modo che uno si fa la sua bella cartella officina
con i suoi dati e snapbend punta lì?" A calibration with real measured
deductions, a stock of sheet thicknesses, the DXFs of a shop's test parts are
that shop's data, not snapbend's.

**The officina folder.** `snapbend/rules/officina.py`: a folder outside the
repo, chosen with `snapbend.set_officina(path)` in a script (wins, lasts for
that program) or with the `SNAPBEND_OFFICINA` environment variable.
`Calibration.load(name)` without `folder` reads
`<officina>/calibrations/<name>.json`, then the generic examples in the repo's
`calibrations/` (`default`, `esempio_din_3cave`, `inside_sum`), then the bare
ones (`din6935`); `SheetThicknessTable.load()` reads
`<officina>/sheet_thicknesses.json` first. A variable pointing to a missing
folder raises instead of being ignored; a calibration found nowhere raises
listing where it looked.

**Officina 1 leaves.** `tests/data/officina/` (20 DXFs and the measured
calibration, tracked since D59) and `tests/test_golden_officina.py` moved to
the private officina tool: they check officina 1, not snapbend's mechanism.
The tests of the "misurato" mechanism use `tests/data/misurata_esempio.json`,
two invented rows. Script `05` compares calibrations on the officina folder's
L/U/Z/O parts; it skips the new-schema names (`L12.dxf`), whose thickness and
die live only in the `.bnc` — it was crashing on them already before today.
`_pre_reorg_backup_5set/` (old notes, tracked by mistake) is untracked, kept
on disk. Officina 1's folder on Federico's machine is the private tool's
`data/`. Suite: 423 passed. The DXFs pushed under D59 stay in history: they
are the shop's own parts, no client's.

### D61 — snapbend works with zero setup; the officina folder is advanced and optional (4 Oct 2026)

Federico, non-negotiable: "se uno vuole solo provare SnapBend, deve poter
piegare la sua lamierina, vedere che funziona e pensare 'ok, interessante'.
Non passare mezz'ora a configurare Windows." `import snapbend` and a
`BentProfile(...).develop()` must work right after `pip install`: no folder,
no environment variable, no `set_officina`. The officina folder (D60) stays as
an advanced, optional path for whoever wants it — never an entry fee.

It was broken, and not since D60: the generic calibrations (`default`,
`esempio_din_3cave`, `inside_sum`) and `sheet_thicknesses.json` sat at the
repo root, outside the package, so a regular (non-editable) install shipped
none of them and even `BentProfile(...)` with no arguments raised "calibrazione
'default' non trovata". Proven in a clean venv. They now live in
`snapbend/data/` and ship as package-data; `tests/test_officina.py`
(`TestZeroConfig`) checks they sit inside the package and that a bend develops
with no officina.

Not built further, on purpose: no more officina machinery. Federico does not
want to build something he himself does not understand. If one day a shop asks
to install its own deduction values, that is discussed then — and it belongs to
the full product, *pippo* (drawing → flat pattern, `docs/ARCHITECTURE.md`),
not to snapbend's entry path.

### D62 — Reopening D36 and D60: radius = thickness by default; only `default` and `inside_sum` ship; no environment variable (4 Oct 2026)

Federico, the same day as D61. Three changes:

- **Radius = thickness** when neither an explicit radius nor a known die
  exists (reopens D36's fixed 1 mm). His reason: an air bend's inner radius
  follows the thickness, more or less; a fixed 1 mm is the same number for a
  0.5 mm and a 15 mm sheet, which is physically less true than a radius that
  scales with the sheet. `DEFAULT_UNKNOWN_RADIUS_MM` became
  `default_radius(thickness)`; `source` says "raggio 3 = spessore". One data
  point, not a verdict: on the L3 test part (3 mm, real TruBend flat 225.78 mm)
  r=1 gave 225.54, r=thickness gives 225.24 — the real die there was V16
  (r ≈ 2.7), so the gap is the DIN K estimate, not the radius. D11's 1 mm
  symbolic radius of the test sections (`Section.default`) is a different
  thing and is untouched.
- **Only `default` and `inside_sum` ship.** `esempio_din_3cave` was a
  simulated shop with three dies — a shop's data, not a generic one. Removed;
  the test that needed a die table builds its own inline. A shop with its own
  dies writes its own calibration.
- **No environment variable.** `SNAPBEND_OFFICINA` is gone from the code and
  from Federico's Windows user. The officina folder survives only as
  `set_officina(path)` in a script; script `05` takes the folder as its
  argument.

Shop configuration is a later stage, deliberately: the generic rule already
gives a reasonable flat, and how a shop's values should enter (per die, per
machine, measured) is not known yet. Building that now would freeze a shape
nobody understands. When a real shop asks, it is designed then — in pippo.

### D63 — bend lines can be drawn as dashes; a dashed bend is still one bend (17 Oct 2026)
Some shops mark the bend on the sheet instead of drawing it whole: a dash at
each end, a few in the middle, equal gaps. The construction is geometry and
went to forge (`forge.geometry.dash_line`, forge MAP.md D115); what stays here
is its meaning — which lines, with what measures.

`trim_bending_lines(result, pattern)` writes `BendingLine.dashes`; it does not
replace one `BendingLine` with N. `geometry` keeps the whole axis, `contours`
draws one LINE per dash. Replacing the bend with its dashes would lose the
axis for every step after it (where the bend starts and stops), and a dashed
bend is the same bend, as in D53 for a bend interrupted by a void.
Trimming always starts from the axis, so doing it again replaces the dashes.

`pattern` is a `DashPattern(head, tail, middle, n_middle)` for every bend, or a
rule `BendingLine → DashPattern | None`: how many dashes and how long depends on
the caller (coverage, maximum dash length, a shop's habit), so snapbend takes
the rule instead of choosing one. `None`, or dashes that cover the whole bend,
leave it whole.

It works on any `ForgeResult` read by `detect_flat`, so on the computed side
too (`FlatGeometry.to_forge_result()` goes through `heal_and_detect`): no
separate adapter. No `FlatPattern` object around `ForgeResult` for now: the
steps on a flat part are functions that mutate and return the result, like
`detect_flat`. An object becomes worth it when a part has to carry what
`ForgeResult` does not (thickness, material, bend direction and angle).

Version **0.3.1** (additive; needs forge 0.15.1 for `dash_line`).

### D64 — forge is now `topo` (`g-topo`); `to_forge_result` → `to_topo_result` ✅
forge renamed itself (topo MAP.md D108, D117, applied in D119): `import topo`,
distribution `g-topo`, model types without the brand (`topo.Result`,
`topo.Cluster`, `topo.Contour`, `topo.Document`), the steps of `heal()` in
`topo.steps`. snapbend follows in one pass, no alias: imports, the
`[tool.gen_index.layers]` rule (`core`/`model`/`rules` never import `topo`),
docs, tests. The method that hands a computed flat to the engine follows the
name: `to_forge_result()` → `to_topo_result()`, on `FlatGeometry` and the
shapes. `FORGE_AVAILABLE` → `TOPO_AVAILABLE`; `ALL_FORGE_LAYERS` comes from
topo as `ALL_LAYERS`. Decisions above keep saying "forge": history as written.

Version **0.4.0** (breaking: the method name; needs topo 0.17.0).

### D65 — topo's public names, written in full; reopening D57 ✅
Reopening D57 (geometry imported from the engine's submodules). topo now has
public namespaces (topo MAP.md D120): `topo.primitives` (the segments),
`topo.model` (curves, roles, `Edge`, detected features), `topo.geometry`,
`topo.steps`, and the top level. snapbend imports only `import topo` and
writes every name in full — `topo.primitives.LineSeg`,
`topo.model.ClosedCurve`, `topo.model.ContourRole`, `topo.geometry.splits_polygon`
(topo D119: a name read bare in the middle of a module doesn't say whose it
is). `Hole`, `BendingLine`, `Engraving` subclass `topo.model.ClosedCurve` /
`topo.model.OpenCurve`.

Still imported from inside topo, waiting for a public name (topo TODO, the
second half of the public surface): the track helpers of
`topo.core.geometry.measure` and `group_collinear_lines` in `flat/detect.py`,
and the DXF layer table (`topo.adapters.dxf.layers`) in the tests. When they
have one, `[tool.gen_index.layers]` gets `"*" = ["topo.core", "topo.adapters"]`
and `tests/test_index.py` forbids the way back.


### D66 — the second half of topo's public surface; a hole's diameter is the circle's, not its bounding box's ✅
topo now exports what `flat/detect.py` and the tests still took from inside
(topo MAP.md D122): `topo.geometry.track_points` / `track_length` /
`track_shape_type` / `chord_angle_deg` / `group_collinear_lines`.
`[tool.gen_index.layers]` has `"*" = ["topo.core", "topo.adapters"]`:
`tests/test_index.py` forbids the way back in the package. The tests still
take the DXF layer table from `topo.adapters.dxf.layers`: topo keeps it
internal on purpose (topo D122), the rule does not cover `tests/`.

One name was not moved but replaced: `circular_geometry` (inside topo) read a
circle's diameter and centre off the bounding box of the *discretized*
polygon, so a Ø22 hole came out 21.9802 and its centre a few hundredths off.
"Is this contour a circle, and how big" is already a public fact,
`topo.geometry.contour_shape` (kind `"circle"`, exact radius and centre from
the primitives), so detection uses that (`_circle` in `flat/detect.py`, D91:
no private copy of a geometric fact).

Proved before touching a golden: process goldens generated with the old and
the new code differ in 25 values only, all hole diameters and centres, each
moving to the value written in the DXF (21.9802 → 22.0, 17.9901 → 18.0,
27.4902 → 27.5, 29.6011 → 29.6208, read back from the CIRCLE entities). No
hole gained or lost on any fixture. Only those 25 values were written into the
goldens; the rest of each file is untouched.

Behaviour change for a caller: hole diameters and centres are now exact. A
contour that is a single near-round ellipse is no longer a hole (it is not a
circle). Version **0.5.0**, needs topo 0.19.0.

### D67 — snapbend's output colours and layers are two maps, not a registration ✅
topo drops its global registry `register_role_style` (topo MAP.md D128,
reopening topo D47): registering at import changed the colours of anyone's
`to_dxf` in the same process, and snapdraw's violet hole silently overrode
snapbend's magenta. `flat/roles.py` now publishes `ROLE_STYLES` (role →
`topo.RoleStyle`, the same RGB as before) and `LAYERS` (role → DXF layer:
`Hole`, `Countersink`, `ThreadHole`, `Bending`, `Engrave`, `Marking`),
exported by `snapbend.flat`. snapbend's own exports (`io/dxf.py`) pass them;
whoever calls `topo.to_dxf`/`split`/`to_svg` directly passes them too, or
composes them (`{**ROLE_STYLES, "hole": ...}`). Without them a hole goes on
the `hole` layer, gray — topo's DXF adapter default.

Tests pass the maps wherever they read an output layer; the layer names in
the process goldens are unchanged (`role_to_dxf_layer(role, layers=LAYERS)`
gives the same names). One golden does change, for another reason: `F6` goes
from 1 to 2 clusters, the strip being a part of its own after topo D111 (an
edge case accepted there, never brought over here). Suite all green.

### D68 — follow topo D129: the DXF adapter is `topo_dxf` ✅
topo no longer reads or writes DXF; its sibling package `topo_dxf` does
(`g-topo[dxf]`). `io/dxf.py` writes through `topo_dxf.to_dxf`; tests and
scripts read through `topo_dxf.load_dxf`/`document_from_msp` and take layer
names from `topo_dxf.layers`. `topo.split` now returns one `Result` per part;
the one test that wrote parts writes each with `topo_dxf.to_dxf`. The rule:
`core`, `model`, `rules` forbid `topo_dxf` as they forbid `topo`; `"*"` keeps
`topo.core` (`topo.adapters` no longer exists). `tests/gen_index.py` is topo's
new copy (several packages, a rule per package). Suite all green.

### D69 — sheet sections in a drawing of views: `snapbend.drawing.find_sections` over `topo.island()` ✅ (23 Oct 2026)
On a drawing of views, a bent part shows up as its section: a closed outline
with two thickness caps (L, U, Z, omega, sella). `topo.island()` hands these
out in three places — an island's `outer` (a section drawn on its own), a
cluster's `inners`, a `ClosedCurve` in `loose` (a section drawn inside
another view or inside the frame, D162) — and says only their geometric
shape. Whether a contour is sheet metal is snapbend's meaning, and
`read_section()` (the triple signal) already answers it; `find_sections(result)`
is the bridge: it converts each contour's native segments to
`read_section`'s entity schema and reads it. Shape kind is not a filter: a
sharp-cornered section is a `polygon`, a rounded one `other`.

One contour at a time, no pairs. A first version also read an outer with its
direct child as one section (a round tube's top view, outer circle + loose
circle). Federico, 23 Oct: tubes are not snapbend's — being able to roll a
big tube is one thing, but reading two nested contours as one section only
pulls in noise (a hole's chamfer, thread or counterbore is two concentric
circles too) and needs nesting among loose curves that topo does not give.
`read_section()` itself still reads two concentric circles (D42, closed);
`drawing/` just never hands it two contours.

No catalogue of shapes: the criterion is sheet metal (faces at a constant
thickness, concentric arc pairs, two caps), so any profile that meets it is
found — six mixed bends, 120/240 or 150 degree bends, different radii per
bend, all checked in `tests/test_drawing_sections.py`. A sheet with no bend
(a flat plate in section, 200x3) is found too: `is_sheet_metal`, not
`is_bent`, one centerline segment = its length (Federico, 23 Oct: wanted).

That exposed a second general bug in `read_section()`: with no arcs the
thickness was the plain mode of the face distances, and in a 200x3 plate
3 and 200 tie (two long sides, two caps) — the entity order decided; in a
sharp-cornered L 100 beat 3. Each distance now weighs as much as the length
over which the two faces actually face each other. A sharp-cornered section
(no bend radius drawn) then reads its thickness right but stops at the
centerline with a note ("sharp corner: no bend radius drawn") instead of an
`IndexError`: the radius is not on the drawing and is not invented here.

It lives in a new package `drawing/`, not in `flat/`: `detect_flat()`
assumes a flat part seen from its face and must never run on `island()`
output (non-negotiable 3). topo now enters snapbend in `io/dxf.py`,
`flat/` and `drawing/`; `core`, `model`, `rules` still never import it.

Building it exposed a general bug in `read_section()`: it only worked in the
entity order `Section` writes. A face chain grew only from its first and
last edge (so a shuffled face split into 3-4 pieces), and the two faces were
walked from the cap's ends without checking which face touches which end
(so the fallback could pair them back to front: an L read 81.3 instead of
114). Both fixed in `rules/read_section.py`; `test_entity_order_does_not_matter`
fails on the old code and passes now.

### D70 — follow topo D165-D168: no shapely type in snapbend's flat model ✅ (25 Oct 2026)

topo 0.23.0 takes and returns no shapely type (topo D166, D168): `.polygon`
is gone from every contour. snapbend applied D168's table row by row and went
one step further on its own types, for the same reason topo did: shapely is a
dependency of topo, not a promise, and a contour's facts are on its segments.

- `Hole` is built from `segments` only; `RenderContour` has no `polygon` —
  topo draws a ring closed when its segments close it (`feature_closed`).
- `BendingLine.geometry` (a `LineString`) → `start`, `end`: the whole axis.
  A stroke with `start`/`end` is what `group_collinear_lines` and
  `bridged_runs` take, so `describe_features` passes the bends as they are.
- `Engraving.geometry` and `.polygon` removed; `closed` is a plain field.
  A closed engraving's length is its exact perimeter (`segment_length`).
- `ClassifiedEntity.polygon` and `.line` → `curve`, the topo curve it was
  read from. A closed one is placed by its exact centroid and
  `outer.contains`; an open one must be wholly covered by the outer grown by
  1e-3 (D54) — a buffer, so it goes through `topo.to_shapely`, as does the
  countersink's ring-in-ring test. These are the only shapely calls left in
  `snapbend/`, all on objects `to_shapely` returns.
- `splits_polygon(outer.polygon, …)` → `splits_contour(outer, …)`;
  `bridged_runs` takes the void contours themselves.

Goldens (`tests/data/flat/**/process`), never regenerated; three changes,
each proved before writing (scripts kept out of the repo):
1. **Areas** (`area_mm2`, inner `area`): exact now (topo D165). Every change
   within `tol × perimeter` — worst 2 % of the bound; e.g. `arc_arc_gap`
   7853.9816 = π·50², `example_4_polylines` 9921.4602 = 10000 − π·5². This
   closes the "16 red goldens" TODO of 22 Oct: they were this.
2. **Order** of parts: topo's cluster order is deterministic (D166 step 2).
   Each new part matched one golden (same inner count, area in bound,
   nearest outer); `example_4_polylines` 1↔2 and `sviluppo_multiparte`
   10–15 (congruent copies) were reordered, not rewritten.
3. **WKT** (`outer_wkt`, `holes_wkt`, `inners_wkt`): topo's discretization
   changed (more vertices on arcs). Same shape: worst Hausdorff 0.068 × tol.
Every other field kept as it was.

Public fields of `BendingLine`, `Engraving`, `ClassifiedEntity` removed → **0.7.0**.

### D71 — a consumer uses snapbend as it uses topo: read-only, and what is missing arrives as a request ✅ (26 Oct 2026)

Federico, 26 October: "hai presente topo che accoglie le richieste di un
consumer? voglio che puoi farlo anche tu". pippo had already written 4
requests under `## Richieste a snapbend` in its `TODO.md`, with no way for
snapbend to collect them. Same rule as topo D140 and snapdraw D42:

1. From a session opened in a consumer, snapbend is **read-only**. The global
   hook `~/.claude/hooks/library_guard.py` (outside the repo) now lists it
   next to topo and snapdraw: it refuses Edit/Write/shell writes into this
   repo from any other project, and at session start puts `docs/API.md`,
   `docs/INDEX.md` and the titles of these decisions in the consumer's
   context.
2. The consumer adapts to the public surface: `snapbend.__all__`,
   `snapbend.flat`, `snapbend.drawing` — what `docs/API.md` has a card for.
   What is missing is a line in **its** `TODO.md`, section
   `## Richieste a snapbend` (what, why, who uses it, test case); meanwhile
   it writes it at home.
3. A session opened here triages them (`TODO.md`, "Richieste dai consumer"):
   a sheet-metal process meaning (development, bend, deduction, section,
   hole to drill) enters with a test and a D##; a geometric fact goes to
   topo (`## Richieste a topo`); a reading of the drawing sheet goes to
   snapdraw; a production choice of the caller stays with the caller.
   Asking is not enough to enter, and a "no" is written with its why.

**Why.** snapbend is a library itself: if a consumer could write into it,
every need of that consumer would become a snapbend name shaped like it —
the risk D140 stopped in topo. It also keeps D69's boundary: snapbend never
imports snapdraw, so a request that hands snapbend "what snapdraw read" has
to arrive in snapbend's own terms (positions, diameters, flanges), with the
consumer doing the translation.

### D72 — pippo request 1, triaged: a flange point onto the development enters; reading views, moving geometry, composing the outline do not ✅ (26 Oct 2026)

pippo asked (its `TODO.md`, `## Richieste a snapbend`, 1) for "features onto
the development": given a bent section, the face-on views of its flanges
and the features snapdraw read there, place each feature on its flange and
carry it onto the flat. Its prototype (`pippo/lab/flat_L.py`) does four
jobs; D71 sorts them:

- **Enters.** Where a point of a flange, dimensioned on the bent part,
  lands on the development. That is a sheet-metal fact: on a flange's
  straight part the part is rigid, so the distance passes unchanged; what
  changes across a bend is the deduction. A distance taken from the outer
  face of the neighbouring flange (its outer virtual sharp, the external
  dimension) pays it; one from the flange's own free edge does not.
  snapbend computed this but only said it through `flat.entities` dicts,
  which pippo had to index by hand (`entities[1]["start"][0]`).
  - `BendResult.position`: the bend line's `u` along the development
    (`BentProfile` only; `None` for `Cone`/`Cylinder`).
  - `FlatGeometry.flanges: list[FlatFlange]` — `start`/`end` (the flange's
    stretch between bend lines), `external`, `origin` (the `u` of the outer
    virtual sharp on the `start` side: `start − setback − (T/2)·tan(a/2)`,
    the same radius-free offset as D28).
  - `FlatFlange.position(distance, measured_from="start"|"end") -> u`;
    `ValueError` if `u` falls outside `[start, end]`, past the bend line.
  `u` is the development coordinate, the same for both orientations. The
  input is numbers (flange, distance, reference), never a snapdraw type:
  snapbend does not import snapdraw (D71).
- **No — snapdraw's / pippo's.** Which view shows which flange, on which
  side the outer face lies, which feature sits on which flange: reading the
  sheet.
- **No — topo's** (pippo already asked it). Rigid motion/mirror of
  segments, clipping the covered part of a flange, contours cancelling on
  the bend line.
- **No — stays with pippo.** Composing the development's outline from the
  views, and what to do with a hole close to a bend: snapbend refuses only
  a point past the bend line, it does not judge the deformation zone (the
  radius is unknown when the deduction is measured).

Checked against pippo's case with the officina calibration (outside the
repo): 54.778 long, bend at u=22.389, the Ø6 at 44.778 (25 from flange a's
outer face), the Ø9 at 15 — the prototype's numbers. Tests use
`tests/data/misurata_esempio.json` (external deduction 5 at t=3, 90°), so
every expected value is checkable by hand. Public names added → **0.8.0**.

### D73 — pippo request 2, triaged: the development's overlay already comes from snapbend's roles; no new API ✅ (26 Oct 2026)

pippo asked (its `TODO.md`, `## Richieste a snapbend`, 2) that the
development come back as a `Result` whose holes are snapbend `Hole`s in
`cluster.detected` and whose bend is a `BendingLine`, built from snapdraw's
reading without running `detect_flat` again — "it would lose callouts and
hole types". Its prototype got the holes on `InnerContour`.

Tried, outside the repo: a flat loaded with `topo.load_segments(...,
role=...)` using **snapbend's** roles (`snapbend.flat.roles.HOLE`,
`THREADED_HOLE`, `COUNTERSINK`, `BEND`) and passed to
`snapbend.flat.heal_and_detect` comes back with one `Hole` per circle, each
with its type and `source="labeled"`, a labelled `BendingLine`, and with
`topo_dxf.to_dxf(result, role_styles=ROLE_STYLES, layers=LAYERS)` on the
layers `Hole`, `ThreadHole`, `Countersink`, `Bending`. The labelled lane
(`_detect_labeled`) runs before the geometric one and the geometric one
looks only at what is still unlabelled, so a type stated by the caller is
never re-guessed. A circle with a role snapbend does not know (a snapdraw
role string) is not structural: it stays in `loose` with its own role and
layer — that is what the prototype saw.

- **No new API.** The way in is the one D30/D67 already give every caller:
  state the role with snapbend's vocabulary at load, run `heal_and_detect`.
  Translating snapdraw's reading into snapbend's roles is pippo's: snapbend
  does not import snapdraw (D71). pippo's request to topo to `promote` an
  inner contour is not needed for this.
- **No — not snapbend's.** A callout's text is notation on the sheet
  (snapdraw's); `Hole` carries type and diameter, which is what the cut
  needs.
- **Gap found, enters later.** A countersink drawn as two concentric
  circles both labelled `COUNTERSINK` comes back as two `Hole`s, with no
  `outer_diameter`: the labelled lane does not pair concentric rings as
  the geometric lane does. Tracked in `TODO.md`.

Federico's question with it: could the development come out of snapbend by
passing it just the drawing? The layers part, yes, already: whatever goes
through snapbend's roles comes out on snapbend's layers, bend lines
included. The "just the drawing" part, no: a section gives thickness and
legs, but the width, each flange's outline and its holes are in the other
views, and reading those is snapdraw's. The single "drawing → development"
call belongs to whoever knows both — pippo, which is what pippo is.

### D74 — pippo request 3, triaged: `read_section` perceives the bent sheet inside an outline that holds more than the section ✅ (26 Oct 2026)

pippo asked (its `TODO.md`, `## Richieste a snapbend`, 3) that
`read_section` read what is certain and flag the rest. Its case: a section
whose ring has three thickness-long caps instead of two, so the walk stops
("expected 2 end caps, found 3") and the reading says only "bent, t=3".
Federico on what the third cap is: the stub of the sheet that stays unbent
— seen from the section's side it is straight, and it is drawn in the same
outline as the bent L. So the ring is two depths of the same part
projected onto one contour, not a section that is wrong.

- **Enters.** Facts that need no walk of the whole ring. Each concentric
  arc pair whose radii differ by the thickness is one bend: its angle (the
  arcs' sweep) and inner radius are read there, whatever else the ring
  holds. `SectionReading` gets them as a list, one entry per pair, filled
  also when the centerline is not recovered; the note keeps saying why it
  was not (how many caps, how many face chains). pippo stops assuming 90°
  from axis-aligned legs.
- **Not given when the walk fails: flange lengths.** With three caps,
  which straight run is a flange and which is the stub is not in the ring:
  it needs the other views. Returning lengths there would be a guess.
- **No — not snapbend's.** Telling which part of the outline is the stub
  (and so cleaning the ring until it walks) is labelling the drawing:
  snapdraw's, as pippo itself wrote (its request 1 to snapdraw). A sharp
  corner with no radius drawn has no arc pair: no bend is read there, and
  the note says so.

**Reopening D74 (same day, before it was implemented)** — Federico: "you
should perceive the bent sheet in there, because sometimes it stays
behind". The outline, looked at edge by edge, showed it can: the inner
face runs whole from one true cap to the other (flange, inner arc r3 of
90°, flange); the outer arc shows only 30° before it enters the stub; the
third cap is the stub's side. So the "no flange lengths" bullet above is
withdrawn, and what is built is:

- `SectionReading.bends: list[SectionBend]` — as decided above: angle (the
  longer sweep of the pair: an arc can be covered, never lengthened), inner
  radius, centre. Filled whenever the thickness is known.
- **One-face reading.** When the two faces cannot be walked together,
  `read_section` looks for exactly one face that runs whole between two
  caps: line-arc-line alternating, every arc tangent to its lines and with
  its concentric partner at distance t somewhere in the outline (partly
  covered is fine). A face line is as long as the centerline's (tangent
  points lie on the same radius); the centerline arc is halfway between the
  arc and its partner; the rest is the same composition as the two-face
  walk (`_compose`, shared). Zero or two such faces: centerline empty and a
  note — never a choice. A note says the profile was read from one face.
- Still not snapbend's: which part of the outline is the stub. Hidden
  (dashed) edges of a box section are not read: `read_section` gets the
  outline only (TODO).

On the drawing that raised it: 23.5 + 33.5 on the centerline (25 × 35
outside), one bend of 90°, inner radius 3 — what pippo's flat assumed. The
test is a synthetic outline of the same shape (`_l_with_stub`), never the
client drawing. `SectionBend` added → **0.9.0**.


### D75 — pippo request 4, triaged: a second part fused into the section's outline; separating parts is not snapbend's, reading the L that is left is ✅ (26 Oct 2026)

pippo's request 4: two bent parts whose section is read as "not bent".
Looked at edge by edge (the two drawings are mirror images): the end view
holds an L, t=4, 110 × 78 outside (outer face 102, outer arc r8, 70; a
4-long cap at each end) — consistent with the CAM development of 180.1 —
**and a second part sitting in the corner, fused into the same outline**.
It covers the L's inner face and the whole inner arc r4, which do not
appear at all. Federico: "this may not be snapbend's: snapdraw's, or an
assembly reader's". Split:

- **Not snapbend's.** Telling that one outline holds two parts, and which
  one is the sheet, is reading an assembly drawing — snapdraw or a future
  assembly reader. pippo forwards it there.
- **snapbend's, to implement — same pattern as D74** (an outline holding
  more than the section, here another part instead of a stub):
  1. *Thickness.* Face distances are weighted by how long the faces face
     each other; here the block's top against the L's outer face (67.5,
     overlapping 62) outweighs the two flanges (4, 40 + 10.5). A sheet's
     thickness is one of the sheet table's: among candidates, the heaviest
     **in the table** wins, the others go to a note.
  2. *One-face reading with the partner arc wholly hidden.* The outer face
     runs whole between two caps, but its arc has no partner. Which side
     the sheet is on is known from the caps (each cap goes from the face
     to the other face), so the centerline radius is `r ∓ t/2` without
     seeing the partner. Expected here: centerline 108 + 76, angle 90,
     outer radius 8.

Built the same day, with one correction found on the way. "The heaviest
candidate in the table wins" alone was too weak: on the request-3 drawing it
turned a 420 × 35 face view into a flat sheet t=3 (a 3-mm step 60 long). A
sheet has its two end caps: a lighter table thickness beats a heavier
non-table one **only if two lines of exactly that length exist**. With
that, the face view stays out, and the two request-4 drawings read t=4,
bent, centerline 108 + 76 (110 × 78 outside). One contour on the request-3
drawing is now read as flat t=3 where before it was not a sheet (two caps,
a 0.223 sliver heavier): pippo keeps only bent sections, so nothing changes
for it. Test: synthetic L + block (`TestSectionWithAPartInTheCorner`).
→ **0.10.0**.

Naming, for the record: Federico prefers **snapweld** for the future
assembly reader.


### D76 — follow topo 0.21 (the 1.0 API): `heal()` → `Network`, `Overlay`, `Result.promote` ✅ (13 Nov 2026, in part)
snapbend's calls move to topo's public surface (topo D148-D248, D175/D176 the
promise): `topo.heal(...)` returns a `Network`, read with `.faces()` (flat
cutting files; `heal_and_detect` does it) or `.outlines()` (drawings of views,
replaces `topo.island()`); `cluster.detected`/`DetectedFeatures` →
`cluster.overlay`/`topo.Overlay`; `topo.promote(result, …)` →
`result.promote(curve, cluster, name, item=…)`; `track_shape_type(pts)` →
`len(pts) == 2`; options keyword-only (`heal_and_detect(doc, *, tolerance=…)`,
now with `max_gap`, `dash_line(…, middle=…, n_middle=…)`, `circle(r, center=…)`);
`flatten_z_flag` → `flatten_z`; `to_svg`/`to_view_model` → `topo.experimental`;
`split_to_files` → `heal` → `split` → `to_dxf(part).saveas()`; warnings are
`topo.Diagnostic`.
`Cluster.custom` and `topo.inject` are gone: counts are derived from the
overlay (`describe_features`), the marking entities live in
`overlay["marking_entities"]`, a bend is already a `BendingLine` in
`bending_lines`. `tests/flat/test_injector.py` tested only the removed hook and
is deleted (clean break, no alias).
`F6` goes back from 2 to 1 cluster (reopening the golden of D67): the file is
built faulty on purpose; at tolerance 0.5 its two parts are joined by two
drawn lines, so one outer is the right reading (Federico, by eye, 13 Nov);
the two lines are two bends, only one lies on a usable line and is read, the
other stays in `loose`. Only `F6.json` regenerated, no other golden moved.
The tray (four bends closing a ring, test `vaschetta`): topo's `faces()` turns
a ring of non-contour edges into an inner (D162/D189 + `build_hierarchy` keeps
every closed curve); asked to topo, and meanwhile `detect_flat` releases any
unlabeled depth-1 inner that touches the outer (`topo.geometry.gap(...)
.distance <= 1e-6`, topo D251): a void cannot share border with the outside.
Its sides go back to `loose` as one `OpenCurve` each, so every lane reads them
through the one path; descendants rise one level. It runs in every call, not
only with the bending lane. The "no inner closer than N mm" limit is another
thing (a process threshold) and is not done.

### D77 — `detect_flat(min_inner_distance=None)`: the limit is the caller's, `gap` measures it ✅ (13 Nov 2026)
A sheet may need no inner closer than N mm to the outer. N is a process choice,
so snapbend has **no default**: `None` runs no check (not `0`: "touches" is
already always handled, D76). With a value, an unlabeled depth-1 inner with
`topo.geometry.gap(inner, outer).distance < N` becomes an `Invalid`
(`reason="inner-too-close"`, `distance`) in `cluster.overlay["invalid"]`, is no
hole candidate, and an `inner-too-close` `Diagnostic` says where. It runs after
the labeled lane and before the geometric ones. A role the caller set is never
overwritten.
`Invalid` is generic on purpose (Federico: "it may serve for other things too"):
role `invalid`, layer `Invalid`, `reason` a kebab-case code like a
`Diagnostic`'s, `void` says whether it still counts as a void of the part.
Why an overlay item and not only a role: topo's DXF writer puts every contour
of `cluster.inners` on the inner layer whatever its role (`topo_dxf/writer.py`,
"anche se ne porta un altro"), so a role alone left the problem invisible in
the output file, which is what a person who never reads warnings looks at.
Same pattern as `Hole`: out of `cluster.inners`, into the overlay.

### D78 — `detect_flat(doc, ...)` is the one entry; `heal_and_detect` is gone ✅ (13 Nov 2026, Federico)
`heal_and_detect` existed only because `heal()` needs snapbend's `is_structural`
and `detect_flat` received an already-healed `Result`: whoever called
`topo.heal(doc).faces()` by hand and forgot the predicate got labeled holes
set aside into `loose` with a warning nobody reads, and a wrong output file.
Now `detect_flat(doc, features=None, *, tolerance, max_gap, label, source_file,
...)` runs `topo.heal(doc, is_structural=...).faces()` itself and then the
lanes; an invalid document returns the `Result` with `is_valid=False` and no
lane runs (what the wrapper did). The lanes on an already-read `Result` are
`flat.detect._detect_in_result`, internal: only the two idempotency tests call
it (running the lanes twice must not duplicate). Clean break, no alias; ~60
call sites moved (tests, `io/dxf.py`). No golden moved.
→ **0.11.0** (D76-D78: topo 1.0 API, `detect_flat(doc)`, `Invalid`).

### D79 — `flat.part_fields()`: the sheet-metal data topo used to give, now snapbend's (Federico, 13 Nov 2026)
Before 8 November topo wrote material, thickness, quantity and the geometry
facts for a CAM/ERP (`build_metadata` + `metadata_schema.py`); topo D230 took
them out because they spoke the domain's language. They are snapbend's now:
`part_fields(material=, thickness_mm=, quantity=1, extra=)` returns the
`extra` callback of `topo.to_json`/`save_json`, so the file is still written by
topo (geometry only) and snapbend adds per cluster: the caller's material,
thickness and quantity (a value or `cluster -> value`; if the caller gives none, material and
thickness are written as "N/D", never invented; an explicit `None` is not written), `plain_holes_count`, `countersink_count`,
`threaded_holes_count`, `holes_count`, `bend_count`, `engrave_length_mm`,
`marking_length_mm`, `total_perimeter_mm`. Area, bbox, perimeters, `inner_count`
and `label` are topo's and are not repeated (a name topo writes raises
`ValueError`). `bend_count` is bends, not strokes (`describe_features`); the
rule "collinear strokes with material between stay separate" is D80.

### D80 — collinear bend strokes with material between them are separate bends (Federico, 13 Nov 2026)
`describe_features` grouped every pair of strokes on the same line into one
bend. That is right when nothing is between them (they touch) or a void is
(a hole interrupts the bend, D53), wrong when there is sheet between them: two
bend strokes with material in the middle are two bends, two strikes of the
press. `_count_bends` sorts each collinear group along its line and, for each
gap wider than the grouping tolerance, looks at its midpoint: in a void (a
hole, an `Invalid`, an inner of odd depth) the strokes stay one bend, on
material they split. The grouping itself is still topo's
(`group_collinear_lines`); only the question "what is in the gap" is snapbend's,
because it is process meaning. The count changes for a file drawn that way
(three strokes, three bends); `senza_linea_piega` and every other golden keep
theirs. A bend drawn dashed in the input (a dash at each end) now counts one
per dash; a dashed bend that snapbend writes itself (D63) is still one
`BendingLine` and one bend.

### D81 — `Cone`/`Cylinder`: the diameter's name says its surface; outer or inner, never ambiguous (Federico, 13 Nov 2026)

`diameter` did not say what it measured: D19 made it the outer one, but one
had to remember it at every call. Now the name carries it: `Cylinder(outer_diameter=…)`
or `Cylinder(inner_diameter=…)`; `Cone(top_/bottom_ + outer_/inner_diameter)`.
Exactly one per side, else `ValueError` (the same "never both" shape as
`sector_angle`/`split`, D46); a cone may mix (top outer, bottom inner). The
inner one becomes outer with `+ 2·thickness` and the calculation does not
change: D19 stands (development on the mean fiber), only the way in is
named. A mean-fiber diameter is not accepted: no drawing is dimensioned that
way. Clean break, no alias: the parameters are keyword-only (the optional pair
cannot come before `height`), and `meta` carries `outer_diameter` /
`top_outer_diameter` / `bottom_outer_diameter` in place of the old keys.
`height` of the cone stays as given, used on the mean fiber as it is.

### D82 — `FlatGeometry.to_json`: the JSON comes from the same in-memory Result as `to_dxf` (Federico, 13 Nov 2026)

`Cone`, `Cylinder`, `BentProfile` and the section already ended in
`to_topo_result()` (what `to_dxf` writes from); the JSON was one line of topo
away but asked the thickness again, which the generator already holds. Now
`flat.to_json(path, material=None, quantity=1)` is the sibling of `to_dxf`:
same `Result` (no file read back), `thickness_mm` from `flat.meta["thickness"]`
(N/D when 0), through `part_fields` (D79). `material` is the grade
("S275JR"), never the generator's calibration key `material="acciaio"` —
those are two different things. No new JSON format: it is topo's, as
`detect_flat` gives it. Lives in `io/dxf.py` (the one door to topo, D69).

### D83 — `to_json`: the quantity multiplies by the pieces the generator makes (Federico, 13 Nov 2026)

A cone with `split=2` is two equal pieces to cut, and the generator knows it:
asking the caller to write `quantity=2` was manual work that can be forgotten.
`flat.to_json(quantity=n)` now writes `n * meta["split"]` (`n` = whole parts,
default 1; `split` absent → 1, so profiles and saddles do not change). The
other half of the datum — how many whole parts the customer orders — stays the
caller's. The material grade as a field of the generator is not done: it needs
a name apart from `material` (the calibration key, D45).

### D84 — `Cone`/`Cylinder`: `overlap`, the opposite of `margin`, a parameter of its own (Federico, 13 Nov 2026)

A very thin sheet is wrapped with the edges overlapping, not with a weld gap:
the sheet must be LONGER than the nominal turn. Two ways: `margin` with a
negative value, or a parameter apart. A parameter apart: the sign would
change the meaning without saying so, and the library's names have to explain
themselves (D81). `margin` and `overlap` are the same number in opposite
directions, never together (`ValueError`, same shape as `sector_angle`/`split`,
D46); negative values of either raise. Inside, one signed `gap = margin −
overlap` (`resolve_seam_gap`), so the code of D-margin is not doubled. The
cone converts it to an angle on the outer radius, as `margin` did. The
cylinder shifts the sheet so the bbox still starts at 0. `reference_entities`
keep the nominal outline. It is the longitudinal seam only, not the butt
weld between two sections (height).

### D85 — `Cone`/`Cylinder`: `top_trim` and `bottom_trim`, the height shortened at the ends (Federico, 13 Nov 2026)

A flange rests on a support and its value is taken off the height: the sheet
must be lower at one or both ends. `margin`/`overlap` (D84) work on the other
axis (the longitudinal seam); this one works along the height, so it is not
redundant with them. Names: `top_trim`, `bottom_trim` — `margin` in this
library means "welding gap" and `setback` is bend vocabulary; the word `trim`
also names the dashing of bend lines in `flat/trim.py` (a different module,
a function, not a parameter of the generators: accepted, noted). Only
shortening: negative values raise, as does `top_trim + bottom_trim ≥ height`.
Cylinder: Y is the axial length, "top" is the larger Y; the bend lines of the
faceted one shorten with the sheet. Cone: the value is on the AXIAL height (it
is how `height` is defined and how a designer thinks), converted to the
generatrix by `slant / height`; the end with the larger mean diameter moves
`r_outer`, the smaller one `r_inner`; the sector angle does not change.
`reference_entities` keep the nominal outline. No allowance beyond the
nominal height: if it is ever needed, it is a new decision.

### D86 — `margin` → `seam_margin`, `overlap` → `seam_overlap`: the name says which edge (Federico, 13 Nov 2026)

With `top_trim`/`bottom_trim` (D85) a bare `margin` no longer says which edge it
works on — the same defect `diameter` had (D81). The longitudinal seam is
`seam_margin` (welding gap) and `seam_overlap` (D84); the ends of the height
stay `top_trim`/`bottom_trim`. Clean break, no alias, nobody uses the library
yet so it stays 0.12.x. The `meta` keys follow (`seam_margin`, `seam_overlap`).
`resolve_seam_gap` takes the new names. NOT renamed: the `margin` of
`export_part`/`write_part_dxf` (the layout gap between stacked views, 20 mm) —
another thing, another module. The older entries (D45-D85) keep the old name
in their text: they are history.

→ **0.12.0** (D79: `part_fields`, the sheet-metal data for the ERP/CAM JSON).
→ **0.12.1** (D79: `UserWarning` when material or thickness are written as "N/D").
→ **0.12.2** (D80: collinear strokes with material between count as separate bends).
→ **0.12.3** (D81: `outer_diameter` / `inner_diameter` in `Cone` and `Cylinder`).
→ **0.12.4** (D82: `FlatGeometry.to_json`).
→ **0.12.5** (D83: `to_json` quantity × split).
→ **0.12.6** (D84: `overlap` in `Cone` and `Cylinder`).
→ **0.12.7** (D85: `top_trim` / `bottom_trim` in `Cone` and `Cylinder`).
→ **0.12.8** (D86: `seam_margin` / `seam_overlap`).

### D87 — snapbend senza `tolerance`, sulla superficie di topo 0.41 (Federico, 27 Nov 2026)

topo D269 ha tolto `tolerance` da `heal()` e dai loader: le soglie sono fisse
in `topo.precision`. Rottura netta, nessun alias: `tolerance` esce da
`detect_flat`, `FlatGeometry.to_topo_result/to_dxf/to_json`, `export_part`,
`Section.to_dxf` e dalle funzioni di `io/dxf.py`. Stesso giro per D286
(`ArcSeg` è `CircleSeg` non pieno: `sections.py`, `detect.py`, `holes.py`), D332
(`cluster_count` → `len(result.clusters)`), D333 (`to_dxf(result)` senza
documento), `topo.split(...).parts`, D335 (`track_length` e `chord_angle_deg`
escono da `topo.geometry`: due righe private in `flat/detect.py`) e
`bridged_runs` senza `angle_tolerance` (`_BEND_ANGLE_TOL` cade). Golden non
toccati: suite verde. I tratti d'incisione scritti due volte si fondono in `detect_flat` (`merge_near_copies`). Versione **0.13.0**.


### D88 — an island inside a hole is a part of its own (Federico, 30 Nov 2026)
topo's `faces()` keeps a contour at depth 2 (material inside a hole) in the
cluster of the part around it, role `inner`: depth is a fact, "separate part"
is a reading, the consumer's (topo D118, D140). On a cut sheet the reading is
fixed: once the hole is cut, what is inside it falls — a nested part or
scrap, never a detail of the plate. Measured before the change: the Ø6 hole
of a square inside a window (depth 3) was counted as a hole of the plate.

`detect_flat` now splits every even-depth inner with no decided role into a
cluster of its own (`_split_islands`), right after `_release_touching_rings`
and before every lane, so holes, bends and engravings of the island are the
island's: its descendants become its inners with depth counted from it, the
loose curves lying entirely inside it get its `cluster_ref`. A labeled entity
goes to the innermost cluster that contains it (`_assign_to_part`).

The exception is the countersink, drawn as two concentric circles whose small
one is at depth 2. Same geometry as a disc in a round hole; the size decides:
a circle concentric to its circular parent with Ø < `max_drill_diameter` is a
countersink bottom and stays for the hole lane. Default chosen by Claude on
Federico's go-ahead, from a measure: in all 72 test drawings the even-depth
inners are 10, all countersinks, small circle 5.5–16 mm, ratio 1.85–3.0; no
real island. No new number, no golden moves. Version **0.14.0**. Tabs (micro-joints) come after
detection, as an output step: see `TODO.md`.

### D89 — a labeled bend curve with more than one piece is one bend per straight piece (18 Dec 2026)
Request from a consumer: `detect_flat` crashed with `KeyError: 'start'` on four
labeled bend lines closing a ring around the base of a tray. `heal` joins
edges that meet end to end: the ring comes back as one `ClosedCurve` of role
`bending`, which the labeled lane sent down the closed-entity path, where no
`start`/`end` exist. A labeled bend drawn as a polyline (more than two
points) hit the same missing key on the open path.

A bend is a straight line, so before the labeled lane every `bending` curve
with more than one piece is cut into one `OpenCurve` per segment
(`_bend_strokes`) — the same rule as the sides of a released ring (D76). No
collinear merge here: consecutive strokes on one line that touch already count
as one bend in `describe_features` (D80). A piece that is not straight (an arc
on the bend layer) is no bend: it stays in `loose` with a `bend-not-straight`
warning instead of crashing. Tests in `tests/flat/test_bend_at_corner.py`; no
golden moves. Version **0.14.1**.

### D90 — `clip_bending_lines(result)`: bends follow the outer after material is removed (18 Dec 2026)
Request from a consumer that cuts disc reliefs and channels out of the outer
after `detect_flat`: the bends running over the removed part must stop at the
new edge, with a warning each. It wrote the shortening twice, once per kind of
cut. A bend cannot cross a void that reaches the outside: that is sheet-metal
meaning, so it is snapbend's; the cut of a segment by a closed region is
topo's (`topo.geometry.cut_by`).

The function takes no region: it reads the outer the caller has already put
in `cluster.outer` and keeps, of each `BendingLine`, what lies inside it. One
mechanism for a disc, a channel or any later edit of the outer, and nothing
to pass around. A bend that comes out shorter keeps its fields with new
`start`/`end`/`length`; one that a cut crosses becomes one `BendingLine` per
piece (the strokes drawn, as in D53); one wholly outside is removed. Each
change is a `Diagnostic` (`bend-shortened` with the millimetres lost,
`bend-removed`). The dashes of a changed bend are cleared, since they were
measured on the old axis (D63): `trim_bending_lines` redoes them. A bend
running along the border (neither inside nor outside for `cut_by`) is left as
it is.

Checked against the consumer's own two shortenings on its 119-bend drawing
and on four built fixtures: the same bends, the same millimetres (channel:
9.07, 3.51, 0.17 mm). Not decided here: a bend split by a notch counts as two
bends in `describe_features`, because D80 treats only holes, `Invalid` and
odd-depth inners as voids, not the outside (see `TODO.md`). Version **0.15.0**.

### D91 — collinear bend strokes with the outside between them are one bend (Federico, 18 Dec 2026)
Closes the question left open in D90. A bend that a notch or a relief splits
in two is made in one stroke of the press: what decides is whether there is
sheet between the two strokes (Federico: "only if there is material in
between it cannot be bent at once, and they become two"). D80 already said
"no material between → one bend", but listed as voids only holes, `Invalid`
and odd-depth inners. Now a gap whose midpoint is outside the outer is no
material too (`_in_void`): the notch of D90, the space between two flanges of
a U. Material between still makes two bends (D80). No golden moves. Version
**0.15.1**.

### D92 — `widen_gaps(result, min_gap)`: narrow gaps between cuts are widened, not only found (Federico, 18 Dec 2026)
Request from smoother (its `TODO.md`, "Richieste a snapbend"): the material
between two cuts must hold and a slot must be wide enough to cut, so every
local minimum of `topo.geometry.gaps` under `min_gap` is brought to
`min_gap`. Who moves is sheet-metal meaning, so it is snapbend's; the minima
are topo's (topo D357). `min_gap` is the caller's, no default (as D77).

Federico's choices: the outer never moves; between two inners each moves
half, and so do the two sides of one slot; a boundary that is not a spline
(a round hole, a slot of lines and arcs, a `Hole` of the overlay) is
translated whole and keeps its shape. A boundary made only of clamped
non-rational B-splines is deformed as in smoother's prototype
(`clearance/prim_fix.py`): for each minimum the p+1 control points of its
span move by δ_i = N_i·v / ΣN², the smallest move carrying the point by v;
knots and control-point count stay. The joint control points of a ring
move together, so it stays closed. N_i is read from topo's `point_at`
(linear in the control points), not from a private copy of the basis.
Each round re-measures only the pairs with a moved boundary.

What cannot be widened is reported, not forced: a crossing, the outer with
itself, a rigid boundary with itself, a boundary squeezed from two sides
(`gap-too-narrow`). Each moved boundary gets `gap-widened` with its largest
move. Tips (sides converging to 0 with no minimum) are left out: every
corner has converging sides, so a rule saying which is a tip is needed
first (Federico: with a real case, `TODO.md`).

Checked on built panels (`tests/flat/test_clearance.py`, smoother's panel
shapes): a 0.5 mm neck inside one spline opens to 2.007 mm in 3 rounds, two
slots 0.5 mm apart move about 0.75 mm each, a hole 0.5 mm from the outer is
translated to 2.001 mm. Not yet measured: smoother's `data/` panel at 1 mm.
Timing goes to a topo session: `gaps` takes 9.7 s on a spline with a triple
control point, 0.11 s without (`TODO.md`, "Richieste a topo"). Version
**0.16.0**.

### D93 — `add_tabs(result, width, count, min_size)`: tabs keep an island in its window; the tabbed island is material of the host (Federico, 19 Dec 2026)
Federico's rule, already settled in smoother: the outer of a part never gets
tabs; a contour at depth 2 is tabbed to its window at depth 1, 4 to 3, and so
on; a sibling in the same window is tabbed instead of the window when it is
nearer. Smoother's `bridge_islands` (`smoother/pipeline.py`) is the
prototype, `topo.tools.strips` (topo D142) the mechanism: `Facing`, `link`
(which rejects a strip that crosses a cut or another strip),
`open_boundaries`. Defaults are smoother's: `width=2.0`, `count=4` rays
equally spaced from the centroid, `min_size = 3 * width` on the smaller bbox
side. Policy added here: each tab goes to the nearest facing boundary and
falls back to the next one if topo rejects it; a tab where a sibling's tab
already joins the island is skipped.

Since D88 splits an island into a cluster of its own, the window is found
again by containment (the smallest odd-depth inner of another cluster that
contains the island's outer). A tabbed island does not fall, so it is no
longer a part of its own: its cluster is merged into the host (inners,
overlay, loose curves, texts; `cluster_ref` renumbered), and the window and
the island's outer are replaced by the closed cuts between the tabs — the
same thing a `heal` of the output file would read. Deeper islands go first.
An island under `min_size`, or joined to the part by no chain of tabs,
stays a separate cluster and falls (`island-not-tabbed`).

topo has no public join of open chains into rings (only a private `_chain`):
`_join_rings` here, and a request in `TODO.md`. Checked on built parts
(`tests/flat/test_tabs.py`): window with island, two siblings, island in an
island, a small island, a round one. Version **0.17.0**.

### D94 — `add_tabs(points=...)`: tabs placed by the caller; an island left to fall is an obstacle, never a partner (Federico, 19 Dec 2026)
Federico: defaults for how many tabs and where, and a way for a caller to put
them where it wants. Defaults stay D93's (`count=4` rays from the centroid,
`width=2.0`). `points` is the custom mode, as smoother's manual anchors: one
tab per point, from the boundary nearest to it (an island or a window, within
`width`) to the nearest other boundary of the same window, with the same
fallback when topo rejects the strip. A point near nothing is reported
(`tab-point-unused`); an island with no point falls.

Found while testing: an island under `min_size` could still be the partner of
a sibling's tab, and then it was held instead of falling. Now it stays in the
window's `Facing` as an obstacle (a tab does not cross it) but is never chosen
as a partner. Checked on every topo primitive as an island (stadium, ellipse,
B-spline, parabola, hyperbola, formula, clothoid: 4 closed cuts each). The
default `min_size` is still open (`TODO.md`). Version **0.18.0**.

### D95 — `add_tabs`: `min_size` is 1 mm by default and is the scrap threshold; `small_to_loose` sends a small island to `loose` (Federico, 19 Dec 2026)
The minimum size under which an island gets no tabs and the "piece or scrap"
threshold of D88 are one number. 6 mm (`3 * width`, smoother's default) is too
high; Federico: 1 mm, the smaller bbox side, a fixed default no longer tied to
the tab width. He does not know the right value yet: it stays an argument.
An island narrower than a tab is still tried; topo rejects tabs that do not
fit and the island falls with `island-not-tabbed`.

With `small_to_loose=True` an island under `min_size` is not a part at all:
its cluster leaves `result.clusters` and its outer, inners and closed overlay
items go to `result.loose` as `unknown` closed curves with the host's
`cluster_ref` (`island-to-loose`), where every reading puts what is nobody's.
Default off: without it the island stays a cluster and falls, as in D88.
Version **0.19.0**.

### D96 — `grade` and `quantity` on `Cone`/`Cylinder`/`BentProfile`; reopening D83 on who holds the whole-part quantity (Federico, 19 Dec 2026)
The material grade and the number of whole parts were only arguments of
`to_json`, given by hand at every call. Now the three generators carry them:
`grade` (a name apart from `material`, which stays the calibration key, D45)
and `quantity` (whole parts, at least 1). Reopening D83 on one point only: the
whole-part quantity may now live on the generator too, not only with the
caller; the `× split` rule of D83 is unchanged. `develop()` writes them in
`.meta` only when given (`grade` not None, `quantity` not 1), so DXF headers
of existing parts do not change. `to_json(grade=None, quantity=None)`
reads `meta["grade"]` / `meta["quantity"]` when not given; an explicit
argument wins. The "generated by snapbend" header field is not here:
`topo.save_json` has no header argument (`extra` is per cluster), asked of
topo in `TODO.md`.

The grade is called `grade` everywhere, also in the JSON: `part_fields(grade=)`,
`to_json(grade=)` and the per-part field `grade` replace `material` (clean
break, no alias). topo has no material field (topo D230), so `material` in the
JSON was snapbend's own name (D79) and carried the grade while the generators'
`material` is the calibration key: one word, two meanings. No consumer read the
field.
Version **0.20.0**.

### D97 — one K concept for every bend: `Bend.k_factor` is honoured in `BentProfile` too (Federico, 19 Dec 2026)
D45 noted that `BentProfile` has no explicit K, only the calibration ladder,
while faceted `Cone`/`Cylinder` take `facet_k_factor` (`rule="esplicito"`). In
the code `Bend(k_factor=...)` inside `BentProfile` is accepted and silently
ignored. Federico: a measured value may replace K, but the concept must be the
same for every bend. Decided: `BentProfile` honours `Bend.k_factor` like the
facets, one ladder for every bend: measured row > explicit K > K per material >
DIN 6935 estimate. A measured value always wins (Federico), so on the facets
`facet_k_factor` no longer beats a measured row as it does today. Measured
data stay caller data passed through snapbend's `Calibration` (file or dict);
the ladder is snapbend's. Forcing another system = choosing a calibration
without measured rows (`"din6935"`, `"inside_sum"`); no per-bend "ignore
measured" flag until a real case asks for it.

Facets done first (Federico: "sb deve comportarsi in modo omologato"). Before,
a measured row on a facet joint crashed (`info.k` is `None` for "misurato")
unless `facet_k_factor` was given, and then K won. Now `resolve_facet_bend`
turns the measured centerline deduction into the allowance the facet model
adds (D45) with the inverse of the neutral-fibre formula,
`bend_allowance_from_deduction` (`rules/deduction.py`), radius from
`facet_bend_radius` or the V opening; `rule="misurato"`, `k_factor=None`.
`BentProfile` honouring `Bend.k_factor` is still to be done
in S11 (`TODO.md`).

### D98 — stretch of a flat pattern: one geometric cut-and-shift, K per bend (Federico, 23 Dec 2026)
"Lo stratch" (TODO.md S11) is a stretch: lengthen a flat pattern by a target
amount. Federico: one stretch function; which lines and how much is the
caller's (a script passes the bend lines); reading K/BD out of a press-brake
DXF and choosing the target is not a snapbend API.

Decided, two public names:

- `snapbend.flat.stretch(result, start, end, by)` — geometry only. The
  infinite line through `start`→`end` cuts the part; everything on its left
  moves rigidly by `by` mm along the left normal; where a curve crosses the
  line a straight bridge joins the two sides. A bending line lying on the
  line moves by `by / 2`: it marks the middle of the bend zone, where the
  material is added. Flanges stay rigid, so a hole keeps its distance from
  its bend. The shop script does not do this: it spreads each bend's
  increment over the following flange (`trasforma_y`), moving a hole in the
  middle of a flange by half the increment. Built on topo's public
  `geometry.cut_by` and `translated`; the cut-and-shift is a geometric
  construction, so it is also asked to topo (`## Richieste a topo`).
  `by > 0` only: shortening removes material and is refused until a real
  case asks for it.
- `snapbend.bend_stretch(angles_deg, thickness, *, total=None, delta_k=None)`
  — pure math, `by = angle_rad * t * delta_k` per bend. Each K stands on its
  own (Federico): `delta_k` gives one ΔK per bend. A `total` alone is spread
  with the same ΔK on every bend (by in proportion to the angle), as the shop
  script does. Federico did not know between "same ΔK" and "same mm per
  line" ("non lo so"): chosen here because it is the shop's practice; reopen
  this D## to change it.
- A warning, not a silent number (Federico: "non si può fare così a cazzo,
  bisogna sparare un warning"): given the current K of each bend (`k=`),
  `bend_stretch` warns for every new K outside [0, 0.5]; without `k`, when
  ΔK alone is wider than that range. K is the usual fraction of t — checked
  on the press-brake text R1.409 K0.496: 2(R+t) − π/2·(R+K·t) = 1.582, its
  BD. The shop script never checks it: on its 0.8 mm test part, K 0.496,
  any stretch above ~0.005 mm per bend takes K past 0.5. A plain
  `UserWarning`, as `part_fields` does; the numbers are still returned.

### D99 — the logos leave the test drawings; the 13 red goldens were topo reading more (23 Dec 2026)
topo 1.1.1 explodes nested INSERTs to the bottom (topo D373); before, a block
inside a block was lost without a word. In `senza_linea_piega` (single and
multiple) and `sviluppo_multiparte` the nested block is the logo of the title
block, in the last one with its frame: read as cuts, it gave 8 clusters
instead of 6 and 22 instead of 18, and shifted the part indexes. 13 goldens
red, none for a fault of `detect_flat`: with only the nested INSERTs dropped
in memory, 104 of 104 passed.

Decided (Federico left the choice to Claude): the nested block is emptied in
the drawings, not the goldens regenerated. The logos name real companies,
which must not be in git, and they are not what these files test. Same for
`lineette_bastarde`, `lineette_spurie` and `fa_che_non_mi_incazzi`, green but
with the same logos. Only the lines inside the block definition are removed,
every other byte is as before; no golden moved. How a title block should be
read stays open in `TODO.md`.

### D100 — reopening D98: `change_length`, longer and shorter; an unknown K is `None` (Federico, 23 Dec 2026)
- `snapbend.flat.stretch` is now `snapbend.flat.change_length`, because it also
  shortens (`by < 0`). A strip `|by|` wide centred on the line is removed: the
  exact inverse of lengthening. Claude's choice: only straight edges
  perpendicular to the line may be in the strip; a hole, a corner, an arc or a
  slanted edge there is refused with its position, and the part is untouched.
  "Perpendicular" is within 0.01 mm over the strip, and a bend stroke is on the
  line within 0.01 mm: a turned part in a DXF rounded to 3-4 decimals never has
  them exact (measured: at 1e-6 mm it was refused at 17, 45 and 133 degrees).
- A bend whose K is not known has `k=None`, not 0: a 0 would make the new K and
  the warning look true. It still warns when ΔK alone is wider than 0.5: the
  new K is then out of range from any starting K, never a false alarm
  (Federico agreed). Below that it is silent.
- The warning stays at [0, 0.5]. That number was Claude's in D98, not
  Federico's; he asked for 1, then for 0.5 if the domain says so. It does: K is
  the place of the neutral fibre, which goes from the middle towards the inner
  face. Past 0.5 K is a correction: the numbers are returned, with a warning.
- Roles as in D98: snapbend changes one bend line or spreads over all; where K
  comes from and how much is the caller's. The length of the part itself (a
  profile to 2000, 3000, 4000 mm) is `change_length` on a line the caller
  chooses, no K. The cut-and-shift will move to topo when topo releases it.

### D101 — features on a generated part: snapbend applies them, the caller decides which and where (Federico, 24 Dec 2026)
- The line drawn by "Fuori scope" moves. A hole at a customer's coordinate is
  still the caller's **choice** (which, where, read from a drawing); **putting
  it** on the development is now snapbend's, like a chamfer or a box relief.
  Federico accepted Claude's proposal.
- One mechanism: a method of `FlatGeometry` that edits `entities`, in their
  own coordinates, mutates and returns the object, and works without topo.
  Now `add_hole(center, diameter)` and `add_inner(entities)`; the corner
  chamfers (S9) and box reliefs (S10) are further methods of the same kind,
  which change the outer instead of adding a contour.
- `cutouts` records what was added, and the check is made on export, in
  `io/dxf.py`: "closed" and "inside" are topo's to say, and the model may not
  import it. Checking there also covers a corner cut made after a hole.
  Refused: open, not wholly inside, touching the edge or another cutout.
  Measured without the check: a hole off the part or across the edge became a
  second part in a valid DXF, an open contour vanished without a word.
- A hole on a bend line is accepted (D72: the caller decides). Entities
  appended to `entities` by hand are not checked: a countersink, two
  concentric circles, is legitimate there.
- **Fault found on the way**: a hand-added `role="inner"` was written on the
  layer `OuterContour`, though the TODO said it worked. topo gives an inner
  the explicit role of the contour around it, and the generators label the
  edge "outer". `to_topo_result` no longer passes "outer" on: topo finds the
  outermost contour by position.

### D102 — chamfers and radii on the corners of the development (24 Dec 2026)
- `FlatGeometry.chamfer_corners(size)` / `round_corners(radius)`, the D101
  mechanism applied to the outer: all the corners, or the ones given as points.
  Points and not indices: they mean the same after a previous cut and with
  either `orientation`. The body is `model/corners.py`, pure math.
- The net width, asked for on 11 Sep, is two numbers in `meta`,
  `net_width_first` and `net_width_last`: the straight edge left at each of the
  two free edges, which may be cut differently. **Claude's reading** of
  "the width really cut", to be confirmed by Federico. Written only after a
  cut and only on a bent part; `width` stays the full one.
- Refused, with the part untouched: a cut that reaches a bend line (the line
  would end off the part) and one longer than what is left of a side. A cut
  exactly as long is good: two radii of half the width round the whole end.
- Only corners between two straight sides. The smooth cone has an arc at
  every corner and is refused; open in `TODO.md`.

### D103 — the same operations on a part read from a file, one implementation each (Federico, 24 Dec 2026)
Federico: do it on read flat patterns too, "uniformiamo quanto più possibile
astraendo dove si può".
- `snapbend.flat.add_hole`, `add_inner`, `chamfer_corners`, `round_corners` on a
  `Result`, beside `change_length` and `add_tabs`: they mutate and return it, and
  leave it untouched on an error.
- **Holes and inners: one code, the one on the `Result`.** A generated part
  records them (`cutouts`) and `to_topo_result` applies them with the same
  functions; the check written for D101 in `io/dxf.py` is gone. So a circle
  given to `add_inner` now stays an inner in both cases: the caller's word wins.
- **Corners: one calculation, `model/corners.py`,** pure math on pairs of points,
  so a generated part still needs no topo. The dicts and the topo primitives each
  have a thin layer that puts the answer back.
- On a read part the corners must be named: a drawing has many (notches,
  reliefs), "all" would be wrong. Inner contours have corners too.
- `flat/edit/` holds the operations that change a read part (these four,
  `change_length`, `add_tabs`, `widen_gaps`, `trim_bending_lines`,
  `clip_bending_lines`); the rest of `flat/` reads and never imports from it
  (`tests/test_index.py`: `gen_index` only knows the first level). A first
  version had the shared helpers in one `cluster_edit.py`, imported by the
  reading too: Federico, "mi puzza". It mixed two things, now apart:
  `edit/common.py` (voids, checks, replacing contours) and `topo_gaps.py`, what
  is topo's to have and is deleted when topo has it.
- **Fault closed**: `widen_gaps` left the contours nested in a moved one with
  the old one as `parent`.
- **Fault closed: `detect_flat` never returned on a washer** whose two circles
  are concentric but for the rounding (centres 1e-13 mm apart, away from the
  origin). It is topo's `gap`; `topo_gaps.near` now asks for it only when the
  borders are close. Asked to topo.
- Measured on the 132 test drawings (125 valid): 224 holes and 386 corners, every area as
  expected; no golden moved.

### D104 — `Sheet` is the base of every generated part (Federico, 24 Dec 2026)
Federico: "tutto deve essere sheet, è quella la base".
- `Cone`, `Cylinder` and `BentProfile` repeated the same six fields: thickness,
  material, grade, quantity, calibration, label. They are now `Sheet`'s, the
  abstract base. **The outline is not in it**: a cone computes its own, it
  cannot be given one. `FlatSheet` has the outline, `BentPanel` extends it.
  `Section` stays out: a view, with only the thickness in common.
- A sheet with no bends is a `FlatSheet`; a `BentPanel` with no wall is refused,
  as a `BentProfile` with one flange is: each name says what the thing is.
- The bend calculation left `BentProfile.develop()` for `develop_chain()`: a row
  of flanges and bends laid flat, used by the profile and by each side of a
  panel. A profile is **not** built as a panel with two walls, though a U is
  one: on a Z or an L the choice of the base would be arbitrary. The
  equivalence is a test instead (`TestSameAsProfile`).
- **Generators and `Bend` take arguments by name only** (Federico). Functions
  keep topo's rule, data positional and options by name (topo D175); not yet
  applied to all of snapbend's, see `TODO.md`. No other project passed
  arguments to the classes by position (checked).
- D97 closed on the way: `Bend.k_factor` is honoured in `BentProfile` too,
  `rule="esplicito"`; a measured value still wins, `inside_sum` ignores it.

### D105 — `BentPanel`: boxes and bends on more axes (Federico, 24 Dec 2026)
- **The model is a star**: a convex base with any number of sides, on each a
  wall and possibly a lip. A box is the case with four, an octagon the one with
  eight. The base does not move: its coordinates on the flat are those on the
  folded part. Centerline inside (D1); `from_external()` and `box()` take the
  outside dimensions, never ambiguous here because every bend folds the same way.
- **Walls** meet edge to edge on the inner corner by default (the groove outside
  is for the weld); `covers=True` makes one run over the thickness of the other,
  only at 90°.
- **Three clearances, all 0 by default** (Federico): `gap` edge to edge and
  between mitred lips, `short_margin` for the wall or lip that stops before
  another, `cover_margin` for the wall that covers. Each moves only its own
  edge, they never add up. Negative ones are refused.
- **Reliefs**: abstract `Relief`, with `RoundRelief` (default), `SquareRelief`,
  `OblongRelief`. A shape says what it contains, where a ray leaves it and its
  border; the rest is common. Sizes not given come from the bend: the round one
  is as wide as the bent zone. Measured with the default calibration: two walls
  closed on the inner corner each enter the other's bent zone, so a relief is
  needed. The oblong is a parabola on the bisector, wanted by Federico because
  there is less to fill with the weld; it is written as a quadratic spline, which
  is that parabola exactly, since `topo.load_geometry` has no parabola.
- A client project has a relief of its own that looks for corners on a drawing.
  It stays there; nothing was taken from it. Here the corner is built, not found.
- **Lips** are mitred by default, or one "short" against one "full".
- **A design error is said, not fixed**: walls and lips that share space on the
  folded part give a `UserWarning`, `flat.warnings`, and a `WARNING` line in the
  notes of the DXF. Federico: the CAM says nothing in this case and wrong parts
  get cut. Bends are taken as sharp in the check.
- Left out on purpose, refused with a message: bends not at 90°, a third flange,
  concave bases, `inside_sum`. A lip always folds inwards.

### D106 — the tree of an edited cluster is written by topo: `Cluster.update_tree()` (24 Dec 2026, branch `topo-update-tree`, trial of topo 1.2)
- `depth` and `parent` are no longer written by hand in `flat/detect.py` and
  `flat/edit/`: the contours are changed, then topo writes the tree. It fixes
  `add_tabs`: the inners of a tabbed island kept as `parent` its outer, gone
  from the cluster. Squares 200/120/80/40: `to_shapely` 32160 → 30560, as `area`.
- The voids of the overlay count in the tree, so it is written once, after they
  have moved too (`change_length`, `widen_gaps`), and only on a cluster with a
  changed contour.
- **An invalid countersink is invalid whole** (completes D77). With
  `min_inner_distance` only its ring became `Invalid`; the bottom stayed a
  hole candidate, and the area lost both circles (39607 instead of 39921).
  Now what is nested in a ring too close goes with it. The innermost is the
  void, the ring has `void=False`: the net area is that of the valid
  countersink, "with or without the limit" as D77 says. The ring still counts
  as a cut for `add_hole` and the like (`edit.common.voids`).
- Two contours that cross stay beside each other, as in the reading (topo D387,
  asked by this trial).
- Not merged before topo 1.2: open points in `TODO.md`.

### D107 — `change_length` lengthens with topo's `cut_and_shift` (24 Dec 2026, branch `topo-update-tree`, trial of topo 1.2)
- The construction asked to topo in D98 is there (topo D375): `_ordered`,
  `_cut`, `_bridge` and the half-plane faked by a huge rectangle are gone.
  Shortening (D100) stays here: it removes a strip, topo only opens one.
- What stays here is the meaning: an open curve on the line, a bend, moves by
  half; which items move whole; styles kept aligned, by the `index` of topo's
  pieces.
- **A contour resting on the line moves whole**: a slot 20 high with a side on
  the line came out 23 high. So a line along an edge of the part, with the part
  on its left, moves the part and does not lengthen it; before, it did, on that
  side only.
- Measured old against new, 132 drawings, bend lines and random lines: the same
  areas (within 0.01 mm²), boxes and trees, but for that rule; 5.2 s against 12.4.

### D108 — a hole drawn on two layers is one hole, read so by topo (24 Dec 2026, branch `topo-update-tree`, trial of topo 1.2)
- `faces()` keeps one of two equal contours and puts the copy in `loose`, with
  the warning `repeated-contour` (topo D391, asked by the trial of D106); the
  labeled one stays. A 200x200 square with a circle radius 10 drawn twice is
  39685.84 with one `Hole`, and an island no longer stops `detect_flat`.
- **The copy of a hole leaves `loose`** (Federico): with the cut layer read as
  `inner` it was written on `InnerContour` beside the hole, to be cut twice.
  The warning stays. Compared by center and diameter: topo has no public "same
  contour", and a hole is a circle; a labeled hole of another shape keeps its
  copy in `loose`.
- The `try` around `update_tree()` in `add_inner` stays: topo still refuses a
  contour given twice when an edit put it there, and `add_inner` promises to
  leave `result` untouched.
- **A role assigned by the caller is not overruled** (Federico). `loose` now
  has the open curves with a structural role (topo D392): a line `inner` or
  `outer` from side to side became a bend, an open `hole` went in
  `hole_entities` and vanished from the DXF. Now only a line without a role or
  with role `bending` is a bend candidate, and an open `hole` stays in `loose`
  with the warning `open-hole`. The arc of a thread is open by nature: no warning.
- `gaps` on a triple control point is fixed in topo (D393): the hourglass of
  `tests/flat/test_clearance.py` has its sharp tip back.

### D109 — follow topo 1.2.0, its three answers applied (26 Dec 2026, branch `topo-update-tree`)
- `cluster.add_feature` and `opened.rings()` (topo D417) replace
  `ensure_overlay` and `_join_rings`, both deleted.
- **The JSON of a generated part says `"generator": "snapbend"` in its header.**
  topo refused a header field: who wrote the file is snapbend's fact.
  `io/dxf.py` puts it in front of `topo.to_json`; `source_format` stays
  `geometry`. `topo.save_json` + `part_fields` on a part that was read does not
  write it: nobody generated that part.
- **`topo_gaps.near` keeps its sampled check, now for speed only.** Its first
  reason, a `gap` that never returned (D103), is gone since topo 1.1.3.
  Measured on the test drawings, 264 readings, 1878 pairs, with and without
  `min_inner_distance`: 0.61 s with the check, 17.64 s without, the same answers.
- `to_view_model` gives `curves`, no longer `points` (topo D414): only a test read them.
- **`detect_flat` does not call `topo.rejoin_sides`** (Federico): it takes steps
  away, but a small notch has the same shape. The caller decides.
- topo is on PyPI as `g-topo`; snapbend needs `g-topo[dxf]>=1.2`. It stays out of
  the dependencies: the calculation does not need it (D43).

### D110 — a hole on the edge is `Invalid`; `widen_gaps` moves only free-form curves (Federico, 26 Dec 2026; reopens D76 and D92)
- **An unlabeled inner with a curved side that touches the outer is `Invalid`**,
  reason `inner-touches-outer`, with its own warning, limit or not. Before, its
  sides went to `loose` like the ring of bends of a tray (D76): not cut, the area
  counted it as material, and only topo's `crossing` said something. Federico:
  a hole on the edge is a mistake, so it is not read as a good hole either. A
  ring of straight sides alone is still read as bends; a square window on the
  edge has the same shape and goes the same way.
- **`widen_gaps` never moves a hole, a slot or a window** (Federico: "i fori non
  vanno spostati", it is for organic figures). D92 translated them whole. In a
  strip 30 wide with a hole 20 in the middle, 5 mm a side, asking 8 left 8 and
  2, asking 10 put it on the edge, asking 12 out of the part with a
  `ValueError` and the part half changed. Now they stay and are reported.
- **A free-form curve with no room stays as drawn**: if its narrowest gap would
  end smaller than it was, or it would cross or swallow another cut, it is held
  and the others are widened around it.
- A gap exactly equal to `min_gap` is no longer reported.

### D111 — a hole across the edge is `Invalid`, not a part (Federico, 26 Dec 2026)
- Completes D110. A circle half in and half out is inside nothing, so topo reads
  it as a cluster: one disc too many among the parts, and only `crossing` said it.
  Now it is an `Invalid` of the part it crosses, reason `inner-crosses-outer`, with
  the bottom of a countersink if there is one. A role `hole` given by the caller
  does not save it: topo makes it a cluster all the same.
- **Only circles**: another shape across a part may be a real part drawn over it,
  and a part must not vanish. A disc that touches the part from outside is a part.
- `void=False`: how much it was meant to take away is unknown, so the area stays
  that of the outer.
- None of the 132 test drawings has parts that overlap: no reading changes.

### D112 — the oblong relief is a true parabola (Federico, 26 Dec 2026; reopens D105 on this point)
- The torn corner of a box. It was a quadratic spline, the same curve, because
  `topo.load_geometry` has no parabola; it still has none in 1.2, but
  `load_segments` takes a `ParabolaSeg`. `core/relief.py` gives an entity
  `parabola` with the fields of that primitive (`core/` never imports topo) and
  `io/dxf.py` translates it.
- In the DXF it stays a `SPLINE` of degree 2 with 3 points: the format has no
  parabola.

### D113 — the corner reliefs of a flat that was read: found and replaced (Federico, 28 Dec 2026; reopens D105 on this point)
- D105 left finding a corner on a drawing to a client project. Federico wants to
  find the relief on an imported flat and put another in its place, the torn one
  (`OblongRelief`) first of all.
- **Who decides**: which shape, size and corners is a shop rule and lives in the
  consumer (pippo), like the dies (D62). snapbend finds, measures and cuts:
  `replace_reliefs()` takes a shape or a rule, corner by corner.
- **A corner** is two bend ends that follow each other along the outline, with
  the lines meeting beyond both. No size threshold; lips are left out by this.
- **Where the relief ends**: at the first straight edge that goes twice as far
  from the crossing as the relief does. That is the wall edge.
- **The bent zone is read from the old relief** (how far it frees the bends, on
  their lines or on the bisector): on the three generated shapes it gives back
  the zone they were computed from, 3.12 mm on the 3 mm box. So thickness and
  die are not needed. The width of the torn one is not in the old relief: given,
  or from `thickness`. Nothing known, nothing guessed: `ValueError`.
- **Left as it is**: a corner where a wall goes on beside its neighbour, its edge
  parallel to its own bend. Both real flats at hand are like this, with a slot at
  45°. Federico, shown one with a torn relief at 45°: it could do, but there it is
  usually left alone. One shape for all skips it with a warning, `relief-kept`; a
  rule that gives it a shape gets a `ValueError`.

### D114 — openings on the bend line beside the cuts too near it (Federico, 31 Dec 2026)
- A hole or a window too near a bend comes out of shape over the die. The cure is
  a small opening on the bend line, a stadium or a rectangle, as wide as the
  sheet is thick unless the caller says otherwise.
- **Nothing is cut by default** (Federico: "None"): `open_bends()` without a
  `BendOpening` only warns. No callable rule as in D113: the standard measure is
  snapbend's, the caller changes a number.
- **The distance**: r + 2t from the bend line to the border of the cut, r = t when
  not known (D62). Federico asked for the ISO one; three searches found no ISO or
  DIN text with a formula (DIN 6932 may have it, not read). r + 2t is what one laser
  shop publishes; others say 2.5t + r. To replace if the norm turns up.
- **Claude's choices, to confirm**: stadium as the default shape; one thickness
  of overhang at each end; only the part of a big cut that is within the
  distance counts; two openings with less than their width between become one.
- **Not a corner relief**: an inner contour on one bend, so it is neither a
  `Relief` nor in `find_reliefs`. It is added with `add_inner`, and the bend line
  stays whole, as across a hole (D101).
- **Left out**: a cut that crosses the bend line, and one so near that the opening
  would touch it (`bend-opening-skipped`): see `TODO.md`. Version **0.22.0**.

### D115 — openings on a bend: length from the hole, width and distance from the calibration (Federico, 31 Dec 2026; reopens D114 on these points)
- **Length**: the straight sides end where the widest part of the hole projects on
  the bend line, for the stadium (round ends after them) and for the rectangle.
  No overhang unless asked for. The whole cut counts, not only its near part.
- **Width**: not the thickness but a table of the calibration,
  `varco_per_spessore`: 1.0 mm, never less, and 1.2 from 4 mm up. Each row holds
  from its thickness on (Claude's reading of "raise it a couple of tenths from
  4 mm": one step). A calibration without the table uses the default one.
- **Distance**: "ISO" meant the default calibration with its K. Half the bent zone,
  from the radius and the K (or the measured value), plus 2t; 9.12 mm at 3 mm, it
  was 9. The 2t stays shop practice. The angle of a read bend is not known: 90°
  unless given.

### D116 — openings on a bend: the bend line is cut there, the width grows with the thickness (Federico, 31 Dec 2026; reopens D114 and D115 on these points)
- **Bend lines**: cut at each opening, one `BendingLine` per piece; the void between
  keeps them one bend (D80). Same cut as `clip_bending_lines`, now one function,
  `cut_bend`. The dashes are dropped, as in D90. A line across a plain hole is
  still not touched.
- **Width**: 1.0 mm up to 3 mm of sheet, 1.2 at 4, 2.0 at 8: the 2 mm is a relief
  Federico cut on 8 mm, "it went rather well". The points are on one line, 0.2 per
  mm, so the table is read in proportion between two rows, not in steps. Above 8
  the line is carried on to 4.4 at 20 mm: Claude's, not tried on a part.

### D117 — a cut that touches its opening: said, and on request moved onto the bend line (Federico, 31 Dec 2026)
- A hole, slot or window nearer than half the width of the opening gets no opening.
  By default a warning, `cut-touches-opening`; with `move_touching=True` the cut
  itself moves, square to the bend, until its nearest side lies on the bend line.
  Not joined to the opening, as Claude had proposed: a `Hole` stays a `Hole`.
- Every move is said, with the millimetres (`cut-moved`): it changes a dimension of
  the part. No room, or something inside the cut: it stays, with the warning.
- Where a straight side ends up on the bend line the line is cut, as at an opening
  (D116). A round hole touches it in one point and the line stays whole.
- The move is measured on the true curves (`topo.geometry.gap`). `NearCut.cut` is
  now the cluster's own item for a countersink too.

### D118 — openings where a bend meets the outline at an angle (Federico, 31 Dec 2026)
- The side of a frame: the flange is cut at 45° to be welded to the next one. Over
  the die the slanted side has no sheet in front of it and a bulge comes out, to be
  ground off. An opening from the edge along the bend avoids it.
- **Length** (Federico's sketch): the edge of the die, half its V off the bend line,
  meets the slanted side; that point projected on the bend line is where the
  straight sides end. Both sides of the bend are looked at, the longer one counts.
- **Always computed when the angle is not 180°, cut only if asked** (Federico):
  `find_angled_ends` gives angle and length, the caller chooses, for example by the
  angle. Where no side comes in (a box corner) there is nothing to open.
- **The angle** is between the outline at the bend and at the two edges of the die,
  so a corner a few tenths off the bend line is still seen.
- **The die is the caller's** (Federico): `v_opening`, or a calibration that has its
  dies. None known, nothing cut and a warning, `die-unknown`; no die is guessed from
  the thickness.
- Its own function beside `open_bends`: that one adds an inner beside a hole, this
  one changes the outer. Same `BendOpening`, same widths (D116).
- Tried on the bent drawings in `tests/data/flat`: two of them are in the tests.

### D119 — one flat piece, `FlatSheet`, read or generated (Federico, 31 Dec 2026; reopens D43, D101–D104)
- snapbend looked like two libraries: a generator with its own dicts and methods, a
  reading with functions on a topo `Result`, and the same operation written twice.
  Now `develop()` and `detect_flat()` both return a `FlatSheet`; an operation is one
  function in `snapbend.flat` that takes it.
- **`Sheet` is the base of both**: thickness, material, grade, quantity, calibration,
  all said by the caller. A generator may not know them either (Federico). `None`
  is "nobody said"; what needs the value raises. The material is no longer
  "acciaio" by itself: a calibration with a K per material now asks for it.
- **topo is a dependency** and the recipes draw with its primitives (Federico: "we
  have it, let's use it"). `FlatGeometry` and its dicts are gone, `read_section` takes
  topo primitives. Only `rules/`, the bend formulas, knows no geometry library.
- **No `model/geometry.py`** (Federico: it does not belong there). The mirror is topo's
  `mirrored`; the checks went beside the recipes that ask them, `core/wrapped.py` and
  `core/orientation.py`. `polar_point` is no longer public: trigonometry, and nobody used it.
- **One `model/`**: `flat/model/` is now `flat/features/`, what is found on a flat piece.
  `Section` moved to `core/`: it describes a part to develop, and only for it `model/`
  imported `core/`.
- **A generated piece goes through the same reading as a drawing**, then gets what
  only the recipe knows. A wrong hole is refused when it is added, not on export.
- **The bend carries its data** (`BendingLine.bend`). On a drawing the angle is not
  known, `set_bends()` says it; it is never taken as 90°. At 30° and 3 mm the right
  distance of a cut from the bend is 7.04 mm, 90° would say 9.12.
- **After `change_length`** flanges, sides, sizes in `meta` and the K of a bend on the line
  are dropped: they were true of the piece before.
- **Header and JSON for both**, with what is known.
- Checked: 27 generated cases, same geometry to 1e-6 before and after; the DXF of the
  numbered scripts, same entities, but for the header text and the margin reference, now
  lines instead of a polyline. `tests/flat/test_one_sheet.py`: each operation on a
  generated piece and on the same one written to DXF and read back.
