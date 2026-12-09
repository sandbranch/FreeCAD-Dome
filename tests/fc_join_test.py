"""Headless FreeCAD test of joined domes (Join domes): David's sketch, a big
dome house with a smaller one joined on each side (join_layout.py), opening straight into it.

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_join_test.py
Log: tests/out/fc_join_test.txt (success marker DOME_JOIN_OK).
DOME_JOIN_QUICK=1 skips the full check inside each dome.
"""
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_join_test")
from join_layout import build  # noqa: E402


def cross(a_sol, b_sol):
    """Interference between two sets of solids, only where their boxes meet."""
    import FreeCAD as App
    ba, bb = App.BoundBox(), App.BoundBox()
    for _, s in a_sol:
        ba.add(s.BoundBox)
    for _, s in b_sol:
        bb.add(s.BoundBox)
    near_a = [s for _, s in a_sol if s.BoundBox.intersect(bb)]
    near_b = [s for _, s in b_sol if s.BoundBox.intersect(ba)]
    total, tested = 0.0, 0
    for s in near_a:
        for t in near_b:
            if s.BoundBox.intersect(t.BoundBox):
                tested += 1
                total += s.common(t).Volume
    return total, tested


try:
    U.setup_path()
    import FreeCAD as App
    from freecad.dome import features

    doc = App.newDocument("DomeJoin")
    big, left, right = build(App, features, doc, log)
    bad = [(o.Label, o.State) for o in doc.Objects if o.State and "Invalid" in o.State]
    log.check(not bad, f"no object in error {bad}")
    seams = [o for o in doc.Objects if features.is_type(o, features.DomeSeam)]
    log.check(len(seams) == 2, f"two seam objects ({len(seams)})")
    for s in seams:
        log(f"{s.Label}: doorway {s.ClearWidth.Value:.0f} wide, {s.ClearHeight.Value:.0f} high, "
            f"{len(s.Shape.Solids)} solids, warnings {list(s.Warnings)}")
        log.check(all(x.isValid() and x.Volume > 0 for x in s.Shape.Solids), f"{s.Label}: solids valid")
        log.check(s.ClearWidth.Value >= 1500 and s.ClearHeight.Value >= 2300, f"{s.Label}: a room-size doorway")
        log.check(not s.Warnings, f"{s.Label}: no warnings")
    sols = {}
    for o in (big, left, right):
        log(f"{o.Label}: seams to {list(o.SeamTo)}; warnings {list(o.Warnings)}")
        if os.environ.get("DOME_JOIN_QUICK"):
            sols[o.Name] = U.labelled_solids(o)
        else:
            sols[o.Name] = U.full_check(log, o.Label, o)
    # Seams against every dome and each other; domes against each other.
    seam_sol = {s.Name: [(("seam", i), x) for i, x in enumerate(s.Shape.Solids)] for s in seams}
    for s in seams:
        for o in (big, left, right):
            total, tested = cross(seam_sol[s.Name], sols[o.Name])
            log(f"{s.Label} / {o.Label}: {total:.4f} mm3 over {tested} pairs")
            log.check(total < U.TOL_VOLUME, f"{s.Label} and {o.Label} do not interfere")
    total, tested = cross(seam_sol[seams[0].Name], seam_sol[seams[1].Name])
    log.check(total < U.TOL_VOLUME, f"the two seams do not interfere ({tested} pairs)")
    for x, y in ((big, left), (big, right), (left, right)):
        total, tested = cross(sols[x.Name], sols[y.Name])
        log(f"{x.Label} / {y.Label}: {total:.4f} mm3 over {tested} pairs")
        log.check(total < U.TOL_VOLUME, f"{x.Label} and {y.Label} do not interfere")

    # Move a small dome closer and update.
    b0 = left.Placement.Base
    left.Placement.Base = b0 * ((b0.Length - 300) / b0.Length)      # 300 mm towards the big dome
    features.join_domes(big, left)
    doc.recompute()
    s = [x for x in seams if left in (x.DomeA, x.DomeB)][0]
    log.check(s.ClearWidth.Value > 1500, f"after moving: doorway {s.ClearWidth.Value:.0f} mm wide")
    total, _ = cross([(None, x) for x in s.Shape.Solids], U.labelled_solids(left))
    log.check(total < U.TOL_VOLUME, "after moving: the seam and the moved dome do not interfere")

    path = os.path.join(U.OUT, "dome_join.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    doc.recompute()
    log.check(all("Invalid" not in o.State for o in doc.Objects), "saved, reopened, recomputed")
    log("DOME_JOIN_OK")
except Exception:
    log(traceback.format_exc())
    log("DOME_JOIN_FAILED")
