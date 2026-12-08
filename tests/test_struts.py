from freecad.dome import cutlist, geodesic as g, model as M, struts as S


def greenhouse():
    return M.Spec(dome=g.DomeParams(radius=2000, frequency=2, base_ring=3, wall_extension=0),
                  construction="struts")


def test_all_struts_of_a_class_cut_to_one_length():
    m = M.build(greenhouse())
    hubs, cuts = cutlist.printed_hub_rows(m)
    assert [c["class"] for c in cuts] == ["A", "B"]
    assert sum(c["count"] for c in cuts) == 65
    assert sum(h["count"] for h in hubs) == 26


def test_hub_types_follow_symmetry():
    """The 2V hemisphere has four kinds of hub: the apex, the ring of five
    round it, and two kinds on the floor ring."""
    m = M.build(greenhouse())
    hubs, _ = cutlist.printed_hub_rows(m)
    assert len(hubs) == 4
    assert sorted(h["count"] for h in hubs) == [5, 5, 6, 10]


def test_reach_clears_the_struts_at_every_hub():
    d = g.build_dome(g.DomeParams(radius=2500, base_ring=5, wall_extension=0))
    sp = S.StrutParams()
    assert S.reach(d, sp) > sp.size
