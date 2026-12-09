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
    from freecad.dome import features, model as M

    log("FreeCAD", ".".join(App.Version()[:3]))
    doc = App.newDocument("DomeTest")
    t0 = time.time()
    dome = features.make_dome(doc=doc)
    log(f"built in {time.time() - t0:.1f}s")
    parts = {p.Kind: p for p in features.parts_of(dome)}
    log.check(sorted(parts) == sorted(M.KINDS), f"{len(M.KINDS)} parts")
    log("counts", {k: p.Count for k, p in parts.items()})
    log.check(dome.Triangles == 105 and dome.PlanSides == 15, "105 triangles on a 15-sided plan")
    log.check(abs(dome.PlanWidth.Value - 8200) < 20, f"plan {dome.PlanWidth.Value:.0f} mm across: the 8.2 m size")
    log(f"height {dome.Height.Value:.0f} plan width {dome.PlanWidth.Value:.0f} "
        f"floor {dome.FloorArea.Value / 1e6:.1f} m2 fraction {dome.SphereFraction} "
        f"board types {dome.BoardTypes} thinnest edge {dome.ThinnestEdge.Value:.1f}")
    log.check(not any(o.State and "Invalid" in o.State for o in doc.Objects), "nothing invalid")
    bb = parts["Foundation"].Shape.BoundBox
    log.check(abs(bb.ZMax) < 1e-6, "floor at the dome placement origin (foundation top at z = 0)")
    log.check(parts["Extensions"].Count >= 1 and parts["Doors"].Count == 1, "entrance wing with a door")
    log.check(list(dome.Warnings) == [], f"no warnings {list(dome.Warnings)}")

    import Part
    from freecad.dome import geometry
    shapes, model = geometry.build_shapes(features.spec_of(dome))
    # A snapped wing's opening is whole triangles left out: no headers,
    # every kept triangle keeps its three boards, the void cuts nothing.
    members = [q for q in model.parts["Frame"] if q.tag[0] in ("header", "trimmer")]
    log.check(len(model.open_faces) == 3 and not members,
              f"wing opening is {len(model.open_faces)} whole triangles, {len(members)} headers")
    # The way in: a doorway-sized passage from the wing's end 1 m into the
    # house is clear of the frame and the connectors.
    import math
    wp, d = model.spec.wings, model.dome
    ways = []
    for a, r0, r1, k in model.wings:
        u = App.Vector(math.cos(a), math.sin(a), 0)
        w = App.Vector(-math.sin(a), math.cos(a), 0)
        ways.append(geometry._box(u, w, (r0 - 1000, r1), (-wp.door_width / 2, wp.door_width / 2),
                                  (1.0, wp.door_height), d.z_floor))
    solid = Part.makeCompound(shapes["Frame"] + shapes["Connectors"])
    v = sum(solid.common(x).Volume for x in ways)
    log.check(v < U.TOL_VOLUME, f"the way in through the wing is clear ({v:.3f} mm3)")
    U.full_check(log, "Dome house 8.2 m", dome)

    # Save, reopen, edit, recompute.
    path = os.path.join(U.OUT, "dome_test.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    dome = [o for o in doc.Objects if features.is_type(o, features.Dome)][0]
    log.check(dome.Preset == "Dome house, 8.2 m", "preset kept on reopen")
    dome.Preset = "Dome house, 11 m"
    dome.Extensions = [0, 2, 4]
    dome.Dormers = [10, 31]
    dome.LoftBeams = 5
    doc.recompute()
    log.check(abs(dome.BoardDepth.Value - 235) < 1e-9 and dome.Rip == "auto",
              "11 m preset: 2x10, auto rip")
    log.check(not any(o.State and "Invalid" in o.State for o in doc.Objects), "nothing invalid after edit")
    log("counts", {p.Kind: p.Count for p in features.parts_of(dome)})
    log.check(list(dome.Warnings) == [], f"no warnings {list(dome.Warnings)}")
    U.full_check(log, "Dome house 11 m, three wings, two dormers, five beams", dome)

    for preset in features.PRESET_NAMES[4:]:
        dome.Preset = preset
        doc.recompute()
        sol = U.labelled_solids(dome)
        log.check(all(s.isValid() for _, s in sol) and not dome.Warnings,
                  f"{preset}: {dome.Triangles} triangles, {len(sol)} valid solids, "
                  f"warnings {list(dome.Warnings)}")
        if dome.Construction == "struts":
            U.full_check(log, preset, dome)
            shapes, model = geometry.build_shapes(features.spec_of(dome))
            from freecad.dome import cutlist
            hubs, _ = cutlist.printed_hub_rows(model)
            out = os.path.join(U.OUT, "hubs_" + preset.split(",")[0].replace(" ", "_"))
            os.makedirs(out, exist_ok=True)
            paths = geometry.export_hubs(model, out)
            import Mesh
            ok = len(paths) == len(hubs) and all(Mesh.Mesh(p).isSolid() for p in paths)
            log.check(ok, f"{preset}: {len(paths)} hub STL files, all closed solids")
    log("DOME_HEADLESS_OK")
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())
