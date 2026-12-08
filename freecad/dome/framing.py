"""Panel framing, sheathing, glazing and connectors as convex solids (pure Python).

Model: every triangle is a panel with its own frame of three boards on edge,
so each inner dome edge carries two boards side by side, one from each panel.
That is how this workbench reads the "double wooden frame" of a modern
example, the BESS DOME (ダブルの木製フレーム, bess-dome.com/product.html),
which publishes no drawing of it.

Every part is the intersection of half-spaces ``n . x <= d``, so it is exact
and convex. Two rules keep parts apart without any boolean operation:

* Panels meet on radial planes, the plane through a dome edge and the sphere
  centre. Each panel's frame, sheathing and glass stay inside its own cone
  from the centre, so parts of neighbouring panels can touch but never
  overlap. Edges of one class between panels of the same shapes get the same
  boards, which keeps the cut list short.
* Inside one panel the three boards meet in mitres on the plane through the
  sphere centre and the corner that halves the two boards' radial planes.
* The board on a floor edge is a sole plate: it lies flat on the floor (its
  mating plane is the floor, not the radial plane), and sole plates meet at
  each floor corner on the vertical plane that halves the corner. Every other
  part of that panel stays above the floor edge's radial plane, which leaves
  the sole plates the strip along the floor to themselves.

Why not simply partition from one point at the floor: then every floor edge's
plane is the floor and the cones close by themselves, but planes through a
point 1.7 m below the sphere centre tilt against the upper panels and the rip
bevels spread from 0 to 33 degrees (36 board types against 14).

"""

import math
from dataclasses import dataclass

from . import vec as V

EPS = 1e-6


@dataclass
class FrameParams:
    thickness: float = 38.0    # board thickness, in the panel plane (2x = 38 mm)
    depth: float = 140.0       # board depth, square to the panel (2x6 = 140, 2x10 = 235)
    sheathing: float = 12.0    # exterior panel sheathing
    glass: float = 24.0        # double glazed unit
    hub_radius: float = 110.0  # connector plate, centre to corner
    hub_thickness: float = 9.0


LUMBER = {"2x6 (38 x 140)": (38.0, 140.0), "2x10 (38 x 235)": (38.0, 235.0),
          "2x4 (38 x 89)": (38.0, 89.0), "2x8 (38 x 184)": (38.0, 184.0)}


class Plane:
    """Half-space n . x <= d (n unit)."""

    __slots__ = ("n", "d")

    def __init__(self, n, d):
        self.n, self.d = n, d

    def inside(self, p, eps=EPS):
        return V.dot(self.n, p) <= self.d + eps

    def flipped(self, offset=0.0):
        """The opposite half-space, n . x >= d - offset: its boundary moved
        ``offset`` into the original half-space."""
        return Plane(V.mul(self.n, -1), -self.d + offset)

    def __repr__(self):
        return f"Plane({self.n}, {self.d:.3f})"


def plane_through(p, n):
    """Half-space n . x <= n . p."""
    n = V.unit(n)
    return Plane(n, V.dot(n, p))


class Poly:
    """A convex polyhedron: vertices and faces (index loops, outward CCW)."""

    def __init__(self, verts, faces, planes):
        self.verts, self.faces, self.planes = verts, faces, planes

    @property
    def volume(self):
        c = V.centroid(self.verts)
        vol = 0.0
        for f in self.faces:
            a = self.verts[f[0]]
            for i in range(1, len(f) - 1):
                b, cc = self.verts[f[i]], self.verts[f[i + 1]]
                vol += V.dot(V.sub(a, c), V.cross(V.sub(b, c), V.sub(cc, c))) / 6
        return vol

    def extent(self, u):
        ps = [V.dot(p, u) for p in self.verts]
        return max(ps) - min(ps)


def convex(planes, tag=None):
    """Convex polyhedron from half-spaces; None if empty or flat."""
    planes = list(planes)
    pts = []
    n = len(planes)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, c = planes[i], planes[j], planes[k]
                p = V.solve3((a.n, b.n, c.n), (a.d, b.d, c.d))
                if p is None:
                    continue
                if all(pl.inside(p, 1e-6) for pl in planes):
                    if not any(V.dist(p, q) < 1e-5 for q in pts):
                        pts.append(p)
    if len(pts) < 4:
        return None
    faces, used = [], []
    for pl in planes:
        on = [i for i, p in enumerate(pts) if abs(V.dot(pl.n, p) - pl.d) < 1e-5]
        if len(on) < 3 or set(on) in used:
            continue
        used.append(set(on))
        c = V.centroid([pts[i] for i in on])
        u = V.unit(V.sub(pts[on[0]], c))
        w = V.cross(pl.n, u)
        on.sort(key=lambda i: math.atan2(V.dot(V.sub(pts[i], c), w), V.dot(V.sub(pts[i], c), u)))
        faces.append(on)
    poly = Poly(pts, faces, planes)
    if poly.volume < 1e-3:
        return None
    poly.tag = tag
    return poly


# ---------------------------------------------------------------- planes of a dome

class Panels:
    """All panel planes of a dome, computed once."""

    def __init__(self, dome, fp=None):
        self.dome, self.fp = dome, fp or FrameParams()
        d = dome
        self.outer = []   # per face: Plane (outward normal, through the face)
        for f in range(len(d.faces)):
            n = d.face_normal(f)
            self.outer.append(plane_through(d.verts[d.faces[f][0]], n))
        self.floor = Plane((0.0, 0.0, -1.0), -d.z_floor)   # z >= z_floor
        self._mating, self._radial = {}, {}

    def is_floor_edge(self, e):
        d = self.dome
        a, b = d.verts[e[0]], d.verts[e[1]]
        return (len(d.edge_faces[e]) == 1 and abs(a[2] - d.z_floor) < 1e-6
                and abs(b[2] - d.z_floor) < 1e-6)

    def radial(self, f, e):
        """Half-space on face f's side of the plane through edge e and the centre."""
        key = (f, e)
        if key not in self._radial:
            d = self.dome
            a, b = d.verts[e[0]], d.verts[e[1]]
            n = V.unit(V.cross(a, b))
            if V.dot(n, d.face_centroid(f)) > 0:
                n = V.mul(n, -1)
            self._radial[key] = Plane(n, 0.0)
        return self._radial[key]

    def mating(self, f, e):
        """The plane face f's board on edge e lies against: the floor for a
        floor edge, the radial plane otherwise."""
        return self.floor if self.is_floor_edge(e) else self.radial(f, e)

    def corner_plane(self, f, e, v):
        """At floor hub v, the vertical plane halving the floor corner, on the
        side of floor edge e."""
        d = self.dome
        w = [x for x in d.boundary_edges() if v in x and x != e][0]
        p = d.verts[v]
        q1 = d.verts[e[0] if e[1] == v else e[1]]
        q2 = d.verts[w[0] if w[1] == v else w[1]]
        u1 = V.unit((q1[0] - p[0], q1[1] - p[1], 0.0))
        u2 = V.unit((q2[0] - p[0], q2[1] - p[1], 0.0))
        n = V.unit(V.sub(u2, u1))                 # points from e's side to w's side
        return plane_through(p, n)

    def face_edges(self, f):
        t = self.dome.faces[f]
        return [(min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3])) for i in range(3)]

    def cone(self, f):
        """The panel's cone from the sphere centre, cut off at the floor."""
        return [self.radial(f, e) for e in self.face_edges(f)] + [self.floor]

    # ------------------------------------------------------------ parts

    def board(self, f, e):
        """The frame board of face f along edge e."""
        fp = self.fp
        out = self.outer[f]
        inner = out.flipped(fp.depth)                # n . x >= d - depth
        m = self.mating(f, e)
        slab = m.flipped(fp.thickness)               # within thickness of the mating plane
        planes = [out, inner, m, slab, self.floor]
        others = [x for x in self.face_edges(f) if x != e]
        planes += [self.radial(f, x) for x in others]
        if self.is_floor_edge(e):
            planes += [self.corner_plane(f, e, v) for v in e]
        else:
            planes.append(self.radial(f, e))
        # Mitres: at each end vertex, halve the angle with the other board there.
        for v in e:
            e2 = [x for x in others if v in x][0]
            m2 = self.mating(f, e2)
            n = V.sub(m.n, m2.n)                     # keep the side nearer m than m2
            ln = V.length(n)
            if ln < 1e-9:
                continue
            planes.append(Plane(V.mul(n, -1 / ln), (m2.d - m.d) / ln))
        return convex(planes, tag=("board", f, e))

    def sheathing(self, f):
        out = self.outer[f]
        return convex([out.flipped(), Plane(out.n, out.d + self.fp.sheathing), self.floor] + self.cone(f),
                      tag=("sheathing", f))

    def glass(self, f):
        """A glazed unit filling the opening inside the frame, flush with the outside."""
        out = self.outer[f]
        planes = [out, out.flipped(self.fp.glass)] + self.cone(f)
        for e in self.face_edges(f):
            m = self.mating(f, e)
            planes.append(Plane(m.n, m.d - self.fp.thickness))
        return convex(planes, tag=("glass", f))

    def hub(self, v):
        """Connector plate inside the frame at vertex v: a regular polygon square to
        the hub axis, set in just far enough to clear every board's inner face.
        Real connector designs are not published; this stands in for one."""
        fp, d = self.fp, self.dome
        p = d.verts[v]
        if abs(p[2] - d.z_floor) < 1e-6:
            return None                                # floor hubs sit on the sill
        axis = V.unit(p)
        faces = d.faces_at(v)
        r = fp.hub_radius
        nb = [e[0] if e[1] == v else e[1] for e in d.edges if v in e]

        def plate(centre_out):
            centre_in = V.sub(centre_out, V.mul(axis, fp.hub_thickness))
            planes = [plane_through(centre_out, axis), plane_through(centre_in, V.mul(axis, -1))]
            apo = r * math.cos(math.pi / len(nb))
            # Sides square to the directions of the struts leaving this hub.
            for j in nb:
                u = V.sub(d.verts[j], p)
                u = V.unit(V.sub(u, V.mul(axis, V.dot(u, axis))))
                planes.append(plane_through(V.add(centre_out, V.mul(u, apo)), u))
            return planes

        # Build it at the hub point, then sink it along the axis until every
        # corner clears every board's inner face (struts are not evenly spaced,
        # so the corners are not all at r).
        trial = convex(plate(p))
        s = 0.0
        for f in faces:
            o = self.outer[f]
            ca = V.dot(o.n, axis)
            for q in trial.verts:
                s = max(s, (V.dot(o.n, q) - (o.d - fp.depth)) / ca)
        planes = plate(V.sub(p, V.mul(axis, s)))
        return convex(planes, tag=("hub", v))

    def inner_planes(self):
        """Half-spaces whose intersection is the clear space inside the frame."""
        return [Plane(o.n, o.d - self.fp.depth) for o in self.outer] + [self.floor]


# ---------------------------------------------------------------- cut list numbers

def board_cuts(panels, f, e):
    """Saw settings for one board: length, rip bevel and both end cuts (degrees)."""
    d = panels.dome
    poly = panels.board(f, e)
    a, b = d.verts[e[0]], d.verts[e[1]]
    u = V.unit(V.sub(b, a))
    n = panels.outer[f].n
    s = V.cross(n, u)
    if V.dot(s, V.sub(d.face_centroid(f), a)) < 0:
        s = V.mul(s, -1)
    m = panels.mating(f, e)
    bevel = math.degrees(math.asin(max(-1.0, min(1.0, abs(V.dot(m.n, n))))))
    ends = []
    for pl in poly.planes[-2:]:
        q = pl.n
        mitre = math.degrees(math.atan2(abs(V.dot(q, s)), abs(V.dot(q, u))))
        tilt = math.degrees(math.asin(max(-1.0, min(1.0, abs(V.dot(q, n))))))
        ends.append((round(mitre, 1), round(tilt, 1)))
    return {"length": poly.extent(u), "bevel": bevel, "ends": ends,
            "edge": d.edge_class[e], "face": d.face_class[f]}


def dihedral(panels, e):
    """Angle between the two panels at an edge (180 = flat), degrees."""
    fs = panels.dome.edge_faces[e]
    if len(fs) != 2:
        return None
    n1, n2 = panels.outer[fs[0]].n, panels.outer[fs[1]].n
    return 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, V.dot(n1, n2)))))
