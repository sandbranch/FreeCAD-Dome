"""Exact pairwise overlap check of every part, in pure Python.

Two convex parts overlap exactly when the solid bounded by both sets of
half-spaces has volume. Headers and trimmers, bolt shanks in their own
boards, and struts in their own sockets are left to the FreeCAD test, which
checks them after the booleans (see overlap_util.allowed)."""
import pytest

from freecad.dome import geodesic as g, model as M
from overlap_util import overlaps


def house(**kw):
    s = M.Spec(dome=g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650))
    for k, v in kw.items():
        setattr(s, k, v)
    return s


def case(name):
    if name == "house":
        s = house()
        s.dormers.faces = [10, 21, 52]
    elif name == "house 11 m square, 5 beams":
        s = M.Spec(dome=g.DomeParams(radius=5584, wall_mode="cylinder", wall_height=2650))
        s.frame.depth, s.frame.rip, s.loft.beams = 235, "square", 5
    elif name == "house 11 m auto rip":
        s = M.Spec(dome=g.DomeParams(radius=5584, wall_mode="cylinder", wall_height=2650))
        s.frame.depth, s.frame.rip = 235, "auto"     # ripped and square boards side by side
    elif name == "3/8 auto rip":
        s = M.Spec(dome=g.DomeParams(radius=3000, base_ring=4, wall_extension=0))
        s.frame.depth, s.frame.rip, s.loft.enabled = 89, "auto", False   # square sole plates
    elif name == "tangent house, hub plates":
        s = M.Spec()
        s.frame.connection = "hub plates"
    elif name == "class II":
        s = M.Spec(dome=g.DomeParams(radius=4000, frequency=4, subdivision="II", base_ring=5,
                                     wall_extension=0))
        s.loft.enabled = False
    elif name == "octahedral":
        s = M.Spec(dome=g.DomeParams(radius=3000, frequency=4, polyhedron="octahedron", base_ring=4,
                                     wall_extension=0))
        s.frame.depth, s.loft.enabled = 89, False
    elif name == "sphere":
        s = M.Spec(dome=g.DomeParams(radius=2000, base_ring=9))
        s.frame.depth = 89
    elif name == "2V bolted panels":
        s = M.Spec(dome=g.DomeParams(radius=2500, frequency=2, base_ring=3, wall_extension=0))
        s.frame.connection, s.frame.depth, s.loft.enabled = "bolted panels", 89, False
    elif name == "3/8 hub plates":
        s = M.Spec(dome=g.DomeParams(radius=3000, base_ring=4, wall_extension=0))
        s.frame.connection, s.frame.depth, s.loft.enabled = "hub plates", 89, False
    elif name == "struts 3V":
        s = M.Spec(dome=g.DomeParams(radius=2500, base_ring=5, wall_extension=0), construction="struts")
    elif name == "struts 2V round":
        s = M.Spec(dome=g.DomeParams(radius=2000, frequency=2, base_ring=3, wall_extension=0),
                   construction="struts")
        s.struts.section = "round"
    return s


CASES = ["house", "house 11 m square, 5 beams", "house 11 m auto rip", "3/8 auto rip", "tangent house, hub plates", "class II", "octahedral",
         "sphere", "2V bolted panels", "3/8 hub plates", "struts 3V", "struts 2V round"]


@pytest.mark.parametrize("name", CASES)
def test_no_part_overlaps_another(name):
    m = M.build(case(name))
    parts = [q for v in m.parts.values() for q in v]
    assert all(q.planes for q in parts)
    bad = overlaps(parts)
    assert bad == [], sorted(bad, key=lambda t: -t[0])[:5]


def test_house_parts_are_all_there():
    m = M.build(case("house"))
    assert len(m.parts["Dormers"]) == 6
    assert sum(1 for q in m.parts["Glazing"] if q.tag[0] == "dormer glass") == 3
    tags = {q.tag[0] for q in m.parts["Connectors"]}
    assert tags == {"tube", "arm", "bolt shank", "bolt head", "bolt nut"}
    assert sum(1 for q in m.parts["Frame"] if q.tag[0] in ("header", "trimmer")) > 0
