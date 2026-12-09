"""VikingDome STAR strengths: the maker's published screw pattern and limits."""
import collections

import pytest

from freecad.dome import framework as F, geodesic as g
from overlap_util import overlaps

DOME = g.DomeParams(radius=2500.0, frequency=3, base_ring=5, wall_extension=0.0)


def build(product, w, d):
    sp = F.Spec(dome=DOME, connector="star plates", width=w, depth=d)
    sp.star.product = product
    return F.build(sp)


@pytest.mark.parametrize("product,w,d,per_arm", [("VikingDome STAR Hobby", 45, 45, 2),
                                                 ("VikingDome STAR Classic", 45, 95, 2),
                                                 ("VikingDome STAR Pro", 45, 70, 5)])
def test_screws_per_arm_inside_only_and_no_overlap(product, w, d, per_arm):
    fw = build(product, w, d)
    ends = 2 * len(fw.dome.edges)
    by_layer = collections.Counter(q.tag[2] for q in fw.parts["Hardware"])
    assert dict(by_layer) == {-1: per_arm * ends}            # inside only, the maker's default
    assert not overlaps([q for k in fw.parts.values() for q in k])


def test_classic_uses_the_makers_screw():
    fw = build("VikingDome STAR Classic", 45, 95)
    from freecad.dome.framework import StarPlate
    assert StarPlate(fw.dome, fw.spec).p.screw == 5.5 and StarPlate(fw.dome, fw.spec).p.screw_length == 40.0


def test_limits_warn():
    assert any("at least 45 x 60" in w for w in build("VikingDome STAR Pro", 40, 40).warnings)
    big = F.Spec(dome=g.DomeParams(radius=4000.0, frequency=3, base_ring=5, wall_extension=0.0),
                 connector="star plates", width=45, depth=45)
    big.star.product = "VikingDome STAR Hobby"
    assert any("up to 6 m" in w for w in F.build(big).warnings)
