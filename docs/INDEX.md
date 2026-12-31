# snapbend — code index

**Generated file — do not edit by hand.** Regenerate with:

```
python tests/gen_index.py
```

What this is: the lookup table of *what already exists* in the package, down to internal helpers. `docs/API.md` documents the public surface (`snapbend.<name>`) with full cards; this file lists every module-level function and class so nothing gets rewritten because it was not found. Signatures and docstring lines come straight from the source, so they cannot drift.

`51` modules · `251` module-level functions · `47` classes · `8734` lines of code.

Sections: [Lookup](#lookup) · [Duplicate names](#duplicate-names) · [Dependency rule](#dependency-rule) · [By module](#by-module) · [Internal dependencies](#internal-dependencies)

---

## Lookup

Every module-level name in the package, alphabetically. **Search here before writing a new helper.**

| name | kind | location | what |
|---|---|---|---|
| `add_hole` | func | `snapbend/flat/edit/cutouts.py:22` | A round hole added to the part that has `center` on its material. It is a |
| `add_inner` | func | `snapbend/flat/edit/cutouts.py:47` | One closed inner contour added to the part it lies in. `contour` is a list |
| `add_tabs` | func | `snapbend/flat/edit/tabs.py:179` | Tabs between every island and its window (MAP.md D93): an island is a |
| `_along` | func | `snapbend/flat/edit/angled_ends.py:209` |  |
| `_along` | func | `snapbend/flat/edit/bend_openings.py:275` |  |
| `along` | func | `snapbend/model/relief.py:24` |  |
| `_angle` | func | `snapbend/flat/edit/angled_ends.py:202` | The angle of the material between the two sides, the outline counter-clockwise. |
| `AngledEnd` | class | `snapbend/flat/edit/angled_ends.py:38` | An end of a bend where the outline does not go straight across. |
| `_apart` | func | `snapbend/flat/edit/clearance.py:89` | Distance between two boxes (0 when they overlap). |
| `_arc_point` | func | `snapbend/drawing/read_section.py:134` |  |
| `_assign_to_part` | func | `snapbend/flat/detect.py:1021` | Scrive `ce` nel cluster che la contiene; False se nessuno la contiene: |
| `_at` | func | `snapbend/flat/edit/bend_openings.py:280` |  |
| `_basis` | func | `snapbend/flat/edit/clearance.py:50` | (index, N_i(t)) for the p+1 control points that move the point at `t`. |
| `_belongs_to_cluster` | func | `snapbend/flat/detect.py:1006` | Un'entità aperta (marking/bending) appartiene al cluster se la sua |
| `Bend` | class | `snapbend/core/bend.py:110` | Una singola piega fra due flange consecutive. |
| `bend_allowance_din6935` | func | `snapbend/rules/deduction.py:86` | Lunghezza dell'asse neutro dentro la piega, con K stimato DIN 6935. |
| `bend_allowance_from_deduction` | func | `snapbend/rules/deduction.py:65` | Inversa di `bend_deduction` a mezzeria: dall'accorciamento (es. un |
| `bend_deduction` | func | `snapbend/rules/deduction.py:49` | Accorciamento di piega, formula della fibra neutra. |
| `bend_ends` | func | `snapbend/flat/reliefs.py:117` | The two ends of the bend carried onto the outline; an end that never |
| `bend_groups` | func | `snapbend/flat/detect.py:457` | The strokes of each press stroke. Two on the same straight line are ONE bend |
| `_bend_lines` | func | `snapbend/io/dxf.py:231` | Una riga per piega nell'header — gli stessi numeri che dice |
| `bend_stretch` | func | `snapbend/core/stretch.py:34` | The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98). |
| `_bend_strokes` | func | `snapbend/flat/detect.py:529` | Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento: |
| `_BendEnd` | class | `snapbend/flat/reliefs.py:59` | Where a bend line, going `out`, meets the outline: on edge `index` of the ring. |
| `_bending_line` | func | `snapbend/flat/detect.py:695` |  |
| `_bending_line_from_data` | func | `snapbend/flat/detect.py:1135` |  |
| `BendingLine` | class | `snapbend/flat/features/bending_line.py:23` |  |
| `BendOpening` | class | `snapbend/flat/edit/bend_openings.py:34` | The opening cut on a bend line, centred on it. |
| `BendResult` | class | `snapbend/model/bend_result.py:15` | angle:          degrees of rotation from flat |
| `_bends` | func | `snapbend/drawing/read_section.py:490` | Ogni coppia di archi concentrici a distanza `thickness` è una piega |
| `_bends` | func | `snapbend/flat/edit/reliefs.py:145` | The bend lines of the cluster, each brought to the border of the new cuts. |
| `BendStretch` | class | `snapbend/core/stretch.py:24` | One bend of a stretch: its angle, the length it adds (mm), the K |
| `BentPanel` | class | `snapbend/core/panel.py:86` | outline: the base, convex, its sides at centerline like the flanges of |
| `BentProfile` | class | `snapbend/core/bend.py:302` | Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe. |
| `_Body` | class | `snapbend/flat/edit/clearance.py:34` | One closed boundary of a cluster; only a free-form one is deformed. |
| `Calibration` | class | `snapbend/rules/deduction.py:247` | Una calibrazione = i dati di calcolo di un'officina. |
| `_canonical` | func | `snapbend/drawing/read_section.py:587` | A section reads the same from either end. Pick a deterministic |
| `_cap_count` | func | `snapbend/drawing/read_section.py:374` | Quante rette lunghe esattamente `thickness`: le testate di una lamiera. |
| `centerline_to_external_flange` | func | `snapbend/rules/deduction.py:153` | Inversa di `external_to_centerline_flange`: da mezzeria a esterno-esterno. |
| `_centroid` | func | `snapbend/flat/detect.py:1075` | Baricentro esatto della curva chiusa; None se non racchiude area. |
| `_chain_vertex` | func | `snapbend/drawing/read_section.py:653` |  |
| `chamfer_corners` | func | `snapbend/flat/edit/corners.py:28` | Chamfers the given corners, `size` mm along each of the two sides. A corner |
| `change_length` | func | `snapbend/flat/edit/change_length.py:278` | The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across |
| `_check_clear` | func | `snapbend/flat/edit/corners.py:185` | Nothing else is drawn in the corner cut off: no other cut, no other part, |
| `_check_clear` | func | `snapbend/flat/edit/reliefs.py:131` | What the new outline adds or takes away has no other cut and no other part in it. |
| `check_end_trims` | func | `snapbend/core/wrapped.py:54` | Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo |
| `check_orientation` | func | `snapbend/core/orientation.py:12` |  |
| `check_outline` | func | `snapbend/flat/build.py:64` | The corners as floats; ValueError if they enclose nothing. |
| `check_positive` | func | `snapbend/flat/edit/common.py:15` |  |
| `_check_room` | func | `snapbend/core/panel.py:416` | The two corners leave some wall between them, and the reliefs stop |
| `_check_sizes` | func | `snapbend/model/relief.py:124` |  |
| `_chord_angle_deg` | func | `snapbend/flat/detect.py:80` | Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso). |
| `_circle` | func | `snapbend/flat/detect.py:791` | (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`, |
| `_circular_inners` | func | `snapbend/flat/detect.py:801` | (contour, diameter, center) per ogni inner geometricamente circolare. |
| `ClassifiedEntity` | class | `snapbend/flat/features/classified.py:14` | Risultato della classificazione di una entità da detect_flat(). |
| `clip_bending_lines` | func | `snapbend/flat/edit/trim.py:58` | Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del |
| `_clipped` | func | `snapbend/flat/edit/angled_ends.py:184` | `walk` up to where it is `half` off the bend, or to an edge that runs along |
| `_compose` | func | `snapbend/drawing/read_section.py:464` | Tratti dritti della mezzeria + archi -> segmenti apice-apice e angoli |
| `Cone` | class | `snapbend/core/cone.py:113` |  |
| `_connected` | func | `snapbend/flat/edit/tabs.py:130` | The clusters joined to `root` by a chain of `links`; `owner` maps each |
| `_contour` | func | `snapbend/flat/edit/bend_openings.py:268` |  |
| `_contour_of` | func | `snapbend/flat/edit/bend_openings.py:222` |  |
| `_contours` | func | `snapbend/drawing/sections.py:58` | (contorno, cluster_ref) per ogni outer, inner e curva chiusa in loose. |
| `_Corner` | class | `snapbend/core/panel.py:394` |  |
| `_corner_cut` | func | `snapbend/flat/edit/corners.py:107` |  |
| `CornerCut` | class | `snapbend/flat/edit/corners.py:51` | The cut of one corner of a ring that runs head to tail. |
| `CornerRelief` | class | `snapbend/flat/reliefs.py:29` | A corner of the base between two bends, counter-clockwise: `bend_a` stops |
| `_crossing` | func | `snapbend/flat/reliefs.py:138` | Where the two lines meet, if it is ahead of both and the base is on the |
| `_cut` | func | `snapbend/flat/edit/corners.py:68` |  |
| `cut_bend` | func | `snapbend/flat/edit/trim.py:42` | The pieces of `bend` "inside" or "outside" the closed `ring`, one |
| `cut_bends` | func | `snapbend/flat/edit/bend_openings.py:177` |  |
| `Cylinder` | class | `snapbend/core/cylinder.py:87` |  |
| `DashPattern` | class | `snapbend/flat/edit/trim.py:26` | Misure del tratteggio di una piega: `head` sul primo capo, `tail` |
| `deduction_din6935` | func | `snapbend/rules/deduction.py:91` | Accorciamento di piega con K stimato DIN 6935 (scorciatoia di |
| `DeductionInfo` | class | `snapbend/rules/deduction.py:207` | Accorciamento di piega + da dove viene il numero. |
| `default_radius` | func | `snapbend/rules/deduction.py:112` | Raggio interno quando non c'è né un raggio esplicito né una cava nota: |
| `_depth` | func | `snapbend/flat/reliefs.py:217` | From the crossing to the cut along the bisector, into the base. |
| `describe_features` | func | `snapbend/flat/detect.py:486` | Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe |
| `_detect_bending` | func | `snapbend/flat/detect.py:708` | Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di |
| `_detect_engrave` | func | `snapbend/flat/detect.py:912` | Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA. |
| `detect_flat` | func | `snapbend/flat/detect.py:306` | Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo: |
| `_detect_holes` | func | `snapbend/flat/detect.py:762` | Lane geometrica: promuove a `Hole` i contorni interni circolari. |
| `_detect_in_result` | func | `snapbend/flat/detect.py:392` | Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna. |
| `_detect_labeled` | func | `snapbend/flat/detect.py:574` |  |
| `develop_chain` | func | `snapbend/core/bend.py:229` | A row of flanges (centerline lengths) joined by bends, laid flat: the |
| `develop_from_external_flanges` | func | `snapbend/human_layer.py:35` | Come `BentProfile.develop()`, ma `external_flanges` sono quote |
| `_die` | func | `snapbend/flat/edit/angled_ends.py:91` |  |
| `_direction` | func | `snapbend/drawing/read_section.py:349` |  |
| `_displacement` | func | `snapbend/flat/edit/clearance.py:154` | The largest move of a control point. |
| `_dist` | func | `snapbend/drawing/read_section.py:126` |  |
| `_distance` | func | `snapbend/flat/edit/tabs.py:89` |  |
| `dot` | func | `snapbend/model/relief.py:28` |  |
| `_draw` | func | `snapbend/io/dxf.py:166` | Lines and arcs drawn as they are, for reference: never a part to cut. |
| `DrawnSection` | class | `snapbend/drawing/sections.py:30` | Una sezione di lamiera trovata nella tavola. |
| `drop_clusters` | func | `snapbend/flat/topo_gaps.py:31` | Removes the clusters in `gone` and renumbers every `cluster_ref`. |
| `_drop_hole_copies` | func | `snapbend/flat/detect.py:419` | A circle given twice is one contour in `faces()`, with the copy in |
| `_Edge` | class | `snapbend/drawing/read_section.py:149` |  |
| `_edge_end` | func | `snapbend/core/section.py:410` |  |
| `_edge_start` | func | `snapbend/core/section.py:402` |  |
| `_endpoint_counts` | func | `snapbend/drawing/read_section.py:617` |  |
| `Engraving` | class | `snapbend/flat/features/engraving.py:29` |  |
| `_engraving_from_closed` | func | `snapbend/flat/detect.py:950` |  |
| `_engraving_from_open` | func | `snapbend/flat/detect.py:935` |  |
| `_enters` | func | `snapbend/flat/edit/corners.py:142` | `bend` has a stretch, or an end on a side, in the triangle cut off at |
| `estimate_k_factor` | func | `snapbend/core/bend.py:90` | Stima un K-factor di partenza da materiale + rapporto R/T, secondo la |
| `export_part` | func | `snapbend/human_layer.py:66` | Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32): |
| `external_flanges_to_centerline` | func | `snapbend/rules/deduction.py:167` | Converte l'intero elenco di flange (come lo si passerebbe a |
| `external_to_centerline_deduction` | func | `snapbend/rules/deduction.py:99` | Converte un accorciamento riferito alle quote esterne (come nei .bnc |
| `external_to_centerline_flange` | func | `snapbend/rules/deduction.py:132` | Converte la lunghezza ESTERNO-ESTERNO di una flangia (apice virtuale |
| `_extract_data` | func | `snapbend/flat/detect.py:1087` |  |
| `_extract_data_from_source` | func | `snapbend/flat/detect.py:1120` | Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti. |
| `_face_pair_distances` | func | `snapbend/drawing/read_section.py:313` | (distance, overlap) for lines that genuinely face each other |
| `_faceted_sector` | func | `snapbend/core/cone.py:105` | Settore sfaccettato fra i vertici dati: le corde esterne, un lato |
| `_find` | func | `snapbend/flat/edit/corners.py:97` | The straight side that ends at `corner` and the one that starts there. |
| `find_angled_ends` | func | `snapbend/flat/edit/angled_ends.py:58` | Every end of a bend where the angle of the outline is not 180° and a side |
| `find_near_cuts` | func | `snapbend/flat/edit/bend_openings.py:75` | Every hole or inner contour nearer than `min_distance` to a bend line of its |
| `find_reliefs` | func | `snapbend/flat/reliefs.py:89` | Every corner where two bends of a part meet, with the relief drawn there. |
| `find_sections` | func | `snapbend/drawing/sections.py:43` | Tutti i contorni chiusi di `result` che `read_section()` dice lamiera |
| `_fixable` | func | `snapbend/flat/edit/clearance.py:108` | A gap is widened only if a free-form curve can move: a crossing has no |
| `FlangeFace` | class | `snapbend/core/section.py:79` | Per una flangia: la faccia ESTERNA (convessa) se è coerente da un |
| `FlangeQuote` | class | `snapbend/core/section.py:93` | La quota da disegnare per una flangia nella vista in sezione |
| `flat_from_outline` | func | `snapbend/flat/build.py:56` |  |
| `flat_from_segments` | func | `snapbend/flat/build.py:28` | `outer`: the topo primitives of the outline, head to tail. `bend_lines`: one |
| `FlatFlange` | class | `snapbend/core/bend.py:175` | Una flangia di `BentProfile` sullo sviluppo (MAP.md D72). |
| `FlatSheet` | class | `snapbend/flat/sheet.py:22` | result:     the geometry, a `topo.Result`: outlines, cuts, bend lines |
| `FlatSide` | class | `snapbend/core/panel.py:57` | A side of a `BentPanel` on the flat pattern. |
| `_fmt` | func | `snapbend/core/section.py:64` |  |
| `_folds` | func | `snapbend/flat/edit/change_length.py:106` | Two edges along the line that run back on each other. |
| `_follow` | func | `snapbend/flat/edit/bend_openings.py:211` | `n` measured again if its cut was moved, for another bend. |
| `_foot` | func | `snapbend/flat/reliefs.py:207` | Where the line of a wall edge crosses the bend line of its wall; None if |
| `_freed` | func | `snapbend/flat/edit/reliefs.py:82` |  |
| `_handle_engrave_closed` | func | `snapbend/flat/detect.py:994` |  |
| `_handle_engrave_closed_loose` | func | `snapbend/flat/detect.py:981` | Come _handle_engrave_open ma per una traccia engrave già chiusa |
| `_handle_engrave_open` | func | `snapbend/flat/detect.py:965` | Una traccia engrave aperta va al cluster che la contiene |
| `_has_concentric_pair` | func | `snapbend/drawing/read_section.py:362` |  |
| `_header` | func | `snapbend/io/dxf.py:216` | What is known of the piece; nothing at all if nobody said anything. |
| `_holds_at` | func | `snapbend/flat/edit/tabs.py:69` | `item` already touches `island` within `2 * width` of `at`. |
| `Hole` | class | `snapbend/flat/features/hole.py:28` |  |
| `_hole_from_contour` | func | `snapbend/flat/detect.py:873` |  |
| `_in_strip` | func | `snapbend/flat/edit/change_length.py:98` | `seg` enters the strip to remove (touching its border is not entering). |
| `_in_void` | func | `snapbend/flat/detect.py:442` | Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio, |
| `Invalid` | class | `snapbend/flat/features/invalid.py:23` |  |
| `_is_across` | func | `snapbend/flat/edit/change_length.py:87` | A straight segment perpendicular to the line: over the width of the |
| `_is_countersink_bottom` | func | `snapbend/flat/detect.py:169` | L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al |
| `_is_free_form` | func | `snapbend/flat/edit/clearance.py:41` | Every primitive is a clamped non-rational B-spline: a figure that can be |
| `is_structural` | func | `snapbend/flat/roles.py:71` | Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/ |
| `is_threaded_hole` | func | `snapbend/flat/holes.py:17` | True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance`` |
| `_joined` | func | `snapbend/flat/edit/bend_openings.py:297` | The spans in order, those with less than `gap` between them made one. |
| `_joints` | func | `snapbend/flat/edit/clearance.py:66` | Control points that are the same point of the ring: the last of a |
| `k_din6935` | func | `snapbend/rules/deduction.py:75` | Stima DIN 6935 del fattore K (in [0, 0.5]), dal SOLO rapporto |
| `_labeled_hole_from_contour` | func | `snapbend/flat/detect.py:890` | `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`. |
| `_lengthened` | func | `snapbend/flat/edit/change_length.py:155` | topo's pieces of one curve cut on the line, moved and bridged. |
| `_level` | func | `snapbend/flat/edit/tabs.py:61` | How many windows contain island `k`: deeper islands are merged first. |
| `_Line` | class | `snapbend/flat/edit/change_length.py:35` | The cut line, its left normal and the move of what lies beyond it. |
| `_lip_limit` | func | `snapbend/core/panel.py:370` | Where the lip of `wall` stops at its corner with `other`: never nearer than |
| `_LipLimit` | class | `snapbend/core/panel.py:272` | How far from the corner a lip stops, at each depth from the outer face: |
| `_longest` | func | `snapbend/flat/edit/clearance.py:96` |  |
| `_mark_crossing_holes` | func | `snapbend/flat/detect.py:123` | A circle across the edge of a larger part, half in and half out, is a hole |
| `_mark_invalid_inners` | func | `snapbend/flat/detect.py:235` | An unlabeled `inner` that touches the outer, or is closer to it than |
| `_measure` | func | `snapbend/flat/edit/clearance.py:101` |  |
| `_meet` | func | `snapbend/core/panel.py:502` | Where the line through `p` along `d` meets the one through `q` along `e`. |
| `_merge` | func | `snapbend/flat/edit/tabs.py:165` | Island `island` becomes material of `host`: its inners, overlay, loose |
| `_merge_engrave_copies` | func | `snapbend/flat/detect.py:376` | Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno |
| `_mid` | func | `snapbend/drawing/read_section.py:130` |  |
| `_min_distance` | func | `snapbend/flat/edit/bend_openings.py:111` |  |
| `minus` | func | `snapbend/model/relief.py:32` |  |
| `_mode` | func | `snapbend/drawing/read_section.py:379` | Il valore più frequente (entro 1e-3); con `weights`, quello di peso totale maggiore. |
| `_move` | func | `snapbend/flat/edit/bend_openings.py:226` | The cut of `n` translated in its cluster; ValueError, nothing touched, if |
| `_narrowest` | func | `snapbend/flat/edit/clearance.py:199` | The narrowest gap of `body` in `found`, `min_gap` if it has none. |
| `near` | func | `snapbend/flat/topo_gaps.py:18` | The `topo.geometry.gap` between the borders of two closed contours if it is |
| `NearCut` | class | `snapbend/flat/edit/bend_openings.py:59` | A cut too near a bend. |
| `_nearest` | func | `snapbend/flat/edit/angled_ends.py:176` | The stretch of the polyline `piece` that `at` lies on. |
| `_nesting` | func | `snapbend/flat/edit/clearance.py:204` | What lies inside what, between shape `b` and every other. |
| `_net_widths` | func | `snapbend/flat/edit/corners.py:206` | How much straight edge is left at the free edge of the first and of the |
| `_normalize_features` | func | `snapbend/flat/detect.py:58` | Normalizza l'argomento `features` di detect_flat() in un set di stringhe. |
| `OblongRelief` | class | `snapbend/model/relief.py:215` | A parabola on the bisector: tip in the base, open towards the corner. It |
| `officina_file` | func | `snapbend/rules/officina.py:36` | Un file dentro la cartella officina, se c'è una cartella officina e il file esiste. |
| `officina_folder` | func | `snapbend/rules/officina.py:27` | La cartella officina scelta con `set_officina`; None se nessuna. |
| `_offset` | func | `snapbend/core/panel.py:508` | Each side moved to its left by its own distance. |
| `_on_bisector` | func | `snapbend/flat/edit/reliefs.py:96` |  |
| `_on_line` | func | `snapbend/flat/edit/change_length.py:78` |  |
| `open_angled_ends` | func | `snapbend/flat/edit/angled_ends.py:99` | `opening` cut from the outline along the bend at every end of |
| `open_bends` | func | `snapbend/flat/edit/bend_openings.py:122` | `opening` cut on the bend line beside every cut of `find_near_cuts()`, or |
| `opening_width` | func | `snapbend/flat/edit/bend_openings.py:261` | That of the opening, or of the calibration for the thickness. |
| `_order_chain` | func | `snapbend/drawing/read_section.py:631` |  |
| `_ordered` | func | `snapbend/flat/edit/bend_openings.py:286` |  |
| `_outer_ends` | func | `snapbend/flat/edit/angled_ends.py:143` | (bend, out, at, edge) for each end on the outline. Of the strokes of one bend |
| `_outer_without` | func | `snapbend/flat/edit/angled_ends.py:233` | A copy of the outer less `region`; ValueError if it is not a clean notch. |
| `_outline` | func | `snapbend/flat/edit/reliefs.py:105` | A copy of the outer with every cut of `work` in place. |
| `outline_size` | func | `snapbend/flat/build.py:79` |  |
| `_overlaps` | func | `snapbend/core/panel.py:460` | Walls and lips of different sides that share some space once folded. |
| `PanelSide` | class | `snapbend/core/panel.py:39` | What is folded on one side of a `BentPanel`. |
| `part_around` | func | `snapbend/flat/edit/cutouts.py:74` | The part `ring` can be cut in: the smallest that holds it, an island |
| `part_fields` | func | `snapbend/flat/part_fields.py:42` | La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di |
| `_partner` | func | `snapbend/drawing/read_section.py:481` | L'arco concentrico ad `arc` il cui raggio differisce dello spessore. |
| `_perimeter` | func | `snapbend/flat/detect.py:1083` |  |
| `_perp_distance` | func | `snapbend/drawing/read_section.py:354` |  |
| `_piece_side` | func | `snapbend/flat/edit/change_length.py:82` |  |
| `_place` | func | `snapbend/flat/edit/tabs.py:93` | One tab from `boundary` at `at`, to the nearest other boundary of |
| `_point_fields` | func | `snapbend/flat/edit/change_length.py:190` | The point fields of an overlay item, moved: all by `share` when the |
| `_points_by_window` | func | `snapbend/flat/edit/tabs.py:113` | ({id(window): [(boundary, point)]}, unused): each caller's point goes to |
| `_polar` | func | `snapbend/core/cone.py:87` |  |
| `_probe_point` | func | `snapbend/flat/detect.py:1069` |  |
| `_projection_overlap` | func | `snapbend/drawing/read_section.py:334` |  |
| `_promote_geometric_holes` | func | `snapbend/flat/detect.py:813` |  |
| `_proxy_pts` | func | `snapbend/flat/detect.py:75` | Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi. |
| `radius_from_v_opening` | func | `snapbend/rules/deduction.py:106` | Stima del raggio interno di piega in aria da una cava a V. |
| `_ray_point` | func | `snapbend/flat/edit/tabs.py:28` | Where the ray from the contour's centroid at `angle` (radians) leaves its |
| `_reach` | func | `snapbend/flat/edit/change_length.py:265` |  |
| `_read` | func | `snapbend/drawing/sections.py:74` | `read_section()` sugli spigoli del contorno; `None` se ha spigoli che |
| `_read` | func | `snapbend/flat/reliefs.py:152` |  |
| `read_section` | func | `snapbend/drawing/read_section.py:191` | `segments`: the outline as topo primitives, in any order (`Contour.segments`, |
| `_recover_centerline` | func | `snapbend/drawing/read_section.py:402` | Returns (segments, angles, pure_arc_radius, pure_arc_angle_deg) - the |
| `_recover_from_one_face` | func | `snapbend/drawing/read_section.py:509` | Mezzeria da UNA faccia (MAP.md D74), quando il contorno ha più della |
| `_RecoverError` | class | `snapbend/drawing/read_section.py:398` |  |
| `_refuse` | func | `snapbend/flat/edit/change_length.py:119` |  |
| `_region` | func | `snapbend/flat/edit/angled_ends.py:213` | The closed ring to take away, from outside the part to the end of the opening. |
| `_release_touching_rings` | func | `snapbend/flat/detect.py:95` | An unlabeled `inner` made of straight sides alone that touches the outer is |
| `Relief` | class | `snapbend/model/relief.py:95` | The shape of a corner relief. A new shape says three things about itself: |
| `ReliefCorner` | class | `snapbend/model/relief.py:37` | A corner of the base between two walls, on the flat; `a` is the wall that |
| `ReliefCut` | class | `snapbend/model/relief.py:82` | start, end:         where the cut leaves the edge of wall `a` and meets that of `b` |
| `RenderContour` | class | `snapbend/flat/features/render.py:21` |  |
| `replace_contours` | func | `snapbend/flat/edit/common.py:42` | Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the |
| `replace_reliefs` | func | `snapbend/flat/edit/reliefs.py:27` | The relief at each corner of `find_reliefs()` taken out and `relief` cut in |
| `resolve_facet_bend` | func | `snapbend/core/bend.py:366` | Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla |
| `resolve_outer_diameter` | func | `snapbend/core/wrapped.py:12` | Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81). |
| `resolve_seam_gap` | func | `snapbend/core/wrapped.py:33` | Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo = |
| `_result_arcs` | func | `snapbend/flat/detect.py:778` | Ogni arco del risultato: ogni curva è contorno di un cluster o sta in |
| `ring` | func | `snapbend/flat/reliefs.py:68` | (segments, styles) of the outer, counter-clockwise; styles aligned, None |
| `_ring_segments` | func | `snapbend/core/panel.py:428` | The outer, from points and curves in order. |
| `_round` | func | `snapbend/flat/edit/clearance.py:114` | One correction for every fixable gap; returns the bodies that moved. |
| `round_corners` | func | `snapbend/flat/edit/corners.py:45` | Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides. |
| `RoundRelief` | class | `snapbend/model/relief.py:131` | A disc on the crossing of the bend lines. `diameter=None`: as wide as the |
| `_samples` | func | `snapbend/flat/edit/change_length.py:73` |  |
| `samples` | func | `snapbend/flat/reliefs.py:81` | Points on `segment`, ends included; a line has only its ends. |
| `Section` | class | `snapbend/core/section.py:111` |  |
| `SectionBend` | class | `snapbend/drawing/read_section.py:91` | Una piega letta da sola, senza camminare il profilo (MAP.md D74): una |
| `SectionReading` | class | `snapbend/drawing/read_section.py:106` |  |
| `_sector` | func | `snapbend/core/cone.py:92` | Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi). |
| `_segment` | func | `snapbend/core/section.py:418` |  |
| `set_officina` | func | `snapbend/rules/officina.py:21` | Sceglie la cartella officina per questo programma; None la toglie. |
| `_settle` | func | `snapbend/flat/edit/clearance.py:160` | Rounds of `_round` until no gap can be widened, or a curve is pushed |
| `_shape` | func | `snapbend/flat/reliefs.py:225` | The shape whose border goes through every point of the cut. |
| `_shared_area` | func | `snapbend/core/panel.py:475` | Area common to two convex, counter-clockwise polygons. |
| `Sheet` | class | `snapbend/model/sheet.py:19` | Every value is the caller's to give and None when nobody said it: nothing is |
| `SheetThicknessTable` | class | `snapbend/drawing/read_section.py:67` |  |
| `_shift_curve` | func | `snapbend/flat/edit/change_length.py:183` | A copy of `curve` translated whole by `share` times the move. |
| `_shift_rendered` | func | `snapbend/flat/edit/change_length.py:245` |  |
| `_shift_text` | func | `snapbend/flat/edit/change_length.py:255` | A text beyond the line moves whole, one in the removed strip by half. |
| `_shorten_chain` | func | `snapbend/flat/edit/change_length.py:124` | The segments of one curve with the strip removed; an edge wholly in |
| `_side` | func | `snapbend/drawing/read_section.py:569` | +1 se `p` sta a sinistra della retta percorsa da start a end, -1 a destra. |
| `signed_area` | func | `snapbend/flat/build.py:74` | Positive counter-clockwise. |
| `_span` | func | `snapbend/flat/edit/bend_openings.py:290` | Where a shapely shape begins and ends along the line. |
| `_spliced` | func | `snapbend/flat/edit/corners.py:163` | A copy of `contour` with the corner cut; the cut takes the style of |
| `_spline_box` | func | `snapbend/flat/edit/clearance.py:81` | The box of the control points: it holds the curve (convex hull), which |
| `_split_into_sides` | func | `snapbend/drawing/read_section.py:597` |  |
| `_split_islands` | func | `snapbend/flat/detect.py:185` | Un inner a profondità pari dentro un foro è materiale staccato: tagliato |
| `SquareRelief` | class | `snapbend/model/relief.py:164` | A square on the crossing, sides parallel to the bend lines (a rhombus where |
| `_stretch_chain` | func | `snapbend/flat/edit/change_length.py:161` | The segments of one curve made longer or shorter; styles kept aligned |
| `_stretch_contours` | func | `snapbend/flat/edit/change_length.py:240` | {id(old): new} for the contours of a cluster (`replace_contours`). |
| `_stretch_curve` | func | `snapbend/flat/edit/change_length.py:174` | A copy of `curve` (a topo curve or an overlay item) stretched. |
| `_stretch_item` | func | `snapbend/flat/edit/change_length.py:211` | One overlay item (a hole, a bend, an engraving, …) stretched. An open |
| `_style_of` | func | `snapbend/flat/edit/angled_ends.py:255` | The style of the edge `segment` is a piece of; a new edge takes that of the nearest. |
| `swap_xy` | func | `snapbend/core/orientation.py:19` | The same curves mirrored on the line y = x: X and Y exchanged, still in |
| `_sweep_deg` | func | `snapbend/drawing/read_section.py:139` | Signed sweep from a0 to a1 in (-360, 360), positive when ccw. |
| `_tab_island` | func | `snapbend/flat/edit/tabs.py:78` | `count` tabs from `island` (an outer of `facing.inside`), at rays equally |
| `_tangent` | func | `snapbend/drawing/read_section.py:576` | La retta tocca l'arco in un suo capo ed è perpendicolare al raggio lì. |
| `_text_lines` | func | `snapbend/io/dxf.py:224` |  |
| `_thickness` | func | `snapbend/drawing/read_section.py:260` |  |
| `tipo_cliente_coerente` | func | `snapbend/rules/deduction.py:481` | Controlla che una calibrazione mantenga la promessa del suo |
| `to_dxf` | func | `snapbend/io/dxf.py:26` | See `FlatSheet.to_dxf()`. Returns the document written. |
| `to_json` | func | `snapbend/io/dxf.py:38` | Writes the JSON of the piece: `topo.to_json` with `part_fields`. |
| `_to_loose` | func | `snapbend/flat/edit/tabs.py:146` | Island `island` is not a part: its outer, its inners and the closed |
| `_track_length` | func | `snapbend/flat/detect.py:85` | Lunghezza di una spezzata: somma delle corde. |
| `_translated` | func | `snapbend/flat/edit/bend_openings.py:254` |  |
| `trim_bending_lines` | func | `snapbend/flat/edit/trim.py:100` | Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure |
| `_turn_deg` | func | `snapbend/core/section.py:68` | Signed rotation relative to going straight (>0 = to the left). |
| `_unique` | func | `snapbend/flat/edit/bend_openings.py:308` |  |
| `_unit` | func | `snapbend/core/section.py:73` |  |
| `_unit` | func | `snapbend/flat/reliefs.py:189` |  |
| `_value` | func | `snapbend/flat/part_fields.py:38` |  |
| `void_items` | func | `snapbend/flat/edit/common.py:30` | (item of the cluster, its contour as `voids()` gives it). |
| `voids` | func | `snapbend/flat/edit/common.py:20` | The closed cuts inside the part: the inners at odd depth and the voids of |
| `_walk` | func | `snapbend/flat/edit/angled_ends.py:157` | The outline from `at`, forwards (`step` 1) or backwards, as points |
| `_Wall` | class | `snapbend/core/panel.py:289` | `start`, `end`: how far from its two outer corners the wall stops; the |
| `_wall_edge` | func | `snapbend/flat/reliefs.py:194` | The first straight edge, walking away from the base, that goes well |
| `_warn_open_hole` | func | `snapbend/flat/detect.py:559` | An open curve with a hole role is no hole: it stays in `loose`, with a |
| `_weights` | func | `snapbend/drawing/read_section.py:385` | valore -> peso totale (o conteggio), i valori entro 1e-3 contano come uno. |
| `_widen_cluster` | func | `snapbend/flat/edit/clearance.py:209` |  |
| `widen_gaps` | func | `snapbend/flat/edit/clearance.py:249` | The gaps between the cuts of a part brought to at least `min_gap` mm by |
| `_windows` | func | `snapbend/flat/edit/tabs.py:41` | {island index: (host index, window)}: the island is a cluster whose outer |
| `_without_touching` | func | `snapbend/flat/edit/bend_openings.py:182` | `near` less the cuts an opening `width` wide would touch: moved onto the |
| `_write_entity` | func | `snapbend/flat/detect.py:1049` | I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è |
| `_write_flange_quotes` | func | `snapbend/io/dxf.py:179` |  |
| `write_part_dxf` | func | `snapbend/io/dxf.py:100` | Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE |
| `_write_reference` | func | `snapbend/io/dxf.py:272` | The whole outline before the margin, dashed around the one to cut. |
| `write_section_dxf` | func | `snapbend/io/dxf.py:64` | Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno |
| `_write_text_lines` | func | `snapbend/io/dxf.py:254` |  |

## Duplicate names

Same name defined at module level in different modules. Not automatically a bug — but each one is either two implementations of one job (merge them) or two different jobs sharing a name (rename one).

| name | defined in |
|---|---|
| `_along` | `snapbend/flat/edit/angled_ends.py:209` · `snapbend/flat/edit/bend_openings.py:275` |
| `_bends` | `snapbend/drawing/read_section.py:490` · `snapbend/flat/edit/reliefs.py:145` |
| `_check_clear` | `snapbend/flat/edit/corners.py:185` · `snapbend/flat/edit/reliefs.py:131` |
| `_read` | `snapbend/drawing/sections.py:74` · `snapbend/flat/reliefs.py:152` |
| `_unit` | `snapbend/core/section.py:73` · `snapbend/flat/reliefs.py:189` |

## Dependency rule

- `rules` never imports `topo`, `topo_dxf`, `io`, `human_layer`, `flat`, `core`, `model`, `drawing`
- `model` never imports `topo_dxf`, `io`, `human_layer`, `flat`, `core`, `drawing`
- `flat` never imports `human_layer`, `core`, `drawing`
- `core` never imports `topo_dxf`, `human_layer`, `drawing`
- `drawing` never imports `topo_dxf`, `io`, `human_layer`, `flat`, `core`
- every module never imports `topo.core`

`TYPE_CHECKING`-only imports count as violations here and must be verified by hand.

**Clean** — no violation found.

## By module

### `snapbend/` (root)

#### `snapbend/__init__.py` — 64 lines

_snapbend_

No module-level function or class.

### `snapbend/core/`

#### `snapbend/core/__init__.py` — 6 lines

_snapbend/core_

No module-level function or class.

#### `snapbend/core/bend.py` — 423 lines

_snapbend/core/bend.py_

- `estimate_k_factor(material: str, radius: float, thickness: float) -> float` — L90 — Stima un K-factor di partenza da materiale + rapporto R/T, secondo la
- **class** `Bend` — L110 — Una singola piega fra due flange consecutive.
  - methods: `from_included`, `bend_allowance`, `centerline_setback`, `outside_setback`, `inside_setback`
- **class** `FlatFlange` — L175 — Una flangia di `BentProfile` sullo sviluppo (MAP.md D72).
  - methods: `position`
- `develop_chain(flanges: List[float], bends: List[Bend], *, thickness: float, calibration, material: Optional[str]) -> Tuple[List[BendResult], List[FlatFlange]]` — L229 — A row of flanges (centerline lengths) joined by bends, laid flat: the
- **class** `BentProfile(Sheet)` — L302 — Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe.
  - methods: `develop`
- `resolve_facet_bend(calibration, thickness: float, angle_deg: float, explicit_radius: Optional[float], explicit_k: Optional[float], material: Optional[str])` — L366 — Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla

#### `snapbend/core/cone.py` — 335 lines

_snapbend/core/cone.py_

- `_polar(radius: float, angle_deg: float) -> tuple` — L87
- `_sector(r_inner: float, r_outer: float, angle: float) -> list` — L92 — Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi).
- `_faceted_sector(r_inner: float, r_outer: float, vertex_angles: list) -> list` — L105 — Settore sfaccettato fra i vertici dati: le corde esterne, un lato
- **class** `Cone(Sheet)` — L113
  - methods: `develop`, `_develop_smooth`, `_develop_faceted`

#### `snapbend/core/cylinder.py` — 243 lines

_snapbend/core/cylinder.py_

- **class** `Cylinder(Sheet)` — L87
  - methods: `develop`, `_faceted_width_and_bends`

#### `snapbend/core/orientation.py` — 22 lines

_snapbend/core/orientation.py_

- `check_orientation(orientation: str) -> None` — L12
- `swap_xy(segments: list) -> list` — L19 — The same curves mirrored on the line y = x: X and Y exchanged, still in

#### `snapbend/core/panel.py` — 522 lines

_snapbend/core/panel.py_

- **class** `PanelSide` — L39 — What is folded on one side of a `BentPanel`.
- **class** `FlatSide` — L57 — A side of a `BentPanel` on the flat pattern.
  - methods: `point`
- **class** `BentPanel(Sheet)` — L86 — outline: the base, convex, its sides at centerline like the flanges of
  - methods: `from_external`, `box`, `develop`, `_walls`, `_corner`
- **class** `_LipLimit` — L272 — How far from the corner a lip stops, at each depth from the outer face:
  - methods: `turn`
- **class** `_Wall` — L289 — `start`, `end`: how far from its two outer corners the wall stops; the
  - methods: `bent`, `outward`, `fold`, `lip`, `at`, `zone`, `lip_depths`, `outline`, `_check_lip`, `solids`
- `_lip_limit(wall: _Wall, other: _Wall, angle: float, least: float, thickness: float, short_margin: float, slack: float) -> _LipLimit` — L370 — Where the lip of `wall` stops at its corner with `other`: never nearer than
- **class** `_Corner` — L394
  - methods: `of`, `tokens`
- `_check_room(wall: _Wall, here: _Corner, after: _Corner) -> None` — L416 — The two corners leave some wall between them, and the reliefs stop
- `_ring_segments(ring: List[Any]) -> list` — L428 — The outer, from points and curves in order.
- `_overlaps(walls: List[_Wall], thickness: float) -> List[str]` — L460 — Walls and lips of different sides that share some space once folded.
- `_shared_area(a: List[Point], b: List[Point]) -> float` — L475 — Area common to two convex, counter-clockwise polygons.
- `_meet(p: Point, d: Point, q: Point, e: Point) -> Point` — L502 — Where the line through `p` along `d` meets the one through `q` along `e`.
- `_offset(points: Sequence[Point], distances: Sequence[float]) -> List[Point]` — L508 — Each side moved to its left by its own distance.

#### `snapbend/core/section.py` — 423 lines

_snapbend/core/section.py_

- `_fmt(x: float) -> str` — L64
- `_turn_deg(angle_name: float) -> float` — L68 — Signed rotation relative to going straight (>0 = to the left).
- `_unit(angle_deg: float)` — L73
- **class** `FlangeFace` — L79 — Per una flangia: la faccia ESTERNA (convessa) se è coerente da un
- **class** `FlangeQuote` — L93 — La quota da disegnare per una flangia nella vista in sezione
- **class** `Section` — L111
  - methods: `default`, `from_external_flanges`, `centerline_radius`, `name`, `to_bent_profile`, `_centerline_primitives`, `_offset_chains`, `flange_faces`, `flange_quotes`, `to_dxf`, `section`, `meta`
- `_edge_start(edge)` — L402
- `_edge_end(edge)` — L410
- `_segment(edge)` — L418

#### `snapbend/core/stretch.py` — 94 lines

_snapbend/core/stretch.py_

- **class** `BendStretch` — L24 — One bend of a stretch: its angle, the length it adds (mm), the K
- `bend_stretch(angles_deg: Sequence[float], thickness: float, *, total: Optional[float]=None, delta_k: Optional[Sequence[float]]=None, k: Optional[Sequence[Optional[float]]]=None) -> List[BendStretch]` — L34 — The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98).

#### `snapbend/core/wrapped.py` — 63 lines

_snapbend/core/wrapped.py_

- `resolve_outer_diameter(prefix: str, outer: Optional[float], inner: Optional[float], thickness: float) -> float` — L12 — Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81).
- `resolve_seam_gap(seam_margin: float, seam_overlap: float) -> float` — L33 — Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo =
- `check_end_trims(top_trim: float, bottom_trim: float, height: float) -> None` — L54 — Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo

### `snapbend/drawing/`

#### `snapbend/drawing/__init__.py` — 13 lines

_snapbend/drawing/__init__.py_

No module-level function or class.

#### `snapbend/drawing/read_section.py` — 656 lines

_snapbend/drawing/read_section.py_

- **class** `SheetThicknessTable` — L67
  - methods: `load`, `contains`
- **class** `SectionBend` — L91 — Una piega letta da sola, senza camminare il profilo (MAP.md D74): una
- **class** `SectionReading` — L106
- `_dist(a: Point, b: Point) -> float` — L126
- `_mid(a: Point, b: Point) -> Point` — L130
- `_arc_point(center: Point, radius: float, angle_deg: float) -> Point` — L134
- `_sweep_deg(a0: float, a1: float, ccw: bool) -> float` — L139 — Signed sweep from a0 to a1 in (-360, 360), positive when ccw.
- **class** `_Edge` — L149
  - methods: `__init__`, `other`, `touches`
- `read_section(segments: list, table: Optional[SheetThicknessTable]=None, join_tol: float=0.0001) -> SectionReading` — L191 — `segments`: the outline as topo primitives, in any order (`Contour.segments`,
- `_thickness(edges: List[_Edge], table: SheetThicknessTable) -> Tuple[Optional[float], List[str]]` — L260
- `_face_pair_distances(edges: List[_Edge]) -> List[Tuple[float, float]]` — L313 — (distance, overlap) for lines that genuinely face each other
- `_projection_overlap(a: _Edge, b: _Edge) -> float` — L334
- `_direction(line: _Edge) -> float` — L349
- `_perp_distance(a: _Edge, b: _Edge) -> float` — L354
- `_has_concentric_pair(edges: List[_Edge], thickness: float) -> bool` — L362
- `_cap_count(edges: List[_Edge], thickness: float) -> int` — L374 — Quante rette lunghe esattamente `thickness`: le testate di una lamiera.
- `_mode(values: List[float], weights: Optional[List[float]]=None) -> float` — L379 — Il valore più frequente (entro 1e-3); con `weights`, quello di peso totale maggiore.
- `_weights(values: List[float], weights: Optional[List[float]]=None) -> dict` — L385 — valore -> peso totale (o conteggio), i valori entro 1e-3 contano come uno.
- **class** `_RecoverError(RuntimeError)` — L398
- `_recover_centerline(edges: List[_Edge], thickness: float, tol: float)` — L402 — Returns (segments, angles, pure_arc_radius, pure_arc_angle_deg) - the
- `_compose(cl_lines: List[float], cl_turns: List[float], cl_setbacks: List[float])` — L464 — Tratti dritti della mezzeria + archi -> segmenti apice-apice e angoli
- `_partner(arc: _Edge, edges: List[_Edge], thickness: float) -> Optional[_Edge]` — L481 — L'arco concentrico ad `arc` il cui raggio differisce dello spessore.
- `_bends(edges: List[_Edge], thickness: float) -> List[SectionBend]` — L490 — Ogni coppia di archi concentrici a distanza `thickness` è una piega
- `_recover_from_one_face(edges: List[_Edge], thickness: float, tol: float)` — L509 — Mezzeria da UNA faccia (MAP.md D74), quando il contorno ha più della
- `_side(line: _Edge, p: Point) -> int` — L569 — +1 se `p` sta a sinistra della retta percorsa da start a end, -1 a destra.
- `_tangent(line: _Edge, arc: _Edge) -> bool` — L576 — La retta tocca l'arco in un suo capo ed è perpendicolare al raggio lì.
- `_canonical(segments: List[float], angles: List[float])` — L587 — A section reads the same from either end. Pick a deterministic
- `_split_into_sides(edges: List[_Edge], caps: List[_Edge], tol: float)` — L597
- `_endpoint_counts(chain: List[_Edge], tol: float)` — L617
- `_order_chain(chain: List[_Edge], start: Point, tol: float)` — L631
- `_chain_vertex(chain: List[_Edge], k: int, tol: float) -> Point` — L653

#### `snapbend/drawing/sections.py` — 79 lines

_snapbend/drawing/sections.py_

- **class** `DrawnSection` — L30 — Una sezione di lamiera trovata nella tavola.
- `find_sections(result: topo.Result, table: Optional[SheetThicknessTable]=None) -> List[DrawnSection]` — L43 — Tutti i contorni chiusi di `result` che `read_section()` dice lamiera
- `_contours(result: topo.Result) -> List[tuple]` — L58 — (contorno, cluster_ref) per ogni outer, inner e curva chiusa in loose.
- `_read(contour: ClosedContour, table: SheetThicknessTable) -> Optional[SectionReading]` — L74 — `read_section()` sugli spigoli del contorno; `None` se ha spigoli che

### `snapbend/flat/`

#### `snapbend/flat/__init__.py` — 45 lines

_snapbend/flat/__init__.py_

No module-level function or class.

#### `snapbend/flat/build.py` — 81 lines

_snapbend/flat/build.py_

- `flat_from_segments(sheet: Sheet, outer: Sequence, bend_lines: Sequence[topo.primitives.LineSeg]=(), bends: Sequence[BendResult]=(), **details: Any) -> FlatSheet` — L28 — `outer`: the topo primitives of the outline, head to tail. `bend_lines`: one
- `flat_from_outline(outline: Sequence[Point], **sheet) -> FlatSheet` — L56
- `check_outline(outline: Sequence[Point]) -> List[Point]` — L64 — The corners as floats; ValueError if they enclose nothing.
- `signed_area(points: Sequence[Point]) -> float` — L74 — Positive counter-clockwise.
- `outline_size(points: Sequence[Point]) -> dict` — L79

#### `snapbend/flat/detect.py` — 1147 lines

_snapbend/flat/detect.py_

- `_normalize_features(features) -> frozenset` — L58 — Normalizza l'argomento `features` di detect_flat() in un set di stringhe.
- `_proxy_pts(proxy) -> list` — L75 — Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi.
- `_chord_angle_deg(start, end) -> float` — L80 — Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso).
- `_track_length(pts: list) -> float` — L85 — Lunghezza di una spezzata: somma delle corde.
- `_release_touching_rings(result: topo.Result) -> None` — L95 — An unlabeled `inner` made of straight sides alone that touches the outer is
- `_mark_crossing_holes(result: topo.Result) -> None` — L123 — A circle across the edge of a larger part, half in and half out, is a hole
- `_is_countersink_bottom(inner, max_drill_diameter: float) -> bool` — L169 — L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al
- `_split_islands(result: topo.Result, max_drill_diameter: float) -> None` — L185 — Un inner a profondità pari dentro un foro è materiale staccato: tagliato
- `_mark_invalid_inners(result: topo.Result, min_distance: Optional[float]) -> None` — L235 — An unlabeled `inner` that touches the outer, or is closer to it than
- `detect_flat(doc: topo.Document, features=None, *, max_gap: Optional[float]=None, label: str='', source_file: str='', max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None, thickness: Optional[float]=None, material: Optional[str]=None, grade: Optional[str]=None, quantity: int=1, calibration='default') -> FlatSheet` — L306 — Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo:
- `_merge_engrave_copies(doc: topo.Document) -> topo.Document` — L376 — Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno
- `_detect_in_result(result: topo.Result, features, *, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None) -> topo.Result` — L392 — Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna.
- `_drop_hole_copies(result: topo.Result) -> None` — L419 — A circle given twice is one contour in `faces()`, with the copy in
- `_in_void(cluster: topo.Cluster, point) -> bool` — L442 — Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio,
- `bend_groups(cluster: topo.Cluster, bending_lines: list) -> List[list]` — L457 — The strokes of each press stroke. Two on the same straight line are ONE bend
- `describe_features(cluster: topo.Cluster) -> dict` — L486 — Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe
- `_bend_strokes(proxy, result: topo.Result) -> list` — L529 — Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento:
- `_warn_open_hole(curve, result: topo.Result) -> None` — L559 — An open curve with a hole role is no hole: it stays in `loose`, with a
- `_detect_labeled(result: topo.Result) -> None` — L574
- `_bending_line(cluster, start, end, length, source='geometric')` — L695
- `_detect_bending(result: topo.Result, bending_tolerance: float=1.0) -> None` — L708 — Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di
- `_detect_holes(result: topo.Result, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD) -> None` — L762 — Lane geometrica: promuove a `Hole` i contorni interni circolari.
- `_result_arcs(result: topo.Result) -> list[topo.primitives.CircleSeg]` — L778 — Ogni arco del risultato: ogni curva è contorno di un cluster o sta in
- `_circle(contour) -> tuple[Optional[float], Optional[tuple]]` — L791 — (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`,
- `_circular_inners(cluster: topo.Cluster) -> list` — L801 — (contour, diameter, center) per ogni inner geometricamente circolare.
- `_promote_geometric_holes(cluster: topo.Cluster, arcs: list[topo.primitives.CircleSeg], max_drill_diameter: float) -> None` — L813
- `_hole_from_contour(contour, diameter, center, *, hole_type, confidence, geometric_hint='', outer_diameter=None)` — L873
- `_labeled_hole_from_contour(contour)` — L890 — `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`.
- `_detect_engrave(result: topo.Result, engrave_tolerance: float=1.0) -> None` — L912 — Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA.
- `_engraving_from_open(proxy, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L935
- `_engraving_from_closed(curve, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L950
- `_handle_engrave_open(proxy: topo.model.OpenCurve, result: topo.Result) -> bool` — L965 — Una traccia engrave aperta va al cluster che la contiene
- `_handle_engrave_closed_loose(proxy, result: topo.Result) -> bool` — L981 — Come _handle_engrave_open ma per una traccia engrave già chiusa
- `_handle_engrave_closed(inner, cluster: topo.Cluster) -> None` — L994
- `_belongs_to_cluster(ce: ClassifiedEntity, cluster: topo.Cluster) -> bool` — L1006 — Un'entità aperta (marking/bending) appartiene al cluster se la sua
- `_assign_to_part(ce: ClassifiedEntity, result: topo.Result) -> bool` — L1021 — Scrive `ce` nel cluster che la contiene; False se nessuno la contiene:
- `_write_entity(ce: ClassifiedEntity, cluster: topo.Cluster) -> None` — L1049 — I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è
- `_probe_point(ce: ClassifiedEntity) -> Optional[tuple]` — L1069
- `_centroid(curve) -> Optional[tuple]` — L1075 — Baricentro esatto della curva chiusa; None se non racchiude area.
- `_perimeter(curve) -> float` — L1083
- `_extract_data(proxy: topo.model.OpenCurve, work_type: str) -> dict` — L1087
- `_extract_data_from_source(work_type: str, curve) -> dict` — L1120 — Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti.
- `_bending_line_from_data(data: dict, cluster_label: str) -> BendingLine` — L1135

#### `snapbend/flat/edit/__init__.py` — 17 lines

_snapbend/flat/edit/__init__.py_

No module-level function or class.

#### `snapbend/flat/edit/angled_ends.py` — 258 lines

_snapbend/flat/edit/angled_ends.py_

- **class** `AngledEnd` — L38 — An end of a bend where the outline does not go straight across.
- `find_angled_ends(flat: FlatSheet, *, v_opening: Optional[float]=None) -> List[AngledEnd]` — L58 — Every end of a bend where the angle of the outline is not 180° and a side
- `_die(flat: FlatSheet, line: BendingLine) -> Optional[float]` — L91
- `open_angled_ends(flat: FlatSheet, opening: Optional[BendOpening]=None, *, v_opening: Optional[float]=None, at: Optional[Sequence[AngledEnd]]=None) -> FlatSheet` — L99 — `opening` cut from the outline along the bend at every end of
- `_outer_ends(cluster: topo.Cluster, segments: list) -> List[tuple]` — L143 — (bend, out, at, edge) for each end on the outline. Of the strokes of one bend
- `_walk(segments: list, index: int, at: Point, out: Point, step: int) -> List[Point]` — L157 — The outline from `at`, forwards (`step` 1) or backwards, as points
- `_nearest(piece: List[Point], at: Point) -> int` — L176 — The stretch of the polyline `piece` that `at` lies on.
- `_clipped(walk: List[Point], half: float) -> Tuple[Point, ...]` — L184 — `walk` up to where it is `half` off the bend, or to an edge that runs along
- `_angle(sides) -> float` — L202 — The angle of the material between the two sides, the outline counter-clockwise.
- `_along(p: Point, direction: Point, by: float) -> Point` — L209
- `_region(end: AngledEnd, opening: BendOpening, width: float) -> list` — L213 — The closed ring to take away, from outside the part to the end of the opening.
- `_outer_without(cluster: topo.Cluster, region: list)` — L233 — A copy of the outer less `region`; ValueError if it is not a clean notch.
- `_style_of(segment, old: list, styles: list)` — L255 — The style of the edge `segment` is a piece of; a new edge takes that of the nearest.

#### `snapbend/flat/edit/bend_openings.py` — 309 lines

_snapbend/flat/edit/bend_openings.py_

- **class** `BendOpening` — L34 — The opening cut on a bend line, centred on it.
- **class** `NearCut` — L59 — A cut too near a bend.
- `find_near_cuts(flat: FlatSheet, *, min_distance: Optional[float]=None) -> List[NearCut]` — L75 — Every hole or inner contour nearer than `min_distance` to a bend line of its
- `_min_distance(flat: FlatSheet, line: BendingLine) -> float` — L111
- `open_bends(flat: FlatSheet, opening: Optional[BendOpening]=None, *, min_distance: Optional[float]=None, at: Optional[Sequence[NearCut]]=None, move_touching: bool=False) -> FlatSheet` — L122 — `opening` cut on the bend line beside every cut of `find_near_cuts()`, or
- `cut_bends(cluster: topo.Cluster, ring: list) -> None` — L177
- `_without_touching(result: topo.Result, near: List[NearCut], width: float, move: bool) -> List[NearCut]` — L182 — `near` less the cuts an opening `width` wide would touch: moved onto the
- `_follow(n: NearCut, moved: dict) -> NearCut` — L211 — `n` measured again if its cut was moved, for another bend.
- `_contour_of(n: NearCut)` — L222
- `_move(result: topo.Result, n: NearCut, contour, by: Tuple[float, float])` — L226 — The cut of `n` translated in its cluster; ValueError, nothing touched, if
- `_translated(curve, by: Tuple[float, float])` — L254
- `opening_width(flat: FlatSheet, opening: BendOpening) -> float` — L261 — That of the opening, or of the calibration for the thickness.
- `_contour(shape: str, axis: BendingLine, lo: float, hi: float, width: float) -> list` — L268
- `_along(axis: BendingLine, point) -> float` — L275
- `_at(axis: BendingLine, t: float) -> Tuple[float, float]` — L280
- `_ordered(a: float, b: float) -> Span` — L286
- `_span(axis: BendingLine, shape) -> Span` — L290 — Where a shapely shape begins and ends along the line.
- `_joined(spans: List[Span], gap: float) -> List[Span]` — L297 — The spans in order, those with less than `gap` between them made one.
- `_unique(items: list) -> list` — L308

#### `snapbend/flat/edit/change_length.py` — 347 lines

_snapbend/flat/edit/change_length.py_

- **class** `_Line` — L35 — The cut line, its left normal and the move of what lies beyond it.
  - methods: `__init__`, `side`, `strip`, `move`, `move_point`
- `_samples(seg) -> List[Point]` — L73
- `_on_line(seg, line: _Line, tolerance: float=_ON_LINE) -> bool` — L78
- `_piece_side(seg, line: _Line) -> int` — L82
- `_is_across(seg, line: _Line) -> bool` — L87 — A straight segment perpendicular to the line: over the width of the
- `_in_strip(seg, line: _Line, strip: list) -> bool` — L98 — `seg` enters the strip to remove (touching its border is not entering).
- `_folds(a, b, line: _Line) -> bool` — L106 — Two edges along the line that run back on each other.
- `_refuse(at: Point, line: _Line)` — L119
- `_shorten_chain(segments: list, styles: list, line: _Line, strip: list, closed: bool) -> Tuple[list, list]` — L124 — The segments of one curve with the strip removed; an edge wholly in
- `_lengthened(segments: list, line: _Line) -> list` — L155 — topo's pieces of one curve cut on the line, moved and bridged.
- `_stretch_chain(segments: list, styles: list, line: _Line, strip: list, closed: bool) -> Tuple[list, list]` — L161 — The segments of one curve made longer or shorter; styles kept aligned
- `_stretch_curve(curve, line: _Line, strip: list, closed: bool, **fields)` — L174 — A copy of `curve` (a topo curve or an overlay item) stretched.
- `_shift_curve(curve, line: _Line, share: float, **fields)` — L183 — A copy of `curve` translated whole by `share` times the move.
- `_point_fields(item, line: _Line, share: Optional[float]) -> dict` — L190 — The point fields of an overlay item, moved: all by `share` when the
- `_stretch_item(item, line: _Line, strip: list)` — L211 — One overlay item (a hole, a bend, an engraving, …) stretched. An open
- `_stretch_contours(contours: Iterable, line: _Line, strip: list) -> dict` — L240 — {id(old): new} for the contours of a cluster (`replace_contours`).
- `_shift_rendered(rendered, line: _Line, share: float)` — L245
- `_shift_text(text, line: _Line)` — L255 — A text beyond the line moves whole, one in the removed strip by half.
- `_reach(result: topo.Result, line: _Line) -> float` — L265
- `change_length(flat: FlatSheet, start: Point, end: Point, by: float) -> FlatSheet` — L278 — The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across

#### `snapbend/flat/edit/clearance.py` — 278 lines

_snapbend/flat/edit/clearance.py_

- **class** `_Body` — L34 — One closed boundary of a cluster; only a free-form one is deformed.
- `_is_free_form(segments: list) -> bool` — L41 — Every primitive is a clamped non-rational B-spline: a figure that can be
- `_basis(seg: topo.primitives.BSplineSeg, t: float) -> List[Tuple[int, float]]` — L50 — (index, N_i(t)) for the p+1 control points that move the point at `t`.
- `_joints(segments: list) -> Dict[Tuple[int, int], Tuple[int, int]]` — L66 — Control points that are the same point of the ring: the last of a
- `_spline_box(segments: list) -> Tuple[float, float, float, float]` — L81 — The box of the control points: it holds the curve (convex hull), which
- `_apart(a: tuple, b: tuple) -> float` — L89 — Distance between two boxes (0 when they overlap).
- `_longest(requests: dict, key, v: Vector) -> None` — L96
- `_measure(bodies: List[_Body], i: int, j: int, min_gap: float) -> list` — L101
- `_fixable(bodies: List[_Body], i: int, j: int, g) -> bool` — L108 — A gap is widened only if a free-form curve can move: a crossing has no
- `_round(bodies: List[_Body], found: Dict[Tuple[int, int], list], min_gap: float) -> Set[int]` — L114 — One correction for every fixable gap; returns the bodies that moved.
- `_displacement(body: _Body) -> float` — L154 — The largest move of a control point.
- `_settle(bodies: List[_Body], boxes: list, min_gap: float) -> Tuple[Set[int], dict, dict]` — L160 — Rounds of `_round` until no gap can be widened, or a curve is pushed
- `_narrowest(found: dict, body: int, min_gap: float) -> float` — L199 — The narrowest gap of `body` in `found`, `min_gap` if it has none.
- `_nesting(shapes: list, b: int) -> list` — L204 — What lies inside what, between shape `b` and every other.
- `_widen_cluster(result: topo.Result, cluster, min_gap: float) -> None` — L209
- `widen_gaps(flat: FlatSheet, min_gap: float) -> FlatSheet` — L249 — The gaps between the cuts of a part brought to at least `min_gap` mm by

#### `snapbend/flat/edit/common.py` — 53 lines

_snapbend/flat/edit/common.py_

- `check_positive(function: str, name: str, value) -> None` — L15
- `voids(cluster: topo.Cluster) -> List[topo.model.ClosedCurve]` — L20 — The closed cuts inside the part: the inners at odd depth and the voids of
- `void_items(cluster: topo.Cluster) -> List[Tuple[object, topo.model.ClosedCurve]]` — L30 — (item of the cluster, its contour as `voids()` gives it).
- `replace_contours(cluster: topo.Cluster, new: Dict[int, topo.Contour]) -> None` — L42 — Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the

#### `snapbend/flat/edit/corners.py` — 218 lines

_snapbend/flat/edit/corners.py_

- `chamfer_corners(flat: FlatSheet, size: float, corners: Optional[Sequence[Point]]=None) -> FlatSheet` — L28 — Chamfers the given corners, `size` mm along each of the two sides. A corner
- `round_corners(flat: FlatSheet, radius: float, corners: Optional[Sequence[Point]]=None) -> FlatSheet` — L45 — Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides.
- **class** `CornerCut` — L51 — The cut of one corner of a ring that runs head to tail.
- `_cut(flat: FlatSheet, size: float, corners: Optional[Sequence[Point]], rounded: bool) -> FlatSheet` — L68
- `_find(contour, corner: Point) -> Optional[Tuple[int, int]]` — L97 — The straight side that ends at `corner` and the one that starts there.
- `_corner_cut(contour, corner: Point, size: float, rounded: bool, bends: Sequence[Side]) -> CornerCut` — L107
- `_enters(bend: Side, p: Point, a: Point, b: Point, cross: float, setback: float) -> bool` — L142 — `bend` has a stretch, or an end on a side, in the triangle cut off at
- `_spliced(contour, cut: CornerCut)` — L163 — A copy of `contour` with the corner cut; the cut takes the style of
- `_check_clear(result: topo.Result, original, contour, cut: CornerCut) -> None` — L185 — Nothing else is drawn in the corner cut off: no other cut, no other part,
- `_net_widths(flat: FlatSheet) -> Dict[str, float]` — L206 — How much straight edge is left at the free edge of the first and of the

#### `snapbend/flat/edit/cutouts.py` — 92 lines

_snapbend/flat/edit/cutouts.py_

- `add_hole(flat: FlatSheet, center: Tuple[float, float], diameter: float) -> FlatSheet` — L22 — A round hole added to the part that has `center` on its material. It is a
- `add_inner(flat: FlatSheet, contour: Sequence) -> FlatSheet` — L47 — One closed inner contour added to the part it lies in. `contour` is a list
- `part_around(result: topo.Result, ring, what: str, ignore=None) -> topo.Cluster` — L74 — The part `ring` can be cut in: the smallest that holds it, an island

#### `snapbend/flat/edit/reliefs.py` — 159 lines

_snapbend/flat/edit/reliefs.py_

- `replace_reliefs(flat: FlatSheet, relief: Union[Relief, ReliefRule]) -> FlatSheet` — L27 — The relief at each corner of `find_reliefs()` taken out and `relief` cut in
- `_freed(found: CornerRelief, cut: ReliefCut, where: str) -> list` — L82
- `_on_bisector(found: CornerRelief, cut: ReliefCut) -> list` — L96
- `_outline(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]])` — L105 — A copy of the outer with every cut of `work` in place.
- `_check_clear(result: topo.Result, cluster: topo.Cluster, contour) -> None` — L131 — What the new outline adds or takes away has no other cut and no other part in it.
- `_bends(cluster: topo.Cluster, work: List[Tuple[CornerRelief, ReliefCut]]) -> list` — L145 — The bend lines of the cluster, each brought to the border of the new cuts.

#### `snapbend/flat/edit/tabs.py` — 301 lines

_snapbend/flat/edit/tabs.py_

- `_ray_point(contour, angle: float) -> Optional[Tuple[float, float]]` — L28 — Where the ray from the contour's centroid at `angle` (radians) leaves its
- `_windows(result: topo.Result) -> Dict[int, Tuple[int, object]]` — L41 — {island index: (host index, window)}: the island is a cluster whose outer
- `_level(k: int, windows: Dict[int, Tuple[int, object]]) -> int` — L61 — How many windows contain island `k`: deeper islands are merged first.
- `_holds_at(item: Link, island, at, width: float) -> bool` — L69 — `item` already touches `island` within `2 * width` of `at`.
- `_tab_island(facing: Facing, island, count: int, width: float, placed: List[Link], warnings: list, name: str, skip: set) -> None` — L78 — `count` tabs from `island` (an outer of `facing.inside`), at rays equally
- `_distance(contour, at) -> float` — L89
- `_place(facing: Facing, boundary, at, width: float, placed: List[Link], warnings: list, name: str, skip: set=frozenset()) -> None` — L93 — One tab from `boundary` at `at`, to the nearest other boundary of
- `_points_by_window(facings: Dict[int, Facing], points: Sequence, width: float) -> Tuple[Dict[int, list], list]` — L113 — ({id(window): [(boundary, point)]}, unused): each caller's point goes to
- `_connected(links: List[Link], owner: Dict[int, int], root: int) -> set` — L130 — The clusters joined to `root` by a chain of `links`; `owner` maps each
- `_to_loose(result: topo.Result, host: int, island: int) -> None` — L146 — Island `island` is not a part: its outer, its inners and the closed
- `_merge(result: topo.Result, host: int, island: int) -> None` — L165 — Island `island` becomes material of `host`: its inners, overlay, loose
- `add_tabs(flat: FlatSheet, width: float=2.0, count: int=4, min_size: float=1.0, points: Optional[Sequence[Tuple[float, float]]]=None, small_to_loose: bool=False) -> FlatSheet` — L179 — Tabs between every island and its window (MAP.md D93): an island is a

#### `snapbend/flat/edit/trim.py` — 119 lines

_snapbend/flat/edit/trim.py_

- **class** `DashPattern` — L26 — Misure del tratteggio di una piega: `head` sul primo capo, `tail`
- `cut_bend(bend: BendingLine, ring: list, keep: str) -> List[BendingLine]` — L42 — The pieces of `bend` "inside" or "outside" the closed `ring`, one
- `clip_bending_lines(flat: FlatSheet) -> FlatSheet` — L58 — Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del
- `trim_bending_lines(flat: FlatSheet, pattern: Union[DashPattern, DashRule]) -> FlatSheet` — L100 — Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure

#### `snapbend/flat/features/__init__.py` — 36 lines

_snapbend/flat/features/__init__.py_

No module-level function or class.

#### `snapbend/flat/features/bending_line.py` — 66 lines

_snapbend/flat/features/bending_line.py_

- **class** `BendingLine(topo.model.OpenCurve)` — L23
  - methods: `contours`, `to_dict`

#### `snapbend/flat/features/classified.py` — 33 lines

_snapbend/flat/features/classified.py_

- **class** `ClassifiedEntity` — L14 — Risultato della classificazione di una entità da detect_flat().

#### `snapbend/flat/features/engraving.py` — 57 lines

_snapbend/flat/features/engraving.py_

- **class** `Engraving(topo.model.OpenCurve)` — L29
  - methods: `contours`, `to_dict`

#### `snapbend/flat/features/hole.py` — 67 lines

_snapbend/flat/features/hole.py_

- **class** `Hole(topo.model.ClosedCurve)` — L28
  - methods: `is_void`, `contours`, `to_dict`

#### `snapbend/flat/features/invalid.py` — 47 lines

_snapbend/flat/features/invalid.py_

- **class** `Invalid(topo.model.ClosedCurve)` — L23
  - methods: `is_void`, `contours`, `to_dict`

#### `snapbend/flat/features/render.py` — 24 lines

_snapbend/flat/features/render.py_

- **class** `RenderContour` — L21

#### `snapbend/flat/holes.py` — 32 lines

_snapbend/flat/holes.py_

- `is_threaded_hole(center: Tuple[float, float], radius: float, all_arcs: list[topo.primitives.CircleSeg], tolerance_center: float=1.0, angle_tolerance: float=35.0, max_radius_ratio: float=THREADED_ARC_MAX_RADIUS_RATIO) -> bool` — L17 — True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance``

#### `snapbend/flat/part_fields.py` — 99 lines

_snapbend/flat/part_fields.py_

- `_value(value: PerPart, cluster: topo.Cluster)` — L38
- `part_fields(*, grade: PerPart=NOT_AVAILABLE, thickness_mm: PerPart=NOT_AVAILABLE, quantity: PerPart=1, extra: Optional[Union[dict, Callable[[topo.Cluster], dict]]]=None) -> Callable[[topo.Cluster], dict]` — L42 — La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di

#### `snapbend/flat/reliefs.py` — 240 lines

_snapbend/flat/reliefs.py_

- **class** `CornerRelief` — L29 — A corner of the base between two bends, counter-clockwise: `bend_a` stops
  - methods: `is_sharp`
- **class** `_BendEnd` — L59 — Where a bend line, going `out`, meets the outline: on edge `index` of the ring.
- `ring(cluster: topo.Cluster) -> Tuple[list, list]` — L68 — (segments, styles) of the outer, counter-clockwise; styles aligned, None
- `samples(segment, pieces: int=16) -> List[Point]` — L81 — Points on `segment`, ends included; a line has only its ends.
- `find_reliefs(flat: FlatSheet) -> List[CornerRelief]` — L89 — Every corner where two bends of a part meet, with the relief drawn there.
- `bend_ends(bend: BendingLine, segments: list) -> List[_BendEnd]` — L117 — The two ends of the bend carried onto the outline; an end that never
- `_crossing(a: _BendEnd, b: _BendEnd) -> Optional[Point]` — L138 — Where the two lines meet, if it is ahead of both and the base is on the
- `_read(cluster, segments: list, a: _BendEnd, b: _BendEnd, crossing: Point) -> CornerRelief` — L152
- `_unit(p: Point, q: Point) -> Point` — L189
- `_wall_edge(segments: list, index: int, step: int, crossing: Point, reach: float) -> Optional[int]` — L194 — The first straight edge, walking away from the base, that goes well
- `_foot(near: Point, out: Point, crossing: Point, bend_out: Point) -> Optional[Point]` — L207 — Where the line of a wall edge crosses the bend line of its wall; None if
- `_depth(cut: list, corner: ReliefCorner, reach: float) -> float` — L217 — From the crossing to the cut along the bisector, into the base.
- `_shape(cut: list, corner: ReliefCorner, depth: float, on_a: Point) -> Optional[Relief]` — L225 — The shape whose border goes through every point of the cut.

#### `snapbend/flat/roles.py` — 102 lines

_snapbend/flat/roles.py_

- `is_structural(role) -> bool` — L71 — Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/

#### `snapbend/flat/sheet.py` — 120 lines

_snapbend/flat/sheet.py_

- **class** `FlatSheet(Sheet)` — L22 — result:     the geometry, a `topo.Result`: outlines, cuts, bend lines
  - methods: `from_outline`, `clusters`, `loose`, `texts`, `is_valid`, `errors`, `warnings`, `bending_lines`, `set_bends`, `to_dxf`, `to_json`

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

- `develop_from_external_flanges(external_flanges: List[float], bends: List[Bend], thickness: float, width: float, calibration: Optional[object]=None, material: Optional[str]=None, orientation: str='horizontal', label: str='bent_profile') -> FlatSheet` — L35 — Come `BentProfile.develop()`, ma `external_flanges` sono quote
- `export_part(section: 'Section', width: float, path: str, calibration: Optional[object]=None, include_section: bool=False, include_header: bool=False, margin: float=20.0)` — L66 — Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32):

### `snapbend/io/`

#### `snapbend/io/__init__.py` — 5 lines

_snapbend/io_

No module-level function or class.

#### `snapbend/io/dxf.py` — 281 lines

_snapbend/io/dxf.py_

- `to_dxf(flat: 'FlatSheet', path, annotate: bool=True, show_margin_reference: bool=False)` — L26 — See `FlatSheet.to_dxf()`. Returns the document written.
- `to_json(flat: 'FlatSheet', path, grade: Optional[str]=None, quantity: Optional[int]=None, extra=None)` — L38 — Writes the JSON of the piece: `topo.to_json` with `part_fields`.
- `write_section_dxf(section: 'Section', quotes: List['FlangeQuote'], path: str, quote_clearance: float=8.0, annotate: bool=True)` — L64 — Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno
- `write_part_dxf(flat: 'FlatSheet', path: str, section: Optional[list]=None, quotes: Optional[List['FlangeQuote']]=None, thickness: Optional[float]=None, include_header: bool=False, quote_clearance: float=8.0, margin: float=20.0)` — L100 — Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE
- `_draw(doc_out, segments: list, attribs: Dict[str, Any]) -> None` — L166 — Lines and arcs drawn as they are, for reference: never a part to cut.
- `_write_flange_quotes(doc_out, quotes: List['FlangeQuote'], thickness: float, clearance: float) -> None` — L179
- `_header(flat: 'FlatSheet') -> List[str]` — L216 — What is known of the piece; nothing at all if nobody said anything.
- `_text_lines(label: str, data: Dict[str, Any]) -> List[str]` — L224
- `_bend_lines(bends: List[Any]) -> List[str]` — L231 — Una riga per piega nell'header — gli stessi numeri che dice
- `_write_text_lines(doc_out, lines: List[str], x0: float, y0: float, layer: str='Notes') -> None` — L254
- `_write_reference(doc_out, segments: list) -> None` — L272 — The whole outline before the margin, dashed around the one to cut.

### `snapbend/model/`

#### `snapbend/model/__init__.py` — 6 lines

_snapbend/model_

No module-level function or class.

#### `snapbend/model/bend_result.py` — 61 lines

_snapbend/model/bend_result.py_

- **class** `BendResult` — L15 — angle:          degrees of rotation from flat
  - methods: `to_dict`

#### `snapbend/model/relief.py` — 274 lines

_snapbend/model/relief.py_

- `along(p: Point, direction: Point, distance: float) -> Point` — L24
- `dot(a: Point, b: Point) -> float` — L28
- `minus(a: Point, b: Point) -> Point` — L32
- **class** `ReliefCorner` — L37 — A corner of the base between two walls, on the flat; `a` is the wall that
  - methods: `known`, `outward`, `half_angle`
- **class** `ReliefCut` — L82 — start, end:         where the cut leaves the edge of wall `a` and meets that of `b`
- **class** `Relief(ABC)` — L95 — The shape of a corner relief. A new shape says three things about itself:
  - methods: `contains`, `_exit`, `_border`, `cut`
- `_check_sizes(**sizes: Optional[float]) -> None` — L124
- **class** `RoundRelief(Relief)` — L131 — A disc on the crossing of the bend lines. `diameter=None`: as wide as the
  - methods: `_radius`, `contains`, `_exit`, `_border`
- **class** `SquareRelief(Relief)` — L164 — A square on the crossing, sides parallel to the bend lines (a rhombus where
  - methods: `_offsets`, `_half`, `contains`, `_exit`, `_border`
- **class** `OblongRelief(Relief)` — L215 — A parabola on the bisector: tip in the base, open towards the corner. It
  - methods: `_depth`, `_local`, `_from_tip`, `_opening`, `contains`, `_exit`, `_border`

#### `snapbend/model/sheet.py` — 63 lines

_snapbend/model/sheet.py_

- **class** `Sheet` — L19 — Every value is the caller's to give and None when nobody said it: nothing is
  - methods: `known_thickness`, `resolved_calibration`, `check_quantity`, `sheet_data`

### `snapbend/rules/`

#### `snapbend/rules/__init__.py` — 7 lines

_snapbend/rules_

No module-level function or class.

#### `snapbend/rules/deduction.py` — 538 lines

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
- `tipo_cliente_coerente(calibration: Calibration) -> list[str]` — L481 — Controlla che una calibrazione mantenga la promessa del suo

#### `snapbend/rules/officina.py` — 42 lines

_snapbend/rules/officina.py_

- `set_officina(path) -> None` — L21 — Sceglie la cartella officina per questo programma; None la toglie.
- `officina_folder() -> Optional[Path]` — L27 — La cartella officina scelta con `set_officina`; None se nessuna.
- `officina_file(*parts: str) -> Optional[Path]` — L36 — Un file dentro la cartella officina, se c'è una cartella officina e il file esiste.

## Internal dependencies

Which `snapbend` modules each module imports — "what works with what". Modules with no internal import are omitted.

| module | imports |
|---|---|
| `snapbend/__init__.py` | `snapbend.core.bend` · `snapbend.core.cone` · `snapbend.core.cylinder` · `snapbend.core.panel` · `snapbend.core.section` · `snapbend.core.stretch` · `snapbend.drawing.read_section` · `snapbend.flat.sheet` · `snapbend.human_layer` · `snapbend.model.bend_result` · `snapbend.model.relief` · `snapbend.model.sheet` · `snapbend.rules.deduction` · `snapbend.rules.officina` |
| `snapbend/core/bend.py` | `snapbend.core.orientation` · `snapbend.flat.build` · `snapbend.flat.sheet` · `snapbend.model.bend_result` · `snapbend.model.sheet` · `snapbend.rules.deduction` |
| `snapbend/core/cone.py` | `snapbend.core.bend` · `snapbend.core.orientation` · `snapbend.core.wrapped` · `snapbend.flat.build` · `snapbend.flat.sheet` · `snapbend.model.sheet` |
| `snapbend/core/cylinder.py` | `snapbend.core.bend` · `snapbend.core.orientation` · `snapbend.core.wrapped` · `snapbend.flat.build` · `snapbend.flat.sheet` · `snapbend.model.sheet` |
| `snapbend/core/panel.py` | `snapbend.core.bend` · `snapbend.flat.build` · `snapbend.flat.sheet` · `snapbend.model.bend_result` · `snapbend.model.relief` · `snapbend.model.sheet` · `snapbend.rules.deduction` |
| `snapbend/core/section.py` | `snapbend.core.bend` · `snapbend.io.dxf` · `snapbend.rules.deduction` |
| `snapbend/drawing/__init__.py` | `snapbend.drawing.sections` |
| `snapbend/drawing/read_section.py` | `snapbend.rules.officina` |
| `snapbend/drawing/sections.py` | `snapbend.drawing.read_section` |
| `snapbend/flat/__init__.py` | `snapbend.flat.detect` · `snapbend.flat.edit` · `snapbend.flat.features` · `snapbend.flat.part_fields` · `snapbend.flat.reliefs` · `snapbend.flat.roles` · `snapbend.flat.sheet` · `snapbend.flat.thresholds` |
| `snapbend/flat/build.py` | `snapbend.flat.detect` · `snapbend.flat.roles` · `snapbend.flat.sheet` · `snapbend.model.bend_result` · `snapbend.model.sheet` |
| `snapbend/flat/detect.py` | `snapbend.flat.features` · `snapbend.flat.holes` · `snapbend.flat.roles` · `snapbend.flat.sheet` · `snapbend.flat.thresholds` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/__init__.py` | `snapbend.flat.edit.angled_ends` · `snapbend.flat.edit.bend_openings` · `snapbend.flat.edit.change_length` · `snapbend.flat.edit.clearance` · `snapbend.flat.edit.corners` · `snapbend.flat.edit.cutouts` · `snapbend.flat.edit.reliefs` · `snapbend.flat.edit.tabs` · `snapbend.flat.edit.trim` |
| `snapbend/flat/edit/angled_ends.py` | `snapbend.flat.edit.bend_openings` · `snapbend.flat.edit.common` · `snapbend.flat.features` · `snapbend.flat.reliefs` · `snapbend.flat.sheet` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/bend_openings.py` | `snapbend.flat.edit.common` · `snapbend.flat.edit.cutouts` · `snapbend.flat.edit.trim` · `snapbend.flat.features` · `snapbend.flat.sheet` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/change_length.py` | `snapbend.flat.edit.common` · `snapbend.flat.sheet` |
| `snapbend/flat/edit/clearance.py` | `snapbend.flat.edit.common` · `snapbend.flat.sheet` |
| `snapbend/flat/edit/corners.py` | `snapbend.flat.edit.common` · `snapbend.flat.sheet` |
| `snapbend/flat/edit/cutouts.py` | `snapbend.flat.edit.common` · `snapbend.flat.features` · `snapbend.flat.roles` · `snapbend.flat.sheet` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/reliefs.py` | `snapbend.flat.edit.common` · `snapbend.flat.reliefs` · `snapbend.flat.sheet` · `snapbend.model.relief` |
| `snapbend/flat/edit/tabs.py` | `snapbend.flat.edit.common` · `snapbend.flat.sheet` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/trim.py` | `snapbend.flat.features` · `snapbend.flat.sheet` |
| `snapbend/flat/features/__init__.py` | `snapbend.flat.features.bending_line` · `snapbend.flat.features.classified` · `snapbend.flat.features.engraving` · `snapbend.flat.features.hole` · `snapbend.flat.features.invalid` · `snapbend.flat.features.render` |
| `snapbend/flat/features/bending_line.py` | `snapbend.flat.features.render` · `snapbend.flat.roles` · `snapbend.model.bend_result` |
| `snapbend/flat/features/engraving.py` | `snapbend.flat.features.render` · `snapbend.flat.roles` |
| `snapbend/flat/features/hole.py` | `snapbend.flat.features.render` · `snapbend.flat.roles` |
| `snapbend/flat/features/invalid.py` | `snapbend.flat.features.render` · `snapbend.flat.roles` |
| `snapbend/flat/holes.py` | `snapbend.flat.thresholds` |
| `snapbend/flat/part_fields.py` | `snapbend.flat.detect` |
| `snapbend/flat/reliefs.py` | `snapbend.flat.features` · `snapbend.flat.sheet` · `snapbend.model.relief` |
| `snapbend/flat/sheet.py` | `snapbend.flat.build` · `snapbend.flat.detect` · `snapbend.flat.features` · `snapbend.io.dxf` · `snapbend.model.bend_result` · `snapbend.model.sheet` |
| `snapbend/human_layer.py` | `snapbend.core.bend` · `snapbend.core.section` · `snapbend.flat.sheet` · `snapbend.io.dxf` · `snapbend.rules.deduction` |
| `snapbend/io/dxf.py` | `snapbend.core.section` · `snapbend.flat.part_fields` · `snapbend.flat.roles` · `snapbend.flat.sheet` |
| `snapbend/model/sheet.py` | `snapbend.rules.deduction` |
| `snapbend/rules/deduction.py` | `snapbend.rules.officina` |

