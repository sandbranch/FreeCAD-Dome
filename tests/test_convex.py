"""The clipping ``convex`` against the plane-triple reference."""
import random

from freecad.dome import framing as fr, geodesic as g, model as M


def test_clipping_matches_the_reference():
    m = M.build(M.Spec(dome=g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650)))
    parts = [q for v in m.parts.values() for q in v if len(q.planes) < 28]
    random.seed(3)
    for q in random.sample(parts, 200):
        a, b = fr.convex(q.planes), fr.convex_slow(q.planes)
        assert (a is None) == (b is None)
        if a is not None:
            assert abs(a.volume - b.volume) < 1e-6 * b.volume
            assert len(a.faces) == len(b.faces)


def test_repeated_planes_do_not_matter():
    box = [fr.Plane((1.0, 0, 0), 1), fr.Plane((-1.0, 0, 0), 1), fr.Plane((0, 1.0, 0), 1),
           fr.Plane((0, -1.0, 0), 1), fr.Plane((0, 0, 1.0), 1), fr.Plane((0, 0, -1.0), 1)]
    p = fr.convex(box + box[:3])
    assert abs(p.volume - 8) < 1e-9 and len(p.faces) == 6


def test_unbounded_is_none():
    assert fr.convex([fr.Plane((1.0, 0, 0), 1), fr.Plane((-1.0, 0, 0), 1)]) is None
