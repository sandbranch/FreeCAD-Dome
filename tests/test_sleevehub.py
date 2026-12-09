"""The sleeve hub of US4262461 (expired): channels, tongues through the
sleeve's openings, a pin through each strut's tongue loops."""
import pytest

from freecad.dome import framework as F, geodesic as g, vec as V
from freecad.dome.framing import convex
from overlap_util import overlaps

DOMES = {"3V 5/8, 8 m": g.DomeParams(radius=4000.0, frequency=3, base_ring=5, wall_extension=0.0),
         "2V, 5 m": g.DomeParams(radius=2500.0, frequency=2, base_ring=3, wall_extension=0.0)}


def _inside(a, b):
    return all(V.dot(p.n, x) <= p.d + 1e-6 for x in a.verts for p in b.planes)


@pytest.mark.parametrize("name", list(DOMES))
def test_sleeve_hub(name):
    fw = F.build(F.Spec(dome=DOMES[name], connector="sleeve hub", width=38.0, depth=184.0))
    cav = {c.tag: c for cs in fw.sockets.values() for c in cs}
    tubes = {q.tag[1]: q for q in fw.parts["Connectors"] if q.tag[0] == "tube"}
    tongues = [q for q in fw.parts["Connectors"] if q.tag[0] == "tongue"]
    pins = {q.tag[1:3]: q for q in fw.parts["Hardware"] if q.tag[0] == "pin"}
    assert len(tongues) == 4 * len(fw.dome.edges) and len(pins) == 2 * len(fw.dome.edges)
    for t in tongues:
        v, e, i = t.tag[1:]
        c = convex(t.planes + tubes[v].planes)
        assert c is not None and _inside(c, cav[("opening", v, e, i)]), t.tag   # through the wall, in its opening
        assert convex(t.planes + pins[(v, e)].planes) is not None, t.tag          # the pin passes through it
    for (v, e), p in pins.items():
        c = convex(p.planes + tubes[v].planes)
        assert c is None or _inside(c, cav[("bore", v)]), (v, e)                   # inside the sleeve
    bad = overlaps([q for k in fw.parts.values() for q in k])
    assert not bad, bad[:5]
