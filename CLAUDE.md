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
No photos could be read (fetches give text only).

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

**Open for step 2:**

- Headers and trimmers around wing openings, instead of cut boards.
- Roof covering (shingles), the ventilation cavity, insulation layers.
- A real connector design: BESS's is unpublished; choose between a hub plate
  and panel-to-panel bolting.
- Spiral staircase; doors and windows in wings; triangular dormers.
- Saw-setup check of the end mitre/tilt convention against a real compound
  mitre saw.
- A look at BESS DOME photos (showroom visit or brochure via request.html)
  to set the wall extension, cupola and colours from evidence.
- License: LGPL-2.1-or-later, copied from Knut; confirm.
