"""Headless FreeCAD test of a cluster: three dome houses of different sizes
joined by passages (Link domes).

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_cluster_test.py
Log: tests/out/fc_cluster_test.txt (success marker DOME_CLUSTER_OK).
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_cluster_test")
try:
    U.setup_path()
    import FreeCAD as App
    from freecad.dome import features

    doc = App.newDocument("DomeCluster")
    a = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Big")
    b = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Small")
    c = features.make_dome(doc=doc, preset="Dome house, 9.5 m", name="Middle")
    b.WallHeight = 2300
    b.PlanDiameter = 6500
    a.ExtensionWidth = 2400       # a corridor, narrower than a wing room
    a.ExtensionAzimuth = 210      # the entrance faces away from the other two
    b.Extensions = []
    c.Extensions = []
    b.Placement = App.Placement(App.Vector(11500, 0, 0), App.Rotation(App.Vector(0, 0, 1), 20))
    c.Placement = App.Placement(App.Vector(5200, 11800, 0), App.Rotation(App.Vector(0, 0, 1), -10))
    doc.recompute()
    log.check(abs(b.PlanWidth.Value - 6500) < 1, f"PlanDiameter sizes the small dome: {b.PlanWidth.Value:.1f} mm")
    for x, y in ((a, b), (a, c), (b, c)):
        w = features.link_domes(x, y)
        log(f"link {x.Label} - {y.Label}: {w}")
    doc.recompute()
    bad = [(o.Label, o.State) for o in doc.Objects if o.State and ("Invalid" in o.State or "Error" in str(o.State))]
    log("objects in error:", bad)
    for o in (a, b, c):
        log(f"{o.Label}: passages {list(o.PassageTo)} azimuths "
            f"{[round(v, 1) for v in o.PassageAzimuths]} reaches {[round(v) for v in o.PassageReaches]}")
        log.check(not [w for w in o.Warnings if "passage" in w], f"{o.Label}: passages built")
        if not os.environ.get("DOME_CLUSTER_QUICK"):
            U.full_check(log, o.Label, o)

    # Across domes: the halves meet flush, nothing else touches.
    sols = {o.Name: U.labelled_solids(o) for o in (a, b, c)}
    for x, y in ((a, b), (a, c), (b, c)):
        total, tested = 0.0, 0
        # Only solids inside the other dome's box can touch it.
        bx = App.BoundBox()
        for _, s in sols[x.Name]:
            bx.add(s.BoundBox)
        by = App.BoundBox()
        for _, t in sols[y.Name]:
            by.add(t.BoundBox)
        near_x = [s for _, s in sols[x.Name] if s.BoundBox.intersect(by)]
        near_y = [t for _, t in sols[y.Name] if t.BoundBox.intersect(bx)]
        for s in near_x:
            for t in near_y:
                if s.BoundBox.intersect(t.BoundBox):
                    tested += 1
                    total += s.common(t).Volume
        log(f"{x.Label} / {y.Label}: {total:.4f} mm3 over {tested} pairs")
        log.check(total < U.TOL_VOLUME, f"{x.Label} and {y.Label} do not interfere")
        ex = [p for p in features.parts_of(x) if p.Kind == "Extensions"][0].Shape
        ey = [p for p in features.parts_of(y) if p.Kind == "Extensions"][0].Shape
        log.check(ex.distToShape(ey)[0] < 1e-3, f"{x.Label} and {y.Label}: passage halves meet")

    # Move one dome and update every passage.
    b.Placement.Base = App.Vector(12500, -800, 0)
    pairs = set()
    for o in (a, b, c):
        for n in o.PassageTo:
            pairs.add(tuple(sorted((o.Name, n))))
    for n1, n2 in sorted(pairs):
        features.link_domes(doc.getObject(n1), doc.getObject(n2))
    doc.recompute()
    ex = [p for p in features.parts_of(a) if p.Kind == "Extensions"][0].Shape
    ey = [p for p in features.parts_of(b) if p.Kind == "Extensions"][0].Shape
    log.check(ex.distToShape(ey)[0] < 1e-3, "after moving: the halves meet again")

    path = os.path.join(U.OUT, "dome_cluster.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    doc.recompute()
    log.check(all("Invalid" not in o.State for o in doc.Objects), "saved, reopened, recomputed")
    log("DOME_CLUSTER_OK")
except Exception:
    log(traceback.format_exc())
    log("DOME_CLUSTER_FAILED")
