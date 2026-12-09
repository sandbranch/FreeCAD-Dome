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
                # The strap's whole inner end lies inside the tube (welded
                # there): every end corner is closer to the axis than the
                # tube's flat faces.
                rr = F.radial_out(d, v, e)
                r_in = r_tube * math.cos(math.pi / 24)
                ends = [x for x in st.verts if V.dot(rr, V.sub(x, p)) < hub.strap_root(v) + 1e-6]
                assert len(ends) == 4
                for x in ends:
                    r = V.sub(x, p)
                    assert V.length(V.sub(r, V.mul(a, V.dot(r, a)))) < r_in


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


def test_printed_hubs_for_sticks_have_a_screw_hole_per_socket():
    dp = g.DomeParams(radius=2000, wall_extension=0)
    fw = F.build(F.Spec(dome=dp, connector="printed", section="round", width=25, depth=25))
    d = fw.dome
    for v in range(len(d.verts)):
        holes = [c for c in fw.sockets[v] if c.tag[0] == "screw hole"]
        assert len(holes) == d.valence(v)
    fw = F.build(F.Spec(dome=dp, connector="printed", width=25, depth=25,
                        printed=F.PrintedParams(screw=0)))
    assert not any(c.tag[0] == "screw hole" for cs in fw.sockets.values() for c in cs)
    rows = F.hub_rows(fw)
    assert sum(r["count"] for r in rows) == len(d.verts)
    assert all(r["print"].endswith(".stl") for r in rows)


def test_extended_dome_frame_wall_row_on_a_cylinder_without_overlap():
    from overlap_util import overlaps
    dp = g.DomeParams(radius=4166, wall_extension=0, wall_mode="cylinder", wall_height=2650)
    fw = F.build(F.Spec(dome=dp, system="panels", connector="tube hubs"))
    d = fw.dome
    assert len(d.faces) == 105 and len(d.floor_polygon) == 15
    assert 2 * max(math.hypot(x, y) for x, y in d.floor_polygon) == pytest.approx(8200, abs=5)
    assert not fw.warnings
    assert overlaps([q for v in fw.parts.values() for q in v]) == []


def test_hexagon_cuts_leave_no_slivers_and_stay_flat():
    import math
    from freecad.dome import vec as V
    for f, sub, R in ((4, "II", 4000), (6, "I", 5000)):
        for br in range(2, g.dual_ring_count(f, "icosahedron", sub)):
            d = g.build_dome(g.DomeParams(radius=R, frequency=f, subdivision=sub, pattern="hexagons",
                                          base_ring=br))
            assert max(v[2] for v in d.verts) - d.z_floor > 0
            for fc in d.faces:
                P = [d.verts[i] for i in fc]
                n = V.unit(V.cross(V.sub(P[1], P[0]), V.sub(P[2], P[0])))
                assert max(abs(V.dot(V.sub(q, P[0]), n)) for q in P) < 1e-6
            # every panel at the sill keeps real height (no sliver), on cuts up
            # to 0.9 of the sphere's height (above that the dome is nearly closed)
            if max(v[2] for v in d.verts) - d.z_floor > 1.8 * R:
                continue
            tall = max(max(d.verts[i][2] for i in fc) - min(d.verts[i][2] for i in fc) for fc in d.faces)
            for fc in d.faces:
                zs = [d.verts[i][2] - d.z_floor for i in fc]
                if min(zs) < 1e-6:
                    assert max(zs) > 0.08 * tall


def test_taller_hexagon_domes_frame_without_overlap():
    for f, sub, R, br in ((4, "II", 4000, 6), (4, "II", 4000, 7), (6, "I", 5000, 9)):
        dome = g.DomeParams(radius=R, frequency=f, subdivision=sub, pattern="hexagons", base_ring=br)
        for con, system, w, dp in (("hub plates", "panels", 38, 140), ("star plates", "struts", 70, 70)):
            fw = F.build(F.Spec(dome=dome, system=system, connector=con, width=w, depth=dp))
            assert overlaps([q for v in fw.parts.values() for q in v]) == []


def test_tube_hubs_warn_on_edges_too_short_for_them():
    dome = g.DomeParams(radius=5000, frequency=6, subdivision="I", pattern="hexagons", base_ring=12)
    fw = F.build(F.Spec(dome=dome, system="panels", connector="tube hubs"))
    assert any("too short for a tube hub" in w for w in fw.warnings)
