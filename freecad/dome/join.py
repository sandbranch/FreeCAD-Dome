"""Joined domes: two dome houses that overlap and open straight into each
other, like adjoining rooms (pure Python).

Two spheres meet in a circle that lies in one plane, and two vertical wall
cylinders meet in vertical lines through the points where their floor
outlines cross. So the seam is one vertical plane through the two points
where the floor outlines cross: each dome is cut back to its own side of it,
and in plan the house is the union of the two outlines.

In the seam plane stands a seam of thickness ``t``, centred on the plane:

- the arch: a band of width ``w`` round the opening, inside both domes'
  frames, in straight segments (one per facet it meets);
- the seam wall: whatever of the plane lies inside either dome's skin but
  outside the space common to both, so the shell is closed where the two
  domes' sections differ (the smaller dome's roof under the larger's).

Every piece is a convex polyhedron from half-spaces, so the overlap checks
are exact. Each dome keeps its parts on its side of the plane, moved back
by ``t / 2``; hubs and bolts that would be cut are left out whole, and the
slabs meet at the plane itself under the seam.

The dome's hull is convex (a cut sphere on a floor), so "inside a dome" is
the intersection of its face planes and the floor; the frame's inside face
is each face plane moved in by the board depth, and the skin each face
plane moved out by the outer layers' thickness.
"""

import math

from . import vec as V
from .framing import Plane, convex

EPS = 1e-6


# ---- frames: a dome's model frame (sphere centre at the origin, floor at
# z_floor) and the world (floor centre at place (x, y, z), turned about z).

def to_world(p, place, z_floor):
    x, y, z, rot = place
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    px, py, pz = p[0], p[1], p[2] - z_floor
    return (x + c * px - s * py, y + s * px + c * py, z + pz)


def plane_to_world(pl, place, z_floor):
    x, y, z, rot = place
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    n = (c * pl.n[0] - s * pl.n[1], s * pl.n[0] + c * pl.n[1], pl.n[2])
    return Plane(n, pl.d + V.dot(n, (x, y, z)) - n[2] * z_floor)


def plane_from_world(pl, place, z_floor):
    x, y, z, rot = place
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    n = (c * pl.n[0] + s * pl.n[1], -s * pl.n[0] + c * pl.n[1], pl.n[2])
    return Plane(n, pl.d - V.dot(pl.n, (x, y, z)) + pl.n[2] * z_floor)


def poly_to_world(q, place, z_floor):
    from .framing import Poly
    r = Poly([to_world(p, place, z_floor) for p in q.verts], q.faces,
             [plane_to_world(pl, place, z_floor) for pl in q.planes])
    r.tag = getattr(q, "tag", None)
    return r


# ---- the seam plane

def _segment_cross(p, q, a, b):
    """Where segments pq and ab cross, or None."""
    r = (q[0] - p[0], q[1] - p[1])
    s = (b[0] - a[0], b[1] - a[1])
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - p[0]) * s[1] - (a[1] - p[1]) * s[0]) / den
    u = ((a[0] - p[0]) * r[1] - (a[1] - p[1]) * r[0]) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (p[0] + t * r[0], p[1] + t * r[1])
    return None


def plan_outline(dome, place):
    return [to_world((x, y, dome.z_floor), place, dome.z_floor)[:2] for x, y in dome.floor_polygon]


def seam_plane(dome_a, place_a, dome_b, place_b):
    """The seam between dome A and dome B, both standing at their places.

    Returns (plane, crossings, warnings): plane is a world Plane, vertical,
    with A on its inside (n . x <= d) and B outside; crossings are the two
    points where the floor outlines cross. Raises ValueError when the
    outlines do not overlap."""
    warnings = []
    if abs(place_a[2] - place_b[2]) > 1.0:
        warnings.append(f"the floors differ by {abs(place_a[2] - place_b[2]):.0f} mm: joined domes "
                        "need one floor level (steps are not modelled)")
    pa, pb = plan_outline(dome_a, place_a), plan_outline(dome_b, place_b)
    pts = []
    for i in range(len(pa)):
        for j in range(len(pb)):
            c = _segment_cross(pa[i], pa[(i + 1) % len(pa)], pb[j], pb[(j + 1) % len(pb)])
            if c is not None and all(math.dist(c, x) > 1.0 for x in pts):
                pts.append(c)
    if len(pts) < 2:
        raise ValueError("the floor outlines do not overlap: move the domes together to join "
                         "them, or link them by a passage")
    # The two crossings farthest apart (an outline that zigzags may cross more often).
    p1, p2 = max(((a, b) for i, a in enumerate(pts) for b in pts[i + 1:]),
                 key=lambda ab: math.dist(*ab))
    t = V.unit((p2[0] - p1[0], p2[1] - p1[1], 0.0))
    n = (t[1], -t[0], 0.0)
    ca, cb = (place_a[0], place_a[1], 0.0), (place_b[0], place_b[1], 0.0)
    if V.dot(n, V.sub(cb, ca)) < 0:
        n = V.mul(n, -1)
    d = V.dot(n, (p1[0], p1[1], 0.0))
    pl = Plane(n, d)
    for name, c, sgn in (("A", ca, 1), ("B", cb, -1)):
        if sgn * (V.dot(n, c) - d) >= 0:
            warnings.append(f"dome {name}'s axis is past the seam: the domes overlap too deeply")
    if len(pts) > 2:
        warnings.append(f"the outlines cross {len(pts)} times: the seam runs through the two "
                        "crossings farthest apart")
    return pl, (p1, p2), warnings


# ---- the seam itself

def _hull_planes(model, offset):
    """World-independent: the dome's face planes moved out by ``offset``
    (negative: in), and its floor, in the model frame."""
    d = model.dome
    out = [Plane(o.n, o.d + offset) for o in model.panels.outer]
    out.append(Plane((0.0, 0.0, -1.0), -d.z_floor))
    return out


def skin(model):
    """How far the outermost layer stands outside the frame line (the face
    planes): the sheathing, and the roof's cavity, boards and roofing."""
    sp = model.spec
    out = sp.frame.sheathing
    if sp.roof.enabled:
        out += sp.roof.cavity + sp.roof.boards + sp.roof.roofing
    return out


def _relevant(planes, region, eps=1e-6):
    """The planes some vertex of ``region`` lies outside of."""
    if region is None:
        return []
    return [h for h in planes if any(V.dot(h.n, x) > h.d + eps for x in region.verts)]


def _minus(base, cut_planes, tag, start=0):
    """base minus the convex set of cut_planes, as disjoint convex pieces."""
    region = convex(base)
    rel = _relevant(cut_planes, region)
    out = []
    for i, h in enumerate(rel):
        q = convex(base + [h.flipped()] + rel[:i], tag=(tag, start + len(out)))
        if q is not None and q.volume > 1000.0:
            out.append(q)
    return out


def seam_parts(model_a, place_a, model_b, place_b, plane, t=140.0, w=240.0):
    """The seam's arch and wall pieces in world coordinates.

    plane: the world seam plane (seam_plane). t: thickness across the plane.
    w: the arch's depth in the plane, inward from both frames' inside faces.
    Returns (arch, wall): lists of convex Polys tagged ("seam arch", i) and
    ("seam wall", i)."""
    def world(model, place, offset):
        return [plane_to_world(h, place, model.dome.z_floor) for h in _hull_planes(model, offset)]

    da, db = model_a.spec.frame.depth, model_b.spec.frame.depth
    floor = world(model_a, place_a, 0.0)[-1]
    slab = [Plane(plane.n, plane.d + t / 2), plane.flipped(t / 2)]
    k_in = world(model_a, place_a, -da)[:-1] + world(model_b, place_b, -db)[:-1] + [floor]
    opening = world(model_a, place_a, -da - w)[:-1] + world(model_b, place_b, -db - w)[:-1]
    out_a = world(model_a, place_a, skin(model_a))[:-1] + [floor]
    out_b = world(model_b, place_b, skin(model_b))[:-1] + [floor]

    arch = _minus(slab + k_in, opening, "seam arch")
    wall = _minus(slab + out_a, k_in, "seam wall")
    # B's share: inside B's skin, outside A's skin and outside the common space.
    rel_a = _relevant(out_a[:-1], convex(slab + out_b))
    for i, h in enumerate(rel_a):
        wall += _minus(slab + out_b + [h.flipped()] + rel_a[:i], k_in, "seam wall", len(wall))
    return arch, wall


def opening_size(arch_parts, plane, floor_z):
    """Width at 1 m and height on the centre line of the opening left by
    the arch: probed along the seam plane's centre (for reports and tests)."""
    t = (-plane.n[1], plane.n[0], 0.0)
    c0 = V.mul(plane.n, plane.d)

    def inside_any(p):
        return any(all(V.dot(h.n, p) <= h.d + 1e-6 for h in q.planes) for q in arch_parts)
    pts = [x for q in arch_parts for x in q.verts]
    if not pts:
        return 0.0, 0.0
    mid = sum(V.dot(t, x) for x in pts) / len(pts)
    base = V.add(c0, V.mul(t, mid))

    def run(direction, start):
        s = 0.0
        while s < 30000 and not inside_any(V.add(start, V.mul(direction, s))):
            s += 10.0
        return s
    p1 = (base[0], base[1], floor_z + 1000.0)
    width = run(t, p1) + run(V.mul(t, -1), p1)
    height = run((0.0, 0.0, 1.0), (base[0], base[1], floor_z + 10.0)) + 10.0
    return width, height
