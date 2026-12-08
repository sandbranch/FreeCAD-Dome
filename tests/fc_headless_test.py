"""Headless FreeCAD test of the Dome objects.

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_headless_test.py
Log: tests/out/fc_headless_test.txt (success marker DOME_HEADLESS_OK).
"""
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_headless_test")
try:
    U.setup_path()
    import FreeCAD as App
    from freecad.dome import features

    doc = App.newDocument("DomeTest")
    t0 = time.time()
    dome = features.make_dome(doc=doc)
    log(f"built in {time.time() - t0:.1f}s")
    parts = {p.Kind: p for p in features.parts_of(dome)}
    log.check(sorted(parts) == sorted(["Frame", "Sheathing", "Glazing", "Connectors", "Cupola",
                                       "Loft", "Foundation", "Extensions"]), "eight parts")
    log("counts", {k: p.Count for k, p in parts.items()})
    log.check(dome.Triangles == 105 and dome.PlanSides == 15, "105 triangles on a 15-sided plan")
    log(f"height {dome.Height.Value:.0f} plan width {dome.PlanWidth.Value:.0f} "
        f"floor {dome.FloorArea.Value / 1e6:.1f} m2 fraction {dome.SphereFraction}")
    log("classes", list(dome.Classes))
    log.check(not any(o.State and "Invalid" in o.State for o in doc.Objects), "nothing invalid")
    bb = parts["Foundation"].Shape.BoundBox
    log.check(abs(bb.ZMax) < 1e-6, "floor at the dome placement origin (foundation top at z = 0)")
    log.check(parts["Extensions"].Count >= 1, "entrance wing present")
    log.check(parts["Frame"].Count > 300, "frame boards present (some cut by the wing opening)")
    U.full_check(log, "Dome house 8.2 m", dome)
    log.check(len(dome.Warnings) == 1 and "headers" in dome.Warnings[0],
              "one warning: the wing opening needs headers")
    log.check(parts["Foundation"].Count == 2, "slab under the dome and under the wing")

    # Wing opening: no frame left inside the wing's clear space.
    import Part
    from freecad.dome import geometry
    shapes, model = geometry.build_shapes(features.spec_of(dome))
    _, voids, _ = geometry.wing_shapes(model)
    frame = Part.makeCompound(shapes["Frame"])
    v = sum(frame.common(x).Volume for x in voids)
    log.check(v < U.TOL_VOLUME, f"wing opening clear of frame ({v:.3f} mm3)")

    # Save, reopen, edit, recompute.
    path = os.path.join(U.OUT, "dome_test.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    dome = [o for o in doc.Objects if features.is_type(o, features.Dome)][0]
    log.check(dome.Preset == "Dome house, 8.2 m", "preset kept on reopen")
    dome.Preset = "Dome house, 11 m"
    dome.Extensions = [0, 2, 4]
    dome.LoftBeams = 15
    doc.recompute()
    log.check(abs(dome.BoardDepth.Value - 235) < 1e-9, "11 m preset sets 2x10 boards")
    log.check(not any(o.State and "Invalid" in o.State for o in doc.Objects), "nothing invalid after edit")
    log("counts", {p.Kind: p.Count for p in features.parts_of(dome)})
    U.full_check(log, "Dome house 11 m, three wings", dome)

    for preset in ("3V 3/8 dome, 6 m", "2V hemisphere, 5 m", "4V hemisphere, 10 m"):
        dome.Preset = preset
        dome.Extensions = []
        dome.Loft = preset.startswith("4V")
        doc.recompute()
        sol = U.labelled_solids(dome)
        log.check(all(s.isValid() for _, s in sol) and not dome.Warnings,
                  f"{preset}: {dome.Triangles} triangles, {len(sol)} valid solids, no warnings")
    log("DOME_HEADLESS_OK")
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())
