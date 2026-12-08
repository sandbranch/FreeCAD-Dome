"""Strut domes with 3D printed hubs (pure Python).

The other construction in this workbench: one strut per dome edge, square or
round, joined at every hub by a printed hub with one socket per strut. It
suits greenhouses, garden domes, play domes and models, where the panel house
is too much. Struts have square ends and all struts of one class have the
same length, which is the point of a printed hub: all the angles are in the
print, none at the saw.

A hub is a core (a short prism on the hub's axis) and one sleeve per strut,
each along its strut. Every strut stops ``reach`` from its hub point, and
``reach`` is one value for the whole dome, chosen so that no two struts touch
at any hub; each socket takes ``socket`` of the strut. The FreeCAD layer
fuses core and sleeves and cuts each socket with ``clearance`` all round.
"""

import math
from dataclasses import dataclass

from . import vec as V
from .framing import Plane, convex, prism_planes


@dataclass
class StrutParams:
    section: str = "square"      # "square" or "round"
    size: float = 45.0           # side of a square strut, diameter of a round one
    socket: float = 50.0         # strut length inside each socket
    wall: float = 4.0            # printed wall round each socket
    clearance: float = 0.4       # socket larger than the strut by this, all round
    core: float = 12.0           # core height beyond the sleeves' outer width


def _strut_frame(dome, e):
    """(start, end, u, k1, k2): k1 square to the radial plane of the edge,
    k2 = u x k1 (pointing out of the sphere)."""
    a, b = dome.verts[e[0]], dome.verts[e[1]]
    u = V.unit(V.sub(b, a))
    k1 = V.unit(V.cross(a, b))
    k2 = V.cross(u, k1)
    if V.dot(k2, V.add(a, b)) < 0:
        k2 = V.mul(k2, -1)
    return a, b, u, k1, k2


def section_planes(c, u, k1, k2, half, round_):
    """Side planes of a strut section about the line through c along u."""
    if round_:
        return prism_planes(c, u, half / math.cos(math.pi / 16), 16)
    return [Plane(k1, V.dot(k1, c) + half), Plane(V.mul(k1, -1), -V.dot(k1, c) + half),
            Plane(k2, V.dot(k2, c) + half), Plane(V.mul(k2, -1), -V.dot(k2, c) + half)]


def reach(dome, sp):
    """Distance from a hub point to the strut ends: the struts of every hub
    clear each other (their corners checked pairwise), plus 5 mm."""
    half = sp.size / 2
    r_out = half * (math.sqrt(2) if sp.section == "square" else 1.0) + sp.clearance
    best = 0.0
    for v in range(len(dome.verts)):
        dirs = []
        for e in dome.edges:
            if v in e:
                o = e[0] if e[1] == v else e[1]
                dirs.append(V.unit(V.sub(dome.verts[o], dome.verts[v])))
        for i in range(len(dirs)):
            for j in range(i + 1, len(dirs)):
                ang = math.acos(max(-1.0, min(1.0, V.dot(dirs[i], dirs[j]))))
                # Two cylinders of radius r_out from one point, at angle ang,
                # are clear beyond r_out / tan(ang / 2) + r_out / sin(ang / 2)... the
                # simpler bound r_out / sin(ang / 2) per strut is enough.
                best = max(best, r_out / math.sin(ang / 2))
    return best + 5.0


def struts(dome, sp, r):
    """One convex strut per edge, ``r`` short of each hub point."""
    parts = []
    half = sp.size / 2
    for e in dome.edges:
        a, b, u, k1, k2 = _strut_frame(dome, e)
        planes = section_planes(a, u, k1, k2, half, sp.section == "round")
        planes += [Plane(V.mul(u, -1), -(V.dot(u, a) + r)), Plane(u, V.dot(u, b) - r)]
        q = convex(planes, tag=("strut", e))
        if q is not None:
            parts.append(q)
    return parts


def hub_pieces(dome, sp, r, v, floor=None):
    """(solid pieces, socket cavities) of the printed hub at v, convex each."""
    d = dome
    p = d.verts[v]
    axis = V.unit(p)
    half = sp.size / 2
    outer = half + sp.clearance + sp.wall
    pieces, cavities = [], []
    for e in d.edges:
        if v not in e:
            continue
        a, b, u, k1, k2 = _strut_frame(d, e)
        if e[1] == v:
            u = V.mul(u, -1)
        # Sleeve: from the hub point out to the socket's mouth.
        sl = section_planes(p, u, k1, k2, outer, sp.section == "round")
        sl += [Plane(V.mul(u, -1), -V.dot(u, p)), Plane(u, V.dot(u, p) + r + sp.socket)]
        cav = section_planes(p, u, k1, k2, half + sp.clearance, sp.section == "round")
        cav += [Plane(V.mul(u, -1), -(V.dot(u, p) + r - sp.clearance)),
                Plane(u, V.dot(u, p) + r + sp.socket + 1.0)]
        if floor is not None:
            sl.append(floor)
        s = convex(sl, tag=("sleeve", v, e))
        c = convex(cav, tag=("socket", v, e))
        if s is not None:
            pieces.append(s)
        if c is not None:
            cavities.append(c)
    # Core: a 12-sided prism on the axis, as wide as the sleeves reach at the
    # socket floor, and tall enough to hold the sleeves.
    hh = outer + sp.core / 2
    core = prism_planes(p, axis, max(r - sp.clearance, outer), 12)
    core += [Plane(axis, V.dot(axis, p) + hh), Plane(V.mul(axis, -1), -V.dot(axis, p) + hh)]
    if floor is not None:
        core.append(floor)
    c = convex(core, tag=("core", v))
    if c is not None:
        pieces.append(c)
    return pieces, cavities


def hub_signature(dome, v, digits=1):
    """Hubs with the same strut directions, seen from the hub axis, print the
    same (up to a turn about the axis). Mirror images count as different."""
    d = dome
    p = d.verts[v]
    a = V.unit(p)
    ref = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = V.unit(V.sub(ref, V.mul(a, V.dot(ref, a))))
    e2 = V.cross(a, e1)
    items = []
    for e in d.edges:
        if v not in e:
            continue
        o = e[0] if e[1] == v else e[1]
        u = V.unit(V.sub(d.verts[o], p))
        az = math.degrees(math.atan2(V.dot(u, e2), V.dot(u, e1))) % 360
        el = math.degrees(math.asin(max(-1.0, min(1.0, V.dot(u, a)))))
        items.append((az, el))
    items.sort()
    n = len(items)
    gaps = [((items[(i + 1) % n][0] - items[i][0]) % 360, items[i][1]) for i in range(n)]
    rots = [tuple((round(g, digits), round(el, digits)) for g, el in gaps[i:] + gaps[:i]) for i in range(n)]
    return min(rots)


def hub_frame(dome, v):
    """(origin, x, y, z) of a hub for printing: z along the axis, x towards
    its first strut."""
    d = dome
    p = d.verts[v]
    z = V.unit(p)
    o = min((e[0] if e[1] == v else e[1]) for e in d.edges if v in e)
    u = V.sub(d.verts[o], p)
    x = V.unit(V.sub(u, V.mul(z, V.dot(u, z))))
    return p, x, V.cross(z, x), z
