"""The framework (members and connectors), apart from the dome house."""
import math

import pytest

from freecad.dome import framework as F, geodesic as g, vec as V
from overlap_util import overlaps

DOMES = {
    "3V 5/8": g.DomeParams(radius=3000, wall_extension=0),
    "2V hemisphere": g.DomeParams(radius=2500, frequency=2, base_ring=3, wall_extension=0),
    "4V hemisphere": g.DomeParams(radius=5000, frequency=4, base_ring=6, wall_extension=0),
    "class II 4V": g.DomeParams(radius=4000, frequency=4, subdivision="II", base_ring=5, wall_extension=0),
    "octahedral 4V": g.DomeParams(radius=3000, frequency=4, polyhedron="octahedron", base_ring=4,
                                  wall_extension=0),
    "sphere 3V": g.DomeParams(radius=3000, base_ring=9),
}


@pytest.mark.parametrize("name", list(DOMES))
def test_strap_tube_framework_has_no_overlap(name):
    fw = F.build(F.Spec(dome=DOMES[name]))
    parts = [q for v in fw.parts.values() for q in v]
    assert len(fw.parts["Members"]) == len(fw.dome.edges)
    bad = overlaps(parts)
    assert bad == [], sorted(bad, key=lambda t: -t[0])[:5]


@pytest.mark.parametrize("name", ["3V 5/8", "class II 4V"])
def test_strap_tube_geometry(name):
    """Each strut lies in its edge's radial plane, between its two straps,
    its end clear of the tube; straps touch the tube; both bolts pass
    through the straps."""
    fw = F.build(F.Spec(dome=DOMES[name]))
    d, sp = fw.dome, fw.spec
    hub = F.StrapTube(d, sp)
    struts = {q.tag[1]: q for q in fw.parts["Members"]}
    straps = {q.tag[1:]: q for q in fw.parts["Connectors"] if q.tag[0] == "strap"}
    for e, q in struts.items():
        _, _, _, k1, _ = F.strut_frame(d, e)
        for x in q.verts:
            assert abs(V.dot(k1, x)) <= sp.width / 2 + 1e-6          # radial plane through the origin
        for v in e:
            a = F.hub_axis(d, v)
            p = d.verts[v]
            r_tube = hub.tube_radius(v)
            for x in q.verts:
                r = V.sub(x, p)
                assert V.length(V.sub(r, V.mul(a, V.dot(r, a)))) >= r_tube + sp.strap.gap - 1e-6
            for side, sg in (("+", 1), ("-", -1)):
                st = straps[(v, e, side)]
                ys = [sg * V.dot(k1, x) for x in st.verts]
                assert min(ys) == pytest.approx(sp.width / 2, abs=1e-6)
                assert max(ys) == pytest.approx(sp.width / 2 + sp.strap.strap_thickness, abs=1e-6)
                # The strap's inner end reaches the tube's circumradius (welded there).
                rr = F.radial_out(d, v, e)
                assert min(V.dot(rr, V.sub(x, p)) for x in st.verts) == pytest.approx(r_tube, abs=1e-6)


def test_crowded_hubs_get_a_larger_tube():
    fw = F.build(F.Spec(dome=DOMES["class II 4V"]))
    rows = F.hub_rows(fw)
    assert max(r["tube_mm"] for r in rows) > fw.spec.strap.tube_diameter + 50
    assert any("tubes are made larger" in w for w in fw.warnings)
    fw = F.build(F.Spec(dome=DOMES["3V 5/8"]))
    assert all(r["tube_mm"] == pytest.approx(114.3, abs=0.05) for r in F.hub_rows(fw))
    assert fw.warnings == []


def test_schedules_count_every_strut_and_hub():
    fw = F.build(F.Spec(dome=DOMES["3V 5/8"]))
    assert sum(r["count"] for r in F.member_rows(fw)) == 165
    hubs = F.hub_rows(fw)
    assert sum(r["count"] for r in hubs) == 61
    # Cut length = chord less both setbacks.
    for e in fw.dome.edges:
        L = V.length(V.sub(fw.dome.verts[e[1]], fw.dome.verts[e[0]]))
        s = fw.setbacks[(e[0], e)] + fw.setbacks[(e[1], e)]
        assert 0 < L - s < L
    txt = F.report(fw)
    assert "Struts (cut lengths" in txt and "Hubs (" in txt


def test_printed_and_panel_frameworks_build_without_overlap():
    for spec in (F.Spec(dome=DOMES["2V hemisphere"], connector="printed", width=45, depth=45),
                 F.Spec(dome=g.DomeParams(radius=3000, frequency=2, base_ring=3, wall_extension=0),
                        system="panels", connector="tube hubs", depth=89)):
        fw = F.build(spec)
        parts = [q for v in fw.parts.values() for q in v]
        assert fw.parts["Members"] and fw.parts["Connectors"]
        assert overlaps(parts) == []


def test_wrong_connector_for_the_system_is_refused():
    with pytest.raises(ValueError):
        F.build(F.Spec(system="struts", connector="tube hubs"))
    with pytest.raises(ValueError):
        F.build(F.Spec(system="panels", connector="strap tube"))
