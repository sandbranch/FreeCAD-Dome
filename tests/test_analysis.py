import math

import pytest

from freecad.dome import analysis as A, geodesic as g, vec as V


def test_tripod_matches_hand_calculation():
    # Three legs from the ground at 120 degrees to an apex 2 m up, 1 m out:
    # a vertical load P gives each leg P / (3 sin(theta)) compression.
    r, h, P = 1000.0, 2000.0, 30000.0
    feet = [(r * math.cos(a), r * math.sin(a), 0.0) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
    t = A.Truss(feet + [(0.0, 0.0, h)], [(0, 3), (1, 3), (2, 3)], [1e8] * 3, {0, 1, 2})
    res = A.solve(t, {3: (0.0, 0.0, -P)})
    sin_t = h / math.hypot(r, h)
    for f in res.force:
        assert f == pytest.approx(-P / (3 * sin_t), rel=1e-9)
    assert res.rank_ok
    assert sum(R[2] for R in res.reaction.values()) == pytest.approx(P)


def test_dome_equilibrium_and_symmetry():
    d = g.build_dome(g.DomeParams(radius=3000, wall_extension=0))
    t = A.dome_truss(d, 38 * 140 * 11000.0)
    assert t.supports == set(d.base)
    loads = {i: (0.0, 0.0, -1000.0) for i in range(len(d.verts)) if i not in t.supports}
    res = A.solve(t, loads)
    assert res.rank_ok
    total = sum(f[2] for f in loads.values())
    assert sum(R[2] for R in res.reaction.values()) == pytest.approx(-total, rel=1e-9)
    assert sum(R[0] for R in res.reaction.values()) == pytest.approx(0, abs=1e-6)
    # Five-fold symmetry: struts of one class at one ring carry one force.
    by = {}
    for (i, j), f in zip(t.bars, res.force):
        key = (d.edge_class[(i, j)], min(d.ring[i], d.ring[j]), max(d.ring[i], d.ring[j]))
        by.setdefault(key, []).append(f)
    for fs in by.values():
        assert max(fs) - min(fs) < 1e-6 * max(1.0, max(abs(x) for x in fs)) * 1e3


def test_face_areas_add_up_to_the_sphere():
    d = g.build_dome(g.DomeParams(radius=1000, frequency=4, base_ring=12, wall_extension=0))
    area = sum(A.face_area(d, f) for f in range(len(d.faces)))
    assert area == pytest.approx(4 * math.pi * 1000 ** 2, rel=0.02)
    assert area < 4 * math.pi * 1000 ** 2       # chords are inside the sphere


def test_balanced_snow_is_0_8_s_on_the_plan_where_the_slope_allows():
    from freecad.dome import structure as S
    d = g.build_dome(g.DomeParams(radius=3000, wall_extension=0))
    sn = dict(guards=False, width=S._snow_width(d), s=2.0)
    loads = S.snow_faces(d, sn, "balanced")
    plan = sum(A.projected_area(d, f) for f in range(len(d.faces)) if A.face_slope(d, f) <= 60)
    assert sum(loads.values()) == pytest.approx(0.8 * 2.0 * plan * 1e-3)
    assert all(A.face_slope(d, f) <= 60 for f in loads)
    half = S.snow_faces(d, sn, "half")
    assert 0.3 < sum(half.values()) / sum(loads.values()) < 0.7


def test_drift_is_heavier_to_leeward_and_capped():
    from freecad.dome import structure as S
    d = g.build_dome(g.DomeParams(radius=3000, wall_extension=0))
    sn = dict(guards=False, width=S._snow_width(d), s=1.0)
    dr = S.snow_faces(d, sn, "drift", 0.0)
    lee = sum(q for f, q in dr.items() if d.face_centroid(f)[0] > 0)
    wind = sum(q for f, q in dr.items() if d.face_centroid(f)[0] < 0)
    assert lee > 1.5 * wind
    for f, q in dr.items():          # mu never above the Swedish cap of 1.6
        assert q <= 1.6 * A.projected_area(d, f) * 1e-3 + 1e-9


def test_member_check_reports_and_scales_with_snow():
    from freecad.dome import framework as F, structure as S
    fw = F.build(F.Spec(dome=g.DomeParams(radius=3000, wall_extension=0)))
    lo = S.check(fw, S.LoadSpec(s0=1.0)).governing["utilisation"]
    hi = S.check(fw, S.LoadSpec(s0=4.0)).governing["utilisation"]
    assert 0 < lo < hi < 1
    with pytest.raises(ValueError):
        S.LoadSpec(ce=0.8)


def test_hexagon_dome_is_stable_with_panel_diagonals_only():
    d = g.build_dome(g.DomeParams(radius=4000, frequency=4, subdivision="II", pattern="hexagons", base_ring=4))
    loads = {i: (0.0, 0.0, -1000.0) for i in range(len(d.verts)) if i not in d.base}
    assert not A.solve(A.dome_truss(d, 1e8), loads).rank_ok
    assert A.solve(A.dome_truss(d, 1e8, panel_ea=1e8), loads).rank_ok


def test_material_database_values_and_factors():
    from freecad.dome import materials as M
    c24 = M.get("C24")
    assert (c24["fm"], c24["ft0"], c24["fc0"], c24["E0mean"], c24["E005"], c24["rhok"]) == \
        (24, 14.5, 21, 11000, 7400, 350)
    gl = M.get("GL30c")
    assert (gl["fm"], gl["ft0"], gl["fc0"], gl["E0mean"], gl["rhok"]) == (30, 19.5, 24.5, 13000, 390)
    assert M.get("GL28h")["ft0"] == 22.4
    assert M.GAMMA_M["glulam"] == M.GAMMA_M["clt"] == 1.25 and M.GAMMA_M["solid"] == 1.3
    assert M.design("C24", "fc0", 2, "M") == pytest.approx(0.8 * 21 / 1.3)
    assert M.kmod("OSB/3 10-18", 2, "M") == 0.55
    with pytest.raises(ValueError):
        M.kmod("KLH (ETA-06/0138)", 3, "M")
    card = M.fcmat("C24")
    assert 'YoungsModulusX: "11000 MPa"' in card and 'YoungsModulusY: "370 MPa"' in card
    assert "PoissonRatio" not in card
    assert sum(M.CLT_LAYUPS["5s 140"]) == 140


def test_glulam_struts_check_lower_than_c24():
    from freecad.dome import framework as F, structure as S
    fw = F.build(F.Spec(dome=g.DomeParams(radius=3000, wall_extension=0)))
    c24 = S.check(fw, S.LoadSpec(s0=3.0, grade="C24")).governing["utilisation"]
    gl = S.check(fw, S.LoadSpec(s0=3.0, grade="GL30c")).governing["utilisation"]
    assert gl < c24
