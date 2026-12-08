# Dome: geodesic timber dome houses for FreeCAD

A FreeCAD workbench that builds a complete timber dome house from a handful of
values: the panel frames, sheathing, glazed triangles, hub connectors, a vented
cupola, a loft on a centre column, extension wings and the foundation. All of
it stays parametric, and it comes with a cut list. Its main preset follows the
**BESS DOME**, the wooden dome house R.C.CORE has sold in Japan since 1989.

![The BESS style dome](docs/images/dome_exterior.png)

## The BESS DOME, as published

What this workbench takes from BESS, with the source for each fact:

| Fact | Source |
| --- | --- |
| A 5/8 sphere made of 105 triangles (三角形を105個組み合わせた、5/8球体) | bess-dome.com/product.html |
| A 15-sided plan, close to a circle (平面は15角形) | bess-dome.com/product.html |
| The first row of triangles is extended to give the ground floor its height (一層目の三角形を延長) | bess-dome.com/product.html |
| Double wooden frames joined by BESS's own connectors (木製フレームをダブルで用い、オリジナルのコネクター) | bess-dome.com/product.html |
| Frames in 2x6, or 2x10 for larger plans and snow regions | bess-dome.com/product.html |
| Three sizes: 8.2, 9.5 and 11 m diameter | bess-dome.com/product.html |
| The upper floor rests on beams radiating from one central column and on the outer frame; no other structural wall | bess-dome.com/product.html |
| A ventilated wall cavity that vents through a cupola at the top (通気工法, キューポラ) | bess-dome.com/product.html |
| Extensions can be added radially in five directions from the 15-sided plan | bess-dome.com/product.html |
| Based on Buckminster Fuller's geodesic dome theory; launched in 1989 as BESS's second series | oceans.tokyo.jp/article/detail/21196 (2018) |

The first two facts fix the geometry exactly. The 3-frequency icosahedral
sphere, with one vertex at the top, has rings of 1, 5, 10, 15, 15 and 15 hubs
counted from the apex. Cut below the third ring of 15, it has exactly 105
triangles on a 15-sided base. Its height over its diameter is 0.594, which
BESS rounds to 5/8.

BESS does not publish its connector, its board layout, the height of the wall
extension, member sizes in the loft, or the cupola's size. Every one of those is
a default here, and every one is editable (see [Assumptions](#assumptions)).
This workbench is not affiliated with BESS or R.C.CORE: it builds a dome in
the shape their pages describe.

## What it builds

![The frame alone](docs/images/dome_frame.png)

- **Panels.** Every triangle is a panel with its own frame of three boards on
  edge. Each inner dome edge therefore carries two boards side by side, one
  per panel; this is how "double frame" is read here. Boards meet in mitres
  inside a panel. Along the floor each panel has a sole plate lying flat on
  the foundation.
- **Sheathing and glass.** Sheathing covers each panel on the outside. Chosen
  panels are glazed instead, with the glass filling the frame opening flush
  with the outside. The default is ten windows: in each fifth of the plan,
  one tall triangle in the wall band and one in the band above.
- **Connectors.** A steel plate sits inside every hub, shaped to the struts
  that meet there, as a stand-in for BESS's unpublished connector.
- **Cupola.** A pentagonal cupola stands on the five apex panels, with a
  pyramid roof.
- **Loft.** A round column carries a head with one flat face per beam. Radial
  beams run out to the frame, and floor boards cover everything except an
  open sector that is left open to the roof.
- **Extensions.** Gable-roofed wings stand in any of the five positions, each
  with a door and its own floor slab. The dome's panels are cut away inside
  each wing.
- **Foundation.** A concrete slab follows the 15-sided plan.
- **Cut list.** It lists strut classes with lengths and dihedral angles, and
  every distinct board with its count, length, rip bevel and both end cuts
  (mitre and tilt). It also counts panels by shape and hubs by valence.
  The cut list prints to the report view and saves as CSV.

![Loft on the centre column](docs/images/dome_loft.png)
![A hub from inside](docs/images/dome_hub.png)

### How parts are kept apart

Every part is an exact convex solid, the intersection of half-spaces, so the
geometry needs no booleans except where wings cut the dome. Three rules keep
parts apart by construction:

1. **Panels meet on radial planes**, each through a dome edge and the sphere
   centre. Each panel's frame, sheathing and glass stay inside the panel's
   own cone from the centre, so neighbouring panels touch but never overlap.
2. **Inside a panel, boards meet in mitres** on the plane through the centre
   and the corner that halves the angle between the two boards' planes.
3. **The strip along the floor belongs to the sole plates.** A sole plate's
   mating plane is the floor, and two sole plates meet at a floor corner on
   the vertical plane that halves the corner. Every other part of a floor
   panel stays above that floor edge's radial plane.

The third rule exists because radial planes alone leave a wedge just inside
each floor corner that two non-adjacent panels both claim. Running every
plane through the floor centre instead would close the cones without it, and
I built and tested that. But planes through a point 1.7 m below the sphere
centre tilt against the upper panels: the BESS style dome went from 14 board
types to 36, with rip bevels up to 33 degrees. With the third rule it keeps 14
types, all rips under 13 degrees.

## Presets

| Preset | Sphere | Plan width | Height | Ground floor |
| --- | --- | --- | --- | --- |
| BESS style, 8.2 m (2x6) | 3V, ring 5 | 7.74 m | 5.77 m | 45.6 m² |
| BESS style, 9.5 m (2x6) | 3V, ring 5 | 9.02 m | 6.54 m | 61.9 m² |
| BESS style, 11 m (2x10) | 3V, ring 5 | 10.49 m | 7.43 m | 83.8 m² |
| 3V 3/8 dome, 6 m | 3V, ring 4 | | | |
| 2V hemisphere, 5 m | 2V, ring 3 | | | |
| 4V hemisphere, 10 m | 4V, ring 6 | | | |

Heights run from the floor to the frame line at the apex, with the default
900 mm wall extension. Choose Custom to set the frequency (1 to 8) and the cut
ring yourself.

## Using it

Put this folder in FreeCAD's `Mod` directory, or install it with the Addon
Manager from this repository. Then switch to the **Dome** workbench:

- **BESS style dome** adds the 8.2 m preset with one entrance wing.
- **Dome from a preset** asks which preset to use.
- **Cut list** prints the selected dome's cut list and saves it as CSV.

The tree shows a Dome holding every value, with eight parts under it. Each
part can be hidden, coloured and exported on its own. Edit any value in the
Dome's properties and recompute.

## Assumptions

These are defaults, not BESS figures. Change them in the properties:

- **Diameter.** The diameter is that of the sphere. BESS does not say whether
  its 8.2 m is the sphere or the plan; the plan of the 8.2 m sphere is 7.74 m
  wide.
- **Wall extension.** The default is 900 mm. Each base hub slides down the
  sphere's tangent until it reaches the floor, which gives a ground floor
  wall about 2.4 m high.
- **Frame.** Boards are 38 mm thick, under 12 mm sheathing and 24 mm glass.
- **Connector plates.** 9 mm thick, 110 mm from centre to corner.
- **Loft.** The floor top is 2700 mm up, on ten 120 x 240 beams and a 240 mm
  column, with a 144 degree sector left open.
- **Cupola.** 650 mm from centre to corner, standing 450 mm above the roof.
- **Wings.** 2.7 m wide, projecting 1.8 m beyond the plan, with 2.4 m walls
  under a 30 degree gable.

## Limits

- Openings under wings have no headers or trimmers: the boards are simply
  cut, and the Dome warns about it.
- Roof covering, insulation, the ventilation cavity and interior fit-out are
  not modelled.
- The spiral staircase in BESS's house kit is not modelled.
- Board end cuts are given as a mitre and a tilt, measured against the face
  and the edge of the board. They are not checked against a real saw setup.

## Tests

```sh
python3 -m pytest tests          # geometry, framing, cut list, exact overlaps (32 tests)
tests/run_freecad_tests.sh       # plus FreeCAD headless and GUI (Flatpak FreeCAD 26.3)
```

The pure tests compare the chord factors with published 2V, 3V and 4V tables
(Desert Domes), and check BESS's numbers: 105 triangles, a 15-sided plan and
a 5/8 sphere. Every pair of shell parts on four different domes is checked
for overlap exactly, by intersecting their half-spaces. The FreeCAD test
builds the BESS style dome and checks every one of its 474 solids for
validity, then checks every pair whose bounding boxes touch with OCCT booleans
(6700 pairs, zero overlap). It saves, reopens and edits to the 11 m preset
with three wings, checks again, and builds the other presets. The GUI test
runs under xvfb with a throwaway FreeCAD home, so it never touches your own
settings, and saves the pictures in this README.

## Licence

LGPL-2.1-or-later.
