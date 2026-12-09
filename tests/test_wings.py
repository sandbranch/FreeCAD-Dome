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
