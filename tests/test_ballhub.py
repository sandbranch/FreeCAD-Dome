"""Ball and socket hubs (the Hubs product's published dimensions): the
maker's own figures for a 2V dome, and an exact overlap check."""
import pytest

from freecad.dome import framework as F, geodesic as g, vec as V
from freecad.dome.framing import convex
from overlap_util import overlaps


def build(dp, w=32.0):
    return F.build(F.Spec(dome=dp, connector="ball hubs", width=w, depth=w))


TWO_V = g.DomeParams(radius=2000.0, frequency=2, base_ring=3, wall_extension=0.0)


def test_2v_kit_matches_the_makers_count():
    """The maker's 2V kit: 6 five-way and 20 six-way hubs, 130 ball connectors."""
    sm = build(TWO_V).hub.summary()
    assert (sm["five_way"], sm["six_way"], sm["balls"]) == (6, 20, 130)


def test_tilt_is_the_makers_17_degrees_on_2v():
    lo, hi = build(TWO_V).hub.summary()["tilt_deg"]
    assert 15 < lo and hi < 19


def test_stick_lengths_match_the_makers_calculator():
    """Calculator: short 0.54653 R - 88, long 0.61803 R - 88 (it rounds the
    hubs' share to 88 mm; the exact share here differs by a few mm)."""
    fw = build(TWO_V)
    R = 2000.0
    for e, L in fw.lengths.items():
        chord = V.dist(fw.dome.verts[e[0]], fw.dome.verts[e[1]])
        maker = min((0.54653 * R - 88, 0.61803 * R - 88), key=lambda m: abs(m + 88 - chord))
        assert abs(L - maker) < 8, (e, L, maker)


def _inside(a, b):
    """Convex a lies inside convex b (every vertex of a on b's inner side)."""
    return all(V.dot(p.n, x) <= p.d + 1e-6 for x in a.verts for p in b.planes)


@pytest.mark.parametrize("dp", [TWO_V, g.DomeParams(radius=2500.0, frequency=3, base_ring=5, wall_extension=0.0)],
                         ids=["2V", "3V 5/8"])
def test_balls_in_sockets_and_no_other_overlap(dp):
    fw = build(dp)
    hub = fw.hub
    cav = {}
    for v, cs in fw.sockets.items():
        for c in cs:
            cav[c.tag] = c
    for q in fw.parts["Connectors"]:
        t = q.tag
        if t[0] == "ball" and t[3] == "ball":
            k = hub.layout[t[1]][2][t[2]]
            assert _inside(q, cav[("socket", t[1], k)]), t
        if t[0] == "ball" and t[3] == "neck":
            assert _inside(q, cav[("mouth", t[1], t[2])]), t
    for q in fw.parts["Hardware"]:
        if q.tag[0] == "wood screw":
            mouth = cav[("mouth", q.tag[1], q.tag[2])]
            for b in (x for x in fw.parts["Connectors"] if x.tag[:2] == ("hub", q.tag[1])):
                c = convex(q.planes + b.planes)
                assert c is None or _inside(c, mouth), q.tag
        if q.tag[0] == "hub screw":
            hole = cav[("centre hole", q.tag[1])]
            body = [x for x in fw.parts["Connectors"] if x.tag[:2] == ("hub", q.tag[1])]
            for b in body:
                c = convex(q.planes + b.planes)
                assert c is None or _inside(c, hole)
    bad = overlaps([q for v in fw.parts.values() for q in v])
    assert not bad, bad[:5]
