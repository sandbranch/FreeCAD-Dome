from freecad.dome import cutlist, model as M


def test_cutlist_totals():
    m = M.build()
    assert sum(r["count"] for r in cutlist.strut_rows(m)) == 165
    assert sum(r["count"] for r in cutlist.board_rows(m)) == 315
    assert sum(r["count"] for r in cutlist.connector_rows(m) if r["item"] == "bolt") > 0
    assert sum(r["count"] for r in cutlist.panel_rows(m)) == 105
    assert sum(r["count"] for r in cutlist.hub_rows(m)) == 61
    text = cutlist.report_text(m)
    assert "105 triangles" in text and "15-sided plan" in text
    assert cutlist.to_csv(m).startswith("# Struts")


def test_three_v_struts_keep_their_chord_factors():
    """Above the extended wall band the struts are the 3V classes."""
    m = M.build()
    r = m.dome.params.radius
    lengths = {round(x["length_mm"] / r, 4) for x in cutlist.strut_rows(m)}
    for cf in (0.3486, 0.4035, 0.4124):
        assert cf in lengths
