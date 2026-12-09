# Analysis in two levels: the workbench and GridForge (design note, 2026-12-09)

David asked how GridForge can complement the analysis of a structure.
This note is the answer, for Dome first, with Canopy and Mortise in view.
It is a proposal, not settled.

## What each side is good at

**The workbench** (Dome's `analysis.py`, Canopy's load checks) knows the
structure as a structure: members, hubs, panels, which load goes where.
It solves the whole frame in a fraction of a second as a pin-jointed
truss, so it can run every load case (self weight, snow by face slope,
unbalanced snow, wind) and check every member and connection against
Eurocode 5 on every change of a property. That is the global level, and
it must stay in the workbench: a designer changes the frequency and
wants the utilisation back at once.

**GridForge** (katalystnord/GridForge) meshes solids and runs CalculiX:
contact, plasticity, linear buckling, mesh convergence, every run kept
and traced (its tenets 9 and 10). It knows nothing of domes, and by its
tenet 6 never will at the code level: it takes a study folder (STEP
geometry, FreeCAD material cards, `study.json`) and gives results back
as files. That is the local level: what happens inside one joint.

The two meet at the member forces. The global solve says what each strut
carries at each hub in the governing case; GridForge says what the hub,
the bolts and the timber around them do under exactly those forces.

## What GridForge adds that the workbench cannot

1. **Joints.** A strap tube hub, a star plate, a printed hub, a tube hub
   of the house, a mortise and tenon, a tree bolt in a trunk: bearing of
   bolts in timber, plate bending, the weld, contact between parts. Hand
   formulas (Johansen's for dowels) cover the bolt groups; FE covers
   what no formula does, such as a printed hub's sleeve or the strap tube
   under unequal strut forces.
2. **Joint stiffness back into the frame.** The truss assumes pins. A
   three-way hexagon dome is a mechanism with pins, so its frame model
   needs the hubs' rotational stiffness, or the panels' shear stiffness
   (today a fan of bars of a guessed stiffness, `analysis.dome_truss`'s
   `panel_ea`). GridForge can measure both on one hub or one panel, and
   the workbench takes the numbers back as springs. That closes the loop.
3. **Buckling of the whole shell.** Shallow domes fail by snap-through,
   not member by member. A linear buckling step (`"kind": "buckle"`,
   study-v1 4.5) gives the first estimate; once GridForge has beam
   sections, a nonlinear one with imperfections.
4. **Panels and CLT.** A plywood hexagon or a CLT floor in the loft as a
   composite shell (`*SHELL SECTION, COMPOSITE`), not a guessed bar.
5. **Trust.** Every number the workbench shows from a GridForge run
   carries its study folder: mesh, deck, solver version, convergence.

## The handover, concretely (Dome first)

A command **Export joint study** on a framework:

1. Pick a hub (or let the workbench pick the one with the highest
   utilisation in the governing case).
2. Write a GridForge study folder:
   - `inputs/joint.step`: the hub's solids and its struts cut off a few
     member depths out (where the stress is uniform again), bolts as
     solids, holes drilled, exactly as the FreeCAD layer builds them now.
   - `inputs/<material>.FCMat`: steel, and timber with its real values
     (from the timber material database, below).
   - `study.json`: groups by name (each strut's cut end, the tube), the
     loads (each strut's axial force from the solve, spread on its cut
     face), supports (the tube held, the loads being in balance), contact
     between bolts and timber (`apart` meshing, study-v1 4.9), and a
     static step with stress output.
3. Open it in GridForge, or run `gf-study solve` from the workbench.

The same pattern serves Canopy (the tree bolt in the trunk and the
floating bracket, with the trunk's real loads) and Mortise (one joint of
a frame, cut from the frame with its member forces).

## What GridForge needs first, for timber (checked against ccx 2.23's source)

| Need | Why | CalculiX keyword (in ccx 2.23) | GridForge today |
| --- | --- | --- | --- |
| Orthotropic elastic material | wood is 30 times stiffer along the grain than across it; an isotropic wood card is wrong in any joint | `*ELASTIC, TYPE=ENGINEERING CONSTANTS` / `ORTHO` (`elastics.f`) | isotropic only (study-v1 4.3 reads IsotropicLinearElastic and LinearElastic); FreeCAD has an OrthotropicLinearElastic model card |
| Grain direction per solid | the material axes follow each member | `*ORIENTATION` | none |
| Bolt pretension | bolted steel to timber | `*PRE-TENSION SECTION` | none |
| Beam and shell sections | the whole frame as a cross-check, buckling of the shell, CLT and plywood panels | `*BEAM SECTION`, `*SHELL SECTION` (`COMPOSITE`) | "solid sections only" (study-v1 4.4); results of shells and beams are already read (ROADMAP phase 1) |
| Springs | joint stiffness in a frame model | `*SPRING` | none |
| Timber failure criteria | not a von Mises material: strength differs by direction and sign (EN 1995 checks, or Hill/Tsai-Wu for a first look) | derived after the solve | none |

None of these is a Dome change: they belong in GridForge's own roadmap,
and the order above is the order a timber joint needs them. Until the
orthotropic material lands, an exported joint study says plainly that it
treats wood as isotropic and the result is a first look only.

## The timber material database

Neither Dome nor Canopy has one today: Dome's `LUMBER` is sizes only, and
FreeCAD ships one generic isotropic wood card (700 kg/m3, E 12000 MPa,
`Materials/Standard/Wood/Wood-Generic.FCMat`). One shared module should
hold the EN 338 (C classes), EN 14080 (glulam, GL h and c), CLT (per
maker's ETA) and LVL values, with kmod, kdef and gamma_M, used by the
Eurocode 5 checks in the workbenches and written out as orthotropic
FreeCAD material cards for GridForge. The values are being gathered with
sources (2026-12-09); nothing is encoded from memory.

## Order of work

1. Workbench: loads (EN 1991-1-3 snow, Swedish values), the truss solve
   (`analysis.py`, done), the Eurocode 5 member and bolt checks.
2. The timber material database, with FCMat export.
3. Export joint study (isotropic first look), checked against a hand
   calculation of a bolted strut end.
4. GridForge: orthotropic material and orientation; then the study
   reports the joint properly.
5. Joint and panel stiffness back into the frame (the hexagon dome).
6. GridForge beam and shell sections: the whole frame cross-checked
   against the workbench's solve, and shell buckling.
