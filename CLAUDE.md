# Dome: FreeCAD workbench for geodesic timber dome houses

## Scope

A geodesic timber dome house workbench. Its main preset is the 3V 5/8 dome
house on a 15-sided plan, whose published facts come from a modern example,
the BESS DOME (R.C.CORE, Japan, since 1989). David means to build himself a
dome house of this kind in the near future. It is standalone and does not
depend on any other workbench.

**Naming rule (David, 2026-12-08):** no BESS branding anywhere: no "BESS
style" preset, command, tagline or description. BESS may be named only as a
modern example of the type, where its published facts are cited. Presets are
"Dome house, 8.2 / 9.5 / 11 m"; the command is `Dome_House`.

History: until 2026-12-08 this file was a deferred placeholder (the original
is in commit d53e8b3). It was deferred because the hands-on experience behind
the other workbenches did not exist for domes yet. David asked for it to be
built on 2026-12-08. Of the placeholder's open
questions:

- Full workbench or generator: answered, a full workbench.
- Connector as joinery or a new connector type: open (see step 2).
- Whether open dome calculators can be reused: not checked. The geometry is
  small enough to own, and it is verified against published chord factor
  tables instead.

## Status

### Step 1 done (2026-12-08): the whole house, parametric

**Facts taken from the modern example (BESS DOME)** (all from bess-dome.com/product.html unless noted;
the bess.jp page has no specs, the 2013 press release PDF on minkabu.jp is
gone (404), and s-housing.jp refuses fetches (403)):

- A 5/8 sphere of 105 triangles on a 15-sided plan.
- The first row of triangles is extended to give the ground floor its height.
- Double wooden frames with BESS's own connectors, in 2x6 or 2x10 (2x10 for
  size and plan expansion and snow regions).
- Three sizes: 8.2, 9.5 and 11 m.
- Structural approval for diameters up to 20 m.
- The loft rests on beams radiating from one central column and on the outer
  frame.
- A ventilation cavity that vents through a cupola at the top; a raised
  cupola is an option.
- Extensions can be added radially in five directions.
- Two kits: the shell kit (frames, connectors, wall panels) and the house kit
  (adds floor, roofing, fittings, spiral stair, cupola, paint).
- From oceans.tokyo.jp/article/detail/21196 (2018): Fuller's geodesic theory;
  launched in 1989; shell kit from 6.5 million yen, house kit from 10.3
  million yen.

Not published anywhere I found: connector design, board layout, wall
extension height, loft member sizes, cupola size, whether 8.2 m is the sphere
or the plan diameter, roof covering, colours. All of these are defaults here.
(Wrong at the time: images can be downloaded with curl and looked at with Read. See "Evidence from the pictures" below.)

**Geometry (pure Python, `freecad/dome/`):**

- `geodesic.py`: an icosahedron with a vertex up (five-fold axis), class I
  subdivision, frequencies 1 to 8. Rings are breadth-first distance from the
  apex (start at the highest vertex: vertex 0 is not the apex after
  subdivision, a bug caught early). The dome is cut below `base_ring`. The
  wall extension slides each base hub down the sphere's tangent to the floor
  plane, `wall_extension` below the lowest base hub (the 3V ring 5 zigzags by
  0.016 R, so the base is flattened as a side effect).
  - 3V ring 5 gives 105 triangles, 165 struts, 61 hubs, a 15-sided plan and
    a sphere fraction of 0.594.
  - 3V ring 4 gives the 3/8 dome with 75 triangles.
  - 2V ring 3 and 4V ring 6 are exact hemispheres.
- `framing.py`: every part is the intersection of half-spaces (`convex()`
  enumerates plane triples, so it is exact and fast for a dozen planes).
  Panels own their three boards on edge; inner edges carry two boards (the
  "double frame" reading). Three rules keep parts apart without booleans:
  1. Radial planes through the sphere centre separate panels.
  2. Mitres on the angle bisector separate a panel's boards.
  3. Sole plates lie on the floor and meet at floor corners on vertical
     bisector planes. All other parts of a floor panel stay above that floor
     edge's radial plane.
  - The connector plate is sunk along the hub axis until every corner clears
    every board's inner face. Its corners are not all at r, because the struts
    leave a hub unevenly; a test caught it.
- `interior.py`: the loft (24-gon column, a head with one flat per beam,
  beams to the exit of the frame's inner half-spaces, floor pieces of up to
  90 degrees from 2D sections), the cupola (five wedges on the apex
  sheathing, a pyramid lid), the foundation, and the wing frames and
  profiles.
- `model.py`: `Spec` (all params, hashable `key()`) and `build()`, giving parts
  by kind. Default glazing is ten triangles standing on their bases, two per
  fifth.
- `cutlist.py`: strut classes with dihedrals, distinct boards with rip bevel
  and end mitre/tilt, panels, hubs, CSV.

**Partition decision (measured):** with radial planes only, the floor edges
have no closing plane. Around each floor hub two non-adjacent panels claimed
the same wedge (56 board pairs at 26,792 mm3 each in the OCCT check). Running
every plane through the floor centre closes the cones exactly, but it spread
the rip bevels from 0.4 to 33 degrees (36 board types). The hybrid (rule 3
above) is exact, as the pure overlap test shows, and gives 14 board types
with all rips under 13 degrees. A partition by cones needs one common point
for all vertex axes (adjacent axes must be coplanar), so no partition with
planes through edges can have both uniform bevels and flat sole plates.
Rule 3 is the way out. The two boards on an edge do not share a bevel when
the panels on either side differ (4.1 against 7.2 degrees on D between AAD
and DEE); I claimed they did at first, and a test proved it wrong.

**FreeCAD layer:**

- `geometry.py`: `poly_solid`, the hull solid (dome triangles plus floor).
  Wings: an outer gable prism minus the inner one, minus the door, minus the
  hull, minus the sheathing. The void (inner profile from the axis) is cut
  from the frame, sheathing, glass and connectors. Pieces under 25 % of their
  board are dropped, and a warning says openings need headers. Wing slabs are
  added to Foundation. Results are cached by `Spec.key()` (LRU of 8).
- `features.py`:
  - `Dome` holds every value; its Shape is the strut line diagram, hidden.
  - The eight `DomePart`s hold Frame, Sheathing, Glazing, Connectors, Cupola,
    Loft, Foundation and Extensions.
  - The Preset and Lumber enums set values in `onChanged`, guarded during
    restore and setup.
- **Placement trap:** a Part feature overwrites its Shape's placement with
  its own Placement property. So the floor offset (`-z_floor`) goes on each
  solid (`translated`) or into the line coordinates. A compound's placement
  is not enough, and setting the parent's Shape placement fed back into the
  parent's Placement.
- `commands.py`: Dome_House, Dome_New (preset picker), Dome_CutList
  (report view and CSV). `viewproviders.py` handles colours and tree children.

**Verification (2026-12-08):**

- `python3 -m pytest tests` passes 32 tests, including:
  - chord factors equal the published 2V, 3V and 4V tables (Desert Domes);
  - full sphere counts;
  - BESS's 105 triangles, 15-sided plan and 5/8 sphere;
  - five-fold symmetry;
  - exact pairwise overlap of all shell parts on four domes (BESS 8.2 and
    11, 3V 3/8, 2V);
  - board-in-cone, mitre sides, sole plates on the floor, glass and
    sheathing in the cone, connectors clear of the boards, the loft inside
    the frame, the cupola on the sheathing;
  - 14 board types; cut list totals.
- `tests/run_freecad_tests.sh` (Flatpak FreeCAD 26.3):
  - BESS 8.2 m: 474 valid solids, 0.0000 mm3 interference over 6700 pairs
    (OCCT `common`), and the wing opening is clear of the frame.
  - Save, reopen, 11 m preset with three wings and 15 beams: 484 solids,
    0.0000 mm3 over 6714 pairs.
  - The 3/8, 2V and 4V presets are valid with no warnings.
  - The GUI test under xvfb saves `dome_exterior/entrance/frame/loft/hub.png`
    (copies in `docs/images/`), all looked at.

**Environment notes:**

- The Flatpak FreeCAD is now 26.3. On the first GUI start of a new version
  it shows a blocking "Welcome to FreeCAD 26.3" settings migration dialog
  (DlgVersionMigrator). Tests run with `FREECAD_USER_HOME=tests/out/fchome`,
  which avoids the dialog and never touches David's real settings. Do not
  answer the migrator on his behalf.
- `pkill -f <pattern>` from a Bash tool call kills the tool's own shell
  (exit 144). Use `timeout` on the run instead.

- 1.1.4 runs from the official AppImage, extracted (not mounted) into the
  session scratchpad: `FreeCAD_1.1.4-Linux-x86_64-py311.AppImage
  --appimage-extract`, then `squashfs-root/AppRun freecadcmd <script>`.
  `DOME_TEST_OUT` points the FreeCAD tests at another output folder, so two
  versions can run at once without overwriting each other's logs.

### Step 2 done (2026-12-08): the step 1 open list, all seven items

David pasted the list and said "please just run with it!".

**Evidence (item 7).** R.C.CORE's own patents fill most of what the web
pages leave out (read by a research subagent; the numbers are in the code
docstrings where each is used):

- JP2007291730A: the lowest row stands on a cylinder of 0.985 R, about
  2.6 m high, and "about 9.5 m" is the plan diameter. So the three sizes are
  plan widths: the house presets solve the sphere for the plan
  (`features._sphere_for_plan`), with `WallMode = cylinder`,
  `WallHeight = 2650`.
- JP2007291730A, JPH06240760A: the connector is a steel tube on the hub
  axis with a flat arm welded on per edge, both boards of an edge bolted to
  one arm with two bolts; an anchor bolt at base hubs.
- JP2014066113A/114A: square glulam column, at most five beams 72 degrees
  apart (3, 4 or 5 beams leave voids of 216, 144, 72 degrees), column top at
  the top of the lowest row, plywood on joists.
- JP5799477B2: the cupola is the five apex triangles raised on five walls.
- JP2009235837A: a triangular-pyramid bay window (the dormer).
- JP2013133585A, JP2014066112A: outer skin, membrane, outer face, vented
  cavity, insulation. Shingles, non-combustible, dark grey.
- Still not found: eaves height, cupola size, column size, layer
  thicknesses, colours (see "Evidence from the pictures" below).

**What was built:**

1. Connectors (`framing.py`): `Connection` = tube hubs (default), hub
   plates, bolted panels, none. Tube hubs: a 24-gon tube, horizontal radial
   at floor hubs (vertical tubes there gave 71 degree tilts); arms against
   the owner panel's board, capped at the edge midpoint; bolts placed by
   washer clearance at the real head and nut centres, axis square to the
   mating plane; holes drilled in FreeCAD (boards, arms, and the bolt's own
   nut and head). Struts with printed hubs are a second construction
   (`struts.py`, `Construction = struts`): one global `reach`, core plus
   sleeves, socket cavities, hub types by signature up to rotation, STL
   export (`Dome_ExportHubs`).
2. Headers and trimmers (`openings.opening_members`): members in the band
   round each wing void, mitred where void faces meet; the frame layer is cut
   by the void grown by `HeaderThickness`, outer layers by the void itself.
3. Roof (`roof.py`): battens (none on floor edges, stopped short of hubs),
   roof boards, roofing; insulation in the frame layer.
4. Wing doors and side windows, dormers (`openings.dormer_parts`, inside the
   triangle's own cone), spiral stair in the loft void, cupola walls.
5. Octahedron base, class II subdivision (lattice points plus convex hull),
   whole spheres (`base_ring` = last ring), `Dome.closed`.
6. Saw check (`saw.py`): see below.
7. Evidence: above.

**Board model, changed in step 2:** one rip per board (trapezoid section):
the mating face ripped, the back face square, full stock thickness at one
face, `_widening` keeps every board inside stock width. Parallelogram boards
(the step 1 model) cannot be cut from 38 mm stock. With tube hubs the two
boards of an edge meet on the bisector of the panels (bevel = half the
dihedral, at most 7.7 degrees on the house); radial mating otherwise.
`Rip = square` leaves boards unripped with a V gap to pack.

**Saw check findings (measured):**

- Every board of every tested dome rebuilds exactly from its saw
  description alone (`saw.rebuild`, `test_saw.py`).
- Tube hubs keep every house board on a mitre saw: max mitre 12.2, max tilt
  1.9 degrees (limits 50 and 45). Hub-plate corners need about 60 degree
  mitres: band saw or jig.
- The rip is the board's full depth (140 or 235 mm): a band saw cut.
- 2x10 ripped at the bevel goes to 7 mm, and the 3V 3/8 dome's 2x4 sole
  plates (its floor ring leans in) bevel 17.2 degrees to 10 mm. Both were
  `Rip = square` in step 2; since step 3 every preset is `Rip = auto` (below).
  `Rip = bevel` warns under 40 % of stock thickness.
- Board types: 27 on each house (cut list rows are canonical over reading a
  board from either end).

**Exactness:** `convex()` clips a big cube plane by plane, solving each new
vertex exactly from three planes, with duplicate planes aliased (duplicates
made it blow up and hang). `convex_slow` is the reference, matched on 600
sampled parts. `Panels.inner_planes(z0, z1)` limits the loft's planes; the
house build went from 21 s to 1.9 s.

**Verification (2026-12-08):**

- `python3 -m pytest tests`: 80 passed. Exact pairwise overlap on 10 domes
  (`test_overlap.py`, allowed pairs in `overlap_util.py`), saw rebuilds,
  convex against the reference, struts, class II and octahedral counts.
- FreeCAD headless (26.3 Flatpak and 1.1.4 AppImage): the 8.2 m house,
  3067 solids, zero OCCT interference over about 41,600 pairs; the 11 m
  house with three wings, two dormers and five beams, 3066 solids, zero over
  42,529 pairs; every other preset valid without warnings; strut presets
  checked and their hubs exported as STL.
- The first FreeCAD run found 1128 shank-in-nut overlaps that the pure test
  allows by tag but OCCT cannot tell apart: nuts and heads are now drilled
  by their own shank, so no exception list is needed in FreeCAD.
- GUI under xvfb: 11 pictures in `docs/images/`, all looked at. A view after
  switching presets clipped half the greenhouse: `fitAll()` after each
  rebuild resets the clipping planes.

**Open:**

- Act on the evidence from the pictures (below): horizontal eaves ring,
  wall height, cupola size, loft column cap.
- Framework connectors still to build (survey in
  `docs/construction-systems.md`): Natural Spaces sleeve hub, star plates,
  flattened tube ends, hubless compound cuts; foam panels last if at all.
- Dome-like structures (survey in `docs/dome-like-structures.md`): zome,
  Goldberg dual (hex and pent), hexagon modules of triangles, rectified
  geodesic (triangles and hexagons).
- Framework base: how the lowest hubs stand on a sill (Timberline cuts the
  base hubs and welds on flat feet). Today the base ring struts lie in their
  tilted radial planes, half below the base plane.

Not on the list, by David's word (2026-12-08): membranes, interior walls
and finishes (this is a frame construction workbench), and a saw trial (a
first version; nobody cuts wood soon).

Patents: see `docs/patents.md` (checked 2026-12-08). Four R.C.CORE patents
are in force until 2032, all Japan only (panel blocking, loft column and
beams, finned column head, vented panels to the cupola); the 5/8 dome on a
cylinder (JP4936777B2) expired in 2026; every US connector patent found
(Timberline, Natural Spaces) expired long ago.

Licence: LGPL-2.1-or-later, confirmed by David on 2026-12-08 (`LICENSE`,
`package.xml`, README).

### Step 3 (2026-12-08): rip per board

`Rip = auto` (the new default, every preset) rips a board only if its thin
edge keeps `rip_min` (`RipMinimum`, 40 %) of the stock; the rest stay square
(`Panels.ripped(f, e)`, the one place that decides). This is safe because
each board, ripped or square, stays on its own side of the shared mating
plane, so a mixed edge cannot overlap. Measured: 8.2 m in 2x6 rips all 315
boards; 11 m in 2x10 rips 35 and leaves 280 square (bevels over about 5.5
degrees); 3V 3/8 in 2x4 leaves only its 10 sole plates square. Cut list rows
say "square, no rip" where it applies; both houses keep 27 board types.
Documents saved before step 3 get "auto" added to their Rip list on restore
and keep their own value.

Verified: `python3 -m pytest tests` 89 passed (exact overlap on the 11 m 2x10
and 3/8 2x4 auto domes; every auto 2x10 board rebuilds from its saw
description). FreeCAD 26.3 headless: the 8.2 m house 0.0000 mm3 over 41,570
pairs; the 11 m house (auto, three wings, two dormers, five beams) 3066 valid
solids, 0.0000 mm3 over 42,748 pairs; every other preset valid without
warnings.

### Evidence from the pictures (2026-12-08)

bess-dome.com has five pages: index, structure, product, history, gallery
(`js/init.js` lists them; step 1 read only product). The gallery is a
Juicebox player whose `config.xml` lists 50 photos (`images/img001.jpg` to
`img050.jpg`). All were downloaded to the session scratchpad and looked at;
they are not in the repository (not ours to ship).

- History page: BESS began (1986, as Big Foot) by importing licensed domes
  from the USA, then developed its own; over 400 built; Minister's approval
  1990, general approval 1993; the current dome was engineered with Arup
  (ultimate horizontal strength calculation), eight patents filed. The
  house model is the one with the first row extended.
- Product page, `p2_31.png`: a price table that sits inside an HTML
  comment (no longer shown, so possibly out of date). Tax included: shell
  kit 2x6 8.2 m 8.03 M yen, 9.5 m 9.35 M; 2x10 8.2 m 10.45 M, 9.5 m
  11.77 M, 11 m 13.64 M. House kit 2x6 12.76 / 14.08 M, 2x10 14.74 /
  16.28 / 19.14 M. The 11 m comes only in 2x10. Each cell has a figure in
  brackets (2x6: ~150 cm on 8.2 m, ~99 cm on 9.5 m; 2x10: ~200, ~200,
  ~100 cm) that the page does not explain; it reads like the rated snow
  depth (the text says 2x10 suits snowy regions), but that is a guess.
- `p2_11.png` (frame render): the wall is the extended first row standing
  on black footing blocks, with horizontal girts at about four levels
  between the wall boards. On top of the wall runs a straight horizontal
  ring beam (wide boards, bolt plates, square black hub blocks); the dome
  sits on it. Our model's eaves ring zigzags by 70 mm (10 hubs at 2650, 5 at
  2720 on the 8.2 m house): it should be one horizontal ring.
- `p2_21.png` (elevations and plans of the three sizes, drawn alike):
  measured in pixels (77 to 79 mm per pixel): eaves about 2.2 m above the
  plinth on 8.2 m and 2.6 m on 9.5 m (the patent's 2.6 m is for 9.5 m), so
  the wall scales with the size (about 0.27 x plan width) instead of a
  fixed 2650. Plinth band about 0.45 m. Cupola: a low cap about 2.6 m
  across (3.0 m on 11 m) and 0.45 m high. Plans: five dashed radial lines
  (five loft beams). Rhombic skylights in upper triangles, small upright
  windows in the wall, a pair of dormer triangles above the entrance wing.
- `p2_41.png`: vent air enters at the foot of the wall, rises in the cavity
  and leaves under the cupola cap.
- Gallery: `img003` the loft column is square timber with a round black
  steel cap; beams meet on the cap, one runs through, and a short post
  carries one beam near the stair. `img023`, `img032`, `img050`: dark grey
  shingles laid per triangle; older domes with no wall row sit on a brick
  riser about 0.8 m high (`img032`); glazed upper rings of triangles with
  raised frames; round porthole windows.

## The two parts (David, 2026-12-08)

The workbench has two parts, never to be mixed:

1. **The framework**: a general geodesic dome FRAMEWORK, geometry, members
   and connectors, for any dome and any construction system. This comes
   first.
2. **The dome house**: a finished construction system for a geodesic dome
   house (walls, roof, loft, cupola, wings, foundation). Later.

### Step 4 (2026-12-08): the framework, apart from the house

- `framework.py` (pure Python): `Spec` (dome, system, connector, member
  width and depth, connector params), `build()` gives a `Framework` with
  parts Members, Connectors, Hardware, the bolt drills, printed sockets,
  setbacks; `member_rows`, `hub_rows`, `report`.
- Systems: `struts` (connectors `strap tube`, `printed`) and `panels`
  (`tube hubs`, `hub plates`, `bolted panels`, through `framing.Panels`).
- Strap tube (US4491437, read in full; it gives the form, no sizes): a
  strut lies in its edge's radial plane, which holds both hub axes; straps
  are plates parallel to it, welded to the tube (their inner end at the
  tube's circumradius); square strut ends at the setback where every end
  corner clears the tube and the neighbouring straps (from the angle about
  the axis between neighbouring struts). Crowded hubs get a larger tube
  (`tube_radius(v)`): class II 4V needs up to 200 mm on 30 hubs, octahedral
  4V 126 mm on 16; the first exact-overlap run caught the straps clashing
  there.
- FreeCAD: `frame_features.py` (DomeFrame plus three DomeFrameParts,
  presets, its own cache; bolt holes drilled by the tags in
  `Framework.drills`), `Dome_Frame` command, `Cut list` prints the
  framework report.
- Verified: pytest 101 passed (12 new in `test_framework.py`: exact
  overlap on six domes, strap and strut geometry, crowded hubs, schedules).
  FreeCAD 26.3 `fc_frame_test.py`: 3V 5/8 2866 solids, 0.0000 mm3 over
  10,757 pairs, members drilled; 2V 0.0000 over 3,872; printed greenhouse
  0.0000; class II 4V 3301 solids, 0.0000 over 12,416; saved and reopened.
  `fc_frame_gui.py` under xvfb: six pictures, all looked at (copies in
  `docs/images/frame_*.png`).

### Step 5 (2026-12-08): welded hubs, sticks, the extended dome

- Strap tube hubs are one weldment: a strap's inner end used to stop at the
  tube's circumradius, which left its outer corner off the round tube
  (David: "the hub metal sections do not join with the center?"). Now every
  end corner is inside the tube wall (`StrapTube.strap_root`), and FreeCAD
  fuses tube and straps per hub, then drills them.
- Sticks on small printed hubs: presets with 25 mm dowels (3V 5/8, 4 m) and
  34 x 34 sticks (2V, 3 m); each sleeve has a hole for one wood screw
  (`ScrewHole`, 4.5 mm). `Export printed hubs` works on a framework: one STL
  per hub type, standing on its axis, named with the count.
- The extended dome (David's name for the type): `BaseRow` (none, tangent,
  cylinder) and `WallHeight` on DomeFrame; preset "Extended dome, 8.2 m
  plan". Its frame is the house's frame from the framework side.
- Surveys: `docs/patents.md`, `docs/dome-like-structures.md`.
- A treehouse workbench, FreeCAD-Canopy, was started next to this one
  (David's idea, 2026-12-08), with its facts in its own docs.


### Step 6 (2026-12-09): hexagons, star plates, loads, Eurocode 5, materials

- Dormer: a triangular pyramid (JP2009235837A's bay window): upright glass
  on the base edge, its top level with the top hub; the cheeks run from
  the sloping edges to it (was a sharp spike along the cone's planes;
  David: "much too acute"). Window top angle about 63 to 65 degrees.
- Hexagon pattern (`DomeParams.pattern = "hexagons"`, `geodesic.build_dual`):
  the Goldberg dual, nodes where three tangent planes meet, so every
  panel is exactly flat (measured 1e-11 mm); cut flat by the plane through
  ring `base_ring`'s geodesic hubs, faces clipped (a clipped face stays
  flat). 4V class II, R 11.6 m, ring 4: base 22.6 m, height 8.2 m, against
  the Roskilde Dome 2012's 22.4 and 7.8 m (docs/loads-and-eurocode5.md;
  22.3 and 7.7 before the cut was moved clear of the nodes, below).
  Panels framing, `face_edges`, `_edges`, `_classify`, `face_normal`
  (Newell) now take polygons. Struts alone on hexagons warn (a mechanism).
- Short edges (the flat cut's sill): straps, star arms and panel arm bolts
  fit each edge (one bolt where two do not fit).
- Star plates (`StarPlate`, VikingDome STAR type): flat stars on the outer
  (and inner) faces of square struts, per-strut wedges round the axis,
  two screws per arm, inner screws staggered; zero overlap on triangles
  and hexagons.
- Structure (`analysis.py`, `structure.py`, `materials.py`): pin-jointed
  truss (numpy), Swedish snow (BFS 2024:6) on faces by slope with the
  cylindrical-roof drift and ISO 4355's dome taper, LK1/LK2 with gamma_d,
  struts checked in compression (EC5 6.3.2) or tension; the material
  database (EN 338, EN 14080 glulam, CLT per ETA, LVL, plywood, OSB, kmod,
  kdef, gamma_M) with FreeCAD material cards. Hexagon panels stand in as
  diagonals of assumed stiffness (said in the report). Command
  `Dome_CheckStructure`. Not checked: bending, connections, wind.
- Docs: loads-and-eurocode5.md, timber-materials.md, gridforge.md (how
  GridForge complements this: joints, joint and panel stiffness back into
  the frame, shell buckling; it needs orthotropic materials first).
- Rounder hexagon domes (David: "could we go more spherical with them?"):
  any `BaseRing` works, from a shallow cap to nearly the whole sphere, and
  a higher frequency gives smaller, rounder facets. Presets: 4V 8 m at 2/3
  of the sphere (ring 6, 5.2 m high, 7.8 m base) and 6V 10 m hemisphere
  (ring 9, 196 panels). A plane through a ring's hubs often runs just past
  a row of nodes, leaving sliver panels (76 mm high on 4V 4 m ring 6) and
  stub edges (29 mm). Two fixes, panels still flat to 1e-10 mm:
  `_snap_down` slides a node just above the cut with two edges going down
  onto the cut along the line of its two upper faces (both stay flat, the
  sliver below vanishes); stubs no slide can remove (a node just below,
  or just above with one edge down) move the plane (`_clear_cut`, to the
  nearest height within half a face where every cut is at least 15 % from
  a node). Bolts closer than a washer and 10 mm merge (`bolt_points`);
  inner star screws keep 2.5 screws from the outer ones. Tube hubs and
  strap tubes on sill edges too short for a tube at each end and a bolt
  between warn and name hub plates. Hub plates are clean on every cut.
  Exact overlap: zero for hub plates, tube hubs, bolted panels, star
  plates and strap tube on 4V rings 5 to 7 and 6V ring 9 (4 m and 5 m).
- Snow codes researched beyond Sweden: docs/snow-canada-alaska.md (NBC
  2020 and 2025, which has a dome rule; IBC/ASCE 7 in Alaska),
  docs/snow-japan-nordics.md (Japan's Order Art. 86 and Notice 1455,
  Norway, Finland, Denmark, Iceland). Not in the code yet.

### Step 7 (2026-12-09): clusters, welded panel hubs, connector catalogue

- Clusters (`cluster.py`, `features.link_domes`, command `Dome_Link`): dome
  houses of any size in one document (`PlanDiameter` solves the sphere for
  a plan width), joined by passages. A passage is two half-wings, one per
  dome, meeting flush at the plane halfway across the gap (no end wall, no
  door; the floor slab stops at that plane). Openings must be at least the
  passage width plus 100 mm apart round the dome. `Link domes` writes
  `PassageAzimuths`, `PassageReaches`, `PassageTo` into both domes.
- Loft floor pieces drop corners on a straight line (`_dedupe`): a 9.5 m
  dome with passages built nothing before (a zero normal in `prism`).
- Panel tube hubs (David: the hub "does not seem to be connected"): each
  arm's inner end reaches into the tube wall at its widest side offset;
  where the panel's other board stands between arm and tube in a sharp
  corner (30 ends on the 8.2 m house), that board's end cut moves 3 to
  10 mm out (`arm_blocked`; still one mitre saw cut) and the arm runs
  through. Tube and arms are fused into one weldment per hub (`geometry._weld`,
  and `frame_features.solids_of` for "tube hubs").
- Connector catalogue (David: model the free designs in detail, and offer
  commercial products), sources in `docs/connector-catalogue.md`:
  - `ballhub.py`, connector "ball hubs": the Hubs (UK) product from the
    maker's part-spec drawings (read by me); 5- or 6-way chosen by fit, so a
    2V hemisphere gives the maker's kit count exactly (6 + 20 hubs, 130 ball
    connectors), stick slope 15.8 to 18 degrees (maker: 17), stick lengths
    within a few mm of the maker's calculator. Neck, flange thickness and
    which face the locking plate takes are read off the drawings: ours.
  - `SleeveHub`, connector "sleeve hub": US4262461 (expired) as drawn in the
    patent: sleeve with openings, bolted U-channel, two looped tongues, a
    tapered pin per strut. Sizes ours except the maker's 1/2 in bolts.
  - `StarParams.product`: VikingDome STAR Hobby, Classic, Pro (screw
    pattern, Classic's 5.5 x 40 screws, inside-only default, least strut
    sections and dome sizes as warnings). Plate sizes are not published: ours.
  - Tests check every deliberate overlap by containment (ball in socket,
    neck in mouth, screws in holes, tongues in openings, pins in the bore).
- Research: `docs/nz-and-earthquakes.md` (NZS 1170.5 equivalent static;
  the Ch(T) table is trimmed to its plateau because the free PDF's licence
  forbids copying it, recorded in the extraction policy), catalogue docs.
  Sites that refuse plain fetches are read through David's own crawl
  service (details in the session memory, not here: this file is public).

### Step 8 (2026-12-09): joined domes

David (with a sketch: a big dome with a smaller one overlapping each side):
a cluster should also be domes directly attached, "like adjoining rooms";
keep the passages as the other way.

- `join.py` (pure Python), command `Dome_Join`, `features.join_domes`,
  `DomeSeam` object. The seam is the vertical plane through the two points
  where the floor outlines cross (spheres meet in a planar circle, wall
  cylinders in vertical lines, so one plane serves both; in plan the house
  is the union of the outlines). Each dome keeps nx x + ny y <= d - half
  (`Spec.seams`, `model.cut_by_seams`); slabs meet at d itself. Dome hulls
  are convex (tested), so "inside" is half-spaces: the seam's arch is
  slab and both inner hulls minus the opening (inner hulls moved in by
  `ArchDepth`), in disjoint convex pieces; the wall is slab and either skin
  minus the common inside. Exact, like everything else.
- Rules learned from the first runs: hubs and bolts the seam would cut are
  left out whole (`_seam_group`); glazed triangles near the seam are clad
  instead (a dropped pane left a hole in the envelope, seen in a picture);
  skins keep any piece however small (a dropped sheathing corner left a
  hole: the test checks every framed triangle keeps sheathing or glass).
- `addProperty`'s fifth argument is flags, not a default value: set the
  value afterwards (ArchDepth was 0 and the arch came out empty).
- Research: `docs/joined-domes.md` (Eden Project: lattice arches on the
  intersection line; Natural Spaces: arches cut to the opening; no timber
  maker found documenting intersecting shells; US12209402B2, docked domes,
  in force per Google Patents, not this design).
- Verified: pytest test_join 10 passed; FreeCAD `fc_join_test.py` (the
  sketch: 8.2 m with two 6.5 m domes): every dome zero interference, seams
  clear of every dome and each other, openings 2.24 m wide at 1 m and about
  3 m high (3.04 m wide after moving a dome 400 mm closer), saved and
  reopened.
- Open: the fixings of cut board ends to the seam; flashing at the seam;
  the seam in the structural check.

Next asked (2026-12-09): a cupola that can be raised and lowered, the stair
up the middle (round the loft column carried to the apex) to a lookout with
windows all round. Not started.

### Step 9 (2026-12-09): fitted joined domes, wings after photos, carport

- The seam (`join.Seam`) is one flat wall with one round-arched doorway in
  a casing (David found the stacked arch "extremely busy"): widest that
  fits inside both frames, at most 3 m, posts up to a 2.1 m head.
- `join.fit`, command `Dome_FitJoin` (`features.fit_domes`): resizes and
  moves the second dome least so the seam ends on a floor hub of both
  domes. On the 11 m 2x10 dome a seam over two bays meets the walls at 24
  degrees and leaves a 0.75 m doorway; three bays (7.5 m side domes) give
  3.0 by 3.6 m. Layout: 11 m with A-frame entrance, two 7.5 m domes without
  cupola; FreeCAD zero interference on all three, saved, reopened.
- Default glazing: each wall-row window with the triangle pointing down
  onto its tip above it (David).
- Wings from David's photos of built dome houses: `WING_STYLES` leaning
  (14 degrees to a 2.6 m knee, 20 degree gable, 3.3 m wide; measured on a
  front-on photo, now the house default), A-frame (70 degrees), gable;
  `ExtensionInset` (porch), `ExtensionOpenEnd` (drive-in). Tests in
  `test_wings.py`; pytest 151 passed.
- Carport illustration (`tests/fc_carport_gui.py`): 6.5 m, open wing,
  glass on two sides, loft for storage.

### Step 10 (2026-12-09): wings on the lattice

David: the wings were off the lattice ("there are even empty triangles",
"All the doors position is off"); a frame picture showed a sliced board
standing loose in the opening. Now (`ExtensionSnap`, on in the house
presets):

- `interior.snap_wings`: the wing stands on the floor hub nearest its
  azimuth; each wall plane holds the strut from the neighbouring floor hub
  to the eaves hub (8.2 m house: 3.36 m wide, lean 17.6 degrees; A-frame
  pitch 72.4 degrees).
- `model._open_wings`: the three triangles round that hub are left out
  whole (boards, skins, glass, the hub's tube, arms and bolts of edges no
  kept panel has); `Model.open_faces`. The wing starts at the chord
  between the two outer floor hubs. No void cut, no headers: `cut_frames`
  gives only passages and unsnapped wings to the void and header code.
- Skins keep every piece after any void cut (no envelope holes).
- Tests: `test_wings.py` (three whole triangles, every other triangle
  keeps its three boards), `fc_headless_test.py` checks the same in
  FreeCAD. Renders and site pictures redone and looked at.

Queue (David, 2026-12-09): entrance between two vertical posts that bisect
the triangles beside it (also for narrow doors); glazed fronts with a door
and the six-triangle hexagon window; the veranda roof ring on sloping posts;
floor details from the frame drawing (footings, sill, ring beam). The tiny
house on wheels is dropped. Crucks belong to FreeCAD-Mortise (handed over).
