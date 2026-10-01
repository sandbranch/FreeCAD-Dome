# Geodesic Dome — FreeCAD Workbench

**Status:** Tentative / placeholder scope document. Least-defined of the workbenches under consideration, and deliberately deferred — not because of a build-order dependency on any other workbench, but because it isn't yet backed by the same depth of hands-on craft experience as the others (see below). Standalone workbench — not dependent on, or scoped around, any other workbench.

## What it is (tentative)
A geodesic dome design workbench. One possible real-world reference point is a wood log geodesic dome (the BESS Dome, a Japanese log-construction geodesic residential product), as an alternative to a bar-and-hub steel/aluminum dome kit — but the geometry approach (log construction, strut-and-hub, or something else) is undecided.

## Why it's deferred rather than scoped now
This is an ambition (a long-term personal BESS Dome-style build project) rather than a body of practiced technique the way the other workbench ideas are. Scoping it in detail now, before that hands-on experience exists, risks designing against assumptions that won't hold. This workbench would own its own geometry (icosahedral/geodesic subdivision, strut-length calculation, hub connector generation, corner/joint logic) rather than reuse another workbench's.

## Landscape deep dive — pending, lowest priority for now
- Existing geodesic dome CAD tools and calculators (there are several dedicated dome strut-length calculators; worth checking whether any are open and reusable rather than building from scratch)
- BESS Dome's actual construction method specifically, since that's the real reference point rather than a generic geodesic dome
- Whether this belongs as a full FreeCAD workbench at all, or as a smaller standalone calculator/generator

## Open questions
- Full workbench vs. lightweight plugin/generator — undecided
- Strut/hub connector geometry as timber joinery vs. as a new connector type
- Whether to scope this at all before the BESS Dome ambition moves from "someday" to an active project
