"""Shared helpers for the FreeCAD-side tests (import after FreeCAD is up)."""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("DOME_TEST_OUT") or os.path.join(ROOT, "tests", "out")
TOL_VOLUME = 1.0   # mm3


def setup_path():
    sys.path.insert(0, ROOT)
    import freecad

    if os.path.join(ROOT, "freecad") not in list(freecad.__path__):
        freecad.__path__.append(os.path.join(ROOT, "freecad"))


class Log:
    """Writes PASS/FAIL lines to tests/out/<name>.txt."""

    def __init__(self, name):
        os.makedirs(OUT, exist_ok=True)
        self.f = open(os.path.join(OUT, name + ".txt"), "w")

    def __call__(self, *a):
        self.f.write(" ".join(str(x) for x in a) + "\n")
        self.f.flush()

    def check(self, cond, msg):
        self(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            raise AssertionError(msg)


def labelled_solids(dome):
    from freecad.dome import features
    out = []
    for p in features.parts_of(dome):
        for i, s in enumerate(p.Shape.Solids):
            out.append(((p.Kind, i), s))
    return out


def interference(solids, log=None):
    total, worst, tested = 0.0, (0.0, None), 0
    hits = []
    boxes = [s.BoundBox for _, s in solids]
    for i in range(len(solids)):
        for j in range(i + 1, len(solids)):
            if not boxes[i].intersect(boxes[j]):
                continue
            tested += 1
            v = solids[i][1].common(solids[j][1]).Volume
            total += v
            if v > 1e-3:
                hits.append((v, solids[i][0], solids[j][0]))
            if v > worst[0]:
                worst = (v, (solids[i][0], solids[j][0]))
    if log is not None and hits:
        from collections import Counter
        log("  overlapping kind pairs:", dict(Counter((a[0], b[0]) for _, a, b in hits)))
        for h in sorted(hits, reverse=True)[:10]:
            log(f"  {h[0]:.1f} mm3 {h[1]} {h[2]}")
    return total, worst, tested


def full_check(log, name, dome):
    sol = labelled_solids(dome)
    ok = all(s.isValid() and s.Volume > 0 for _, s in sol)
    log.check(ok, f"{name}: all {len(sol)} solids valid with positive volume")
    t0 = time.time()
    total, worst, tested = interference(sol, log)
    log(f"{name}: interference {total:.4f} mm3, worst {worst}, {tested} pairs tested "
        f"({time.time() - t0:.1f}s)")
    log.check(total < TOL_VOLUME, f"{name}: zero interference")
    log(f"{name}: warnings {list(dome.Warnings)}")
    return sol
