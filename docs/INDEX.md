# snapbend — code index

**Generated file — do not edit by hand.** Regenerate with:

```
python tests/gen_index.py
```

What this is: the lookup table of *what already exists* in the package, down to internal helpers. `docs/API.md` documents the public surface (`snapbend.<name>`) with full cards; this file lists every module-level function and class so nothing gets rewritten because it was not found. Signatures and docstring lines come straight from the source, so they cannot drift.

`41` modules · `199` module-level functions · `30` classes · `7165` lines of code.

Sections: [Lookup](#lookup) · [Duplicate names](#duplicate-names) · [Dependency rule](#dependency-rule) · [By module](#by-module) · [Internal dependencies](#internal-dependencies)

---

## Lookup

Every module-level name in the package, alphabetically. **Search here before writing a new helper.**

| name | kind | location | what |
|---|---|---|---|
| `add_hole` | func | `snapbend/flat/edit/cutouts.py:23` | A round hole added to the part that has `center` on its material. It is a |
| `add_inner` | func | `snapbend/flat/edit/cutouts.py:47` | One closed inner contour added to the part it lies in. `contour` is a list |
| `add_tabs` | func | `snapbend/flat/edit/tabs.py:224` | Tabs between every island and its window (MAP.md D93): an island is a |
| `_apart` | func | `snapbend/flat/edit/clearance.py:94` | Distance between two boxes (0 when they overlap). |
| `_arc_point` | func | `snapbend/rules/read_section.py:131` |  |
| `_assign_to_part` | func | `snapbend/flat/detect.py:889` | Scrive `ce` nel cluster che la contiene; False se nessuno la contiene: |
| `_basis` | func | `snapbend/flat/edit/clearance.py:55` | (index, N_i(t)) for the p+1 control points that move the point at `t`. |
| `_belongs_to_cluster` | func | `snapbend/flat/detect.py:874` | Un'entità aperta (marking/bending) appartiene al cluster se la sua |
| `Bend` | class | `snapbend/core/bend.py:104` | Una singola piega fra due flange consecutive. |
| `bend_allowance_din6935` | func | `snapbend/rules/deduction.py:86` | Lunghezza dell'asse neutro dentro la piega, con K stimato DIN 6935. |
| `bend_allowance_from_deduction` | func | `snapbend/rules/deduction.py:65` | Inversa di `bend_deduction` a mezzeria: dall'accorciamento (es. un |
| `bend_deduction` | func | `snapbend/rules/deduction.py:49` | Accorciamento di piega, formula della fibra neutra. |
| `_bend_lines` | func | `snapbend/io/dxf.py:356` | Una riga per piega nell'header — gli stessi numeri che dice |
| `bend_stretch` | func | `snapbend/core/stretch.py:34` | The stretch of each bend, one `BendStretch` per angle, in order (MAP.md D98). |
| `_bend_strokes` | func | `snapbend/flat/detect.py:419` | Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento: |
| `_bending_line` | func | `snapbend/flat/detect.py:565` |  |
| `_bending_line_from_data` | func | `snapbend/flat/detect.py:1003` |  |
| `BendingLine` | class | `snapbend/flat/model/bending_line.py:22` |  |
| `BendResult` | class | `snapbend/core/bend.py:169` | Esito del calcolo di UNA piega dentro `BentProfile.develop()` (o di |
| `_bends` | func | `snapbend/rules/read_section.py:485` | Ogni coppia di archi concentrici a distanza `thickness` è una piega |
| `BendStretch` | class | `snapbend/core/stretch.py:24` | One bend of a stretch: its angle, the length it adds (mm), the K |
| `BentProfile` | class | `snapbend/core/bend.py:257` | Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe. |
| `_Body` | class | `snapbend/flat/edit/clearance.py:33` | One closed boundary of a cluster and how it may move. |
| `_bridge` | func | `snapbend/flat/edit/change_length.py:121` |  |
| `Calibration` | class | `snapbend/rules/deduction.py:247` | Una calibrazione = i dati di calcolo di un'officina. |
| `_canonical` | func | `snapbend/rules/read_section.py:582` | A section reads the same from either end. Pick a deterministic |
| `_cap` | func | `snapbend/model/section.py:416` |  |
| `_cap_count` | func | `snapbend/rules/read_section.py:369` | Quante rette lunghe esattamente `thickness`: le testate di una lamiera. |
| `centerline_to_external_flange` | func | `snapbend/rules/deduction.py:153` | Inversa di `external_to_centerline_flange`: da mezzeria a esterno-esterno. |
| `_centroid` | func | `snapbend/flat/detect.py:943` | Baricentro esatto della curva chiusa; None se non racchiude area. |
| `_chain_vertex` | func | `snapbend/rules/read_section.py:648` |  |
| `chamfer_corners` | func | `snapbend/flat/edit/corners.py:23` | Chamfers the given corners, `size` mm along each of the two sides. A corner |
| `change_length` | func | `snapbend/flat/edit/change_length.py:323` | The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across |
| `_check_clear` | func | `snapbend/flat/edit/corners.py:92` | Nothing else is drawn in the corner cut off: no other cut, no other part, |
| `check_end_trims` | func | `snapbend/model/geometry.py:89` | Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo |
| `_check_orientation` | func | `snapbend/model/geometry.py:40` |  |
| `check_positive` | func | `snapbend/flat/edit/common.py:15` |  |
| `check_size` | func | `snapbend/model/corners.py:133` |  |
| `_chord_angle_deg` | func | `snapbend/flat/detect.py:79` | Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso). |
| `_circle` | func | `snapbend/flat/detect.py:659` | (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`, |
| `_circular_inners` | func | `snapbend/flat/detect.py:669` | (contour, diameter, center) per ogni inner geometricamente circolare. |
| `ClassifiedEntity` | class | `snapbend/flat/model/classified.py:14` | Risultato della classificazione di una entità da detect_flat(). |
| `clip_bending_lines` | func | `snapbend/flat/edit/trim.py:41` | Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del |
| `_compose` | func | `snapbend/rules/read_section.py:459` | Tratti dritti della mezzeria + archi -> segmenti apice-apice e angoli |
| `Cone` | class | `snapbend/core/cone.py:144` |  |
| `_connected` | func | `snapbend/flat/edit/tabs.py:157` | The clusters joined to `root` by a chain of `links`; `owner` maps each |
| `_contours` | func | `snapbend/drawing/sections.py:59` | (contorno, cluster_ref) per ogni outer, inner e curva chiusa in loose. |
| `CornerArc` | class | `snapbend/model/corners.py:29` | Angles in degrees, as in the "arc" of `FlatGeometry.entities`. |
| `CornerCut` | class | `snapbend/model/corners.py:39` | The cut of one corner of a ring that runs head to tail. |
| `_count_bends` | func | `snapbend/flat/detect.py:348` | Colpi di piega (non tratti). Due tratti sulla stessa retta sono UNA piega |
| `_cut` | func | `snapbend/flat/edit/change_length.py:107` | (piece, side) for each piece of `seg` in its order: side +1 beyond the |
| `_cut` | func | `snapbend/flat/edit/corners.py:42` |  |
| `cut_corner` | func | `snapbend/model/corners.py:64` | The cut at `corner` of a closed ring: a chamfer with legs `size`, or an arc of |
| `cut_flat_geometry` | func | `snapbend/model/corners.py:171` | The body of `FlatGeometry.chamfer_corners()` / `.round_corners()`. On any |
| `Cylinder` | class | `snapbend/core/cylinder.py:81` |  |
| `DashPattern` | class | `snapbend/flat/edit/trim.py:25` | Misure del tratteggio di una piega: `head` sul primo capo, `tail` |
| `deduction_din6935` | func | `snapbend/rules/deduction.py:91` | Accorciamento di piega con K stimato DIN 6935 (scorciatoia di |
| `DeductionInfo` | class | `snapbend/rules/deduction.py:207` | Accorciamento di piega + da dove viene il numero. |
| `default_radius` | func | `snapbend/rules/deduction.py:112` | Raggio interno quando non c'è né un raggio esplicito né una cava nota: |
| `describe_features` | func | `snapbend/flat/detect.py:376` | Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe |
| `_detect_bending` | func | `snapbend/flat/detect.py:578` | Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di |
| `_detect_engrave` | func | `snapbend/flat/detect.py:780` | Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA. |
| `detect_flat` | func | `snapbend/flat/detect.py:237` | Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo: |
| `_detect_holes` | func | `snapbend/flat/detect.py:630` | Lane geometrica: promuove a `Hole` i contorni interni circolari. |
| `_detect_in_result` | func | `snapbend/flat/detect.py:307` | Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna. |
| `_detect_labeled` | func | `snapbend/flat/detect.py:449` |  |
| `develop_from_external_flanges` | func | `snapbend/human_layer.py:35` | Come `BentProfile.develop()`, ma `external_flanges` sono quote |
| `_direction` | func | `snapbend/rules/read_section.py:344` |  |
| `_displacement` | func | `snapbend/flat/edit/clearance.py:171` | The largest move of the boundary: the translation of a rigid one, the |
| `_dist` | func | `snapbend/rules/read_section.py:123` |  |
| `_distance` | func | `snapbend/flat/edit/tabs.py:116` |  |
| `DrawnSection` | class | `snapbend/drawing/sections.py:31` | Una sezione di lamiera trovata nella tavola. |
| `_drop_clusters` | func | `snapbend/flat/edit/tabs.py:210` | Removes the clusters in `gone` and renumbers every `cluster_ref`. |
| `_Edge` | class | `snapbend/rules/read_section.py:146` |  |
| `_edge_end` | func | `snapbend/model/section.py:408` |  |
| `_edge_start` | func | `snapbend/model/section.py:400` |  |
| `_edge_to_entity` | func | `snapbend/model/section.py:420` |  |
| `_endpoint_counts` | func | `snapbend/rules/read_section.py:612` |  |
| `Engraving` | class | `snapbend/flat/model/engraving.py:29` |  |
| `_engraving_from_closed` | func | `snapbend/flat/detect.py:818` |  |
| `_engraving_from_open` | func | `snapbend/flat/detect.py:803` |  |
| `ensure_overlay` | func | `snapbend/flat/topo_gaps.py:32` | `cluster.overlay`, created at the first write. |
| `_enters` | func | `snapbend/model/corners.py:146` | `bend` has a stretch, or an end on a side, in the triangle cut off at |
| `_entities_bbox` | func | `snapbend/io/dxf.py:253` | Bbox degli entity grezzi (linee/archi, schema `FlatGeometry.entities`) |
| `_entity` | func | `snapbend/drawing/sections.py:87` | Segmento nativo di topo -> entità dello schema di `read_section()` |
| `estimate_k_factor` | func | `snapbend/core/bend.py:84` | Stima un K-factor di partenza da materiale + rapporto R/T, secondo la |
| `_exploded` | func | `snapbend/model/corners.py:201` | The outer with every polygon turned into its sides. |
| `export_part` | func | `snapbend/human_layer.py:66` | Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32): |
| `external_flanges_to_centerline` | func | `snapbend/rules/deduction.py:167` | Converte l'intero elenco di flange (come lo si passerebbe a |
| `external_to_centerline_deduction` | func | `snapbend/rules/deduction.py:99` | Converte un accorciamento riferito alle quote esterne (come nei .bnc |
| `external_to_centerline_flange` | func | `snapbend/rules/deduction.py:132` | Converte la lunghezza ESTERNO-ESTERNO di una flangia (apice virtuale |
| `_extract_data` | func | `snapbend/flat/detect.py:955` |  |
| `_extract_data_from_source` | func | `snapbend/flat/detect.py:988` | Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti. |
| `_face_pair_distances` | func | `snapbend/rules/read_section.py:308` | (distance, overlap) for lines that genuinely face each other |
| `_faceted_sector_outline` | func | `snapbend/core/cone.py:106` | Perimetro del settore sfaccettato fra i vertici dati: N corde esterne, un |
| `_find` | func | `snapbend/model/corners.py:138` |  |
| `find_sections` | func | `snapbend/drawing/sections.py:44` | Tutti i contorni chiusi di `result` che `read_section()` dice lamiera |
| `_fixable` | func | `snapbend/flat/edit/clearance.py:113` | A gap is widened only if something can move it: a crossing has no |
| `FlangeFace` | class | `snapbend/model/section.py:78` | Per una flangia: la faccia ESTERNA (convessa) se è coerente da un |
| `FlangeQuote` | class | `snapbend/model/section.py:92` | La quota da disegnare per una flangia nella vista in sezione |
| `FlatFlange` | class | `snapbend/core/bend.py:202` | Una flangia di `BentProfile` sullo sviluppo (MAP.md D72). |
| `FlatGeometry` | class | `snapbend/model/geometry.py:151` | Sviluppo piano di una forma sviluppabile — output di Cone.develop() / |
| `_fmt` | func | `snapbend/model/section.py:63` |  |
| `_folds` | func | `snapbend/flat/edit/change_length.py:145` | Two edges along the line that run back on each other. |
| `_handle_engrave_closed` | func | `snapbend/flat/detect.py:862` |  |
| `_handle_engrave_closed_loose` | func | `snapbend/flat/detect.py:849` | Come _handle_engrave_open ma per una traccia engrave già chiusa |
| `_handle_engrave_open` | func | `snapbend/flat/detect.py:833` | Una traccia engrave aperta va al cluster che la contiene |
| `_has_concentric_pair` | func | `snapbend/rules/read_section.py:357` |  |
| `has_corner` | func | `snapbend/model/corners.py:59` | `corner` is where a straight side ends and the next one starts. |
| `_holds_at` | func | `snapbend/flat/edit/tabs.py:96` | `item` already touches `island` within `2 * width` of `at`. |
| `Hole` | class | `snapbend/flat/model/hole.py:28` |  |
| `_hole_from_contour` | func | `snapbend/flat/detect.py:741` |  |
| `_in_strip` | func | `snapbend/flat/edit/change_length.py:137` | `seg` enters the strip to remove (touching its border is not entering). |
| `_in_void` | func | `snapbend/flat/detect.py:333` | Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio, |
| `Invalid` | class | `snapbend/flat/model/invalid.py:21` |  |
| `_is_across` | func | `snapbend/flat/edit/change_length.py:126` | A straight segment perpendicular to the line: over the width of the |
| `_is_countersink_bottom` | func | `snapbend/flat/detect.py:128` | L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al |
| `is_structural` | func | `snapbend/flat/roles.py:71` | Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/ |
| `is_threaded_hole` | func | `snapbend/flat/holes.py:17` | True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance`` |
| `_join_rings` | func | `snapbend/flat/edit/tabs.py:70` | The open chains of primitives joined head to tail into closed rings |
| `_joint` | func | `snapbend/flat/edit/corners.py:68` |  |
| `_joint` | func | `snapbend/model/corners.py:218` |  |
| `_joints` | func | `snapbend/flat/edit/clearance.py:71` | Control points that are the same point of the ring: the last of a |
| `k_din6935` | func | `snapbend/rules/deduction.py:75` | Stima DIN 6935 del fattore K (in [0, 0.5]), dal SOLO rapporto |
| `_labeled_hole_from_contour` | func | `snapbend/flat/detect.py:758` | `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`. |
| `_level` | func | `snapbend/flat/edit/tabs.py:62` | How many windows contain island `k`: deeper islands are merged first. |
| `_Line` | class | `snapbend/flat/edit/change_length.py:32` | The cut line, its left normal and the move of what lies beyond it. |
| `_longest` | func | `snapbend/flat/edit/clearance.py:101` |  |
| `_mark_invalid_inners` | func | `snapbend/flat/detect.py:196` | Un `inner` senza ruolo a meno di `min_distance` mm dall'outer (misura: |
| `_measure` | func | `snapbend/flat/edit/clearance.py:106` |  |
| `_merge` | func | `snapbend/flat/edit/tabs.py:192` | Island `island` becomes material of `host`: its inners, overlay, loose |
| `_merge_engrave_copies` | func | `snapbend/flat/detect.py:291` | Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno |
| `_meta_lines` | func | `snapbend/io/dxf.py:346` |  |
| `_mid` | func | `snapbend/rules/read_section.py:127` |  |
| `_mode` | func | `snapbend/flat/edit/clearance.py:41` | `spline` when every primitive is a clamped non-rational B-spline (it is |
| `_mode` | func | `snapbend/rules/read_section.py:374` | Il valore più frequente (entro 1e-3); con `weights`, quello di peso totale maggiore. |
| `near` | func | `snapbend/flat/topo_gaps.py:19` | The `topo.geometry.gap` between the borders of two closed contours if it is |
| `_net_widths` | func | `snapbend/model/corners.py:226` | How much straight edge is left at the free edge of the first and of the |
| `_normalize_features` | func | `snapbend/flat/detect.py:57` | Normalizza l'argomento `features` di detect_flat() in un set di stringhe. |
| `officina_file` | func | `snapbend/rules/officina.py:36` | Un file dentro la cartella officina, se c'è una cartella officina e il file esiste. |
| `officina_folder` | func | `snapbend/rules/officina.py:27` | La cartella officina scelta con `set_officina`; None se nessuna. |
| `_on_line` | func | `snapbend/flat/edit/change_length.py:83` |  |
| `_order_chain` | func | `snapbend/rules/read_section.py:626` |  |
| `order_meta` | func | `snapbend/model/geometry.py:101` | I dati d'ordine di un generatore per `.meta` (MAP.md D96): il grado del |
| `_ordered` | func | `snapbend/flat/edit/change_length.py:92` | `pieces` (the tiles of `seg` from `cut_by`) in the order of `seg`. |
| `_part_around` | func | `snapbend/flat/edit/cutouts.py:74` | The part `ring` can be cut in: the smallest that holds it, an island |
| `part_fields` | func | `snapbend/flat/part_fields.py:42` | La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di |
| `_partner` | func | `snapbend/rules/read_section.py:476` | L'arco concentrico ad `arc` il cui raggio differisce dello spessore. |
| `_perimeter` | func | `snapbend/flat/detect.py:951` |  |
| `_perp_distance` | func | `snapbend/rules/read_section.py:349` |  |
| `_piece_side` | func | `snapbend/flat/edit/change_length.py:87` |  |
| `_place` | func | `snapbend/flat/edit/tabs.py:120` | One tab from `boundary` at `at`, to the nearest other boundary of |
| `_point_fields` | func | `snapbend/flat/edit/change_length.py:235` | The point fields of an overlay item, moved: all by `share` when the |
| `_points_by_window` | func | `snapbend/flat/edit/tabs.py:140` | ({id(window): [(boundary, point)]}, unused): each caller's point goes to |
| `polar_point` | func | `snapbend/model/geometry.py:30` | Punto a coordinate polari (angolo in gradi). |
| `_probe_point` | func | `snapbend/flat/detect.py:937` |  |
| `_projection_overlap` | func | `snapbend/rules/read_section.py:329` |  |
| `_promote_geometric_holes` | func | `snapbend/flat/detect.py:681` |  |
| `_proxy_pts` | func | `snapbend/flat/detect.py:74` | Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi. |
| `radius_from_v_opening` | func | `snapbend/rules/deduction.py:106` | Stima del raggio interno di piega in aria da una cava a V. |
| `_ray_point` | func | `snapbend/flat/edit/tabs.py:29` | Where the ray from the contour's centroid at `angle` (radians) leaves its |
| `_reach` | func | `snapbend/flat/edit/change_length.py:310` |  |
| `_read` | func | `snapbend/drawing/sections.py:75` | `read_section()` sugli spigoli del contorno; `None` se ha spigoli che |
| `read_section` | func | `snapbend/rules/read_section.py:190` |  |
| `_recover_centerline` | func | `snapbend/rules/read_section.py:397` | Returns (segments, angles, pure_arc_radius, pure_arc_angle_deg) - the |
| `_recover_from_one_face` | func | `snapbend/rules/read_section.py:504` | Mezzeria da UNA faccia (MAP.md D74), quando il contorno ha più della |
| `_RecoverError` | class | `snapbend/rules/read_section.py:393` |  |
| `_refuse` | func | `snapbend/flat/edit/change_length.py:158` |  |
| `_release_touching_rings` | func | `snapbend/flat/detect.py:94` | Un `inner` senza ruolo che tocca l'outer non è un contorno interno del |
| `RenderContour` | class | `snapbend/flat/model/render.py:21` |  |
| `replace_contours` | func | `snapbend/flat/edit/common.py:36` | Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the |
| `_resized` | func | `snapbend/model/corners.py:214` |  |
| `resolve_calibration` | func | `snapbend/core/bend.py:411` | Nome stringa -> `Calibration` caricata, oggetto già risolto -> se |
| `resolve_facet_bend` | func | `snapbend/core/bend.py:422` | Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla |
| `resolve_outer_diameter` | func | `snapbend/model/geometry.py:47` | Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81). |
| `resolve_seam_gap` | func | `snapbend/model/geometry.py:68` | Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo = |
| `_result_arcs` | func | `snapbend/flat/detect.py:646` | Ogni arco del risultato: ogni curva è contorno di un cluster o sta in |
| `_round` | func | `snapbend/flat/edit/clearance.py:123` | One correction for every fixable gap; returns the bodies that moved. |
| `round_corners` | func | `snapbend/flat/edit/corners.py:37` | Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides. |
| `_samples` | func | `snapbend/flat/edit/change_length.py:78` |  |
| `Section` | class | `snapbend/model/section.py:110` |  |
| `SectionBend` | class | `snapbend/rules/read_section.py:88` | Una piega letta da sola, senza camminare il profilo (MAP.md D74): una |
| `SectionReading` | class | `snapbend/rules/read_section.py:103` |  |
| `_sector_entities` | func | `snapbend/core/cone.py:81` | Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi). |
| `set_officina` | func | `snapbend/rules/officina.py:21` | Sceglie la cartella officina per questo programma; None la toglie. |
| `SheetThicknessTable` | class | `snapbend/rules/read_section.py:64` |  |
| `_shift_curve` | func | `snapbend/flat/edit/change_length.py:228` | A copy of `curve` translated whole by `share` times the move. |
| `_shift_rendered` | func | `snapbend/flat/edit/change_length.py:290` |  |
| `_shift_text` | func | `snapbend/flat/edit/change_length.py:300` | A text beyond the line moves whole, one in the removed strip by half. |
| `_shorten_chain` | func | `snapbend/flat/edit/change_length.py:163` | The segments of one curve with the strip removed; an edge wholly in |
| `_side` | func | `snapbend/rules/read_section.py:564` | +1 se `p` sta a sinistra della retta percorsa da start a end, -1 a destra. |
| `_sides` | func | `snapbend/flat/edit/corners.py:63` |  |
| `splice` | func | `snapbend/model/corners.py:114` | The ring `edges` with `joint` (the chamfer or the arc) in place of the |
| `_spliced` | func | `snapbend/flat/edit/corners.py:76` | A copy of `contour` with the corner cut; the cut takes the style of |
| `_spline_box` | func | `snapbend/flat/edit/clearance.py:86` | The box of the control points: it holds the curve (convex hull), which |
| `_split_into_sides` | func | `snapbend/rules/read_section.py:592` |  |
| `_split_islands` | func | `snapbend/flat/detect.py:144` | Un inner a profondità pari dentro un foro è materiale staccato: tagliato |
| `_stretch_chain` | func | `snapbend/flat/edit/change_length.py:194` | The segments of one curve cut, moved and bridged; styles kept aligned |
| `_stretch_contours` | func | `snapbend/flat/edit/change_length.py:285` | {id(old): new} for the contours of a cluster (`replace_contours`). |
| `_stretch_curve` | func | `snapbend/flat/edit/change_length.py:219` | A copy of `curve` (a topo curve or an overlay item) stretched. |
| `_stretch_item` | func | `snapbend/flat/edit/change_length.py:256` | One overlay item (a hole, a bend, an engraving, …) stretched. An open |
| `swap_xy` | func | `snapbend/model/geometry.py:117` | Riflette la geometria lungo la diagonale y=x (scambia gli assi X/Y) — il |
| `_sweep_deg` | func | `snapbend/rules/read_section.py:136` | Signed sweep from a0 to a1 in (-360, 360), positive when ccw. |
| `_tab_island` | func | `snapbend/flat/edit/tabs.py:105` | `count` tabs from `island` (an outer of `facing.inside`), at rays equally |
| `_tangent` | func | `snapbend/rules/read_section.py:571` | La retta tocca l'arco in un suo capo ed è perpendicolare al raggio lì. |
| `_thickness` | func | `snapbend/rules/read_section.py:255` |  |
| `tipo_cliente_coerente` | func | `snapbend/rules/deduction.py:438` | Controlla che una calibrazione mantenga la promessa del suo |
| `to_dxf` | func | `snapbend/io/dxf.py:71` | Scrive `flat` su file DXF via topo_dxf.to_dxf() — layer/colori coerenti |
| `to_json` | func | `snapbend/io/dxf.py:106` | Scrive su file il JSON del pezzo, dallo stesso Result in memoria che |
| `_to_loose` | func | `snapbend/flat/edit/tabs.py:173` | Island `island` is not a part: its outer, its inners and the closed |
| `to_topo_result` | func | `snapbend/io/dxf.py:26` | Traduce `flat` in un Result passando da topo.load_geometry() + |
| `_track_length` | func | `snapbend/flat/detect.py:84` | Lunghezza di una spezzata: somma delle corde. |
| `trim_bending_lines` | func | `snapbend/flat/edit/trim.py:91` | Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure |
| `_turn_deg` | func | `snapbend/model/section.py:67` | Signed rotation relative to going straight (>0 = to the left). |
| `_unit` | func | `snapbend/model/section.py:72` |  |
| `_value` | func | `snapbend/flat/part_fields.py:38` |  |
| `voids` | func | `snapbend/flat/edit/common.py:20` | The closed cuts inside the part: the inners at odd depth and the voids of |
| `_weights` | func | `snapbend/rules/read_section.py:380` | valore -> peso totale (o conteggio), i valori entro 1e-3 contano come uno. |
| `_widen_cluster` | func | `snapbend/flat/edit/clearance.py:180` |  |
| `widen_gaps` | func | `snapbend/flat/edit/clearance.py:252` | Every local minimum of the distance between the cuts of a part brought to |
| `_windows` | func | `snapbend/flat/edit/tabs.py:42` | {island index: (host index, window)}: the island is a cluster whose outer |
| `_write_entity` | func | `snapbend/flat/detect.py:917` | I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è |
| `_write_flange_quotes` | func | `snapbend/io/dxf.py:309` |  |
| `_write_meta_block` | func | `snapbend/io/dxf.py:395` |  |
| `write_part_dxf` | func | `snapbend/io/dxf.py:184` | Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE |
| `_write_reference_lines` | func | `snapbend/io/dxf.py:403` | Disegna il contorno PIENO (prima del margine) — non solo due lati |
| `write_section_dxf` | func | `snapbend/io/dxf.py:146` | Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno |
| `_write_section_view_entities` | func | `snapbend/io/dxf.py:275` | Disegna la vista in sezione come linee/archi diretti, traslati di |
| `_write_text_lines` | func | `snapbend/io/dxf.py:379` |  |

## Duplicate names

Same name defined at module level in different modules. Not automatically a bug — but each one is either two implementations of one job (merge them) or two different jobs sharing a name (rename one).

| name | defined in |
|---|---|
| `_cut` | `snapbend/flat/edit/change_length.py:107` · `snapbend/flat/edit/corners.py:42` |
| `_joint` | `snapbend/flat/edit/corners.py:68` · `snapbend/model/corners.py:218` |
| `_mode` | `snapbend/flat/edit/clearance.py:41` · `snapbend/rules/read_section.py:374` |

## Dependency rule

- `core` never imports `topo`, `topo_dxf`, `io`, `human_layer`, `flat`
- `model` never imports `topo`, `topo_dxf`, `human_layer`, `flat`
- `rules` never imports `topo`, `topo_dxf`, `io`, `human_layer`, `flat`
- every module never imports `topo.core`

`TYPE_CHECKING`-only imports count as violations here and must be verified by hand.

**Clean** — no violation found.

## By module

### `snapbend/` (root)

#### `snapbend/__init__.py` — 65 lines

_snapbend_

No module-level function or class.

### `snapbend/core/`

#### `snapbend/core/__init__.py` — 7 lines

_snapbend/core_

No module-level function or class.

#### `snapbend/core/bend.py` — 479 lines

_snapbend/core/bend.py_

- `estimate_k_factor(material: str, radius: float, thickness: float) -> float` — L84 — Stima un K-factor di partenza da materiale + rapporto R/T, secondo la
- **class** `Bend` — L104 — Una singola piega fra due flange consecutive.
  - methods: `from_included`, `bend_allowance`, `centerline_setback`, `outside_setback`, `inside_setback`
- **class** `BendResult` — L169 — Esito del calcolo di UNA piega dentro `BentProfile.develop()` (o di
  - methods: `to_dict`
- **class** `FlatFlange` — L202 — Una flangia di `BentProfile` sullo sviluppo (MAP.md D72).
  - methods: `position`
- **class** `BentProfile` — L257 — Profilo piegato: N flange (quote a MEZZERIA) unite da N-1 pieghe.
  - methods: `_resolve_calibration`, `develop`
- `resolve_calibration(calibration)` — L411 — Nome stringa -> `Calibration` caricata, oggetto già risolto -> se
- `resolve_facet_bend(calibration, thickness: float, angle_deg: float, explicit_radius: Optional[float], explicit_k: Optional[float], material: str)` — L422 — Risolve raggio e K per UNA piega a faccette di `Cone`/`Cylinder` dalla

#### `snapbend/core/cone.py` — 384 lines

_snapbend/core/cone.py_

- `_sector_entities(r_inner: float, r_outer: float, angle: float, role: str=None) -> list` — L81 — Settore anulare simmetrico rispetto a X, ampiezza angolare `angle` (gradi).
- `_faceted_sector_outline(r_inner: float, r_outer: float, vertex_angles: list, role: str) -> list` — L106 — Perimetro del settore sfaccettato fra i vertici dati: N corde esterne, un
- **class** `Cone` — L144
  - methods: `develop`, `_develop_smooth`, `_develop_faceted`

#### `snapbend/core/cylinder.py` — 263 lines

_snapbend/core/cylinder.py_

- **class** `Cylinder` — L81
  - methods: `develop`, `_faceted_width_and_bends`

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

#### `snapbend/flat/__init__.py` — 39 lines

_snapbend/flat/__init__.py_

No module-level function or class.

#### `snapbend/flat/detect.py` — 1015 lines

_snapbend/flat/detect.py_

- `_normalize_features(features) -> frozenset` — L57 — Normalizza l'argomento `features` di detect_flat() in un set di stringhe.
- `_proxy_pts(proxy) -> list` — L74 — Vertici di un proxy aperto (OpenCurve), derivati dai suoi segmenti nativi.
- `_chord_angle_deg(start, end) -> float` — L79 — Angolo della corda start→end in gradi, modulo 180 (una retta non ha verso).
- `_track_length(pts: list) -> float` — L84 — Lunghezza di una spezzata: somma delle corde.
- `_release_touching_rings(result: topo.Result) -> None` — L94 — Un `inner` senza ruolo che tocca l'outer non è un contorno interno del
- `_is_countersink_bottom(inner, max_drill_diameter: float) -> bool` — L128 — L'inner è il cerchio piccolo di una svasatura: un cerchio concentrico al
- `_split_islands(result: topo.Result, max_drill_diameter: float) -> None` — L144 — Un inner a profondità pari dentro un foro è materiale staccato: tagliato
- `_mark_invalid_inners(result: topo.Result, min_distance: float) -> None` — L196 — Un `inner` senza ruolo a meno di `min_distance` mm dall'outer (misura:
- `detect_flat(doc: topo.Document, features=None, *, max_gap: Optional[float]=None, label: str='', source_file: str='', max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None) -> topo.Result` — L237 — Legge un pezzo piano (file di taglio, sviluppo) dal `Document` di topo:
- `_merge_engrave_copies(doc: topo.Document) -> topo.Document` — L291 — Una copia di `doc` con i tratti d'incisione scritti due volte fusi in uno
- `_detect_in_result(result: topo.Result, features, *, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD, bending_tolerance: float=1.0, engrave_tolerance: float=1.0, min_inner_distance: Optional[float]=None) -> topo.Result` — L307 — Le lane di `detect_flat()` su un `Result` già letto. Muta `result` e lo ritorna.
- `_in_void(cluster: topo.Cluster, point) -> bool` — L333 — Il punto non sta sul materiale del pezzo: fuori dall'outer (un intaglio,
- `_count_bends(cluster: topo.Cluster, bending_lines: list) -> int` — L348 — Colpi di piega (non tratti). Due tratti sulla stessa retta sono UNA piega
- `describe_features(cluster: topo.Cluster) -> dict` — L376 — Conteggio ricco per i tipi **noti di topo** — fori per tipo, pieghe
- `_bend_strokes(proxy, result: topo.Result) -> list` — L419 — Una curva di ruolo piega con più segmenti, una `OpenCurve` per segmento:
- `_detect_labeled(result: topo.Result) -> None` — L449
- `_bending_line(cluster, start, end, length, source='geometric')` — L565
- `_detect_bending(result: topo.Result, bending_tolerance: float=1.0) -> None` — L578 — Una piega attraversa il pezzo (`topo.geometry.splits_contour`, prolungata di
- `_detect_holes(result: topo.Result, max_drill_diameter: float=HOLE_DIAMETER_THRESHOLD) -> None` — L630 — Lane geometrica: promuove a `Hole` i contorni interni circolari.
- `_result_arcs(result: topo.Result) -> list[topo.primitives.CircleSeg]` — L646 — Ogni arco del risultato: ogni curva è contorno di un cluster o sta in
- `_circle(contour) -> tuple[Optional[float], Optional[tuple]]` — L659 — (diametro, centro) se il contorno è un cerchio per `topo.geometry.contour_shape`,
- `_circular_inners(cluster: topo.Cluster) -> list` — L669 — (contour, diameter, center) per ogni inner geometricamente circolare.
- `_promote_geometric_holes(cluster: topo.Cluster, arcs: list[topo.primitives.CircleSeg], max_drill_diameter: float) -> None` — L681
- `_hole_from_contour(contour, diameter, center, *, hole_type, confidence, geometric_hint='', outer_diameter=None)` — L741
- `_labeled_hole_from_contour(contour)` — L758 — `Contour` con ruolo foro da role_rules → `Hole(source="labeled")`.
- `_detect_engrave(result: topo.Result, engrave_tolerance: float=1.0) -> None` — L780 — Inferenza geometrica delle incisioni — NON ANCORA IMPLEMENTATA.
- `_engraving_from_open(proxy, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L803
- `_engraving_from_closed(curve, cluster_label: str='', source: str='labeled', confidence: float=1.0) -> Engraving` — L818
- `_handle_engrave_open(proxy: topo.model.OpenCurve, result: topo.Result) -> bool` — L833 — Una traccia engrave aperta va al cluster che la contiene
- `_handle_engrave_closed_loose(proxy, result: topo.Result) -> bool` — L849 — Come _handle_engrave_open ma per una traccia engrave già chiusa
- `_handle_engrave_closed(inner, cluster: topo.Cluster) -> None` — L862
- `_belongs_to_cluster(ce: ClassifiedEntity, cluster: topo.Cluster) -> bool` — L874 — Un'entità aperta (marking/bending) appartiene al cluster se la sua
- `_assign_to_part(ce: ClassifiedEntity, result: topo.Result) -> bool` — L889 — Scrive `ce` nel cluster che la contiene; False se nessuno la contiene:
- `_write_entity(ce: ClassifiedEntity, cluster: topo.Cluster) -> None` — L917 — I dati dell'entità nell'overlay, sotto `<tipo>_entities`. La piega no: è
- `_probe_point(ce: ClassifiedEntity) -> Optional[tuple]` — L937
- `_centroid(curve) -> Optional[tuple]` — L943 — Baricentro esatto della curva chiusa; None se non racchiude area.
- `_perimeter(curve) -> float` — L951
- `_extract_data(proxy: topo.model.OpenCurve, work_type: str) -> dict` — L955
- `_extract_data_from_source(work_type: str, curve) -> dict` — L988 — Dati di un'entità chiusa (`ClosedCurve`) letti sui suoi segmenti.
- `_bending_line_from_data(data: dict, cluster_label: str) -> BendingLine` — L1003

#### `snapbend/flat/edit/__init__.py` — 14 lines

_snapbend/flat/edit/__init__.py_

No module-level function or class.

#### `snapbend/flat/edit/change_length.py` — 377 lines

_snapbend/flat/edit/change_length.py_

- **class** `_Line` — L32 — The cut line, its left normal and the move of what lies beyond it.
  - methods: `__init__`, `side`, `region`, `strip`, `move`, `move_point`
- `_samples(seg) -> List[Point]` — L78
- `_on_line(seg, line: _Line, tolerance: float=_ON_LINE) -> bool` — L83
- `_piece_side(seg, line: _Line) -> int` — L87
- `_ordered(seg, pieces: list) -> list` — L92 — `pieces` (the tiles of `seg` from `cut_by`) in the order of `seg`.
- `_cut(seg, line: _Line, region: list) -> List[Tuple[object, int]]` — L107 — (piece, side) for each piece of `seg` in its order: side +1 beyond the
- `_bridge(at: Point, line: _Line, outward: bool)` — L121
- `_is_across(seg, line: _Line) -> bool` — L126 — A straight segment perpendicular to the line: over the width of the
- `_in_strip(seg, line: _Line, strip: list) -> bool` — L137 — `seg` enters the strip to remove (touching its border is not entering).
- `_folds(a, b, line: _Line) -> bool` — L145 — Two edges along the line that run back on each other.
- `_refuse(at: Point, line: _Line)` — L158
- `_shorten_chain(segments: list, styles: list, line: _Line, strip: list, closed: bool) -> Tuple[list, list]` — L163 — The segments of one curve with the strip removed; an edge wholly in
- `_stretch_chain(segments: list, styles: list, line: _Line, region: list, closed: bool) -> Tuple[list, list]` — L194 — The segments of one curve cut, moved and bridged; styles kept aligned
- `_stretch_curve(curve, line: _Line, region: list, closed: bool, **fields)` — L219 — A copy of `curve` (a topo curve or an overlay item) stretched.
- `_shift_curve(curve, line: _Line, share: float, **fields)` — L228 — A copy of `curve` translated whole by `share` times the move.
- `_point_fields(item, line: _Line, share: Optional[float]) -> dict` — L235 — The point fields of an overlay item, moved: all by `share` when the
- `_stretch_item(item, line: _Line, region: list)` — L256 — One overlay item (a hole, a bend, an engraving, …) stretched. An open
- `_stretch_contours(contours: Iterable, line: _Line, region: list) -> dict` — L285 — {id(old): new} for the contours of a cluster (`replace_contours`).
- `_shift_rendered(rendered, line: _Line, share: float)` — L290
- `_shift_text(text, line: _Line)` — L300 — A text beyond the line moves whole, one in the removed strip by half.
- `_reach(result: topo.Result, line: _Line) -> float` — L310
- `change_length(result: topo.Result, start: Point, end: Point, by: float) -> topo.Result` — L323 — The part made longer (`by > 0`) or shorter (`by < 0`) by `by` mm across

#### `snapbend/flat/edit/clearance.py` — 281 lines

_snapbend/flat/edit/clearance.py_

- **class** `_Body` — L33 — One closed boundary of a cluster and how it may move.
- `_mode(segments: list, movable: bool) -> str` — L41 — `spline` when every primitive is a clamped non-rational B-spline (it is
- `_basis(seg: topo.primitives.BSplineSeg, t: float) -> List[Tuple[int, float]]` — L55 — (index, N_i(t)) for the p+1 control points that move the point at `t`.
- `_joints(segments: list) -> Dict[Tuple[int, int], Tuple[int, int]]` — L71 — Control points that are the same point of the ring: the last of a
- `_spline_box(segments: list) -> Tuple[float, float, float, float]` — L86 — The box of the control points: it holds the curve (convex hull), which
- `_apart(a: tuple, b: tuple) -> float` — L94 — Distance between two boxes (0 when they overlap).
- `_longest(requests: dict, key, v: Vector) -> None` — L101
- `_measure(bodies: List[_Body], i: int, j: int, min_gap: float) -> list` — L106
- `_fixable(bodies: List[_Body], i: int, j: int, g) -> bool` — L113 — A gap is widened only if something can move it: a crossing has no
- `_round(bodies: List[_Body], found: Dict[Tuple[int, int], list], min_gap: float) -> Set[int]` — L123 — One correction for every fixable gap; returns the bodies that moved.
- `_displacement(body: _Body) -> float` — L171 — The largest move of the boundary: the translation of a rigid one, the
- `_widen_cluster(result: topo.Result, cluster, min_gap: float) -> None` — L180
- `widen_gaps(result: topo.Result, min_gap: float) -> topo.Result` — L252 — Every local minimum of the distance between the cuts of a part brought to

#### `snapbend/flat/edit/common.py` — 45 lines

_snapbend/flat/edit/common.py_

- `check_positive(function: str, name: str, value) -> None` — L15
- `voids(cluster: topo.Cluster) -> List[topo.model.ClosedCurve]` — L20 — The closed cuts inside the part: the inners at odd depth and the voids of
- `replace_contours(cluster: topo.Cluster, new: Dict[int, topo.Contour]) -> None` — L36 — Puts in `cluster` the contours of `new`, {id(old): new}, in the place of the

#### `snapbend/flat/edit/corners.py` — 110 lines

_snapbend/flat/edit/corners.py_

- `chamfer_corners(result: topo.Result, size: float, corners: Sequence[Point]) -> topo.Result` — L23 — Chamfers the given corners, `size` mm along each of the two sides. A corner
- `round_corners(result: topo.Result, radius: float, corners: Sequence[Point]) -> topo.Result` — L37 — Like `chamfer_corners()`, with an arc of `radius` tangent to the two sides.
- `_cut(result: topo.Result, size: float, corners: Sequence[Point], rounded: bool) -> topo.Result` — L42
- `_sides(contour) -> List[Optional[Tuple[Point, Point]]]` — L63
- `_joint(cut: CornerCut)` — L68
- `_spliced(contour, cut: CornerCut, joint)` — L76 — A copy of `contour` with the corner cut; the cut takes the style of
- `_check_clear(result: topo.Result, original, contour, cut: CornerCut, joint) -> None` — L92 — Nothing else is drawn in the corner cut off: no other cut, no other part,

#### `snapbend/flat/edit/cutouts.py` — 90 lines

_snapbend/flat/edit/cutouts.py_

- `add_hole(result: topo.Result, center: Tuple[float, float], diameter: float) -> topo.Result` — L23 — A round hole added to the part that has `center` on its material. It is a
- `add_inner(result: topo.Result, contour: Sequence) -> topo.Result` — L47 — One closed inner contour added to the part it lies in. `contour` is a list
- `_part_around(result: topo.Result, ring, what: str) -> topo.Cluster` — L74 — The part `ring` can be cut in: the smallest that holds it, an island

#### `snapbend/flat/edit/tabs.py` — 343 lines

_snapbend/flat/edit/tabs.py_

- `_ray_point(contour, angle: float) -> Optional[Tuple[float, float]]` — L29 — Where the ray from the contour's centroid at `angle` (radians) leaves its
- `_windows(result: topo.Result) -> Dict[int, Tuple[int, object]]` — L42 — {island index: (host index, window)}: the island is a cluster whose outer
- `_level(k: int, windows: Dict[int, Tuple[int, object]]) -> int` — L62 — How many windows contain island `k`: deeper islands are merged first.
- `_join_rings(pieces: List[list]) -> List[list]` — L70 — The open chains of primitives joined head to tail into closed rings
- `_holds_at(item: Link, island, at, width: float) -> bool` — L96 — `item` already touches `island` within `2 * width` of `at`.
- `_tab_island(facing: Facing, island, count: int, width: float, placed: List[Link], warnings: list, name: str, skip: set) -> None` — L105 — `count` tabs from `island` (an outer of `facing.inside`), at rays equally
- `_distance(contour, at) -> float` — L116
- `_place(facing: Facing, boundary, at, width: float, placed: List[Link], warnings: list, name: str, skip: set=frozenset()) -> None` — L120 — One tab from `boundary` at `at`, to the nearest other boundary of
- `_points_by_window(facings: Dict[int, Facing], points: Sequence, width: float) -> Tuple[Dict[int, list], list]` — L140 — ({id(window): [(boundary, point)]}, unused): each caller's point goes to
- `_connected(links: List[Link], owner: Dict[int, int], root: int) -> set` — L157 — The clusters joined to `root` by a chain of `links`; `owner` maps each
- `_to_loose(result: topo.Result, host: int, island: int) -> None` — L173 — Island `island` is not a part: its outer, its inners and the closed
- `_merge(result: topo.Result, host: int, island: int, depth_shift: int, parent) -> None` — L192 — Island `island` becomes material of `host`: its inners, overlay, loose
- `_drop_clusters(result: topo.Result, gone: set) -> None` — L210 — Removes the clusters in `gone` and renumbers every `cluster_ref`.
- `add_tabs(result: topo.Result, width: float=2.0, count: int=4, min_size: float=1.0, points: Optional[Sequence[Tuple[float, float]]]=None, small_to_loose: bool=False) -> topo.Result` — L224 — Tabs between every island and its window (MAP.md D93): an island is a

#### `snapbend/flat/edit/trim.py` — 109 lines

_snapbend/flat/edit/trim.py_

- **class** `DashPattern` — L25 — Misure del tratteggio di una piega: `head` sul primo capo, `tail`
- `clip_bending_lines(result: topo.Result) -> topo.Result` — L41 — Ogni `BendingLine` ridotta alla parte che sta dentro l'outer attuale del
- `trim_bending_lines(result: topo.Result, pattern: Union[DashPattern, DashRule]) -> topo.Result` — L91 — Tratteggia ogni `BendingLine` di `result` con `pattern`: le stesse misure

#### `snapbend/flat/holes.py` — 32 lines

_snapbend/flat/holes.py_

- `is_threaded_hole(center: Tuple[float, float], radius: float, all_arcs: list[topo.primitives.CircleSeg], tolerance_center: float=1.0, angle_tolerance: float=35.0, max_radius_ratio: float=THREADED_ARC_MAX_RADIUS_RATIO) -> bool` — L17 — True se attorno al cerchio c'è un arco a ~270° (entro ``angle_tolerance``

#### `snapbend/flat/model/__init__.py` — 34 lines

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

#### `snapbend/flat/model/invalid.py` — 45 lines

_snapbend/flat/model/invalid.py_

- **class** `Invalid(topo.model.ClosedCurve)` — L21
  - methods: `is_void`, `contours`, `to_dict`

#### `snapbend/flat/model/render.py` — 24 lines

_snapbend/flat/model/render.py_

- **class** `RenderContour` — L21

#### `snapbend/flat/part_fields.py` — 99 lines

_snapbend/flat/part_fields.py_

- `_value(value: PerPart, cluster: topo.Cluster)` — L38
- `part_fields(*, grade: PerPart=NOT_AVAILABLE, thickness_mm: PerPart=NOT_AVAILABLE, quantity: PerPart=1, extra: Optional[Union[dict, Callable[[topo.Cluster], dict]]]=None) -> Callable[[topo.Cluster], dict]` — L42 — La funzione `extra` per `topo.to_json(result, extra=...)`, con i dati di

#### `snapbend/flat/roles.py` — 102 lines

_snapbend/flat/roles.py_

- `is_structural(role) -> bool` — L71 — Predicato strutturale COMPLETO: outer/inner (motore) + hole/countersink/

#### `snapbend/flat/thresholds.py` — 29 lines

_snapbend/flat/thresholds.py_

No module-level function or class.

#### `snapbend/flat/topo_gaps.py` — 36 lines

_snapbend/flat/topo_gaps.py_

- `near(a, b, limit: float=TOUCH) -> Optional[topo.geometry.Gap]` — L19 — The `topo.geometry.gap` between the borders of two closed contours if it is
- `ensure_overlay(cluster: topo.Cluster) -> topo.Overlay` — L32 — `cluster.overlay`, created at the first write.

### `snapbend/` (root)

#### `snapbend/human_layer.py` — 96 lines

_snapbend/human_layer.py_

- `develop_from_external_flanges(external_flanges: List[float], bends: List[Bend], thickness: float, width: float, calibration: Optional[object]=None, material: str='acciaio', orientation: str='horizontal', label: str='bent_profile') -> FlatGeometry` — L35 — Come `BentProfile.develop()`, ma `external_flanges` sono quote
- `export_part(section: 'Section', width: float, path: str, calibration: Optional[object]=None, include_section: bool=False, include_header: bool=False, margin: float=20.0)` — L66 — Esporta un pezzo su un UNICO file DXF a livelli (Fase 3, MAP.md D32):

### `snapbend/io/`

#### `snapbend/io/__init__.py` — 6 lines

_snapbend/io_

No module-level function or class.

#### `snapbend/io/dxf.py` — 438 lines

_snapbend/io/dxf.py_

- `to_topo_result(flat: 'FlatGeometry')` — L26 — Traduce `flat` in un Result passando da topo.load_geometry() +
- `to_dxf(flat: 'FlatGeometry', path: str, annotate: bool=True, show_margin_reference: bool=False)` — L71 — Scrive `flat` su file DXF via topo_dxf.to_dxf() — layer/colori coerenti
- `to_json(flat: 'FlatGeometry', path: str, grade: Optional[str]=None, quantity: Optional[int]=None, extra=None)` — L106 — Scrive su file il JSON del pezzo, dallo stesso Result in memoria che
- `write_section_dxf(section: 'Section', quotes: List['FlangeQuote'], path: str, quote_clearance: float=8.0, annotate: bool=True)` — L146 — Esporta la vista in sezione (Fase 3.3/3.4, MAP.md D31): il contorno
- `write_part_dxf(flat: 'FlatGeometry', path: str, section_flat: Optional['FlatGeometry']=None, quotes: Optional[List['FlangeQuote']]=None, thickness: Optional[float]=None, include_header: bool=False, quote_clearance: float=8.0, margin: float=20.0)` — L184 — Esporta un pezzo su un unico file a LIVELLI impilati in VERTICALE
- `_entities_bbox(entities: List[Dict[str, Any]])` — L253 — Bbox degli entity grezzi (linee/archi, schema `FlatGeometry.entities`)
- `_write_section_view_entities(doc_out, entities: List[Dict[str, Any]], dx: float, dy: float, layer: str='SectionView') -> None` — L275 — Disegna la vista in sezione come linee/archi diretti, traslati di
- `_write_flange_quotes(doc_out, quotes: List['FlangeQuote'], thickness: float, clearance: float) -> None` — L309
- `_meta_lines(label: str, meta: Dict[str, Any], bends: Optional[List[Any]]=None) -> List[str]` — L346
- `_bend_lines(bends: List[Any]) -> List[str]` — L356 — Una riga per piega nell'header — gli stessi numeri che dice
- `_write_text_lines(doc_out, lines: List[str], x0: float, y0: float, layer: str='Notes') -> None` — L379
- `_write_meta_block(doc_out, result, label: str, meta: Dict[str, Any], bends: Optional[List[Any]]=None) -> None` — L395
- `_write_reference_lines(doc_out, reference_entities: List[Dict[str, Any]]) -> None` — L403 — Disegna il contorno PIENO (prima del margine) — non solo due lati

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

#### `snapbend/model/geometry.py` — 313 lines

_snapbend/model/geometry.py_

- `polar_point(radius: float, angle_deg: float, origin: Tuple[float, float]=(0.0, 0.0)) -> Tuple[float, float]` — L30 — Punto a coordinate polari (angolo in gradi).
- `_check_orientation(orientation: str) -> None` — L40
- `resolve_outer_diameter(prefix: str, outer: Optional[float], inner: Optional[float], thickness: float) -> float` — L47 — Diametro ESTERNO a partire da quello dato, esterno o interno (MAP.md D81).
- `resolve_seam_gap(seam_margin: float, seam_overlap: float) -> float` — L68 — Gioco della cucitura longitudinale CON SEGNO (MAP.md D84): positivo =
- `check_end_trims(top_trim: float, bottom_trim: float, height: float) -> None` — L89 — Accorciamenti alle due estremità dell'altezza (MAP.md D85): solo
- `order_meta(grade: Optional[str], quantity: int) -> Dict[str, Any]` — L101 — I dati d'ordine di un generatore per `.meta` (MAP.md D96): il grado del
- `swap_xy(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]` — L117 — Riflette la geometria lungo la diagonale y=x (scambia gli assi X/Y) — il
- **class** `FlatGeometry` — L151 — Sviluppo piano di una forma sviluppabile — output di Cone.develop() /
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

#### `snapbend/rules/deduction.py` — 495 lines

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
  - methods: `__init__`, `tipo_cliente`, `load`, `_field`, `v_opening_for_thickness`, `k_for_material`, `_measured_row`, `_has_measured_for_thickness`, `bend_allowance_din`, `centerline_deduction`, `deduction_detail`
- `tipo_cliente_coerente(calibration: Calibration) -> list[str]` — L438 — Controlla che una calibrazione mantenga la promessa del suo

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
| `snapbend/__init__.py` | `snapbend.core.bend` · `snapbend.core.cone` · `snapbend.core.cylinder` · `snapbend.core.stretch` · `snapbend.human_layer` · `snapbend.model.geometry` · `snapbend.model.section` · `snapbend.rules.deduction` · `snapbend.rules.officina` · `snapbend.rules.read_section` |
| `snapbend/core/bend.py` | `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/core/cone.py` | `snapbend.core.bend` · `snapbend.model.geometry` |
| `snapbend/core/cylinder.py` | `snapbend.core.bend` · `snapbend.model.geometry` |
| `snapbend/drawing/__init__.py` | `snapbend.drawing.sections` |
| `snapbend/drawing/sections.py` | `snapbend.rules.read_section` |
| `snapbend/flat/__init__.py` | `snapbend.flat.detect` · `snapbend.flat.edit` · `snapbend.flat.model` · `snapbend.flat.part_fields` · `snapbend.flat.roles` · `snapbend.flat.thresholds` |
| `snapbend/flat/detect.py` | `snapbend.flat.holes` · `snapbend.flat.model` · `snapbend.flat.roles` · `snapbend.flat.thresholds` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/__init__.py` | `snapbend.flat.edit.change_length` · `snapbend.flat.edit.clearance` · `snapbend.flat.edit.corners` · `snapbend.flat.edit.cutouts` · `snapbend.flat.edit.tabs` · `snapbend.flat.edit.trim` |
| `snapbend/flat/edit/change_length.py` | `snapbend.flat.edit.common` |
| `snapbend/flat/edit/clearance.py` | `snapbend.flat.edit.common` |
| `snapbend/flat/edit/corners.py` | `snapbend.flat.edit.common` · `snapbend.model.corners` |
| `snapbend/flat/edit/cutouts.py` | `snapbend.flat.edit.common` · `snapbend.flat.model` · `snapbend.flat.roles` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/tabs.py` | `snapbend.flat.edit.common` · `snapbend.flat.topo_gaps` |
| `snapbend/flat/edit/trim.py` | `snapbend.flat.model` |
| `snapbend/flat/holes.py` | `snapbend.flat.thresholds` |
| `snapbend/flat/model/__init__.py` | `snapbend.flat.model.bending_line` · `snapbend.flat.model.classified` · `snapbend.flat.model.engraving` · `snapbend.flat.model.hole` · `snapbend.flat.model.invalid` · `snapbend.flat.model.render` |
| `snapbend/flat/model/bending_line.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/engraving.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/hole.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/model/invalid.py` | `snapbend.flat.model.render` · `snapbend.flat.roles` |
| `snapbend/flat/part_fields.py` | `snapbend.flat.detect` |
| `snapbend/human_layer.py` | `snapbend.core.bend` · `snapbend.io.dxf` · `snapbend.model.geometry` · `snapbend.model.section` · `snapbend.rules.deduction` |
| `snapbend/io/dxf.py` | `snapbend.flat` · `snapbend.flat.part_fields` · `snapbend.flat.roles` · `snapbend.model.geometry` · `snapbend.model.section` |
| `snapbend/model/corners.py` | `snapbend.model.geometry` |
| `snapbend/model/geometry.py` | `snapbend.io.dxf` · `snapbend.model.corners` |
| `snapbend/model/section.py` | `snapbend.core.bend` · `snapbend.io.dxf` · `snapbend.model.geometry` · `snapbend.rules.deduction` |
| `snapbend/rules/deduction.py` | `snapbend.rules.officina` |
| `snapbend/rules/read_section.py` | `snapbend.rules.officina` |

