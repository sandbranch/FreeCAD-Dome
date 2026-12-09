"""Joined domes: overlapping dome houses opening straight into each other."""

import math

import pytest

from freecad.dome import geodesic as g, join as J, model as M, vec as V
from overlap_util import overlaps

BIG = g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650)      # 8.2 m plan
SMALL = g.DomeParams(radius=3300, wall_mode="cylinder", wall_height=2400)    # about 6.5 m plan
PA = (0.0, 0.0, 0.0, 0.0)


def at(dist, az, rot=0.0):
    return (dist * math.cos(math.radians(az)), dist * math.sin(math.radians(az)), 0.0, rot)


def joined(pairs, t=140.0):
    """pairs: [(dome, place)], the first joined to each of the others. Returns
    (models, planes)."""
    (d0, p0), rest = pairs[0], pairs[1:]
    b0 = g.build_dome(d0)
    seams = {0: []}
    planes = []
    for i, (d, p) in enumerate(rest, 1):
        pl, _, warn = J.seam_plane(b0, p0, g.build_dome(d), p)
        assert warn == []
        planes.append(pl)
        m0 = J.plane_from_world(pl, p0, b0.z_floor)
        seams[0].append((m0.n[0], m0.n[1], m0.d, t / 2))
        mi = J.plane_from_world(pl.flipped(), p, g.build_dome(d).z_floor)
        seams[i] = [(mi.n[0], mi.n[1], mi.d, t / 2)]
    models = []
    for i, (d, p) in enumerate(pairs):
        s = M.Spec(dome=d, seams=tuple(seams[i]))
        s.wings.positions = []
        models.append(M.build(s))
    return models, planes


@pytest.fixture(scope="module")
def two():
    pb = at(6000, 30, 20)
    (ma, mb), (pl,) = joined([(BIG, PA), (SMALL, pb)])
    return ma, mb, pb, pl


def test_seam_runs_through_the_outline_crossings():
    pb = at(6000, 30, 20)
    pl, (c1, c2), warn = J.seam_plane(g.build_dome(BIG), PA, g.build_dome(SMALL), pb)
    assert warn == [] and abs(pl.n[2]) < 1e-12
    for c in (c1, c2):
        assert abs(V.dot(pl.n, (c[0], c[1], 0.0)) - pl.d) < 1e-6
    # A's axis inside, B's outside.
    assert V.dot(pl.n, (0.0, 0.0, 0.0)) < pl.d < V.dot(pl.n, (pb[0], pb[1], 0.0))
    # Each outline crosses there: the points lie on both.
    assert 3000 < math.dist(c1, c2) < 5000


def test_apart_or_on_one_axis_is_refused():
    with pytest.raises(ValueError):
        J.seam_plane(g.build_dome(BIG), PA, g.build_dome(SMALL), at(9000, 0))


def test_hulls_are_convex():
    for dp in (BIG, SMALL):
        d = g.build_dome(dp)
        for t in d.faces:
            a, b, c = (d.verts[i] for i in t)
            n = V.unit(V.cross(V.sub(b, a), V.sub(c, a)))
            if V.dot(n, a) < 0:
                n = V.mul(n, -1)
            assert all(V.dot(n, V.sub(p, a)) <= 1e-6 for p in d.verts)


def test_each_dome_stays_on_its_side(two):
    ma, mb, pb, pl = two
    for m, place, sgn in ((ma, PA, 1), (mb, pb, -1)):
        for kind, qs in m.parts.items():
            lim = 0.0 if kind == "Foundation" else -70.0
            for q in qs:
                for x in q.verts:
                    s = sgn * (V.dot(pl.n, J.to_world(x, place, m.dome.z_floor)) - pl.d)
                    assert s <= lim + 1e-6, (kind, q.tag, s)


def test_glass_at_the_seam_is_clad_not_left_open(two):
    ma, mb, _, _ = two
    for m in (ma, mb):
        assert not any("left out: glaze" in w for w in m.warnings)
        assert any("glazed triangles at the seam are clad" in w for w in m.warnings)
        # No hole: every triangle that keeps frame boards keeps sheathing or glass.
        framed = {q.tag[1] for q in m.parts["Frame"] if q.tag[0] == "board"}
        skinned = {q.tag[1] for q in m.parts["Sheathing"] + m.parts["Glazing"]
                   if q.tag[0] in ("sheathing", "glass")}
        assert framed - skinned == set(), sorted(framed - skinned)


def test_hubs_and_bolts_are_whole(two):
    ma, mb, _, _ = two
    for m in (ma, mb):
        assert any("hubs at the seam are left out" in w for w in m.warnings)
        full = M.build(M.Spec(dome=m.spec.dome))
        count = {}
        for q in full.parts["Connectors"]:
            count[M._seam_group(q)[:2]] = count.get(M._seam_group(q)[:2], 0) + 1
        have = {}
        for q in m.parts["Connectors"]:
            have[M._seam_group(q)[:2]] = have.get(M._seam_group(q)[:2], 0) + 1
        for k, n in have.items():
            if k[0] == "hub":
                assert n == count[k], k


def test_each_cut_dome_has_no_overlap(two):
    ma, mb, _, _ = two
    for m in (ma, mb):
        assert overlaps([q for v in m.parts.values() for q in v]) == []


def test_seam_closes_and_opens(two):
    ma, mb, pb, pl = two
    casing, wall, sm = J.seam_parts(ma, PA, mb, pb, pl, 140.0)
    assert casing and wall and sm.warnings == []
    assert len(casing) == sm.segments + 2           # two posts and the arch segments
    assert overlaps(casing + wall) == []
    for q in casing + wall:
        for x in q.verts:
            assert abs(V.dot(pl.n, x) - pl.d) <= 70.0 + 1e-6
            assert x[2] >= -1e-6
    assert sm.width >= 2000 and sm.clear_height >= 2300, (sm.width, sm.clear_height)
    # The casing stands inside both domes' frames.
    for q in casing:
        for x in q.verts:
            assert all(V.dot(h.n, x) <= h.d + 1e-6 for h in sm.k_in)
    # The doorway is clear: points on its centre line are in no piece.
    for z in (100.0, 1000.0, sm.clear_height - 50):
        p = sm.point(0.0, z)
        assert not any(all(V.dot(h.n, p) <= h.d + 1e-6 for h in q.planes) for q in casing + wall)


def test_sketch_big_dome_with_two_small_ones():
    """David's sketch: a big dome, a smaller one each side, each opening
    into the big one; the small ones apart."""
    pl_, pr_ = at(6000, 200), at(6000, 320)
    models, planes = joined([(BIG, PA), (SMALL, pl_), (SMALL, pr_)])
    big, left, right = models
    assert overlaps([q for v in big.parts.values() for q in v]) == []
    seams = []
    for m, place, pl in ((left, pl_, planes[0]), (right, pr_, planes[1])):
        casing, wall, sm = J.seam_parts(big, PA, m, place, pl, 140.0)
        assert sm.width >= 1500 and sm.clear_height >= 2300, (sm.width, sm.clear_height)
        seams.append(casing + wall)
    assert overlaps(seams[0] + seams[1]) == []
    # The small domes do not reach each other: their plans are apart.
    r = max(math.hypot(x, y) for x, y in left.dome.floor_polygon) + 100
    assert math.dist(pl_[:2], pr_[:2]) > 2 * r


def test_no_seam_no_change():
    s = M.Spec(dome=SMALL)
    assert s.key() != M.Spec(dome=SMALL, seams=((1.0, 0.0, 0.0, 70.0),)).key()


def test_fit_puts_both_seam_ends_on_hubs():
    import dataclasses
    db = g.build_dome(SMALL)
    sc, place, info = J.fit(g.build_dome(BIG), PA, db, at(6200, 200))
    small = dataclasses.replace(SMALL, radius=SMALL.radius * sc)
    ds = g.build_dome(small)
    pl, (c1, c2), warn = J.seam_plane(g.build_dome(BIG), PA, ds, place)
    hubs_a = J.plan_outline(g.build_dome(BIG), PA)
    hubs_b = J.plan_outline(ds, place)
    for c in (c1, c2):
        assert min(math.dist(c, h) for h in hubs_a) < 1.0
        assert min(math.dist(c, h) for h in hubs_b) < 1.0
    assert 0.8 < sc < 1.25 and info["span_a"] >= 1


def test_windows_pair_up():
    """The default glazing: each triangle on the floor ring has the triangle
    pointing down onto its apex above it (David, 2026-12-09)."""
    m = M.build(M.Spec(dome=BIG))
    d, base = m.dome, BIG.base_ring
    low = [f for f in m.glazed if max(d.ring[i] for i in d.faces[f]) == base]
    high = [f for f in m.glazed if f not in low]
    assert len(low) == len(high) == 5
    for f in low:
        apex = [i for i in d.faces[f] if d.ring[i] == base - 1][0]
        assert any(apex in d.faces[h] and sum(1 for i in d.faces[h] if d.ring[i] == base - 2) == 2
                   for h in high)
