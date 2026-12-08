"""The layers outside the sheathing: vent battens, roof boards, roofing (pure Python).

The build-up follows R.C.CORE's patents for their dome house (JP2013133585A,
JP2014066112A): over the panel's outer face lies a vented cavity, then an outer
skin and the roofing (shingles; the dome house's own pages and photos show
shingles). Air rises in the cavity and leaves through the cupola. No
thicknesses are published, so every one is a default.

Battens run along every panel edge except the floor edges, so air can come in
at the foot of the wall, and they stop short of every hub, so air passes round
the corners on its way up. Each panel's battens, boards and roofing stay in
the panel's own cone from the sphere centre, like everything else, so the
layers of neighbouring panels touch but never overlap.
"""

from dataclasses import dataclass

from . import vec as V
from .framing import Plane, convex


@dataclass
class RoofParams:
    enabled: bool = True
    cavity: float = 24.0          # batten thickness: the vented cavity
    batten_width: float = 45.0
    vent_gap: float = 80.0        # battens stop this far from each hub
    boards: float = 12.0          # outer skin over the battens
    roofing: float = 8.0          # shingles


def _levels(panels, rp):
    s = panels.fp.sheathing
    return s, s + rp.cavity, s + rp.cavity + rp.boards, s + rp.cavity + rp.boards + rp.roofing


def _slab(panels, f, lo, hi):
    out = panels.outer[f]
    return [Plane(V.mul(out.n, -1), -(out.d + lo)), Plane(out.n, out.d + hi)]


def battens(panels, f, rp):
    """The battens of panel f: one along each edge that is not on the floor."""
    if not rp.enabled:
        return []
    d = panels.dome
    a, b, _, _ = _levels(panels, rp)
    parts = []
    edges = panels.face_edges(f)
    for e in edges:
        if panels.is_floor_edge(e):
            continue
        r = panels.radial(f, e)
        planes = _slab(panels, f, a, b) + panels.cone(f) + [r.flipped(rp.batten_width)]
        p0, p1 = d.verts[e[0]], d.verts[e[1]]
        u = V.unit(V.sub(p1, p0))
        planes.append(Plane(V.mul(u, -1), -(V.dot(u, p0) + rp.vent_gap)))
        planes.append(Plane(u, V.dot(u, p1) - rp.vent_gap))
        # Mitre with the panel's other battens, as with the boards.
        for e2 in edges:
            if e2 == e or panels.is_floor_edge(e2):
                continue
            r2 = panels.radial(f, e2)
            nn = V.sub(r.n, r2.n)
            ln = V.length(nn)
            if ln > 1e-9:
                planes.append(Plane(V.mul(nn, -1 / ln), (r2.d - r.d) / ln))
        q = convex(planes, tag=("batten", f, e))
        if q is not None:
            parts.append(q)
    return parts


def roof_boards(panels, f, rp):
    if not rp.enabled:
        return None
    _, b, c, _ = _levels(panels, rp)
    return convex(_slab(panels, f, b, c) + panels.cone(f), tag=("roof board", f))


def roofing(panels, f, rp):
    if not rp.enabled:
        return None
    _, _, c, t = _levels(panels, rp)
    return convex(_slab(panels, f, c, t) + panels.cone(f), tag=("roofing", f))


def thickness(panels, rp):
    """Everything outside the frame: sheathing plus the roof layers."""
    return _levels(panels, rp)[3] if rp.enabled else panels.fp.sheathing
