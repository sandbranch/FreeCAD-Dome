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


def _outline(w, hs, n, grow=0.0):
    """A round-arched doorway in the seam's (s, z) frame, z from the floor:
    two posts w apart springing at hs, an arch of n straight segments,
    grown outward by ``grow``. Counterclockwise, the floor edge last."""
    r = w / 2 + grow
    pts = [(r, 0.0), (r, hs)]
    for k in range(1, n):
        a = math.pi * k / n
        pts.append((r * math.cos(a), hs + r * math.sin(a)))
    pts += [(-r, hs), (-r, 0.0)]
    return pts


class Seam:
    """The seam between two joined domes: one flat wall in the seam plane
    with a round-arched doorway in it, framed by a casing.

    The doorway is the widest (up to ``width``, if given) whose casing fits
    inside both domes' frames with its top at least ``min_top`` above the
    floor; it springs as high as fits up to a door head of 2.1 m (or at
    ``spring``, if given), and is at most ``max_width`` wide."""

    def __init__(self, model_a, place_a, model_b, place_b, plane, crossings, t=140.0, casing=140.0,
                 width=0.0, spring=0.0, segments=6, min_top=2300.0, max_width=3000.0):
        self.plane, self.t, self.casing, self.segments = plane, t, casing, max(2, int(segments))
        self.warnings = []

        def world(model, place, offset):
            return [plane_to_world(h, place, model.dome.z_floor) for h in _hull_planes(model, offset)]
        self.floor = world(model_a, place_a, 0.0)[-1]
        self.z0 = -self.floor.d                     # the floor is z >= z0
        self.slab = [Plane(plane.n, plane.d + t / 2), plane.flipped(t / 2)]
        da, db = model_a.spec.frame.depth, model_b.spec.frame.depth
        self.k_in = world(model_a, place_a, -da)[:-1] + world(model_b, place_b, -db)[:-1] + [self.floor]
        self.out_a = world(model_a, place_a, skin(model_a))[:-1] + [self.floor]
        self.out_b = world(model_b, place_b, skin(model_b))[:-1] + [self.floor]
        self.tv = (-plane.n[1], plane.n[0], 0.0)
        (x1, y1), (x2, y2) = crossings
        self.base = ((x1 + x2) / 2, (y1 + y2) / 2, 0.0)
        chord = math.dist(crossings[0], crossings[1])
        self.max_width = max_width
        self.head = 2100.0                  # the posts stop at a door head, at most
        self.width, self.spring = self._fit(chord, width, spring, min_top)

    def point(self, s, z, across=0.0):
        return (self.base[0] + s * self.tv[0] + across * self.plane.n[0],
                self.base[1] + s * self.tv[1] + across * self.plane.n[1], self.z0 + z)

    def _fits(self, w, hs):
        for s, z in _outline(w, hs, self.segments, self.casing):
            for across in (-self.t / 2, self.t / 2):
                p = self.point(s, z, across)
                if not all(V.dot(h.n, p) <= h.d + 1e-6 for h in self.k_in):
                    return False
        return True

    def _spring_max(self, w):
        if not self._fits(w, 0.0):
            return None
        lo, hi = 0.0, 8000.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self._fits(w, mid) else (lo, mid)
        return lo

    def _fit(self, chord, width, spring, min_top):
        if width > 0:
            hs = spring if spring > 0 else self._spring_max(width)
            if hs is None or not self._fits(width, hs):
                self.warnings.append(f"a doorway {width:.0f} mm wide does not fit between the domes")
            return width, hs or 0.0
        w = math.floor(min(chord - 2 * self.casing, self.max_width) / 50) * 50
        best = None
        while w >= 600:
            hs = self._spring_max(w)
            if hs is not None:
                if spring > 0:
                    if spring <= hs:
                        return w, spring
                elif hs + w / 2 >= min_top:
                    return w, min(hs, self.head)
                if best is None:
                    best = (w, hs)
            w -= 50
        if best is None:
            self.warnings.append("no doorway fits between the domes: move them closer together")
            return 0.0, 0.0
        self.warnings.append(f"the doorway is under {min_top:.0f} mm high: move the domes closer together")
        return best

    def _planes(self, grow):
        """The doorway as half-spaces (inside), grown by ``grow``; the floor last."""
        pts = _outline(self.width, self.spring, self.segments, grow)
        out = []
        for (s1, z1), (s2, z2) in zip(pts, pts[1:]):
            ds, dz = s2 - s1, z2 - z1
            ln = math.hypot(ds, dz)
            ns, nz = dz / ln, -ds / ln
            n = (ns * self.tv[0], ns * self.tv[1], nz)
            out.append(Plane(n, V.dot(n, self.point(s1, z1))))
        return out + [self.floor]

    def parts(self):
        """(casing, wall): the casing round the doorway (one piece per post and
        arch segment) and the wall, as convex Polys in world coordinates."""
        def less(base, cut, start=0):
            if not cut:
                q = convex(base, tag=("seam wall", start))
                return [q] if q is not None else []
            return _minus(base, cut, "seam wall", start)
        door = self._planes(0.0) if self.width > 0 else []
        frame = self._planes(self.casing) if self.width > 0 else []
        casing = _minus(self.slab + frame, door[:-1], "seam casing") if door else []
        wall = less(self.slab + self.out_a, frame)
        rel_a = _relevant(self.out_a[:-1], convex(self.slab + self.out_b))
        for i, h in enumerate(rel_a):
            wall += less(self.slab + self.out_b + [h.flipped()] + rel_a[:i], frame, len(wall))
        return casing, wall

    @property
    def clear_height(self):
        return self.spring + self.width / 2


def seam_parts(model_a, place_a, model_b, place_b, plane, t=140.0, crossings=None, **kw):
    """(casing, wall, seam) between two joined domes (see Seam)."""
    if crossings is None:
        plane2, crossings, _ = seam_plane(model_a.dome, place_a, model_b.dome, place_b)
    sm = Seam(model_a, place_a, model_b, place_b, plane, crossings, t, **kw)
    casing, wall = sm.parts()
    return casing, wall, sm


# ---- sizes and places that fit: both ends of the seam on a floor hub of each dome

def _hubs(dome):
    return [(x, y) for x, y in dome.floor_polygon]


def fit(dome_a, place_a, dome_b, place_b, min_chord=2600.0, spans=range(1, 7)):
    """The size and place for dome B nearest to its own, at which the floor
    outlines cross exactly at a floor hub of each dome at both ends of the
    seam, so each shell's cut starts and ends at a hub.

    Returns (scale, place_b, info): B's sphere radius (and plan) times
    ``scale``; info has the hub spans and how far B moved and turned. The
    plan of a dome on a cylinder wall scales with its radius."""
    pa = [to_world((x, y, dome_a.z_floor), place_a, dome_a.z_floor)[:2] for x, y in _hubs(dome_a)]
    pb = _hubs(dome_b)
    na, nb = len(pa), len(pb)
    ca = (place_a[0], place_a[1])
    cb0 = (place_b[0], place_b[1])
    rb = max(math.hypot(x, y) for x, y in pb)
    want = math.atan2(cb0[1] - ca[1], cb0[0] - ca[0])
    best = None
    for i in range(na):
        for k in spans:
            p1, p2 = pa[i], pa[(i + k) % na]
            chord = math.dist(p1, p2)
            if chord < min_chord:
                continue
            mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
            ang = math.atan2(mid[1] - ca[1], mid[0] - ca[0])
            if abs((ang - want + math.pi) % (2 * math.pi) - math.pi) > math.radians(40):
                continue
            for j in range(nb):
                for m in spans:
                    q1, q2 = pb[j], pb[(j + m) % nb]
                    sc = chord / math.dist(q1, q2)
                    for a1, a2 in ((p1, p2), (p2, p1)):
                        # Turn and move B so q1 -> a1 and q2 -> a2.
                        rot = math.atan2(a2[1] - a1[1], a2[0] - a1[0]) - math.atan2(q2[1] - q1[1], q2[0] - q1[0])
                        c, s_ = math.cos(rot), math.sin(rot)
                        cx = a1[0] - sc * (c * q1[0] - s_ * q1[1])
                        cy = a1[1] - sc * (s_ * q1[0] + c * q1[1])
                        # B's centre beyond the chord, A's before it.
                        side = lambda p: (p2[0] - p1[0]) * (p[1] - p1[1]) - (p2[1] - p1[1]) * (p[0] - p1[0])  # noqa: E731
                        if side((cx, cy)) * side(ca) >= 0:
                            continue
                        moved = math.dist((cx, cy), cb0)
                        score = abs(sc - 1) + moved / (2 * rb)
                        if best is None or score < best[0]:
                            best = (score, sc, (cx, cy, place_a[2], math.degrees(rot) % 360.0),
                                    dict(span_a=k, span_b=m, moved=moved))
    if best is None:
        raise ValueError("no fit found: put dome B overlapping dome A in the direction you want")
    _, sc, place, info = best
    info["turn"] = (place[3] - place_b[3] + 180.0) % 360.0 - 180.0
    return sc, place, info
