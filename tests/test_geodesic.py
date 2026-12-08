import math

import pytest

from freecad.dome import geodesic as g
from freecad.dome import vec as V

# Chord factors of class I icosahedral spheres, as published by dome
# calculators (e.g. Desert Domes' 2V, 3V and 4V tables), radius 1.
PUBLISHED = {
    2: [0.54653, 0.61803],
    3: [0.34862, 0.40355, 0.41241],
    4: [0.25318, 0.29453, 0.29524, 0.29859, 0.31287, 0.32492],
}


@pytest.mark.parametrize("freq", [2, 3, 4])
def test_chord_factors_match_published_tables(freq):
    assert g.chord_factors(freq) == PUBLISHED[freq]


@pytest.mark.parametrize("freq", [1, 2, 3, 4, 5, 6])
def test_full_sphere_counts(freq):
    verts, faces = g.geodesic_sphere(freq)
    assert len(faces) == 20 * freq ** 2
    assert len(verts) == 10 * freq ** 2 + 2
    assert len(g._edges(faces)) == 30 * freq ** 2
    for v in verts:
        assert abs(V.length(v) - 1) < 1e-12


def test_dome_house_shape():
    """A 5/8 sphere of 105 triangles on a 15-sided plan, as published for a
    modern example of the type (bess-dome.com/product.html)."""
    d = g.build_dome(g.DomeParams(radius=4100, frequency=3, base_ring=5, wall_extension=900))
    s = g.summary(d)
    assert s["triangles"] == 105
    assert s["plan_sides"] == 15
    assert 0.58 < s["sphere_fraction"] < 0.63      # nominally 5/8
    assert s["struts"] == 165 and s["hubs"] == 61
    for i in d.base:
        assert abs(d.verts[i][2] - d.z_floor) < 1e-9
    # Disc topology: V - E + F = 1.
    assert s["hubs"] - s["struts"] + s["triangles"] == 1
    # The floor is 900 mm below the lowest base hub of the unextended dome.
    assert abs(min(d._unextended_base_z) - 900 - d.z_floor) < 1e-9


def test_five_fold_symmetry():
    d = g.build_dome(g.DomeParams())
    pts = sorted((round(x, 6), round(y, 6), round(z, 6)) for x, y, z in d.verts)
    rot = sorted(tuple(round(c, 6) for c in V.rotate_z(p, 2 * math.pi / 5)) for p in d.verts)
    assert pts == rot


def test_three_eighths_has_75_triangles():
    d = g.build_dome(g.DomeParams(radius=1, base_ring=4, wall_extension=0))
    assert len(d.faces) == 75


@pytest.mark.parametrize("freq,ring", [(2, 3), (4, 6)])
def test_even_frequency_hemisphere_is_flat_half(freq, ring):
    d = g.build_dome(g.DomeParams(radius=1, frequency=freq, base_ring=ring, wall_extension=0))
    assert abs(d.sphere_fraction - 0.5) < 1e-9
    assert len(d.faces) == 10 * freq ** 2


def test_faces_point_outward():
    d = g.build_dome(g.DomeParams())
    for f in range(len(d.faces)):
        assert V.dot(d.face_normal(f), d.face_centroid(f)) > 0


def test_base_ring_range_is_checked():
    with pytest.raises(ValueError):
        g.build_dome(g.DomeParams(base_ring=0))
    with pytest.raises(ValueError):
        g.build_dome(g.DomeParams(base_ring=9))
