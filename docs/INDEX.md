# snapbend — code index

**Generated file — do not edit by hand.** Regenerate with:

```
python tests/gen_index.py
```

What this is: the lookup table of *what already exists* in the package, down to internal helpers. `docs/API.md` documents the public surface (`snapbend.<name>`) with full cards; this file lists every module-level function and class so nothing gets rewritten because it was not found. Signatures and docstring lines come straight from the source, so they cannot drift.

`48` modules · `261` module-level functions · `49` classes · `9127` lines of code.

Sections: [Lookup](#lookup) · [Duplicate names](#duplicate-names) · [Dependency rule](#dependency-rule) · [By module](#by-module) · [Internal dependencies](#internal-dependencies)

---

## Lookup

Every module-level name in the package, alphabetically. **Search here before writing a new helper.**

| name | kind | location | what |
|---|---|---|---|
| `add_hole` | func | `snapbend/flat/edit/cutouts.py:23` | A round hole added to the part that has `center` on its material. It is a |
| `add_inner` | func | `snapbend/flat/edit/cutouts.py:47` | One closed inner contour added to the part it lies in. `contour` is a list |
| `add_tabs` | func | `snapbend/flat/edit/tabs.py:178` | Tabs between every island and its window (MAP.md D93): an island is a |
| `along` | func | `snapbend/core/relief.py:20` |  |
| `_along` | func | `snapbend/flat/edit/angled_ends.py:204` |  |
| `_along` | func | `snapbend/flat/edit/bend_openings.py:269` |  |
| `_angle` | func | `snapbend/flat/edit/angled_ends.py:197` | The angle of the material between the two sides, the outline counter-clockwise. |
| `AngledEnd` | class | `snapbend/flat/edit/angled_ends.py:38` | An end of a bend where the outline does not go straight across. |
| `_apart` | func | `snapbend/flat/edit/clearance.py:88` | Distance between two boxes (0 when they overlap). |
| `_arc_point` | func | `snapbend/rules/read_section.py:131` |  |
| `_area` | func | `snapbend/core/panel.py:529` | Signed: positive counter-clockwise. |
| `_assign_to_part` | func | `snapbend/flat/detect.py:1008` | Scrive `ce` nel cluster che la contiene; False se nessuno la contiene: |
| `_at` | func | `snapbend/flat/edit/bend_openings.py:274` |  |
| `_basis` | func | `snapbend/flat/edit/clearance.py:49` | (index, N_i(t)) for the p+1 control points that move the point at `t`. |
| `_belongs_to_cluster` | func | `snapbend/flat/detect.py:993` | Un'entità aperta (marking/bending) appartiene al cluster se la sua |
| `Bend` | class | `snapbend/core/bend.py:105` | Una singola piega fra due flange consecutive. |
| `bend_allowance_din6935` | func | `snapbend/rules/deduction.py:86` | Lunghezza dell'asse neutro dentro la piega, con K stimato DIN 6935. |
| `bend_allowance_from_deduction` | func | `snapbend/rules/deduction.py:65` | Inversa di `bend_deduction` a mezzeria: dall'accorciamento (es. un |
| `bend_deduction` | func | `snapbend/rules/deduction.py:49` | Accorciamento di piega, formula della fibra neutra. |
| `bend_ends` | func | `snapbend/flat/reliefs.py:116` | The two ends of the bend carried onto the outline; an end that never |
| `_bend_lines` | func | `snapbend/io/dxf.py:379` | Una riga per piega nell'header — gli stessi numeri che dice |
| `bend_stretch` | func | `snapbend/core/stretch.py:34` | The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98). |
| `_bend_strokes` | func | `snapbend/flat/detect.py:516` | Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento: |
| `_BendEnd` | class | `snapbend/flat/reliefs.py:58` | Where a bend line, going `out`, meets the outline: on edge `index` of the ring. |
| `_bending_line` | func | `snapbend/flat/detect.py:682` |  |
| `_bending_line_from_data` | func | `snapbend/flat/detect.py:1122` |  |
| `BendingLine` | class | `snapbend/flat/model/bending_line.py:22` |  |
| `BendOpening` | class | `snapbend/flat/edit/bend_openings.py:34` | The opening cut on a bend line, centred on it. |
| `BendResult` | class | `snapbend/core/bend.py:170` | Esito del calcolo di UNA piega dentro `BentProfile.develop()` (o di |
| `_bends` | func | `snapbend/flat/edit/reliefs.py:159` | The bend lines of the cluster, each brought to the border of the new cuts. |
| `_bends` | func | `snapbend/rules/read_section.py:485` | Ogni coppia di archi concentrici a distanza `thickness` è una piega |
| `BendStretch` | class | `snapbend/core/stretch.py:24` | One bend of a stretch: its angle, the length it adds (mm), the K |
| `BentPanel` | class | `snapbend/core/panel.py:110` | outline: the base, convex, its sides at centerline like the flanges of |
| `BentProfile` | class | `snapbend/core/bend.py:331` | Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe. |
| `_Body` | class | `snapbend/flat/edit/clearance.py:33` | One closed boundary of a cluster; only a free-form one is deformed. |
| `Calibration` | class | `snapbend/rules/deduction.py:247` | Una calibrazione = i dati di calcolo di un'officina. |
| `_canonical` | func | `snapbend/rules/read_section.py:582` | A section reads the same from either end. Pick a deterministic |
| `_cap` | func | `snapbend/model/section.py:416` |  |
| `_cap_count` | func | `snapbend/rules/read_section.py:369` | Quante rette lunghe esattamente `thickness`: le testate di una lamiera. |
| `centerline_to_external_flange` | func | `snapbend/rules/deduction.py:153` | Inversa di `external_to_centerline_flange`: da mezzeria a esterno-esterno. |
| `_centroid` | func | `snapbend/flat/detect.py:1062` | Baricentro esatto della curva chiusa; None se non racchiude area. |
| `_chain_vertex` | func | `snapbend/rules/read_section.py:648` |  |
| `chamfer_corners` | func | `snapbend/flat/edit/corners.py:23` | Chamfers the given corners, `size` mm along each of the two sides. A corner |
| `change_length` | func | `snapbend/flat/edit/change_length.py:275` | The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across |
| `_check_clear` | func | `snapbend/flat/edit/corners.py:92` | Nothing else is drawn in the corner cut off: no other cut, no other part, |
| `_check_clear` | func | `snapbend/flat/edit/reliefs.py:145` | What the new outline adds or takes away has no other cut and no other part in it. |
| `check_end_trims` | func | `snapbend/model/geometry.py:91` | Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo |
| `_check_orientation` | func | `snapbend/model/geometry.py:42` |  |
| `check_positive` | func | `snapbend/flat/edit/common.py:15` |  |
| `_check_room` | func | `snapbend/core/panel.py:441` | The two corners leave some wall between them, and the reliefs stop |
| `check_size` | func | `snapbend/model/corners.py:133` |  |
| `_check_sizes` | func | `snapbend/core/relief.py:120` |  |
| `_chord_angle_deg` | func | `snapbend/flat/detect.py:79` | Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso). |
| `_circle` | func | `snapbend/flat/detect.py:778` | (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`, |
| `_circular_inners` | func | `snapbend/flat/detect.py:788` | (contour, diameter, center) per ogni inner geometricamente circolare. |
| `ClassifiedEntity` | class | `snapbend/flat/model/classified.py:14` | Risultato della classificazione di una entità da detect_flat(). |
| `clip_bending_lines` | func | `snapbend/flat/edit/trim.py:57` | Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del |
| `_clipped` | func | `snapbend/flat/edit/angled_ends.py:179` | `walk` up to where it is `half` off the bend, or to an edge that runs along |
| `_compose` | func | `snapbend/rules/read_section.py:459` | Tratti dritti della mezzeria + archi -> segmenti apice-apice e angoli |
| `Cone` | class | `snapbend/core/cone.py:145` |  |
| `_connected` | func | `snapbend/flat/edit/tabs.py:129` | The clusters joined to `root` by a chain of `links`; `owner` maps each |
| `_contour` | func | `snapbend/flat/edit/bend_openings.py:262` |  |
| `_contour_of` | func | `snapbend/flat/edit/bend_openings.py:219` |  |
| `_contours` | func | `snapbend/drawing/sections.py:59` | (contorno, cluster_ref) per ogni outer, inner e curva chiusa in loose. |
| `_Corner` | class | `snapbend/core/panel.py:420` |  |
| `CornerArc` | class | `snapbend/model/corners.py:29` | Angles in degrees, as in the "arc" of `FlatGeometry.entities`. |
| `CornerCut` | class | `snapbend/model/corners.py:39` | The cut of one corner of a ring that runs head to tail. |
| `CornerRelief` | class | `snapbend/flat/reliefs.py:28` | A corner of the base between two bends, counter-clockwise: `bend_a` stops |
| `_count_bends` | func | `snapbend/flat/detect.py:445` | Colpi di piega (non tratti). Due tratti sulla stessa retta sono UNA piega |
| `_crossing` | func | `snapbend/flat/reliefs.py:137` | Where the two lines meet, if it is ahead of both and the base is on the |
| `_cut` | func | `snapbend/flat/edit/corners.py:42` |  |
| `cut_bend` | func | `snapbend/flat/edit/trim.py:41` | The pieces of `bend` "inside" or "outside" the closed `ring`, one |
| `cut_bends` | func | `snapbend/flat/edit/bend_openings.py:174` |  |
| `cut_corner` | func | `snapbend/model/corners.py:64` | The cut at `corner` of a closed ring: a chamfer with legs `size`, or an arc of |
| `cut_flat_geometry` | func | `snapbend/model/corners.py:171` | The body of `FlatGeometry.chamfer_corners()` / `.round_corners()`. On any |
| `Cylinder` | class | `snapbend/core/cylinder.py:82` |  |
| `DashPattern` | class | `snapbend/flat/edit/trim.py:25` | Misure del tratteggio di una piega: `head` sul primo capo, `tail` |
| `deduction_din6935` | func | `snapbend/rules/deduction.py:91` | Accorciamento di piega con K stimato DIN 6935 (scorciatoia di |
| `DeductionInfo` | class | `snapbend/rules/deduction.py:207` | Accorciamento di piega + da dove viene il numero. |
| `default_radius` | func | `snapbend/rules/deduction.py:112` | Raggio interno quando non c'è né un raggio esplicito né una cava nota: |
| `_depth` | func | `snapbend/flat/reliefs.py:216` | From the crossing to the cut along the bisector, into the base. |
| `describe_features` | func | `snapbend/flat/detect.py:473` | Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe |
| `_detect_bending` | func | `snapbend/flat/detect.py:695` | Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di |
| `_detect_engrave` | func | `snapbend/flat/detect.py:899` | Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA. |
| `detect_flat` | func | `snapbend/flat/detect.py:305` | Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo: |
| `_detect_holes` | func | `snapbend/flat/detect.py:749` | Lane geometrica: promuove a `Hole` i contorni interni circolari. |
| `_detect_in_result` | func | `snapbend/flat/detect.py:380` | Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna. |
| `_detect_labeled` | func | `snapbend/flat/detect.py:561` |  |
| `develop_chain` | func | `snapbend/core/bend.py:258` | A row of flanges (centerline lengths) joined by bends, laid flat: the |
| `develop_from_external_flanges` | func | `snapbend/human_layer.py:35` | Come `BentProfile.develop()`, ma `external_flanges` sono quote |
| `_direction` | func | `snapbend/rules/read_section.py:344` |  |
| `_displacement` | func | `snapbend/flat/edit/clearance.py:153` | The largest move of a control point. |
| `_dist` | func | `snapbend/rules/read_section.py:123` |  |
| `_distance` | func | `snapbend/flat/edit/tabs.py:88` |  |
| `dot` | func | `snapbend/core/relief.py:24` |  |
| `DrawnSection` | class | `snapbend/drawing/sections.py:31` | Una sezione di lamiera trovata nella tavola. |
| `drop_clusters` | func | `snapbend/flat/topo_gaps.py:31` | Removes the clusters in `gone` and renumbers every `cluster_ref`. |
| `_drop_hole_copies` | func | `snapbend/flat/detect.py:407` | A circle given twice is one contour in `faces()`, with the copy in |
| `_Edge` | class | `snapbend/rules/read_section.py:146` |  |
| `_edge_end` | func | `snapbend/model/section.py:408` |  |
| `_edge_start` | func | `snapbend/model/section.py:400` |  |
| `_edge_to_entity` | func | `snapbend/model/section.py:420` |  |
| `_endpoint_counts` | func | `snapbend/rules/read_section.py:612` |  |
| `Engraving` | class | `snapbend/flat/model/engraving.py:29` |  |
| `_engraving_from_closed` | func | `snapbend/flat/detect.py:937` |  |
| `_engraving_from_open` | func | `snapbend/flat/detect.py:922` |  |
| `_enters` | func | `snapbend/model/corners.py:146` | `bend` has a stretch, or an end on a side, in the triangle cut off at |
| `_entities_bbox` | func | `snapbend/io/dxf.py:276` | Bbox degli entity grezzi (linee/archi, schema `FlatGeometry.entities`) |
| `_entity` | func | `snapbend/drawing/sections.py:87` | Segmento nativo di topo -> entità dello schema di `read_section()` |
| `estimate_k_factor` | func | `snapbend/core/bend.py:85` | Stima un K-factor di partenza da materiale + rapporto R/T, secondo la |
| `_exploded` | func | `snapbend/model/corners.py:201` | The outer with every polygon turned into its sides. |
| `export_part` | func | `snapbend/human_layer.py:66` | Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32): |
| `external_flanges_to_centerline` | func | `snapbend/rules/deduction.py:167` | Converte l'intero elenco di flange (come lo si passerebbe a |
| `external_to_centerline_deduction` | func | `snapbend/rules/deduction.py:99` | Converte un accorciamento riferito alle quote esterne (come nei .bnc |
| `external_to_centerline_flange` | func | `snapbend/rules/deduction.py:132` | Converte la lunghezza ESTERNO-ESTERNO di una flangia (apice virtuale |
| `_extract_data` | func | `snapbend/flat/detect.py:1074` |  |
| `_extract_data_from_source` | func | `snapbend/flat/detect.py:1107` | Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti. |
| `_face_pair_distances` | func | `snapbend/rules/read_section.py:308` | (distance, overlap) for lines that genuinely face each other |
| `_faceted_sector_outline` | func | `snapbend/core/cone.py:107` | Perimetro del settore sfaccettato fra i vertici dati: N corde esterne, un |
| `_find` | func | `snapbend/model/corners.py:138` |  |
| `find_angled_ends` | func | `snapbend/flat/edit/angled_ends.py:58` | Every end of a bend where the angle of the outline is not 180° and a side |
| `find_near_cuts` | func | `snapbend/flat/edit/bend_openings.py:75` | Every hole or inner contour nearer than `min_distance` to a bend line of its |
| `find_reliefs` | func | `snapbend/flat/reliefs.py:88` | Every corner where two bends of a part meet, with the relief drawn there. |
| `find_sections` | func | `snapbend/drawing/sections.py:44` | Tutti i contorni chiusi di `result` che `read_section()` dice lamiera |
| `_fixable` | func | `snapbend/flat/edit/clearance.py:107` | A gap is widened only if a free-form curve can move: a crossing has no |
| `FlangeFace` | class | `snapbend/model/section.py:78` | Per una flangia: la faccia ESTERNA (convessa) se è coerente da un |
| `FlangeQuote` | class | `snapbend/model/section.py:92` | La quota da disegnare per una flangia nella vista in sezione |
| `FlatFlange` | class | `snapbend/core/bend.py:204` | Una flangia di `BentProfile` sullo sviluppo (MAP.md D72). |
| `FlatGeometry` | class | `snapbend/model/geometry.py:153` | Sviluppo piano di una forma sviluppabile — output di Cone.develop() / |
| `FlatSheet` | class | `snapbend/core/panel.py:36` | A sheet with no bends. `outline`: its corners in order, either way round. |
| `FlatSide` | class | `snapbend/core/panel.py:81` | A side of a `BentPanel` on the flat pattern. |
| `_fmt` | func | `snapbend/model/section.py:63` |  |
| `_folds` | func | `snapbend/flat/edit/change_length.py:103` | Two edges along the line that run back on each other. |
| `_follow` | func | `snapbend/flat/edit/bend_openings.py:208` | `n` measured again if its cut was moved, for another bend. |
| `_foot` | func | `snapbend/flat/reliefs.py:206` | Where the line of a wall edge crosses the bend line of its wall; None if |
| `_freed` | func | `snapbend/flat/edit/reliefs.py:82` |  |
| `_handle_engrave_closed` | func | `snapbend/flat/detect.py:981` |  |
| `_handle_engrave_closed_loose` | func | `snapbend/flat/detect.py:968` | Come _handle_engrave_open ma per una traccia engrave già chiusa |
| `_handle_engrave_open` | func | `snapbend/flat/detect.py:952` | Una traccia engrave aperta va al cluster che la contiene |
| `_has_concentric_pair` | func | `snapbend/rules/read_section.py:357` |  |
| `has_corner` | func | `snapbend/model/corners.py:59` | `corner` is where a straight side ends and the next one starts. |
| `_holds_at` | func | `snapbend/flat/edit/tabs.py:68` | `item` already touches `island` within `2 * width` of `at`. |
| `Hole` | class | `snapbend/flat/model/hole.py:28` |  |
| `_hole_from_contour` | func | `snapbend/flat/detect.py:860` |  |
| `_in_strip` | func | `snapbend/flat/edit/change_length.py:95` | `seg` enters the strip to remove (touching its border is not entering). |
| `_in_void` | func | `snapbend/flat/detect.py:430` | Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio, |
| `Invalid` | class | `snapbend/flat/model/invalid.py:23` |  |
| `_is_across` | func | `snapbend/flat/edit/change_length.py:84` | A straight segment perpendicular to the line: over the width of the |
| `_is_countersink_bottom` | func | `snapbend/flat/detect.py:168` | L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al |
| `_is_free_form` | func | `snapbend/flat/edit/clearance.py:40` | Every primitive is a clamped non-rational B-spline: a figure that can be |
| `is_structural` | func | `snapbend/flat/roles.py:71` | Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/ |
| `is_threaded_hole` | func | `snapbend/flat/holes.py:17` | True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance`` |
| `_joined` | func | `snapbend/flat/edit/bend_openings.py:291` | The spans in order, those with less than `gap` between them made one. |
| `_joint` | func | `snapbend/flat/edit/corners.py:68` |  |
| `_joint` | func | `snapbend/model/corners.py:218` |  |
| `_joints` | func | `snapbend/flat/edit/clearance.py:65` | Control points that are the same point of the ring: the last of a |
| `k_din6935` | func | `snapbend/rules/deduction.py:75` | Stima DIN 6935 del fattore K (in [0, 0.5]), dal SOLO rapporto |
| `_labeled_hole_from_contour` | func | `snapbend/flat/detect.py:877` | `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`. |
| `_lengthened` | func | `snapbend/flat/edit/change_length.py:152` | topo's pieces of one curve cut on the line, moved and bridged. |
| `_level` | func | `snapbend/flat/edit/tabs.py:60` | How many windows contain island `k`: deeper islands are merged first. |
| `_Line` | class | `snapbend/flat/edit/change_length.py:32` | The cut line, its left normal and the move of what lies beyond it. |
| `_lip_limit` | func | `snapbend/core/panel.py:396` | Where the lip of `wall` stops at its corner with `other`: never nearer than |
| `_LipLimit` | class | `snapbend/core/panel.py:298` | How far from the corner a lip stops, at each depth from the outer face: |
| `load_calibration` | func | `snapbend/flat/edit/bend_openings.py:258` |  |
| `_load_entities` | func | `snapbend/io/dxf.py:26` | `topo.load_geometry(entities)`, and the entities of type "parabola" it does |
| `_longest` | func | `snapbend/flat/edit/clearance.py:95` |  |
| `_mark_crossing_holes` | func | `snapbend/flat/detect.py:122` | A circle across the edge of a larger part, half in and half out, is a hole |
| `_mark_invalid_inners` | func | `snapbend/flat/detect.py:234` | An unlabeled `inner` that touches the outer, or is closer to it than |
| `_measure` | func | `snapbend/flat/edit/clearance.py:100` |  |
| `_meet` | func | `snapbend/core/panel.py:534` | Where the line through `p` along `d` meets the one through `q` along `e`. |
| `_merge` | func | `snapbend/flat/edit/tabs.py:164` | Island `island` becomes material of `host`: its inners, overlay, loose |
| `_merge_engrave_copies` | func | `snapbend/flat/detect.py:364` | Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno |
| `_meta_lines` | func | `snapbend/io/dxf.py:369` |  |
| `_mid` | func | `snapbend/rules/read_section.py:127` |  |
| `minus` | func | `snapbend/core/relief.py:28` |  |
| `_mode` | func | `snapbend/rules/read_section.py:374` | Il valore più frequente (entro 1e-3); con `weights`, quello di peso totale maggiore. |
| `_move` | func | `snapbend/flat/edit/bend_openings.py:223` | The cut of `n` translated in its cluster; ValueError, nothing touched, if |
| `_narrowest` | func | `snapbend/flat/edit/clearance.py:198` | The narrowest gap of `body` in `found`, `min_gap` if it has none. |
| `near` | func | `snapbend/flat/topo_gaps.py:18` | The `topo.geometry.gap` between the borders of two closed contours if it is |
| `NearCut` | class | `snapbend/flat/edit/bend_openings.py:59` | A cut too near a bend. |
| `_nearest` | func | `snapbend/flat/edit/angled_ends.py:171` | The stretch of the polyline `piece` that `at` lies on. |
| `_nesting` | func | `snapbend/flat/edit/clearance.py:203` | What lies inside what, between shape `b` and every other. |
| `_net_widths` | func | `snapbend/model/corners.py:226` | How much straight edge is left at the free edge of the first and of the |
| `_normalize_features` | func | `snapbend/flat/detect.py:57` | Normalizza l'argomento `features` di detect_flat() in un set di stringhe. |
| `OblongRelief` | class | `snapbend/core/relief.py:211` | A parabola on the bisector: tip in the base, open towards the corner. It |
| `officina_file` | func | `snapbend/rules/officina.py:36` | Un file dentro la cartella officina, se c'è una cartella officina e il file esiste. |
| `officina_folder` | func | `snapbend/rules/officina.py:27` | La cartella officina scelta con `set_officina`; None se nessuna. |
| `_offset` | func | `snapbend/core/panel.py:540` | Each side moved to its left by its own distance. |
| `_on_bisector` | func | `snapbend/flat/edit/reliefs.py:96` |  |
| `_on_line` | func | `snapbend/flat/edit/change_length.py:75` |  |
| `open_angled_ends` | func | `snapbend/flat/edit/angled_ends.py:93` | `opening` cut from the outline along the bend at every end of |
| `open_bends` | func | `snapbend/flat/edit/bend_openings.py:116` | `opening` cut on the bend line beside every cut of `find_near_cuts()`, or |
| `_order_chain` | func | `snapbend/rules/read_section.py:626` |  |
| `order_meta` | func | `snapbend/model/geometry.py:103` | I dati d'ordine di un generatore per `.meta` (MAP.md D96): il grado del |
| `_ordered` | func | `snapbend/flat/edit/bend_openings.py:280` |  |
| `_outer_ends` | func | `snapbend/flat/edit/angled_ends.py:138` | (bend, out, at, edge) for each end on the outline. Of the strokes of one bend |
| `_outer_without` | func | `snapbend/flat/edit/angled_ends.py:228` | A copy of the outer less `region`; ValueError if it is not a clean notch. |
| `_outline` | func | `snapbend/flat/edit/reliefs.py:119` | A copy of the outer with every cut of `work` in place. |
| `_overlaps` | func | `snapbend/core/panel.py:487` | Walls and lips of different sides that share some space once folded. |
| `PanelSide` | class | `snapbend/core/panel.py:63` | What is folded on one side of a `BentPanel`. |
| `part_around` | func | `snapbend/flat/edit/cutouts.py:79` | The part `ring` can be cut in: the smallest that holds it, an island |
| `part_fields` | func | `snapbend/flat/part_fields.py:42` | La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di |
| `_partner` | func | `snapbend/rules/read_section.py:476` | L'arco concentrico ad `arc` il cui raggio differisce dello spessore. |
| `_perimeter` | func | `snapbend/flat/detect.py:1070` |  |
| `_perp_distance` | func | `snapbend/rules/read_section.py:349` |  |
| `_piece_side` | func | `snapbend/flat/edit/change_length.py:79` |  |
| `_place` | func | `snapbend/flat/edit/tabs.py:92` | One tab from `boundary` at `at`, to the nearest other boundary of |
| `_point_fields` | func | `snapbend/flat/edit/change_length.py:187` | The point fields of an overlay item, moved: all by `share` when the |
| `_points_by_window` | func | `snapbend/flat/edit/tabs.py:112` | ({id(window): [(boundary, point)]}, unused): each caller's point goes to |
| `polar_point` | func | `snapbend/model/geometry.py:32` | Punto a coordinate polari (angolo in gradi). |
| `_primitive` | func | `snapbend/flat/edit/reliefs.py:105` | The topo primitive of an entity of `ReliefCut`. |
| `_probe_point` | func | `snapbend/flat/detect.py:1056` |  |
| `_projection_overlap` | func | `snapbend/rules/read_section.py:329` |  |
| `_promote_geometric_holes` | func | `snapbend/flat/detect.py:800` |  |
| `_proxy_pts` | func | `snapbend/flat/detect.py:74` | Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi. |
| `radius_from_v_opening` | func | `snapbend/rules/deduction.py:106` | Stima del raggio interno di piega in aria da una cava a V. |
| `_ray_point` | func | `snapbend/flat/edit/tabs.py:27` | Where the ray from the contour's centroid at `angle` (radians) leaves its |
| `_reach` | func | `snapbend/flat/edit/change_length.py:262` |  |
| `_read` | func | `snapbend/drawing/sections.py:75` | `read_section()` sugli spigoli del contorno; `None` se ha spigoli che |
| `_read` | func | `snapbend/flat/reliefs.py:151` |  |
| `read_section` | func | `snapbend/rules/read_section.py:190` |  |
| `_recover_centerline` | func | `snapbend/rules/read_section.py:397` | Returns (segments, angles, pure_arc_radius, pure_arc_angle_deg) - the |
| `_recover_from_one_face` | func | `snapbend/rules/read_section.py:504` | Mezzeria da UNA faccia (MAP.md D74), quando il contorno ha più della |
| `_RecoverError` | class | `snapbend/rules/read_section.py:393` |  |
| `_refuse` | func | `snapbend/flat/edit/change_length.py:116` |  |
| `_region` | func | `snapbend/flat/edit/angled_ends.py:208` | The closed ring to take away, from outside the part to the end of the opening. |
| `_release_touching_rings` | func | `snapbend/flat/detect.py:94` | An unlabeled `inner` made of straight sides alone that touches the outer is |
| `Relief` | class | `snapbend/core/relief.py:91` | The shape of a corner relief. A new shape says three things about itself: |
| `ReliefCorner` | class | `snapbend/core/relief.py:33` | A corner of the base between two walls, on the flat; `a` is the wall that |
| `ReliefCut` | class | `snapbend/core/relief.py:78` | start, end:         where the cut leaves the edge of wall `a` and meets that of `b` |
| `RenderContour` | class | `snapbend/flat/model/render.py:21` |  |
| `replace_contours` | func | `snapbend/flat/edit/common.py:42` | Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the |
| `replace_reliefs` | func | `snapbend/flat/edit/reliefs.py:26` | The relief at each corner of `find_reliefs()` taken out and `relief` cut in |
| `_resized` | func | `snapbend/model/corners.py:214` |  |
| `resolve_facet_bend` | func | `snapbend/core/bend.py:413` | Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla |
| `resolve_outer_diameter` | func | `snapbend/model/geometry.py:49` | Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81). |
| `resolve_seam_gap` | func | `snapbend/model/geometry.py:70` | Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo = |
| `_result_arcs` | func | `snapbend/flat/detect.py:765` | Ogni arco del risultato: ogni curva è contorno di un cluster o sta in |
| `ring` | func | `snapbend/flat/reliefs.py:67` | (segments, styles) of the outer, counter-clockwise; styles aligned, None |
| `_ring_entities` | func | `snapbend/core/panel.py:453` | The outer, from points and curves in order; a polygon if it has no curve. |
| `_round` | func | `snapbend/flat/edit/clearance.py:113` | One correction for every fixable gap; returns the bodies that moved. |
| `round_corners` | func | `snapbend/flat/edit/corners.py:37` | Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides. |
| `RoundRelief` | class | `snapbend/core/relief.py:127` | A disc on the crossing of the bend lines. `diameter=None`: as wide as the |
| `_samples` | func | `snapbend/flat/edit/change_length.py:70` |  |
| `samples` | func | `snapbend/flat/reliefs.py:80` | Points on `segment`, ends included; a line has only its ends. |
| `Section` | class | `snapbend/model/section.py:110` |  |
| `SectionBend` | class | `snapbend/rules/read_section.py:88` | Una piega letta da sola, senza camminare il profilo (MAP.md D74): una |
| `SectionReading` | class | `snapbend/rules/read_section.py:103` |  |
| `_sector_entities` | func | `snapbend/core/cone.py:82` | Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi). |
| `set_officina` | func | `snapbend/rules/officina.py:21` | Sceglie la cartella officina per questo programma; None la toglie. |
| `_settle` | func | `snapbend/flat/edit/clearance.py:159` | Rounds of `_round` until no gap can be widened, or a curve is pushed |
| `_shape` | func | `snapbend/flat/reliefs.py:224` | The shape whose border goes through every point of the cut. |
| `_shared_area` | func | `snapbend/core/panel.py:502` | Area common to two convex, counter-clockwise polygons. |
| `Sheet` | class | `snapbend/core/sheet.py:19` | thickness:   sheet thickness (mm) |
| `SheetThicknessTable` | class | `snapbend/rules/read_section.py:64` |  |
| `_shift_curve` | func | `snapbend/flat/edit/change_length.py:180` | A copy of `curve` translated whole by `share` times the move. |
| `_shift_rendered` | func | `snapbend/flat/edit/change_length.py:242` |  |
| `_shift_text` | func | `snapbend/flat/edit/change_length.py:252` | A text beyond the line moves whole, one in the removed strip by half. |
| `_shorten_chain` | func | `snapbend/flat/edit/change_length.py:121` | The segments of one curve with the strip removed; an edge wholly in |
| `_side` | func | `snapbend/rules/read_section.py:564` | +1 se `p` sta a sinistra della retta percorsa da start a end, -1 a destra. |
| `_sides` | func | `snapbend/flat/edit/corners.py:63` |  |
| `_span` | func | `snapbend/flat/edit/bend_openings.py:284` | Where a shapely shape begins and ends along the line. |
| `splice` | func | `snapbend/model/corners.py:114` | The ring `edges` with `joint` (the chamfer or the arc) in place of the |
| `_spliced` | func | `snapbend/flat/edit/corners.py:76` | A copy of `contour` with the corner cut; the cut takes the style of |
| `_spline_box` | func | `snapbend/flat/edit/clearance.py:80` | The box of the control points: it holds the curve (convex hull), which |
| `_split_into_sides` | func | `snapbend/rules/read_section.py:592` |  |
| `_split_islands` | func | `snapbend/flat/detect.py:184` | Un inner a profondità pari dentro un foro è materiale staccato: tagliato |
| `SquareRelief` | class | `snapbend/core/relief.py:160` | A square on the crossing, sides parallel to the bend lines (a rhombus where |
| `_stretch_chain` | func | `snapbend/flat/edit/change_length.py:158` | The segments of one curve made longer or shorter; styles kept aligned |
| `_stretch_contours` | func | `snapbend/flat/edit/change_length.py:237` | {id(old): new} for the contours of a cluster (`replace_contours`). |
| `_stretch_curve` | func | `snapbend/flat/edit/change_length.py:171` | A copy of `curve` (a topo curve or an overlay item) stretched. |
| `_stretch_item` | func | `snapbend/flat/edit/change_length.py:208` | One overlay item (a hole, a bend, an engraving, …) stretched. An open |
| `_style_of` | func | `snapbend/flat/edit/angled_ends.py:250` | The style of the edge `segment` is a piece of; a new edge takes that of the nearest. |
| `swap_xy` | func | `snapbend/model/geometry.py:119` | Riflette la geometria lungo la diagonale y=x (scambia gli assi X/Y) — il |
| `_sweep_deg` | func | `snapbend/rules/read_section.py:136` | Signed sweep from a0 to a1 in (-360, 360), positive when ccw. |
| `_tab_island` | func | `snapbend/flat/edit/tabs.py:77` | `count` tabs from `island` (an outer of `facing.inside`), at rays equally |
| `_tangent` | func | `snapbend/rules/read_section.py:571` | La retta tocca l'arco in un suo capo ed è perpendicolare al raggio lì. |
| `_thickness` | func | `snapbend/rules/read_section.py:255` |  |
| `tipo_cliente_coerente` | func | `snapbend/rules/deduction.py:475` | Controlla che una calibrazione mantenga la promessa del suo |
| `to_dxf` | func | `snapbend/io/dxf.py:86` | Scrive `flat` su file DXF via topo_dxf.to_dxf() — layer/colori coerenti |
| `to_json` | func | `snapbend/io/dxf.py:121` | Scrive su file il JSON del pezzo, dallo stesso Result in memoria che |
| `_to_loose` | func | `snapbend/flat/edit/tabs.py:145` | Island `island` is not a part: its outer, its inners and the closed |
| `to_topo_result` | func | `snapbend/io/dxf.py:41` | Traduce `flat` in un Result passando da topo.load_geometry() + |
| `_track_length` | func | `snapbend/flat/detect.py:84` | Lunghezza di una spezzata: somma delle corde. |
| `_translated` | func | `snapbend/flat/edit/bend_openings.py:251` |  |
| `trim_bending_lines` | func | `snapbend/flat/edit/trim.py:98` | Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure |
| `_turn_deg` | func | `snapbend/model/section.py:67` | Signed rotation relative to going straight (>0 = to the left). |
| `_unique` | func | `snapbend/flat/edit/bend_openings.py:302` |  |
| `_unit` | func | `snapbend/flat/reliefs.py:188` |  |
| `_unit` | func | `snapbend/model/section.py:72` |  |
| `_value` | func | `snapbend/flat/part_fields.py:38` |  |
| `void_items` | func | `snapbend/flat/edit/common.py:30` | (item of the cluster, its contour as `voids()` gives it). |
| `voids` | func | `snapbend/flat/edit/common.py:20` | The closed cuts inside the part: the inners at odd depth and the voids of |
| `_walk` | func | `snapbend/flat/edit/angled_ends.py:152` | The outline from `at`, forwards (`step` 1) or backwards, as points |
| `_Wall` | class | `snapbend/core/panel.py:315` | `start`, `end`: how far from its two outer corners the wall stops; the |
| `_wall_edge` | func | `snapbend/flat/reliefs.py:193` | The first straight edge, walking away from the base, that goes well |
| `_warn_open_hole` | func | `snapbend/flat/detect.py:546` | An open curve with a hole role is no hole: it stays in `loose`, with a |
| `_weights` | func | `snapbend/rules/read_section.py:380` | valore -> peso totale (o conteggio), i valori entro 1e-3 contano come uno. |
| `_widen_cluster` | func | `snapbend/flat/edit/clearance.py:208` |  |
| `widen_gaps` | func | `snapbend/flat/edit/clearance.py:248` | The gaps between the cuts of a part brought to at least `min_gap` mm by |
| `_windows` | func | `snapbend/flat/edit/tabs.py:40` | {island index: (host index, window)}: the island is a cluster whose outer |
| `_without_touching` | func | `snapbend/flat/edit/bend_openings.py:179` | `near` less the cuts an opening `width` wide would touch: moved onto the |
| `_write_entity` | func | `snapbend/flat/detect.py:1036` | I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è |
| `_write_flange_quotes` | func | `snapbend/io/dxf.py:332` |  |
| `_write_meta_block` | func | `snapbend/io/dxf.py:418` |  |
| `write_part_dxf` | func | `snapbend/io/dxf.py:207` | Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE |
| `_write_reference_lines` | func | `snapbend/io/dxf.py:426` | Disegna il contorno PIENO (prima del margine) — non solo due lati |
| `write_section_dxf` | func | `snapbend/io/dxf.py:169` | Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno |
| `_write_section_view_entities` | func | `snapbend/io/dxf.py:298` | Disegna la vista in sezione come linee/archi diretti, traslati di |
| `_write_text_lines` | func | `snapbend/io/dxf.py:402` |  |

## Duplicate names

Same name defined at module level in different modules. Not automatically a bug — but each one is either two implementations of one job (merge them) or two different jobs sharing a name (rename one).

| name | defined in |
|---|---|
| `_along` | `snapbend/flat/edit/angled_ends.py:204` · `snapbend/flat/edit/bend_openings.py:269` |
| `_bends` | `snapbend/flat/edit/reliefs.py:159` · `snapbend/rules/read_section.py:485` |
| `_check_clear` | `snapbend/flat/edit/corners.py:92` · `snapbend/flat/edit/reliefs.py:145` |
| `_joint` | `snapbend/flat/edit/corners.py:68` · `snapbend/model/corners.py:218` |
| `_read` | `snapbend/drawing/sections.py:75` · `snapbend/flat/reliefs.py:151` |
| `_unit` | `snapbend/flat/reliefs.py:188` · `snapbend/model/section.py:72` |

## Dependency rule

- `core` never imports `topo`, `topo_dxf`, `io`, `human_layer`, `flat`
- `model` never imports `topo`, `topo_dxf`, `human_layer`, `flat`
- `rules` never imports `topo`, `topo_dxf`, `io`, `human_layer`, `flat`
- every module never imports `topo.core`

`TYPE_CHECKING`-only imports count as violations here and must be verified by hand.

**Clean** — no violation found.

## By module

### `snapbend/` (root)

#### `snapbend/__init__.py` — 71 lines

_snapbend_

No module-level function or class.

### `snapbend/core/`

#### `snapbend/core/__init__.py` — 7 lines

_snapbend/core_

No module-level function or class.

#### `snapbend/core/bend.py` — 470 lines

_snapbend/core/bend.py_

- `estimate_k_factor(material: str, radius: float, thickness: float) -> float` — L85 — Stima un K-factor di partenza da materiale + rapporto R/T, secondo la
- **class** `Bend` — L105 — Una singola piega fra due flange consecutive.
  - methods: `from_included`, `bend_allowance`, `centerline_setback`, `outside_setback`, `inside_setback`
- **class** `BendResult` — L170 — Esito del calcolo di UNA piega dentro `BentProfile.develop()` (o di
  - methods: `to_dict`
- **class** `FlatFlange` — L204 — Una flangia di `BentProfile` sullo sviluppo (MAP.md D72).
  - methods: `position`
- `develop_chain(flanges: List[float], bends: List[Bend], *, thickness: float, calibration, material: str) -> Tuple[List[BendResult], List[FlatFlange]]` — L258 — A row of flanges (centerline lengths) joined by bends, laid flat: the
- **class** `BentProfile(Sheet)` — L331 — Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe.
  - methods: `develop`
- `resolve_facet_bend(calibration, thickness: float, angle_deg: float, explicit_radius: Optional[float], explicit_k: Optional[float], material: str)` — L413 — Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla

#### `snapbend/core/cone.py` — 381 lines

_snapbend/core/cone.py_

- `_sector_entities(r_inner: float, r_outer: float, angle: float, role: str=None) -> list` — L82 — Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi).
- `_faceted_sector_outline(r_inner: float, r_outer: float, vertex_angles: list, role: str) -> list` — L107 — Perimetro del settore sfaccettato fra i vertici dati: N corde esterne, un
- **class** `Cone(Sheet)` — L145
  - methods: `develop`, `_develop_smooth`, `_develop_faceted`

#### `snapbend/core/cylinder.py` — 260 lines

_snapbend/core/cylinder.py_

- **class** `Cylinder(Sheet)` — L82
  - methods: `develop`, `_faceted_width_and_bends`

#### `snapbend/core/panel.py` — 554 lines

_snapbend/core/panel.py_

- **class** `FlatSheet(Sheet)` — L36 — A sheet with no bends. `outline`: its corners in order, either way round.
  - methods: `_check`, `_meta`, `develop`
- **class** `PanelSide` — L63 — What is folded on one side of a `BentPanel`.
- **class** `FlatSide` — L81 — A side of a `BentPanel` on the flat pattern.
  - methods: `point`
- **class** `BentPanel(FlatSheet)` — L110 — outline: the base, convex, its sides at centerline like the flanges of
  - methods: `from_external`, `box`, `develop`, `_walls`, `_corner`
- **class** `_LipLimit` — L298 — How far from the corner a lip stops, at each depth from the outer face:
  - methods: `turn`
- **class** `_Wall` — L315 — `start`, `end`: how far from its two outer corners the wall stops; the
  - methods: `bent`, `outward`, `fold`, `lip`, `at`, `zone`, `lip_depths`, `outline`, `_check_lip`, `solids`
- `_lip_limit(wall: _Wall, other: _Wall, angle: float, least: float, thickness: float, short_margin: float, slack: float) -> _LipLimit` — L396 — Where the lip of `wall` stops at its corner with `other`: never nearer than
- **class** `_Corner` — L420
  - methods: `of`, `tokens`
- `_check_room(wall: _Wall, here: _Corner, after: _Corner) -> None` — L441 — The two corners leave some wall between them, and the reliefs stop
- `_ring_entities(ring: List[Any]) -> List[Dict[str, Any]]` — L453 — The outer, from points and curves in order; a polygon if it has no curve.
- `_overlaps(walls: List[_Wall], thickness: float) -> List[str]` — L487 — Walls and lips of different sides that share some space once folded.
- `_shared_area(a: List[Point], b: List[Point]) -> float` — L502 — Area common to two convex, counter-clockwise polygons.
- `_area(points: Sequence[Point]) -> float` — L529 — Signed: positive counter-clockwise.
- `_meet(p: Point, d: Point, q: Point, e: Point) -> Point` — L534 — Where the line through `p` along `d` meets the one through `q` along `e`.
- `_offset(points: Sequence[Point], distances: Sequence[float]) -> List[Point]` — L540 — Each side moved to its left by its own distance.

#### `snapbend/core/relief.py` — 271 lines

_snapbend/core/relief.py_

- `along(p: Point, direction: Point, distance: float) -> Point` — L20
- `dot(a: Point, b: Point) -> float` — L24
- `minus(a: Point, b: Point) -> Point` — L28
- **class** `ReliefCorner` — L33 — A corner of the base between two walls, on the flat; `a` is the wall that
  - methods: `known`, `outward`, `half_angle`
- **class** `ReliefCut` — L78 — start, end:         where the cut leaves the edge of wall `a` and meets that of `b`
- **class** `Relief(ABC)` — L91 — The shape of a corner relief. A new shape says three things about itself:
  - methods: `contains`, `_exit`, `_border`, `cut`
- `_check_sizes(**sizes: Optional[float]) -> None` — L120
- **class** `RoundRelief(Relief)` — L127 — A disc on the crossing of the bend lines. `diameter=None`: as wide as the
  - methods: `_radius`, `contains`, `_exit`, `_border`
- **class** `SquareRelief(Relief)` — L160 — A square on the crossing, sides parallel to the bend lines (a rhombus where
  - methods: `_offsets`, `_half`, `contains`, `_exit`, `_border`
- **class** `OblongRelief(Relief)` — L211 — A parabola on the bisector: tip in the base, open towards the corner. It
  - methods: `_depth`, `_local`, `_from_tip`, `_opening`, `contains`, `_exit`, `_border`

#### `snapbend/core/sheet.py` — 49 lines

_snapbend/core/sheet.py_

- **class** `Sheet(ABC)` — L19 — thickness:   sheet thickness (mm)
  - methods: `develop`, `_resolved_calibration`, `_order_meta`

#### `snapbend/core/stretch.py` — 94 lines

_snapbend/core/stretch.py_

- **class** `BendStretch` — L24 — One bend of a stretch: its angle, the length it adds (mm), the K
- `bend_stretch(angles_deg: Sequence[float], thickness: float, *, total: Optional[float]=None, delta_k: Optional[Sequence[float]]=None, k: Optional[Sequence[Optional[float]]]=None) -> List[BendStretch]` — L34 — The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98).

### `snapbend/drawing/`

#### `snapbend/drawing/__init__.py` — 13 lines

_snapbend/drawing/__init__.py_

No module-level function or class.

#### `snapbend/drawing/sections.py` — 98 lines

_snapbend/drawing/sections.py_

- **class** `DrawnSection` — L31 — Una sezione di lamiera trovata nella tavola.
- `find_sections(result: topo.Result, table: Optional[SheetThicknessTable]=None) -> List[DrawnSection]` — L44 — Tutti i contorni chiusi di `result` che `read_section()` dice lamiera
- `_contours(result: topo.Result) -> List[tuple]` — L59 — (contorno, cluster_ref) per ogni outer, inner e curva chiusa in loose.
- `_read(contour: ClosedContour, table: SheetThicknessTable) -> Optional[SectionReading]` — L75 — `read_section()` sugli spigoli del contorno; `None` se ha spigoli che
- `_entity(seg) -> Optional[dict]` — L87 — Segmento nativo di topo -> entità dello schema di `read_section()`

### `snapbend/flat/`

#### `snapbend/flat/__init__.py` — 44 lines

_snapbend/flat/__init__.py_

No module-level function or class.

#### `snapbend/flat/detect.py` — 1134 lines

_snapbend/flat/detect.py_

- `_normalize_features(features) -> frozenset` — L57 — Normalizza l'argomento `features` di detect_flat() in un set di stringhe.
- `_proxy_pts(proxy) -> list` — L74 — Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi.
- `_chord_angle_deg(start, end) -> float` — L79 — Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso).
- `_track_length(pts: list) -> float` — L84 — Lunghezza di una spezzata: somma delle corde.
- `_release_touching_rings(result: topo.Result) -> None` — L94 — An unlabeled `inner` made of straight sides alone that touches the outer is
- `_mark_crossing_holes(result: topo.Result) -> None` — L122 — A circle across the edge of a larger part, half in and half out, is a hole
- `_is_countersink_bottom(inner, max_drill_diameter: float) -> bool` — L168 — L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al
- `_split_islands(result: topo.Result, max_drill_diameter: float) -> None` — L184 — Un inner a profondità pari dentro un foro è materiale staccato: tagliato
- `_mark_invalid_inners(result: topo.Result, min_distance: Optional[float]) -> None` — L234 — An unlabeled `inner` that touches the outer, or is closer to it than
- `detect_flat(doc: topo.Document, features=None, *, max_gap: Optional[float]=None, label: str='', source_file: str='', max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None) -> topo.Result` — L305 — Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo:
- `_merge_engrave_copies(doc: topo.Document) -> topo.Document` — L364 — Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno
- `_detect_in_result(result: topo.Result, features, *, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None) -> topo.Result` — L380 — Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna.
- `_drop_hole_copies(result: topo.Result) -> None` — L407 — A circle given twice is one contour in `faces()`, with the copy in
- `_in_void(cluster: topo.Cluster, point) -> bool` — L430 — Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio,
- `_count_bends(cluster: topo.Cluster, bending_lines: list) -> int` — L445 — Colpi di piega (non tratti). Due tratti sulla stessa retta sono UNA piega
- `describe_features(cluster: topo.Cluster) -> dict` — L473 — Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe
- `_bend_strokes(proxy, result: topo.Result) -> list` — L516 — Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento:
- `_warn_open_hole(curve, result: topo.Result) -> None` — L546 — An open curve with a hole role is no hole: it stays in `loose`, with a
- `_detect_labeled(result: topo.Result) -> None` — L561
- `_bending_line(cluster, start, end, length, source='geometric')` — L682
- `_detect_bending(result: topo.Result, bending_tolerance: float=1.0) -> None` — L695 — Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di
- `_detect_holes(result: topo.Result, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD) -> None` — L749 — Lane geometrica: promuove a `Hole` i contorni interni circolari.
- `_result_arcs(result: topo.Result) -> list[topo.primitives.CircleSeg]` — L765 — Ogni arco del risultato: ogni curva è contorno di un cluster o sta in
- `_circle(contour) -> tuple[Optional[float], Optional[tuple]]` — L778 — (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`,
- `_circular_inners(cluster: topo.Cluster) -> list` — L788 — (contour, diameter, center) per ogni inner geometricamente circolare.
- `_promote_geometric_holes(cluster: topo.Cluster, arcs: list[topo.primitives.CircleSeg], max_drill_diameter: float) -> None` — L800
- `_hole_from_contour(contour, diameter, center, *, hole_type, confidence, geometric_hint='', outer_diameter=None)` — L860
- `_labeled_hole_from_contour(contour)` — L877 — `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`.
- `_detect_engrave(result: topo.Result, engrave_tolerance: float=1.0) -> None` — L899 — Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA.
- `_engraving_from_open(proxy, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L922
- `_engraving_from_closed(curve, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L937
- `_handle_engrave_open(proxy: topo.model.OpenCurve, result: topo.Result) -> bool` — L952 — Una traccia engrave aperta va al cluster che la contiene
- `_handle_engrave_closed_loose(proxy, result: topo.Result) -> bool` — L968 — Come _handle_engrave_open ma per una traccia engrave già chiusa
- `_handle_engrave_closed(inner, cluster: topo.Cluster) -> None` — L981
- `_belongs_to_cluster(ce: ClassifiedEntity, cluster: topo.Cluster) -> bool` — L993 — Un'entità aperta (marking/bending) appartiene al cluster se la sua
- `_assign_to_part(ce: ClassifiedEntity, result: topo.Result) -> bool` — L1008 — Scrive `ce` nel cluster che la contiene; False se nessuno la contiene:
- `_write_entity(ce: ClassifiedEntity, cluster: topo.Cluster) -> None` — L1036 — I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è
- `_probe_point(ce: ClassifiedEntity) -> Optional[tuple]` — L1056
- `_centroid(curve) -> Optional[tuple]` — L1062 — Baricentro esatto della curva chiusa; None se non racchiude area.
- `_perimeter(curve) -> float` — L1070
- `_extract_data(proxy: topo.model.OpenCurve, work_type: str) -> dict` — L1074
- `_extract_data_from_source(work_type: str, curve) -> dict` — L1107 — Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti.
- `_bending_line_from_data(data: dict, cluster_label: str) -> BendingLine` — L1122

#### `snapbend/flat/edit/__init__.py` — 17 lines

_snapbend/flat/edit/__init__.py_

No module-level function or class.

#### `snapbend/flat/edit/angled_ends.py` — 253 lines

_snapbend/flat/edit/angled_ends.py_

- **class** `AngledEnd` — L38 — An end of a bend where the outline does not go straight across.
- `find_angled_ends(result: topo.Result, *, thickness: float, calibration: Union[Calibration, str]='default', v_opening: Optional[float]=None) -> List[AngledEnd]` — L58 — Every end of a bend where the angle of the outline is not 180° and a side
- `open_angled_ends(result: topo.Result, opening: Optional[BendOpening]=None, *, thickness: float, calibration: Union[Calibration, str]='default', v_opening: Optional[float]=None, at: Optional[Sequence[AngledEnd]]=None) -> topo.Result` — L93 — `opening` cut from the outline along the bend at every end of
- `_outer_ends(cluster: topo.Cluster, segments: list) -> List[tuple]` — L138 — (bend, out, at, edge) for each end on the outline. Of the strokes of one bend
- `_walk(segments: list, index: int, at: Point, out: Point, step: int) -> List[Point]` — L152 — The outline from `at`, forwards (`step` 1) or backwards, as points
- `_nearest(piece: List[Point], at: Point) -> int` — L171 — The stretch of the polyline `piece` that `at` lies on.
- `_clipped(walk: List[Point], half: float) -> Tuple[Point, ...]` — L179 — `walk` up to where it is `half` off the bend, or to an edge that runs along
- `_angle(sides) -> float` — L197 — The angle of the material between the two sides, the outline counter-clockwise.
- `_along(p: Point, direction: Point, by: float) -> Point` — L204
- `_region(end: AngledEnd, opening: BendOpening, width: float) -> list` — L208 — The closed ring to take away, from outside the part to the end of the opening.
- `_outer_without(cluster: topo.Cluster, region: list)` — L228 — A copy of the outer less `region`; ValueError if it is not a clean notch.
- `_style_of(segment, old: list, styles: list)` — L250 — The style of the edge `segment` is a piece of; a new edge takes that of the nearest.

#### `snapbend/flat/edit/bend_openings.py` — 303 lines

_snapbend/flat/edit/bend_openings.py_

- **class** `BendOpening` — L34 — The opening cut on a bend line, centred on it.
- **class** `NearCut` — L59 — A cut too near a bend.
- `find_near_cuts(result: topo.Result, *, thickness: float, calibration: Union[Calibration, str]='default', angle_deg: float=90.0, material: str='acciaio', min_distance: Optional[float]=None) -> List[NearCut]` — L75 — Every hole or inner contour nearer than `min_distance` to a bend line of its
- `open_bends(result: topo.Result, opening: Optional[BendOpening]=None, *, thickness: float, calibration: Union[Calibration, str]='default', angle_deg: float=90.0, material: str='acciaio', min_distance: Optional[float]=None, at: Optional[Sequence[NearCut]]=None, move_touching: bool=False) -> topo.Result` — L116 — `opening` cut on the bend line beside every cut of `find_near_cuts()`, or
- `cut_bends(cluster: topo.Cluster, ring: list) -> None` — L174
- `_without_touching(result: topo.Result, near: List[NearCut], width: float, move: bool) -> List[NearCut]` — L179 — `near` less the cuts an opening `width` wide would touch: moved onto the
- `_follow(n: NearCut, moved: dict) -> NearCut` — L208 — `n` measured again if its cut was moved, for another bend.
- `_contour_of(n: NearCut)` — L219
- `_move(result: topo.Result, n: NearCut, contour, by: Tuple[float, float])` — L223 — The cut of `n` translated in its cluster; ValueError, nothing touched, if
- `_translated(curve, by: Tuple[float, float])` — L251
- `load_calibration(calibration: Union[Calibration, str]) -> Calibration` — L258
- `_contour(shape: str, axis: BendingLine, lo: float, hi: float, width: float) -> list` — L262
- `_along(axis: BendingLine, point) -> float` — L269
- `_at(axis: BendingLine, t: float) -> Tuple[float, float]` — L274
- `_ordered(a: float, b: float) -> Span` — L280
- `_span(axis: BendingLine, shape) -> Span` — L284 — Where a shapely shape begins and ends along the line.
- `_joined(spans: List[Span], gap: float) -> List[Span]` — L291 — The spans in order, those with less than `gap` between them made one.
- `_unique(items: list) -> list` — L302

#### `snapbend/flat/edit/change_length.py` — 328 lines

_snapbend/flat/edit/change_length.py_

- **class** `_Line` — L32 — The cut line, its left normal and the move of what lies beyond it.
  - methods: `__init__`, `side`, `strip`, `move`, `move_point`
- `_samples(seg) -> List[Point]` — L70
- `_on_line(seg, line: _Line, tolerance: float=_ON_LINE) -> bool` — L75
- `_piece_side(seg, line: _Line) -> int` — L79
- `_is_across(seg, line: _Line) -> bool` — L84 — A straight segment perpendicular to the line: over the width of the
- `_in_strip(seg, line: _Line, strip: list) -> bool` — L95 — `seg` enters the strip to remove (touching its border is not entering).
- `_folds(a, b, line: _Line) -> bool` — L103 — Two edges along the line that run back on each other.
- `_refuse(at: Point, line: _Line)` — L116
- `_shorten_chain(segments: list, styles: list, line: _Line, strip: list, closed: bool) -> Tuple[list, list]` — L121 — The segments of one curve with the strip removed; an edge wholly in
- `_lengthened(segments: list, line: _Line) -> list` — L152 — topo's pieces of one curve cut on the line, moved and bridged.
- `_stretch_chain(segments: list, styles: list, line: _Line, strip: list, closed: bool) -> Tuple[list, list]` — L158 — The segments of one curve made longer or shorter; styles kept aligned
- `_stretch_curve(curve, line: _Line, strip: list, closed: bool, **fields)` — L171 — A copy of `curve` (a topo curve or an overlay item) stretched.
- `_shift_curve(curve, line: _Line, share: float, **fields)` — L180 — A copy of `curve` translated whole by `share` times the move.
- `_point_fields(item, line: _Line, share: Optional[float]) -> dict` — L187 — The point fields of an overlay item, moved: all by `share` when the
- `_stretch_item(item, line: _Line, strip: list)` — L208 — One overlay item (a hole, a bend, an engraving, …) stretched. An open
- `_stretch_contours(contours: Iterable, line: _Line, strip: list) -> dict` — L237 — {id(old): new} for the contours of a cluster (`replace_contours`).
- `_shift_rendered(rendered, line: _Line, share: float)` — L242
- `_shift_text(text, line: _Line)` — L252 — A text beyond the line moves whole, one in the removed strip by half.
- `_reach(result: topo.Result, line: _Line) -> float` — L262
- `change_length(result: topo.Result, start: Point, end: Point, by: float) -> topo.Result` — L275 — The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across

#### `snapbend/flat/edit/clearance.py` — 276 lines

_snapbend/flat/edit/clearance.py_

- **class** `_Body` — L33 — One closed boundary of a cluster; only a free-form one is deformed.
- `_is_free_form(segments: list) -> bool` — L40 — Every primitive is a clamped non-rational B-spline: a figure that can be
- `_basis(seg: topo.primitives.BSplineSeg, t: float) -> List[Tuple[int, float]]` — L49 — (index, N_i(t)) for the p+1 control points that move the point at `t`.
- `_joints(segments: list) -> Dict[Tuple[int, int], Tuple[int, int]]` — L65 — Control points that are the same point of the ring: the last of a
- `_spline_box(segments: list) -> Tuple[float, float, float, float]` — L80 — The box of the control points: it holds the curve (convex hull), which
- `_apart(a: tuple, b: tuple) -> float` — L88 — Distance between two boxes (0 when they overlap).
- `_longest(requests: dict, key, v: Vector) -> None` — L95
- `_measure(bodies: List[_Body], i: int, j: int, min_gap: float) -> list` — L100
- `_fixable(bodies: List[_Body], i: int, j: int, g) -> bool` — L107 — A gap is widened only if a free-form curve can move: a crossing has no
- `_round(bodies: List[_Body], found: Dict[Tuple[int, int], list], min_gap: float) -> Set[int]` — L113 — One correction for every fixable gap; returns the bodies that moved.
- `_displacement(body: _Body) -> float` — L153 — The largest move of a control point.
- `_settle(bodies: List[_Body], boxes: list, min_gap: float) -> Tuple[Set[int], dict, dict]` — L159 — Rounds of `_round` until no gap can be widened, or a curve is pushed
- `_narrowest(found: dict, body: int, min_gap: float) -> float` — L198 — The narrowest gap of `body` in `found`, `min_gap` if it has none.
- `_nesting(shapes: list, b: int) -> list` — L203 — What lies inside what, between shape `b` and every other.
- `_widen_cluster(result: topo.Result, cluster, min_gap: float) -> None` — L208
- `widen_gaps(result: topo.Result, min_gap: float) -> topo.Result` — L248 — The gaps between the cuts of a part brought to at least `min_gap` mm by

#### `snapbend/flat/edit/common.py` — 53 lines

_snapbend/flat/edit/common.py_

- `check_positive(function: str, name: str, value) -> None` — L15
- `voids(cluster: topo.Cluster) -> List[topo.model.ClosedCurve]` — L20 — The closed cuts inside the part: the inners at odd depth and the voids of
- `void_items(cluster: topo.Cluster) -> List[Tuple[object, topo.model.ClosedCurve]]` — L30 — (item of the cluster, its contour as `voids()` gives it).
- `replace_contours(cluster: topo.Cluster, new: Dict[int, topo.Contour]) -> None` — L42 — Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the

#### `snapbend/flat/edit/corners.py` — 110 lines

_snapbend/flat/edit/corners.py_

- `chamfer_corners(result: topo.Result, size: float, corners: Sequence[Point]) -> topo.Result` — L23 — Chamfers the given corners, `size` mm along each of the two sides. A corner
- `round_corners(result: topo.Result, radius: float, corners: Sequence[Point]) -> topo.Result` — L37 — Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides.
- `_cut(result: topo.Result, size: float, corners: Sequence[Point], rounded: bool) -> topo.Result` — L42
- `_sides(contour) -> List[Optional[Tuple[Point, Point]]]` — L63
- `_joint(cut: CornerCut)` — L68
- `_spliced(contour, cut: CornerCut, joint)` — L76 — A copy of `contour` with the corner cut; the cut takes the style of
- `_check_clear(result: topo.Result, original, contour, cut: CornerCut, joint) -> None` — L92 — Nothing else is drawn in the corner cut off: no other cut, no other part,

#### `snapbend/flat/edit/cutouts.py` — 97 lines

_snapbend/flat/edit/cutouts.py_

- `add_hole(result: topo.Result, center: Tuple[float, float], diameter: float) -> topo.Result` — L23 — A round hole added to the part that has `center` on its material. It is a
- `add_inner(result: topo.Result, contour: Sequence) -> topo.Result` — L47 — One closed inner contour added to the part it lies in. `contour` is a list
- `part_around(result: topo.Result, ring, what: str, ignore=None) -> topo.Cluster` — L79 — The part `ring` can be cut in: the smallest that holds it, an island

#### `snapbend/flat/edit/reliefs.py` — 173 lines

_snapbend/flat/edit/reliefs.py_

- `replace_reliefs(result: topo.Result, relief: Union[Relief, ReliefRule], *, thickness: Optional[float]=None) -> topo.Result` — L26 — The relief at each corner of `find_reliefs()` taken out and `relief` cut in
- `_freed(found: CornerRelief, cut: ReliefCut, where: str) -> list` — L82
- `_on_bisector(found: CornerRelief, cut: ReliefCut) -> list` — L96
- `_primitive(entity: dict)` — L105 — The topo primitive of an entity of `ReliefCut`.
- `_outline(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]])` — L119 — A copy of the outer with every cut of `work` in place.
- `_check_clear(result: topo.Result, cluster: topo.Cluster, contour) -> None` — L145 — What the new outline adds or takes away has no other cut and no other part in it.
- `_bends(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]]) -> list` — L159 — The bend lines of the cluster, each brought to the border of the new cuts.

#### `snapbend/flat/edit/tabs.py` — 299 lines

_snapbend/flat/edit/tabs.py_

- `_ray_point(contour, angle: float) -> Optional[Tuple[float, float]]` — L27 — Where the ray from the contour's centroid at `angle` (radians) leaves its
- `_windows(result: topo.Result) -> Dict[int, Tuple[int, object]]` — L40 — {island index: (host index, window)}: the island is a cluster whose outer
- `_level(k: int, windows: Dict[int, Tuple[int, object]]) -> int` — L60 — How many windows contain island `k`: deeper islands are merged first.
- `_holds_at(item: Link, island, at, width: float) -> bool` — L68 — `item` already touches `island` within `2 * width` of `at`.
- `_tab_island(facing: Facing, island, count: int, width: float, placed: List[Link], warnings: list, name: str, skip: set) -> None` — L77 — `count` tabs from `island` (an outer of `facing.inside`), at rays equally
- `_distance(contour, at) -> float` — L88
- `_place(facing: Facing, boundary, at, width: float, placed: List[Link], warnings: list, name: str, skip: set=frozenset()) -> None` — L92 — One tab from `boundary` at `at`, to the nearest other boundary of
- `_points_by_window(facings: Dict[int, Facing], points: Sequence, width: float) -> Tuple[Dict[int, list], list]` — L112 — ({id(window): [(boundary, point)]}, unused): each caller's point goes to
- `_connected(links: List[Link], owner: Dict[int, int], root: int) -> set` — L129 — The clusters joined to `root` by a chain of `links`; `owner` maps each
- `_to_loose(result: topo.Result, host: int, island: int) -> None` — L145 — Island `island` is not a part: its outer, its inners and the closed
- `_merge(result: topo.Result, host: int, island: int) -> None` — L164 — Island `island` becomes material of `host`: its inners, overlay, loose
- `add_tabs(result: topo.Result, width: float=2.0, count: int=4, min_size: float=1.0, points: Optional[Sequence[Tuple[float, float]]]=None, small_to_loose: bool=False) -> topo.Result` — L178 — Tabs between every island and its window (MAP.md D93): an island is a

#### `snapbend/flat/edit/trim.py` — 116 lines

_snapbend/flat/edit/trim.py_

- **class** `DashPattern` — L25 — Misure del tratteggio di una piega: `head` sul primo capo, `tail`
- `cut_bend(bend: BendingLine, ring: list, keep: str) -> List[BendingLine]` — L41 — The pieces of `bend` "inside" or "outside" the closed `ring`, one
- `clip_bending_lines(result: topo.Result) -> topo.Result` — L57 — Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del
- `trim_bending_lines(result: topo.Result, pattern: Union[DashPattern, DashRule]) -> topo.Result` — L98 — Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure

#### `snapbend/flat/holes.py` — 32 lines

_snapbend/flat/holes.py_

- `is_threaded_hole(center: Tuple[float, float], radius: float, all_arcs: list[topo.primitives.CircleSeg], tolerance_center: float=1.0, angle_tolerance: float=35.0, max_radius_ratio: float=THREADED_ARC_MAX_RADIUS_RATIO) -> bool` — L17 — True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance``

#### `snapbend/flat/model/__init__.py` — 36 lines

_snapbend/flat/model/__init__.py_

No module-level function or class.

#### `snapbend/flat/model/bending_line.py` — 59 lines

_snapbend/flat/model/bending_line.py_

- **class** `BendingLine(topo.model.OpenCurve)` — L22
  - methods: `contours`, `to_dict`

#### `snapbend/flat/model/classified.py` — 33 lines

_snapbend/flat/model/classified.py_

- **class** `ClassifiedEntity` — L14 — Risultato della classificazione di una entità da detect_flat().

#### `snapbend/flat/model/engraving.py` — 57 lines

_snapbend/flat/model/engraving.py_

- **class** `Engraving(topo.model.OpenCurve)` — L29
  - methods: `contours`, `to_dict`

#### `snapbend/flat/model/hole.py` — 67 lines

_snapbend/flat/model/hole.py_

- **class** `Hole(topo.model.ClosedCurve)` — L28
  - methods: `is_void`, `contours`, `to_dict`

#### `snapbend/flat/model/invalid.py` — 47 lines

_snapbend/flat/model/invalid.py_

- **class** `Invalid(topo.model.ClosedCurve)` — L23
  - methods: `is_void`, `contours`, `to_dict`

#### `snapbend/flat/model/render.py` — 24 lines

_snapbend/flat/model/render.py_

- **class** `RenderContour` — L21

#### `snapbend/flat/part_fields.py` — 99 lines

_snapbend/flat/part_fields.py_

- `_value(value: PerPart, cluster: topo.Cluster)` — L38
- `part_fields(*, grade: PerPart=NOT_AVAILABLE, thickness_mm: PerPart=NOT_AVAILABLE, quantity: PerPart=1, extra: Optional[Union[dict, Callable[[topo.Cluster], dict]]]=None) -> Callable[[topo.Cluster], dict]` — L42 — La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di

#### `snapbend/flat/reliefs.py` — 239 lines

_snapbend/flat/reliefs.py_

- **class** `CornerRelief` — L28 — A corner of the base between two bends, counter-clockwise: `bend_a` stops
  - methods: `is_sharp`
- **class** `_BendEnd` — L58 — Where a bend line, going `out`, meets the outline: on edge `index` of the ring.
- `ring(cluster: topo.Cluster) -> Tuple[list, list]` — L67 — (segments, styles) of the outer, counter-clockwise; styles aligned, None
- `samples(segment, pieces: int=16) -> List[Point]` — L80 — Points on `segment`, ends included; a line has only its ends.
- `find_reliefs(result: topo.Result) -> List[CornerRelief]` — L88 — Every corner where two bends of a part meet, with the relief drawn there.
- `bend_ends(bend: BendingLine, segments: list) -> List[_BendEnd]` — L116 — The two ends of the bend carried onto the outline; an end that never
- `_crossing(a: _BendEnd, b: _BendEnd) -> Optional[Point]` — L137 — Where the two lines meet, if it is ahead of both and the base is on the
- `_read(cluster, segments: list, a: _BendEnd, b: _BendEnd, crossing: Point) -> CornerRelief` — L151
- `_unit(p: Point, q: Point) -> Point` — L188
- `_wall_edge(segments: list, index: int, step: int, crossing: Point, reach: float) -> Optional[int]` — L193 — The first straight edge, walking away from the base, that goes well
- `_foot(near: Point, out: Point, crossing: Point, bend_out: Point) -> Optional[Point]` — L206 — Where the line of a wall edge crosses the bend line of its wall; None if
- `_depth(cut: list, corner: ReliefCorner, reach: float) -> float` — L216 — From the crossing to the cut along the bisector, into the base.
- `_shape(cut: list, corner: ReliefCorner, depth: float, on_a: Point) -> Optional[Relief]` — L224 — The shape whose border goes through every point of the cut.

#### `snapbend/flat/roles.py` — 102 lines

_snapbend/flat/roles.py_

- `is_structural(role) -> bool` — L71 — Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/

#### `snapbend/flat/thresholds.py` — 29 lines

_snapbend/flat/thresholds.py_

No module-level function or class.

#### `snapbend/flat/topo_gaps.py` — 42 lines

_snapbend/flat/topo_gaps.py_

- `near(a, b, limit: float=TOUCH) -> Optional[topo.geometry.Gap]` — L18 — The `topo.geometry.gap` between the borders of two closed contours if it is
- `drop_clusters(result: topo.Result, gone: set) -> None` — L31 — Removes the clusters in `gone` and renumbers every `cluster_ref`.

### `snapbend/` (root)

#### `snapbend/human_layer.py` — 96 lines

_snapbend/human_layer.py_

- `develop_from_external_flanges(external_flanges: List[float], bends: List[Bend], thickness: float, width: float, calibration: Optional[object]=None, material: str='acciaio', orientation: str='horizontal', label: str='bent_profile') -> FlatGeometry` — L35 — Come `BentProfile.develop()`, ma `external_flanges` sono quote
- `export_part(section: 'Section', width: float, path: str, calibration: Optional[object]=None, include_section: bool=False, include_header: bool=False, margin: float=20.0)` — L66 — Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32):

### `snapbend/io/`

#### `snapbend/io/__init__.py` — 6 lines

_snapbend/io_

No module-level function or class.

#### `snapbend/io/dxf.py` — 461 lines

_snapbend/io/dxf.py_

- `_load_entities(entities: list, source_path: str)` — L26 — `topo.load_geometry(entities)`, and the entities of type "parabola" it does
- `to_topo_result(flat: 'FlatGeometry')` — L41 — Traduce `flat` in un Result passando da topo.load_geometry() +
- `to_dxf(flat: 'FlatGeometry', path: str, annotate: bool=True, show_margin_reference: bool=False)` — L86 — Scrive `flat` su file DXF via topo_dxf.to_dxf() — layer/colori coerenti
- `to_json(flat: 'FlatGeometry', path: str, grade: Optional[str]=None, quantity: Optional[int]=None, extra=None)` — L121 — Scrive su file il JSON del pezzo, dallo stesso Result in memoria che
- `write_section_dxf(section: 'Section', quotes: List['FlangeQuote'], path: str, quote_clearance: float=8.0, annotate: bool=True)` — L169 — Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno
- `write_part_dxf(flat: 'FlatGeometry', path: str, section_flat: Optional['FlatGeometry']=None, quotes: Optional[List['FlangeQuote']]=None, thickness: Optional[float]=None, include_header: bool=False, quote_clearance: float=8.0, margin: float=20.0)` — L207 — Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE
- `_entities_bbox(entities: List[Dict[str, Any]])` — L276 — Bbox degli entity grezzi (linee/archi, schema `FlatGeometry.entities`)
- `_write_section_view_entities(doc_out, entities: List[Dict[str, Any]], dx: float, dy: float, layer: str='SectionView') -> None` — L298 — Disegna la vista in sezione come linee/archi diretti, traslati di
- `_write_flange_quotes(doc_out, quotes: List['FlangeQuote'], thickness: float, clearance: float) -> None` — L332
- `_meta_lines(label: str, meta: Dict[str, Any], bends: Optional[List[Any]]=None) -> List[str]` — L369
- `_bend_lines(bends: List[Any]) -> List[str]` — L379 — Una riga per piega nell'header — gli stessi numeri che dice
- `_write_text_lines(doc_out, lines: List[str], x0: float, y0: float, layer: str='Notes') -> None` — L402
- `_write_meta_block(doc_out, result, label: str, meta: Dict[str, Any], bends: Optional[List[Any]]=None) -> None` — L418
- `_write_reference_lines(doc_out, reference_entities: List[Dict[str, Any]]) -> None` — L426 — Disegna il contorno PIENO (prima del margine) — non solo due lati

### `snapbend/model/`

#### `snapbend/model/__init__.py` — 6 lines

_snapbend/model_

No module-level function or class.

#### `snapbend/model/corners.py` — 240 lines

_snapbend/model/corners.py_

- **class** `CornerArc` — L29 — Angles in degrees, as in the "arc" of `FlatGeometry.entities`.
- **class** `CornerCut` — L39 — The cut of one corner of a ring that runs head to tail.
- `has_corner(sides: Sequence[Optional[Side]], corner: Point) -> bool` — L59 — `corner` is where a straight side ends and the next one starts.
- `cut_corner(sides: Sequence[Optional[Side]], corner: Point, size: float, rounded: bool, bends: Sequence[Side]=()) -> CornerCut` — L64 — The cut at `corner` of a closed ring: a chamfer with legs `size`, or an arc of
- `splice(edges: Sequence[Any], cut: CornerCut, joint: Any, resized: Callable[[Any, Optional[Point], Optional[Point]], Any]) -> List[Any]` — L114 — The ring `edges` with `joint` (the chamfer or the arc) in place of the
- `check_size(size: float) -> None` — L133
- `_find(sides: Sequence[Optional[Side]], corner: Point) -> Optional[Tuple[int, int]]` — L138
- `_enters(bend: Side, p: Point, a: Point, b: Point, cross: float, setback: float) -> bool` — L146 — `bend` has a stretch, or an end on a side, in the triangle cut off at
- `cut_flat_geometry(flat: 'FlatGeometry', size: float, corners: Optional[Sequence[Point]], rounded: bool) -> None` — L171 — The body of `FlatGeometry.chamfer_corners()` / `.round_corners()`. On any
- `_exploded(outer: List[Dict[str, Any]]) -> List[Dict[str, Any]]` — L201 — The outer with every polygon turned into its sides.
- `_resized(edge: Dict[str, Any], start: Optional[Point], end: Optional[Point]) -> Dict[str, Any]` — L214
- `_joint(cut: CornerCut) -> Dict[str, Any]` — L218
- `_net_widths(flat: 'FlatGeometry', edges: List[Dict[str, Any]]) -> Dict[str, float]` — L226 — How much straight edge is left at the free edge of the first and of the

#### `snapbend/model/geometry.py` — 321 lines

_snapbend/model/geometry.py_

- `polar_point(radius: float, angle_deg: float, origin: Tuple[float, float]=(0.0, 0.0)) -> Tuple[float, float]` — L32 — Punto a coordinate polari (angolo in gradi).
- `_check_orientation(orientation: str) -> None` — L42
- `resolve_outer_diameter(prefix: str, outer: Optional[float], inner: Optional[float], thickness: float) -> float` — L49 — Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81).
- `resolve_seam_gap(seam_margin: float, seam_overlap: float) -> float` — L70 — Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo =
- `check_end_trims(top_trim: float, bottom_trim: float, height: float) -> None` — L91 — Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo
- `order_meta(grade: Optional[str], quantity: int) -> Dict[str, Any]` — L103 — I dati d'ordine di un generatore per `.meta` (MAP.md D96): il grado del
- `swap_xy(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]` — L119 — Riflette la geometria lungo la diagonale y=x (scambia gli assi X/Y) — il
- **class** `FlatGeometry` — L153 — Sviluppo piano di una forma sviluppabile — output di Cone.develop() /
  - methods: `add_hole`, `add_inner`, `chamfer_corners`, `round_corners`, `_add_cutout`, `to_topo_result`, `to_json`, `to_dxf`

#### `snapbend/model/section.py` — 428 lines

_snapbend/model/section.py_

- `_fmt(x: float) -> str` — L63
- `_turn_deg(angle_name: float) -> float` — L67 — Signed rotation relative to going straight (>0 = to the left).
- `_unit(angle_deg: float)` — L72
- **class** `FlangeFace` — L78 — Per una flangia: la faccia ESTERNA (convessa) se è coerente da un
- **class** `FlangeQuote` — L92 — La quota da disegnare per una flangia nella vista in sezione
- **class** `Section` — L110
  - methods: `default`, `from_external_flanges`, `centerline_radius`, `name`, `to_bent_profile`, `_centerline_primitives`, `_offset_chains`, `flange_faces`, `flange_quotes`, `to_dxf`, `section`
- `_edge_start(edge)` — L400
- `_edge_end(edge)` — L408
- `_cap(a, b)` — L416
- `_edge_to_entity(edge)` — L420

### `snapbend/rules/`

#### `snapbend/rules/__init__.py` — 7 lines

_snapbend/rules_

No module-level function or class.

#### `snapbend/rules/deduction.py` — 532 lines

_snapbend/rules/deduction.py_

- `bend_deduction(radius: float, thickness: float, angle_deg: float, k: float, reference: str='mezzeria') -> float` — L49 — Accorciamento di piega, formula della fibra neutra.
- `bend_allowance_from_deduction(deduction: float, radius: float, thickness: float, angle_deg: float) -> float` — L65 — Inversa di `bend_deduction` a mezzeria: dall'accorciamento (es. un
- `k_din6935(radius: float, thickness: float) -> float` — L75 — Stima DIN 6935 del fattore K (in [0, 0.5]), dal SOLO rapporto
- `bend_allowance_din6935(radius: float, thickness: float, angle_deg: float) -> float` — L86 — Lunghezza dell'asse neutro dentro la piega, con K stimato DIN 6935.
- `deduction_din6935(radius: float, thickness: float, angle_deg: float, reference: str='mezzeria') -> float` — L91 — Accorciamento di piega con K stimato DIN 6935 (scorciatoia di
- `external_to_centerline_deduction(external_deduction: float, thickness: float, angle_deg: float) -> float` — L99 — Converte un accorciamento riferito alle quote esterne (come nei .bnc
- `radius_from_v_opening(v_opening: float) -> float` — L106 — Stima del raggio interno di piega in aria da una cava a V.
- `default_radius(thickness: float) -> float` — L112 — Raggio interno quando non c'è né un raggio esplicito né una cava nota:
- `external_to_centerline_flange(external_length: float, thickness: float, angle_before: Optional[float]=None, angle_after: Optional[float]=None) -> float` — L132 — Converte la lunghezza ESTERNO-ESTERNO di una flangia (apice virtuale
- `centerline_to_external_flange(centerline_length: float, thickness: float, angle_before: Optional[float]=None, angle_after: Optional[float]=None) -> float` — L153 — Inversa di `external_to_centerline_flange`: da mezzeria a esterno-esterno.
- `external_flanges_to_centerline(external_flanges: list[float], bend_angles: list[float], thickness: float) -> list[float]` — L167 — Converte l'intero elenco di flange (come lo si passerebbe a
- **class** `DeductionInfo` — L207 — Accorciamento di piega + da dove viene il numero.
- **class** `Calibration` — L247 — Una calibrazione = i dati di calcolo di un'officina.
  - methods: `__init__`, `tipo_cliente`, `load`, `_field`, `v_opening_for_thickness`, `k_for_material`, `opening_width`, `min_cut_distance`, `_measured_row`, `_has_measured_for_thickness`, `bend_allowance_din`, `centerline_deduction`, `deduction_detail`
- `tipo_cliente_coerente(calibration: Calibration) -> list[str]` — L475 — Controlla che una calibrazione mantenga la promessa del suo

#### `snapbend/rules/officina.py` — 42 lines

_snapbend/rules/officina.py_

- `set_officina(path) -> None` — L21 — Sceglie la cartella officina per questo programma; None la toglie.
- `officina_folder() -> Optional[Path]` — L27 — La cartella officina scelta con `set_officina`; None se nessuna.
- `officina_file(*parts: str) -> Optional[Path]` — L36 — Un file dentro la cartella officina, se c'è una cartella officina e il file esiste.

#### `snapbend/rules/read_section.py` — 651 lines

_snapbend/rules/read_section.py_

- **class** `SheetThicknessTable` — L64
  - methods: `load`, `contains`
- **class** `SectionBend` — L88 — Una piega letta da sola, senza camminare il profilo (MAP.md D74): una
- **class** `SectionReading` — L103
- `_dist(a: Point, b: Point) -> float` — L123
- `_mid(a: Point, b: Point) -> Point` — L127
- `_arc_point(center: Point, radius: float, angle_deg: float) -> Point` — L131
- `_sweep_deg(a0: float, a1: float, ccw: bool) -> float` — L136 — Signed sweep from a0 to a1 in (-360, 360), positive when ccw.
- **class** `_Edge` — L146
  - methods: `__init__`, `other`, `touches`
- `read_section(entities: List[dict], table: Optional[SheetThicknessTable]=None, join_tol: float=0.0001) -> SectionReading` — L190
- `_thickness(edges: List[_Edge], table: SheetThicknessTable) -> Tuple[Optional[float], List[str]]` — L255
- `_face_pair_distances(edges: List[_Edge]) -> List[Tuple[float, float]]` — L308 — (distance, overlap) for lines that genuinely face each other
- `_projection_overlap(a: _Edge, b: _Edge) -> float` — L329
- `_direction(line: _Edge) -> float` — L344
- `_perp_distance(a: _Edge, b: _Edge) -> float` — L349
- `_has_concentric_pair(edges: List[_Edge], thickness: float) -> bool` — L357
- `_cap_count(edges: List[_Edge], thickness: float) -> int` — L369 — Quante rette lunghe esattamente `thickness`: le testate di una lamiera.
- `_mode(values: List[float], weights: Optional[List[float]]=None) -> float` — L374 — Il valore più frequente (entro 1e-3); con `weights`, quello di peso totale maggiore.
- `_weights(values: List[float], weights: Optional[List[float]]=None) -> dict` — L380 — valore -> peso totale (o conteggio), i valori entro 1e-3 contano come uno.
- **class** `_RecoverError(RuntimeError)` — L393
- `_recover_centerline(edges: List[_Edge], thickness: float, tol: float)` — L397 — Returns (segments, angles, pure_arc_radius, pure_arc_angle_deg) - the
- `_compose(cl_lines: List[float], cl_turns: List[float], cl_setbacks: List[float])` — L459 — Tratti dritti della mezzeria + archi -> segmenti apice-apice e angoli
- `_partner(arc: _Edge, edges: List[_Edge], thickness: float) -> Optional[_Edge]` — L476 — L'arco concentrico ad `arc` il cui raggio differisce dello spessore.
- `_bends(edges: List[_Edge], thickness: float) -> List[SectionBend]` — L485 — Ogni coppia di archi concentrici a distanza `thickness` è una piega
- `_recover_from_one_face(edges: List[_Edge], thickness: float, tol: float)` — L504 — Mezzeria da UNA faccia (MAP.md D74), quando il contorno ha più della
- `_side(line: _Edge, p: Point) -> int` — L564 — +1 se `p` sta a sinistra della retta percorsa da start a end, -1 a destra.
- `_tangent(line: _Edge, arc: _Edge) -> bool` — L571 — La retta tocca l'arco in un suo capo ed è perpendicolare al raggio lì.
- `_canonical(segments: List[float], angles: List[float])` — L582 — A section reads the same from either end. Pick a deterministic
- `_split_into_sides(edges: List[_Edge], caps: List[_Edge], tol: float)` — L592
- `_endpoint_counts(chain: List[_Edge], tol: float)` — L612
- `_order_chain(chain: List[_Edge], start: Point, tol: float)` — L626
- `_chain_vertex(chain: List[_Edge], k: int, tol: float) -> Point` — L648

## Internal dependencies

Which `snapbend` modules each module imports — "what works with what". Modules with no internal import are omitted.

| module | imports |
|---|---|
| `snapbend/__init__.py` | `snapbend.core.bend` · `snapbend.core.cone` · `snapbend.core.cylinder` · `snapbend.core.panel` · `snapbend.core.relief` · `snapbend.core.sheet` · `snapbend.core.stretch` · `snapbend.human_layer` · `snapbend.model.geometry` · `snapbend.model.section` · `snapbend.rules.deduction` · `snapbend.rules.officina` · `snapbend.rules.read_section` |
| `snapbend/core/bend.py` | `snapbend.core.sheet` · `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/core/cone.py` | `snapbend.core.bend` · `snapbend.core.sheet` · `snapbend.model.geometry` |
| `snapbend/core/cylinder.py` | `snapbend.core.bend` · `snapbend.core.sheet` · `snapbend.model.geometry` |
| `snapbend/core/panel.py` | `snapbend.core.bend` · `snapbend.core.relief` · `snapbend.core.sheet` · `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/core/sheet.py` | `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/drawing/__init__.py` | `snapbend.drawing.sections` |
| `snapbend/drawing/sections.py` | `snapbend.rules.read_section` |
| `snapbend/flat/__init__.py` | `snapbend.flat.detect` · `snapbend.flat.edit` · `snapbend.flat.model` · `snapbend.flat.part_fields` · `snapbend.flat.reliefs` · `snapbend.flat.roles` · `snapbend.flat.thresholds` |
| `snapbend/flat/detect.py` | `snapbend.flat.holes` · `snapbend.flat.model` · `snapbend.flat.roles` · `snapbend.flat.thresholds` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/__init__.py` | `snapbend.flat.edit.angled_ends` · `snapbend.flat.edit.bend_openings` · `snapbend.flat.edit.change_length` · `snapbend.flat.edit.clearance` · `snapbend.flat.edit.corners` · `snapbend.flat.edit.cutouts` · `snapbend.flat.edit.reliefs` · `snapbend.flat.edit.tabs` · `snapbend.flat.edit.trim` |
| `snapbend/flat/edit/angled_ends.py` | `snapbend.flat.edit.bend_openings` · `snapbend.flat.edit.common` · `snapbend.flat.model` · `snapbend.flat.reliefs` · `snapbend.flat.topo_gaps` · `snapbend.rules.deduction` |
| `snapbend/flat/edit/bend_openings.py` | `snapbend.flat.edit.common` · `snapbend.flat.edit.cutouts` · `snapbend.flat.edit.trim` · `snapbend.flat.model` · `snapbend.flat.topo_gaps` · `snapbend.rules.deduction` |
| `snapbend/flat/edit/change_length.py` | `snapbend.flat.edit.common` |
| `snapbend/flat/edit/clearance.py` | `snapbend.flat.edit.common` |
| `snapbend/flat/edit/corners.py` | `snapbend.flat.edit.common` · `snapbend.model.corners` |
| `snapbend/flat/edit/cutouts.py` | `snapbend.flat.edit.common` · `snapbend.flat.model` · `snapbend.flat.roles` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/reliefs.py` | `snapbend.core.relief` · `snapbend.flat.edit.common` · `snapbend.flat.reliefs` |
| `snapbend/flat/edit/tabs.py` | `snapbend.flat.edit.common` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/trim.py` | `snapbend.flat.model` |
| `snapbend/flat/holes.py` | `snapbend.flat.thresholds` |
| `snapbend/flat/model/__init__.py` | `snapbend.flat.model.bending_line` · `snapbend.flat.model.classified` · `snapbend.flat.model.engraving` · `snapbend.flat.model.hole` · `snapbend.flat.model.invalid` · `snapbend.flat.model.render` |
| `snapbend/flat/model/bending_line.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/engraving.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/hole.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/invalid.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/part_fields.py` | `snapbend.flat.detect` |
| `snapbend/flat/reliefs.py` | `snapbend.core.relief` · `snapbend.flat.model` |
| `snapbend/human_layer.py` | `snapbend.core.bend` · `snapbend.io.dxf` · `snapbend.model.geometry` · `snapbend.model.section` · `snapbend.rules.deduction` |
| `snapbend/io/dxf.py` | `snapbend.flat` · `snapbend.flat.part_fields` · `snapbend.flat.roles` · `snapbend.model.geometry` · `snapbend.model.section` |
| `snapbend/model/corners.py` | `snapbend.model.geometry` |
| `snapbend/model/geometry.py` | `snapbend.io.dxf` · `snapbend.model.corners` |
| `snapbend/model/section.py` | `snapbend.core.bend` · `snapbend.io.dxf` · `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/rules/deduction.py` | `snapbend.rules.officina` |
| `snapbend/rules/read_section.py` | `snapbend.rules.officina` |

