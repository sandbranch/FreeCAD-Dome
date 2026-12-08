"""The cut list is enough to make every board: rebuild each board from its
saw description alone and compare it with the exact board."""
import pytest

from freecad.dome import framing as fr, geodesic as g, saw

DOMES = {
    "house": g.DomeParams(radius=4162, wall_mode="cylinder", wall_height=2650),
    "tangent": g.DomeParams(),
    "3/8": g.DomeParams(radius=3000, base_ring=4, wall_extension=0),
    "sphere": g.DomeParams(radius=2000, base_ring=9),
}


@pytest.mark.parametrize("dome", list(DOMES))
@pytest.mark.parametrize("fp", [fr.FrameParams(), fr.FrameParams(connection="hub plates"),
                                fr.FrameParams(rip="square"), fr.FrameParams(rip="auto", depth=235)],
                         ids=["tubes", "mitres", "square", "auto 2x10"])
def test_every_board_rebuilds_from_its_saw_settings(dome, fp):
    d = g.build_dome(DOMES[dome])
    p = fr.Panels(d, fp)
    for f in range(len(d.faces)):
        for e in p.face_edges(f):
            ok, dv = saw.check_board(p, f, e)
            assert ok, (f, e, dv)


@pytest.mark.parametrize("dome", list(DOMES))
def test_tube_hub_boards_cut_on_a_mitre_saw(dome):
    """With tube hubs every board end is one cut within a common sliding
    compound mitre saw's range, with the board lying flat."""
    d = g.build_dome(DOMES[dome])
    p = fr.Panels(d)
    for f in range(len(d.faces)):
        for e in p.face_edges(f):
            s = saw.board_saw(p, f, e)
            assert s["on_mitre_saw"] and s["stance"] == "flat" and not s["compound"]


def test_mitred_corners_need_more_than_a_mitre_saw():
    """A triangle's corner mitre turns about 60 degrees from square: beyond a
    common mitre saw, so the cut list says band saw or jig."""
    d = g.build_dome(DOMES["house"])
    p = fr.Panels(d, fr.FrameParams(connection="hub plates"))
    s = saw.board_saw(p, 0, p.face_edges(0)[0])
    assert not s["on_mitre_saw"]
