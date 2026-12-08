import math
import pytest

from freecad.dome import framing as fr, geodesic as g, interior as it, model as M
from freecad.dome import vec as V


def house():
    return g.build_dome(g.DomeParams())


def cylinder_house():
    return g.build_dome(g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650))


RADIAL = fr.FrameParams(connection="hub plates")


def test_every_board_stays_in_its_panel_cone():
    """Neighbouring panels can only touch: each board lies inside its own panel's
    cone from the sphere centre, on the inner side of the panel plane, within
    the board depth. Sole plates leave the cone only across their own floor
    edge's radial plane, into the strip along the floor kept for them."""
    d = house()
    p = fr.Panels(d, RADIAL)
    n = 0
    for f in range(len(d.faces)):
        out = p.outer[f]
        for e in p.face_edges(f):
            b = p.board(f, e)
            assert b is not None and b.volume > 0
            cone = [p.radial(f, x) for x in p.face_edges(f)
                    if not (x == e and p.is_floor_edge(e))] + [p.floor]
            for q in b.verts:
                assert all(pl.inside(q, 1e-6) for pl in cone)
                assert out.d - p.fp.depth - 1e-6 <= V.dot(out.n, q) <= out.d + 1e-6
            n += 1
    inner = sum(1 for e in d.edges if len(d.edge_faces[e]) == 2)
    assert n == 2 * inner + len(d.boundary_edges()) == 315


def test_dome_house_cut_list_has_fourteen_board_types():
    """Radial planes from the sphere centre keep the boards few and the rip
    bevels gentle: 14 board types, all rips under 13 degrees, on the tangent
    wall dome house with mitred corners (a partition from the floor centre
    gave 36 types and rips up to 33)."""
    from freecad.dome import cutlist
    rows = cutlist.board_rows(M.build(M.Spec(frame=RADIAL)))
    assert len(rows) == 14
    assert max(r["rip_bevel_deg"] for r in rows) < 13


def test_tube_hub_boards_rip_at_half_the_dihedral():
    """With tube hubs, the two boards of an inner edge meet on the bisector:
    both get half the panels' dihedral as their bevel."""
    d = cylinder_house()
    p = fr.Panels(d)
    for e in d.edges:
        fs = d.edge_faces[e]
        if len(fs) != 2:
            continue
        half = (180 - fr.dihedral(p, e)) / 2
        for f in fs:
            m = p.mating(f, e)
            b = math.degrees(math.asin(abs(V.dot(m.n, p.outer[f].n))))
            assert abs(b - half) < 1e-6


def test_boards_never_need_wider_stock():
    """A board is ripped from stock of the frame thickness: never wider than
    that anywhere, and its thin edge is reported."""
    for dp in (g.DomeParams(), g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650)):
        d = g.build_dome(dp)
        for fp in (fr.FrameParams(), RADIAL, fr.FrameParams(rip="square"), fr.FrameParams(rip="bevel"),
                   fr.FrameParams(rip="auto", depth=235)):
            p = fr.Panels(d, fp)
            for f in range(len(d.faces)):
                for e in p.face_edges(f):
                    b = p.board(f, e)
                    sv = p.inward(f, e)
                    ys = [V.dot(sv, q) for q in b.verts]
                    assert max(ys) - min(ys) <= fp.thickness + 1e-6
                    assert p.thin_edge(f, e) <= fp.thickness + 1e-9


def test_boards_of_one_panel_do_not_overlap():
    """Inside a panel, each board is on its own side of both mitre planes."""
    d = house()
    p = fr.Panels(d, RADIAL)
    for f in range(len(d.faces)):
        boards = {e: p.board(f, e) for e in p.face_edges(f)}
        for e, b in boards.items():
            m = p.mating(f, e)
            for e2 in boards:
                if e2 == e:
                    continue
                m2 = p.mating(f, e2)
                # depth into the panel from e is never more than from e2 (+ tolerance)
                for q in b.verts:
                    assert (m.d - V.dot(m.n, q)) <= (m2.d - V.dot(m2.n, q)) + 1e-6


def test_sole_plates_sit_on_the_floor():
    d = house()
    p = fr.Panels(d)
    for e in d.boundary_edges():
        f = d.edge_faces[e][0]
        b = p.board(f, e)
        zs = [q[2] for q in b.verts]
        assert abs(min(zs) - d.z_floor) < 1e-6


def test_glass_and_sheathing_inside_cone():
    d = house()
    p = fr.Panels(d, RADIAL)
    for f in range(len(d.faces)):
        for part in (p.glass(f), p.sheathing(f)):
            for q in part.verts:
                assert all(pl.inside(q, 1e-6) for pl in p.cone(f))


def test_connector_plates_clear_the_boards():
    d = house()
    p = fr.Panels(d, RADIAL)
    for v in range(len(d.verts)):
        h = p.hub(v)
        if h is None:
            continue
        for f in d.faces_at(v):
            inner = fr.Plane(p.outer[f].n, p.outer[f].d - p.fp.depth)
            assert all(inner.inside(q, 1e-6) for q in h.verts)


def test_loft_stays_inside_the_frame():
    d = cylinder_house()
    p = fr.Panels(d)
    inner = p.inner_planes()
    lp = it.LoftParams()
    parts = it.loft_parts(d, inner, lp)
    kinds = [x.tag[0] for x in parts]
    assert kinds.count("column") == 1 and kinds.count("beam") == 4 and kinds.count("deck") == 3
    assert kinds.count("joist") > 10
    for part in parts:
        for q in part.verts:
            assert all(pl.inside(q, 1e-6) for pl in inner)


def test_loft_beams_follow_the_patent():
    """Up to five beams 72 degrees apart: 3, 4 or 5 beams leave 216, 144 or
    72 degrees open (R.C.CORE, JP2014066113A)."""
    for n, void in ((3, 216), (4, 144), (5, 72)):
        assert it.LoftParams(beams=n).void_angle == void


def test_stair_stays_in_the_open_sector_and_under_the_deck():
    d = cylinder_house()
    p = fr.Panels(d)
    lp, sp = it.LoftParams(), it.StairParams()
    parts, why = it.stair_parts(d, lp, sp)
    assert why is None
    treads = [x for x in parts if x.tag[0] == "tread"]
    assert len(treads) == 13
    inner = p.inner_planes()
    half = math.radians(lp.void_angle) / 2
    va = math.radians(lp.void_azimuth)
    for t in treads:
        for q in t.verts:
            assert all(pl.inside(q, 1e-6) for pl in inner)
            assert q[2] <= d.z_floor + lp.height - lp.board + 1e-6
            off = (math.atan2(q[1], q[0]) - va + math.pi) % (2 * math.pi) - math.pi
            assert abs(off) < half


def test_cupola_walls_stand_under_the_lifted_cap():
    d = cylinder_house()
    p = fr.Panels(d)
    cp = it.CupolaParams()
    walls = it.cupola_walls(d, p, cp)
    assert len(walls) == 5
    for w in walls:
        f = w.tag[1]
        out = p.outer[f]
        for q in w.verts:
            assert V.dot(out.n, q) >= out.d - 1e-6
            assert V.dot(out.n, q) <= out.d + cp.height * out.n[2] - p.fp.depth + 1e-6


def test_model_counts_and_default_windows():
    m = M.build(M.Spec(dome=g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650)))
    boards = [q for q in m.parts["Frame"] if q.tag[0] == "board"]
    assert len(boards) == 315
    assert len(m.glazed) == 10
    assert len(m.parts["Glazing"]) == 10
    assert len(m.parts["Sheathing"]) == len(m.parts["Insulation"]) == len(m.parts["Roofing"]) == 95
    assert len(m.parts["Cupola"]) == 5
    assert m.warnings == []


def test_spec_key_changes_with_values():
    a, b = M.Spec(), M.Spec()
    assert a.key() == b.key()
    b.wings.positions = [0, 2]
    assert a.key() != b.key()


@pytest.mark.parametrize("dp, depth, n_square", [
    (g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650), 140, 0),
    (g.DomeParams(radius=5584, wall_mode="cylinder", wall_height=2650), 235, 280),
    (g.DomeParams(radius=3000, base_ring=4, wall_extension=0), 89, 10),
], ids=["8.2 m 2x6", "11 m 2x10", "3/8 2x4"])
def test_auto_rip_keeps_every_thin_edge(dp, depth, n_square):
    """Rip = auto rips a board only where its thin edge keeps rip_min of the
    stock; the rest stay square at full thickness. Measured: the 2x6 house
    rips everything, the 2x10 house only bevels under about 5.5 degrees, the
    3/8 dome everything but its ten sole plates."""
    d = g.build_dome(dp)
    fp = fr.FrameParams(depth=depth, rip="auto")
    p = fr.Panels(d, fp)
    boards = [(f, e) for f in range(len(d.faces)) for e in p.face_edges(f)]
    assert min(p.thin_edge(f, e) for f, e in boards) >= fp.rip_min * fp.thickness - 1e-9
    square = [(f, e) for f, e in boards if not p.ripped(f, e)]
    assert len(square) == n_square
    bevel = fr.Panels(d, fr.FrameParams(depth=depth, rip="bevel"))
    for f, e in boards:
        if p.ripped(f, e):
            assert p.thin_edge(f, e) == bevel.thin_edge(f, e)
        else:
            assert p.thin_edge(f, e) == fp.thickness
