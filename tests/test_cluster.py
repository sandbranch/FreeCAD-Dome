"""A passage between two dome houses of different sizes."""

import math

from freecad.dome import cluster as C, geodesic as g, model as M
from overlap_util import overlaps

BIG = g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650)      # 8.2 m plan
SMALL = g.DomeParams(radius=3300, wall_mode="cylinder", wall_height=2400)    # about 6.5 m plan
PA = (0.0, 0.0, 0.0, 0.0)
PB = (11000 * math.cos(math.radians(30)), 11000 * math.sin(math.radians(30)), 0.0, 20.0)


def test_halves_meet_on_one_plane():
    (aa, ra), (ab, rb), gap, warn = C.link(BIG, PA, SMALL, PB)
    assert warn == [] and gap > 1000
    assert abs(ra + rb - 11000) < 1e-6
    # The two ends, in the site frame, are the same point.
    ea = (PA[0] + ra * math.cos(math.radians(aa + PA[3])), PA[1] + ra * math.sin(math.radians(aa + PA[3])))
    eb = (PB[0] + rb * math.cos(math.radians(ab + PB[3])), PB[1] + rb * math.sin(math.radians(ab + PB[3])))
    assert math.dist(ea, eb) < 1e-6
    # Halfway across the gap between the outlines.
    from freecad.dome.interior import floor_edge
    assert abs((ra - floor_edge(g.build_dome(BIG), math.radians(aa)))
               - (rb - floor_edge(g.build_dome(SMALL), math.radians(ab)))) < 1e-6


def test_each_dome_frames_its_passage_without_overlap():
    (aa, ra), (ab, rb), _, _ = C.link(BIG, PA, SMALL, PB)
    for dome, half in ((BIG, (aa, ra)), (SMALL, (ab, rb))):
        s = M.Spec(dome=dome)
        s.wings.positions = []
        s.wings.passages = [half]
        m = M.build(s)
        assert [w for w in m.warnings if "passage" in w] == []
        assert any(fr[3] == "p0" for fr in m.wings)
        assert any(q.tag[0] in ("header", "trimmer") and q.tag[2] == "p0" for q in m.parts["Frame"])
        assert overlaps([q for v in m.parts.values() for q in v]) == []


def test_domes_too_close_warn_and_leave_the_passage_out():
    near = (7400.0, 0.0, 0.0, 0.0)
    (aa, ra), (ab, rb), gap, warn = C.link(BIG, PA, SMALL, near)
    assert gap < 280 and any("too close" in w for w in warn)
    s = M.Spec(dome=BIG)
    s.wings.passages = [(aa, ra - 300)]
    m = M.build(s)
    assert any("ends inside" in w for w in m.warnings)
    assert all(fr[3] != "p0" for fr in m.wings)


def test_floors_on_different_levels_warn():
    _, _, _, warn = C.link(BIG, PA, SMALL, (12000.0, 0.0, 300.0, 0.0))
    assert any("floors differ" in w for w in warn)


def test_a_passage_into_a_wing_is_left_out():
    s = M.Spec(dome=BIG)
    s.wings.positions, s.wings.azimuth = [0], 0.0
    s.wings.passages = [(10.0, 6000.0), (200.0, 6000.0)]
    m = M.build(s)
    assert any("runs into a wing" in w for w in m.warnings)
    assert [fr[3] for fr in m.wings] == [0, "p1"]
