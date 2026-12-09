# Dome: geodesic dome frameworks and timber dome houses for FreeCAD

A FreeCAD workbench in two parts. Website: https://sandbranch.github.io/FreeCAD-Dome/

1. **The framework** (`Dome framework`): the frame of any geodesic dome, as
   members and connectors, built by one of the real construction systems
   (see [docs/construction-systems.md](docs/construction-systems.md) for the
   survey of them, with sources). It gives every member to cut and every hub
   to make.
2. **The dome house** (`Dome house`): a finished 3V 5/8 timber dome house on
   a 15-sided plan, from framed panels to sheathing, roof, cupola, loft,
   extension wings and foundation, with a cut list for a real saw.

![A strap tube hub](docs/images/frame_hub_out.png)

## The framework

One `DomeFrame` object holds the geometry (sphere diameter, frequency,
icosahedron or octahedron, class I or II, the ring to cut at, a level base),
the member system and the connector. It has three parts: Members,
Connectors, Hardware. Nothing of the house is in it.

| System | Connector | Built like |
| --- | --- | --- |
| Struts, one per edge | **Strap tube**: a steel tube on the hub axis with a pair of flat straps welded on per strut; the board sits on edge between its straps, two bolts through | Timberline Geodesics, US4491437 |
| Struts | **Printed**: struts in the sockets of a 3D printed hub, one STL per hub type | our own design |
| Struts | **Star plates**: flat steel stars on the struts' faces, screws through each arm; optionally a VikingDome STAR strength (Hobby, Classic, Pro: its published screw pattern, Classic's 5.5 x 40 screws, its least strut sections and largest domes) | VikingDome STAR |
| Struts | **Ball hubs**: moulded 5- and 6-way hubs, a ball connector screwed to each stick end, a locking plate; every dimension from the maker's published drawings | Hubs (Build With Hubs, UK) |
| Struts | **Sleeve hub**: a steel sleeve, a bolted U-channel per strut end whose tongues go in through the sleeve and are locked by a tapered pin (sizes ours; the patent gives none) | US4262461 (Natural Spaces Domes, expired) |
| Panels, one per triangle, two boards per edge | **Tube hubs**, **hub plates** or **bolted panels** | BESS DOME, Good Karma, Cathedralite, Oregon Dome |

Every strut lies in its edge's radial plane, the plane through the sphere
centre and both hub points. That plane holds both hubs' axes, so a strut's
straps and the direction of its bolts follow from it exactly, and every
strut end is a square cut. Each strut stops where it clears the tube and the
next strut's straps. Where the struts crowd a hub (class II domes have hubs
with struts only 29 degrees apart), that hub gets a larger tube so its
straps can still be welded to it, and the framework says so.

`Cut list` on a framework prints each strut to cut (class, length, bolt
holes) and each hub type to make: tube size, and for every strut round the
axis the angle to the next one and the strut's tilt, which is what the
welder sets the straps to.

![A strap tube framework](docs/images/frame_overview.png)

Which designs are free to use, which products are sold, and every published
number behind the catalogue options (with the date each was read) are in
`docs/connector-catalogue.md` and `docs/patents.md`. Values a maker does not
publish are ours and are marked so in the code.

Still to come: flattened tube ends, hubless compound cuts, and the base:
how the lowest hubs stand on a sill.

## The dome house, from a modern example

Wooden dome houses of this kind are built today. The geometry and the
house layout here follow the published facts of one modern example, the BESS
DOME (R.C.CORE, Japan, since 1989), and the patents R.C.CORE holds on it,
with the source for each fact:

| Fact | Source |
| --- | --- |
| A 5/8 sphere made of 105 triangles (三角形を105個組み合わせた、5/8球体) | bess-dome.com/product.html |
| A 15-sided plan, close to a circle (平面は15角形) | bess-dome.com/product.html |
| The first row of triangles is extended to give the ground floor its height (一層目の三角形を延長) | bess-dome.com/product.html |
| The lowest row stands on a cylinder of 0.985 R, about 2.6 m high; "about 9.5 m" is the plan width | JP2007291730A |
| Double wooden frames joined by connectors (木製フレームをダブルで用い、オリジナルのコネクター) | bess-dome.com/product.html |
| The connector: a steel tube at each hub with a flat arm welded on per edge; each pair of frames bolts to its arm with two bolts | JP2007291730A, JPH06240760A |
| Frames in 2x6, or 2x10 for larger plans and snow regions | bess-dome.com/product.html |
| Three sizes: 8.2, 9.5 and 11 m | bess-dome.com/product.html |
| The upper floor rests on beams radiating from one central column and on the outer frame | bess-dome.com/product.html |
| A square glulam column; at most five beams, 72 degrees apart; its top at the top of the lowest row; plywood on joists | JP2014066113A, JP2014066114A |
| A ventilated wall cavity that vents through a cupola at the top (通気工法, キューポラ) | bess-dome.com/product.html |
| Wall build-up: outer skin, membrane, outer face, vented cavity, insulation | JP2013133585A, JP2014066112A |
| The cupola: the five apex triangles raised on five rectangular walls | JP5799477B2 |
| A triangular-pyramid bay window in one triangle | JP2009235837A |
| Extensions can be added radially in five directions from the 15-sided plan | bess-dome.com/product.html |
| Based on Buckminster Fuller's geodesic dome theory | oceans.tokyo.jp/article/detail/21196 (2018) |

The first two facts fix the geometry exactly. The 3-frequency icosahedral
sphere, with one vertex at the top, has rings of 1, 5, 10, 15, 15 and 15 hubs
counted from the apex. Cut below the third ring of 15, it has exactly 105
triangles on a 15-sided base. Its height over its diameter is 0.594, which
rounds to 5/8.

Not published anywhere I found: the eaves height, the cupola's size, the
column's size, the layer thicknesses and the colours. Every one of those is
a default here, and every one is editable (see [Assumptions](#assumptions)).

## What it builds

![The frame alone](docs/images/dome_frame.png)

- **Panels.** Every triangle is a panel with its own frame of three boards on
  edge. Each inner dome edge therefore carries two boards side by side, one
  per panel; this is how "double frame" is read here. Each board is one rip
  of stock: its mating face is ripped at a bevel so it lies flat against its
  neighbour, and the back face stays square. Boards meet in mitres inside a
  panel; along the floor each panel has a sole plate on the foundation.
- **Connectors.** Choose one:
  - *Tube hubs* (the default, after the patents): a steel tube on every
    hub's axis, a welded arm per edge, two bolts through each pair of boards.
    Board ends stop short of the tube, so every board end is a single cut.
  - *Hub plates*: a steel plate inside each hub, boards mitred to the corner.
  - *Bolted panels*: no hub; the two boards of each edge bolted together.
  - Bolt holes are drilled through the boards, arms and nuts.
- **Shell layers.** Insulation inside the frame, sheathing on it, then a
  vented cavity on battens (open at the foot of the wall and round every hub,
  so air rises to the cupola), roof boards and roofing.
- **Glass and dormers.** Chosen panels are glazed; the default is ten, two in
  each fifth of the plan. A dormer turns a triangle into a triangular bay
  window with a vertical front.
- **Cupola.** The five apex triangles are lifted on five walls, which leaves
  a vented gap all round.
- **Loft and stair.** A square column with a head carries three to five
  radial beams 72 degrees apart; joists and a deck span between them and the
  frame, leaving a void of 216, 144 or 72 degrees open to the roof. A spiral
  stair rises in the void.
- **Extensions.** Gable-roofed wings stand in any of the five positions, with
  doors and side windows and their own slabs. A wing is fitted to the
  lattice (`ExtensionSnap`, on by default): it stands on a floor hub, its
  walls lie on the struts beside it, and its opening is the three triangles
  round that hub, left out whole, so no board is cut. Wings off the lattice
  and passages are framed with headers and trimmers instead.
- **Foundation.** A concrete slab follows the plan.
- **Strut domes.** One strut per edge with square ends, all struts of a class
  the same length, joined by 3D printed hubs with a socket per strut. Each
  hub type exports as an STL ready for a slicer.
- **Cut list.** Strut classes, every distinct board with its count and its
  saw settings, headers and trimmers, connectors and bolts, loft members,
  layer areas, printed hubs. It prints to the report view and saves as CSV.

![Loft, column and spiral stair](docs/images/dome_loft.png)

### Tube hubs

![A tube hub from inside](docs/images/dome_hub.png)

Each hub is a tube along the hub's axis (at floor hubs, horizontal and
radial, so the floor ring needs no steep cuts). Every edge gets one flat arm
welded to the tube; the arm lies against one of the edge's two boards, and
two bolts go through the arm and both boards, square to the boards' mating
plane. Boards are cut back past the tube and past their own mitres, so each
board end is one plane, one saw cut. Bolts are placed so that washers, heads
and nuts clear the neighbouring boards and arms.

### A cut list for a real saw

The cut list gives each board as it is made: rip the mating face at the
bevel along the whole length, then cut each end on a compound mitre saw,
either lying flat or standing on edge, with a mitre (turn of the table) and a
tilt (lean of the blade) and which side comes out long. A test then rebuilds
every board of every preset from those settings alone and compares it with
the exact board: they match for all of them. What it found:

- With tube hubs every board of the dome house fits a common mitre saw: the
  largest mitre is 12.2 degrees and the largest tilt 1.9 degrees.
- The rip is 140 mm deep for 2x6 (235 mm for 2x10), deeper than a table saw
  reaches with a tilted blade: it is a band saw cut.
- Hub plates instead mitre the boards into the corners at about 60 degrees,
  past a mitre saw's range: those boards need a band saw or a jig, and the
  cut list says so.
- **Rip = auto** (the default) rips a board only where its thin edge keeps
  `RipMinimum` (40 %) of the stock thickness; the others stay square, and
  the V between them and their neighbour is packed. A ripped and a square
  board can share an edge. On the 8.2 m house in 2x6 every board is ripped.
  A 2x10 ripped at the steepest bevel would be 7 mm thin, so on the 11 m
  house only the 35 boards under about 5.5 degrees are ripped and 280 stay
  square. On the 3V 3/8 dome the lowest panels lean in, so its ten 2x4 sole
  plates would bevel 17 degrees down to 10 mm: those stay square.
  **Rip = bevel** rips every board, and the Dome warns when an edge goes
  under 40 %; **Rip = square** rips none.

### How parts are kept apart

Every part is an exact convex solid, the intersection of half-spaces, so the
geometry needs no booleans except for the wing openings, bolt holes and
printed hub sockets. These rules keep parts apart by construction:

1. **Panels own a cone.** Each panel's frame, layers and glass stay inside
   the panel's own cone from the sphere centre, bounded by the radial planes
   through its edges, so neighbouring panels touch but never overlap.
2. **The two boards of an edge meet on the bisector** of the two panels when
   the hubs are tubes (the bevel is half the dihedral angle), or on the
   radial plane otherwise.
3. **Inside a panel, boards meet in mitres** on the plane through the centre
   and the corner that halves the angle between the two boards' planes.
4. **The strip along the floor belongs to the sole plates.** Two sole plates
   meet at a floor corner on the vertical plane that halves the corner.

Every pair of parts is then checked for overlap: exactly, by intersecting
half-spaces, in the pure tests, and with OCCT booleans in FreeCAD.

## Presets

| Preset | Sphere | Plan width | Height | Notes |
| --- | --- | --- | --- | --- |
| Dome house, 8.2 m | 3V 5/8, 105 triangles | 8.20 m | 6.10 m | 2x6, 51.3 m² ground floor, 27 board types |
| Dome house, 9.5 m | 3V 5/8 | 9.50 m | 6.65 m | 2x6, 68.8 m² |
| Dome house, 11 m | 3V 5/8 | 11.00 m | 7.28 m | 2x10, Rip = auto, 92.3 m² |
| 3V 3/8 dome, 6 m | 3V, 75 triangles | 5.91 m | 2.49 m | 2x4, Rip = auto |
| 2V hemisphere, 5 m | 2V, 40 triangles | 5.00 m | 2.50 m | 2x4 |
| 4V hemisphere, 10 m | 4V, 160 triangles | 10.00 m | 5.00 m | 2x6, loft |
| Class II 4V dome, 8 m | class II 4V, 120 triangles | 8.38 m | 4.70 m | 2x6 |
| Octahedral 4V hemisphere, 6 m | octahedral 4V, 64 triangles | 6.00 m | 3.00 m | 2x4 |
| Whole sphere 3V, 4 m | 3V, 180 triangles | | 4.00 m | no floor |
| Greenhouse 2V, 4 m, printed hubs | 2V | 4.00 m | 2.00 m | struts, 4 hub types |
| Garden dome 3V 5/8, 5 m, printed hubs | 3V 5/8 | 4.91 m | 2.97 m | struts, 9 hub types |

Heights run from the floor to the frame line at the apex. The dome house
sizes are read as plan widths, as the patent's "about 9.5 m" is. Choose
Custom to set the polyhedron (icosahedron or octahedron), the subdivision
(class I or II), the frequency (1 to 8), the cut ring (the last ring gives a
whole sphere) and the wall: tangent (base hubs slide down the sphere's
tangent) or cylinder (the lowest row stands on a vertical cylinder, as in the
patent).

<p>
<img src="docs/images/dome_greenhouse.png" width="49%" alt="A 2V strut greenhouse with printed hubs">
<img src="docs/images/dome_printed_hub.png" width="49%" alt="A printed hub close up">
</p>
<p>
<img src="docs/images/dome_class2.png" width="49%" alt="A class II 4V dome">
<img src="docs/images/dome_sphere.png" width="49%" alt="A whole 3V sphere">
</p>

## Using it

Put this folder in FreeCAD's `Mod` directory, or install it with the Addon
Manager from this repository. Then switch to the **Dome** workbench:

- **Dome house** adds the 8.2 m preset with one entrance wing.
- **Dome from a preset** asks which preset to use.
- **Cut list** prints the selected dome's cut list and saves it as CSV.
- **Export printed hubs** writes one STL per hub type of a strut dome, named
  with the type and how many to print.
- **Link domes** joins two dome houses standing apart by a passage (see
  below).
- **Join domes** joins two dome houses that overlap, so they open straight
  into each other; **Fit and join domes** first sizes and places the second
  so the seam ends on hubs (see below).

The tree shows a Dome holding every value, with fifteen parts under it
(frame, sheathing, glazing, insulation, connectors, battens, roof boards,
roofing, cupola, dormers, loft, stair, foundation, extensions, doors). Each
part can be hidden, coloured and exported on its own. Edit any value in the
Dome's properties and recompute.

![The entrance wing](docs/images/dome_entrance.png)

### Several domes

Dome houses of any size can share one document, each placed and turned
where you want it (size one by its floor plan with `PlanDiameter`). Two
ways to put them together:

- **Joined** (Join domes): the domes overlap and open straight into each
  other, like adjoining rooms. Two spheres meet in a circle that lies in one
  plane, and two wall cylinders meet in vertical lines, so the seam is one
  vertical plane through the two points where the floor outlines cross;
  in plan the house is the union of the outlines. Each dome is cut back to
  its side of the seam, and the seam holds one flat wall with a round-arched
  doorway in a plain casing, the widest that fits inside both frames (at
  most 3 m). Hubs and bolts the seam would cut are left out whole, glazed
  triangles at the seam are clad instead, and the slabs meet under the
  seam. **Fit and join domes** sizes and places the second dome, as little
  as it can, so each seam ends on a floor hub of both domes. The fixings of
  the cut boards to the seam are not modelled yet. How builders join domes,
  and what is and is not documented, is in `docs/joined-domes.md`.
- **Linked** (Link domes): the domes stand apart and a passage joins them:
  two half-wings, one from each dome, meeting flush halfway across the gap.

Move a dome and run the command again with nothing selected to update
every seam or passage.

![A big dome house with a smaller one joined on each side](docs/images/join.png)

## Assumptions

These are defaults, not published figures. Change them in the properties:

- **Wall.** The dome house's lowest row stands on a cylinder 2650 mm high.
- **Frame.** Boards are 38 mm thick, under 12 mm sheathing and 24 mm glass.
- **Tube hubs.** 114.3 mm tube, 9 mm arms 260 mm long, M12 bolts with
  washers and nuts.
- **Roof.** A 24 mm vented cavity on 45 mm battens, 12 mm roof boards, 8 mm
  roofing; insulation fills the frame layer.
- **Loft.** The deck top is 2650 mm up, on four 120 x 300 beams and a 180 mm
  square column, with 45 x 200 joists at 455 mm; the void is 144 degrees.
- **Stair.** 800 mm radius, 200 mm rise.
- **Cupola.** The apex triangles are lifted 600 mm on 90 mm walls.
- **Wings.** Read off photographs of built dome houses (3.3 m wide, walls
  leaning in 14 degrees to a knee at 2.6 m, a 20 degree gable), then fitted
  to the lattice: on the 8.2 m house 3.36 m wide, walls leaning 17.6
  degrees to the eaves at 2.65 m, projecting 1.8 m beyond the plan (`ExtensionStyle` also gives the alpine
  A-frame and a plain gable; `ExtensionInset` makes a porch,
  `ExtensionOpenEnd` a drive-in).
- **Printed hubs.** 45 mm struts, 50 mm sockets, 4 mm walls, 0.4 mm
  clearance.

## Limits

- The membranes in the wall build-up are not drawn.
- Interior walls, finishes, wiring and plumbing are not modelled.
- The cut list's saw settings are checked by rebuilding each board from them;
  they have not been tried on a real saw yet.
- Dormers stand only on triangles that rest on two low hubs, and not on the
  cupola.

## Tests

```sh
python3 -m pytest tests          # geometry, framing, saw, struts, exact overlaps (151 tests)
tests/run_freecad_tests.sh       # plus FreeCAD headless and GUI (Flatpak FreeCAD 26.3)
```

The pure tests compare the chord factors with published tables (Desert
Domes) and check the dome house's numbers: 105 triangles, a 15-sided plan and
a 5/8 sphere. Every pair of parts on ten different domes (houses with
dormers and wings, all three connections, class II, octahedral, a sphere,
strut domes) is checked for overlap exactly. Every board of every preset is
rebuilt from its saw settings and compared with the exact board.

The FreeCAD test builds the 8.2 m dome house, checks all of its 3067 solids
for validity and every pair whose bounding boxes touch with OCCT booleans
(about 41,600 pairs, zero overlap), saves and reopens, edits to the 11 m
preset with three wings, two dormers and five beams and checks again, builds
every other preset, and exports the printed hubs as STL. It passes on
FreeCAD 1.1.4 and 26.3. The GUI test runs under xvfb with a throwaway FreeCAD
home, so it never touches your own settings, and saves the pictures in this
README.

## Licence

LGPL-2.1-or-later.
