"""Exact pairwise overlap check of every shell part, in pure Python.

Two convex parts overlap exactly when the solid bounded by both sets of
half-spaces has volume."""
import pytest

from freecad.dome import framing as fr, geodesic as g, model as M


def overlaps(parts, tol=1e-3):
    boxes = []
    for p in parts:
        xs, ys, zs = zip(*p.verts)
        boxes.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    bad = []
    for i in range(len(parts)):
        bi = boxes[i]
        for j in range(i + 1, len(parts)):
            bj = boxes[j]
            if bi[1] <= bj[0] or bj[1] <= bi[0] or bi[3] <= bj[2] or bj[3] <= bi[2] \
                    or bi[5] <= bj[4] or bj[5] <= bi[4]:
                continue
            c = fr.convex(parts[i].planes + parts[j].planes)
            if c is not None and c.volume > tol:
                bad.append((c.volume, parts[i].tag, parts[j].tag))
    return bad


@pytest.mark.parametrize("dp", [g.DomeParams(), g.DomeParams(radius=5500),
                                g.DomeParams(radius=3000, base_ring=4, wall_extension=0),
                                g.DomeParams(radius=2500, frequency=2, base_ring=3, wall_extension=0)])
def test_shell_parts_never_overlap(dp):
    spec = M.Spec(dome=dp)
    m = M.build(spec)
    parts = m.parts["Frame"] + m.parts["Sheathing"] + m.parts["Glazing"] + m.parts["Connectors"]
    bad = overlaps(parts)
    assert bad == [], sorted(bad, reverse=True)[:5]
