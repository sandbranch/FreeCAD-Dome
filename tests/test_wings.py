"""Wing shapes read off photographs of built dome houses (David, 2026-12-09):
walls leaning in to a knee, the tall A-frame, the end wall set back as a
porch. The section math, and the dome's own parts round each opening."""
import math

import pytest

from freecad.dome import model as M
from freecad.dome.geodesic import DomeParams
from freecad.dome.interior import WING_STYLES, WingParams, wing_profile
from overlap_util import overlaps

HOUSE = DomeParams(radius=4162.0, wall_mode="cylinder", wall_height=2650.0)


def _inside(p, poly):
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) < -1e-6:
            return False
    return True


def _dist(p, a, b):
    (x1, y1), (x2, y2) = a, b
    return abs((x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1)) / math.hypot(x2 - x1, y2 - y1)


@pytest.mark.parametrize("style", list(WING_STYLES))
def test_profile_walls_and_roof_keep_their_thickness(style):
    wp = WingParams(**WING_STYLES[style])
    out, inn = wing_profile(wp), wing_profile(wp, inner=True)
    assert len(out) == len(inn)
    for p in inn:
        assert _inside(p, out)
    n = len(out)
    for i in range(1, n):          # every edge but the floor
        want = wp.roof if (style == "A-frame" or i in (2, 3)) else wp.wall
        assert _dist(inn[i], out[i], out[(i + 1) % n]) == pytest.approx(want, abs=1e-6)
    # Room for the door under the roof.
    assert _inside((wp.door_width / 2, wp.door_height), inn)


def test_leaning_matches_the_photo():
    wp = WingParams(**WING_STYLES["leaning"])
    (_, _), (x, _), (kx, kz), (_, ridge), _ = wing_profile(wp)
    assert 2 * x == pytest.approx(3300) and 1800 < 2 * kx < 2100 and 2850 < ridge < 3050


@pytest.mark.parametrize("style,inset", [("leaning", 0.0), ("A-frame", 900.0), ("leaning", 1200.0)])
def test_house_parts_round_the_wing_do_not_overlap(style, inset):
    wings = WingParams(positions=[0, 2], inset=inset, **WING_STYLES[style])
    m = M.build(M.Spec(dome=HOUSE, wings=wings))
    assert m.wings and not [w for w in m.warnings if "fail" in w.lower()]
    assert overlaps([q for k in m.parts for q in m.parts[k]]) == []


@pytest.mark.parametrize("style", ["leaning", "A-frame"])
@pytest.mark.parametrize("radius", [4162.0, 5583.0])
def test_snapped_wing_walls_run_along_the_struts(style, radius):
    """Snapped (David: wings on the lattice): the wing stands on a floor hub
    and each wall plane holds the strut from the next floor hub to the
    eaves hub, so the opening is three whole triangles."""
    dome_p = DomeParams(radius=radius, wall_mode="cylinder", wall_height=2650.0)
    m = M.build(M.Spec(dome=dome_p, wings=WingParams(snap=True, azimuth=10.0, **WING_STYLES[style])))
    wp, d = m.spec.wings, m.dome
    a = math.radians(wp.azimuth)
    hub = [i for i in d.base if abs(math.atan2(d.verts[i][1], d.verts[i][0]) - math.atan2(math.sin(a), math.cos(a))) < 1e-6]
    assert len(hub) == 1, "the wing stands on a floor hub"
    w = (-math.sin(a), math.cos(a))
    prof = wing_profile(wp)
    right = [(prof[1], prof[2])]
    (x0, z0), (x1, z1) = right[0]
    base = d.params.base_ring
    for f in d.faces:
        if hub[0] not in f:
            continue
        for i in f:
            if i == hub[0]:
                continue
            p = d.verts[i]
            x, z = p[0] * w[0] + p[1] * w[1], p[2] - d.z_floor
            if abs(x) < 1e-6:
                continue
            # Every hub of the triangles round the wing's hub lies on the wall line or inside it.
            xs = x0 + (x1 - x0) * (z / z1) if z1 else x0
            assert abs(x) <= xs + 1e-6
    # The two struts (floor hub to eaves hub) lie exactly on the wall lines.
    on = 0
    for i in d.base:
        for j in range(len(d.verts)):
            if d.ring[j] != base - 1 or not any(i in f and j in f for f in d.faces):
                continue
            pi, pj = d.verts[i], d.verts[j]
            xi, xj = abs(pi[0] * w[0] + pi[1] * w[1]), abs(pj[0] * w[0] + pj[1] * w[1])
            zi, zj = pi[2] - d.z_floor, pj[2] - d.z_floor
            ui, uj = pi[0] * math.cos(a) + pi[1] * math.sin(a), pj[0] * math.cos(a) + pj[1] * math.sin(a)
            if ui > 0 and uj > 0 and abs(xi - x0) < 1e-6 and abs(zi) < 1e-6:
                xl = x0 + (x1 - x0) * (zj / z1) if z1 else x0
                on += abs(xj - xl) < 1e-6
    assert on == 2


def test_snapped_house_parts_do_not_overlap():
    dome_p = DomeParams(radius=4162.0, wall_mode="cylinder", wall_height=2650.0)
    m = M.build(M.Spec(dome=dome_p, wings=WingParams(snap=True, positions=[0, 2], **WING_STYLES["leaning"])))
    assert overlaps([q for k in m.parts for q in m.parts[k]]) == []


@pytest.mark.parametrize("style", ["leaning", "A-frame"])
def test_snapped_wing_opens_three_whole_triangles(style):
    """A snapped wing's opening is the three triangles round its floor hub,
    left out whole: no headers, and every other triangle keeps all three
    boards, so no triangle is left half framed."""
    m = M.build(M.Spec(dome=DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650),
                       wings=WingParams(snap=True, positions=[0, 2], **WING_STYLES[style])))
    d = m.dome
    assert len(m.open_faces) == 6
    assert not [p for p in m.parts["Frame"] if p.tag[0] in ("header", "trimmer")]
    boards = {}
    for p in m.parts["Frame"]:
        if p.tag[0] == "board":
            boards.setdefault(p.tag[1], set()).add(p.tag[2])
    for f in range(len(d.faces)):
        if f in m.open_faces:
            assert f not in boards
        else:
            assert len(boards.get(f, ())) == 3, f
    for f in m.open_faces:
        assert sum(1 for i in d.faces[f] if i in d.base) >= 1
