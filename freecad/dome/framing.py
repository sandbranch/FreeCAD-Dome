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

A board is what one rip makes of a stock board: the mating face is ripped at
the bevel, the back face stays square to the panel, and the board keeps its
full thickness at the outside face. The inside edge gets thinner by
``depth * tan(bevel)``, and the cut list says how thin.

Connections (``FrameParams.connection``):

* ``tube hubs``: a steel tube along each hub's axis with a flat arm welded on
  for every edge; the two boards of an edge are bolted to their arm with two
  bolts. This is the connector of R.C.CORE's patents for their dome house
  (JP2007291730A, JPH06240760A). Boards stop short of the tube.
* ``hub plates``: a steel plate inside each hub, boards mitred to the corner.
* ``bolted panels``: no hub; the two boards of every edge are bolted to each
  other along the edge.
* ``none``.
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
    connection: str = "tube hubs"   # "tube hubs", "hub plates", "bolted panels" or "none"
    tube_diameter: float = 114.3    # hub tube (shown solid)
    tube_gap: float = 10.0          # board ends clear of the tube by this much
    arm_thickness: float = 9.0
    arm_length: float = 260.0       # beyond the board end
    arm_clear: float = 40.0         # arms stop this far below the outside face (clear of glass)
    bolt_diameter: float = 12.0
    head: float = 8.0               # bolt head and washer, height
    nut: float = 10.0               # nut and washer, height
    washer: float = 24.0            # head, nut and washer diameter
    bolt_spacing: float = 600.0     # bolted panels: most between bolts
    bolt_end: float = 150.0         # bolted panels: first bolt from the hub
    insulation: float = 20.0        # insulation held back this far from the boards (room for hardware)
    mating: str = "bisector"        # inner edges: "bisector" of the two panels or "radial" plane
    rip: str = "auto"               # "bevel": rip every mating face; "square": no rip, a V gap;
                                    # "auto": rip each board whose thin edge keeps rip_min
    rip_min: float = 0.4            # auto: least thin edge, as a fraction of thickness


CONNECTIONS = ("tube hubs", "hub plates", "bolted panels", "none")
RIPS = ("auto", "bevel", "square")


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
    """Convex polyhedron from half-spaces; None if empty, flat or unbounded.

    Starts from a large cube and clips it by each half-space in turn, keeping
    for every vertex the set of planes through it (an edge joins two vertices
    that share two planes)."""
    planes = list(planes)
    L = 1e7
    cube = [Plane((1.0, 0.0, 0.0), L), Plane((-1.0, 0.0, 0.0), L), Plane((0.0, 1.0, 0.0), L),
            Plane((0.0, -1.0, 0.0), L), Plane((0.0, 0.0, 1.0), L), Plane((0.0, 0.0, -1.0), L)]
    verts = []
    for sx in (0, 1):
        for sy in (2, 3):
            for sz in (4, 5):
                p = (L if sx == 0 else -L, L if sy == 2 else -L, L if sz == 4 else -L)
                verts.append((p, frozenset((-1 - sx, -1 - sy, -1 - sz))))
    eps = 1e-7
    # A plane given twice would make every pair of vertices on its face share
    # "two" planes and look like an edge: clip by each distinct plane once.
    alias = {}
    for i, pl in enumerate(planes):
        for j in range(i):
            q = planes[j]
            if j not in alias and abs(pl.d - q.d) < 1e-9 * max(1.0, abs(q.d)) + 1e-9 and \
                    abs(pl.n[0] - q.n[0]) + abs(pl.n[1] - q.n[1]) + abs(pl.n[2] - q.n[2]) < 1e-12:
                alias[i] = j
                break
    for i, pl in enumerate(planes):
        if i in alias:
            continue
        n, d = pl.n, pl.d
        vals = [n[0] * p[0] + n[1] * p[1] + n[2] * p[2] - d for p, _ in verts]
        if all(v <= eps for v in vals):
            verts = [(p, S | {i}) if abs(v) <= eps else (p, S) for (p, S), v in zip(verts, vals)]
            continue
        if all(v >= -eps for v in vals):
            return None
        new = []
        for (p, S), v in zip(verts, vals):
            if v <= eps:
                new.append((p, S | {i} if v >= -eps else S))
        m = len(verts)
        for a in range(m):
            va = vals[a]
            if va >= -eps:
                continue
            pa, Sa = verts[a]
            for b in range(m):
                vb = vals[b]
                if vb <= eps:
                    continue
                pb, Sb = verts[b]
                common = Sa & Sb
                if len(common) < 2:
                    continue
                t = va / (va - vb)
                q = (pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), pa[2] + t * (pb[2] - pa[2]))
                # Exactly, from the new plane and two through the edge (the
                # interpolation above loses precision on edges out at the cube).
                cl = sorted(common)
                for x in range(len(cl)):
                    for y in range(x + 1, len(cl)):
                        A = cube[-1 - cl[x]] if cl[x] < 0 else planes[cl[x]]
                        B = cube[-1 - cl[y]] if cl[y] < 0 else planes[cl[y]]
                        r = V.solve3((A.n, B.n, n), (A.d, B.d, d))
                        if r is not None and V.length(V.cross(V.cross(A.n, B.n), n)) > 1e-6 or \
                                (r is not None and abs(V.dot(V.cross(A.n, B.n), n)) > 1e-3):
                            q = r
                            break
                    else:
                        continue
                    break
                new.append((q, common | {i}))
        # Merge duplicates (several edges can meet the plane at one point).
        merged = []
        for p, S in new:
            for k, (q, T) in enumerate(merged):
                if abs(p[0] - q[0]) < 1e-6 and abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6:
                    merged[k] = (q, T | S)
                    break
            else:
                merged.append((p, S))
        verts = merged
        if len(verts) < 4:
            return None
    if any(min(S) < 0 and any(x < 0 for x in S) for _, S in verts if any(x < 0 for x in S)):
        return None                                   # the cube still bounds it: unbounded
    pts = [p for p, _ in verts]
    sets = [S for _, S in verts]
    faces, used = [], []
    for k, pl in enumerate(planes):
        kk = alias.get(k, k)
        on = [i for i, S in enumerate(sets) if kk in S]
        if len(on) < 3 or set(on) in used:
            continue
        used.append(set(on))
        c = V.centroid([pts[i] for i in on])
        u = V.unit(V.sub(pts[on[0]], c)) if V.length(V.sub(pts[on[0]], c)) > 1e-12 else (1.0, 0.0, 0.0)
        w = V.cross(pl.n, u)
        on.sort(key=lambda i: math.atan2(V.dot(V.sub(pts[i], c), w), V.dot(V.sub(pts[i], c), u)))
        faces.append(on)
    poly = Poly(pts, faces, planes)
    if poly.volume < 1e-3:
        return None
    poly.tag = tag
    return poly


def convex_slow(planes, tag=None):
    """The original plane-triple version of ``convex``, kept as the reference
    the clipping version is tested against."""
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


def prism_planes(c, axis, r, n):
    """Side planes of an n-sided prism around the line through c along axis,
    circumradius r (no end planes)."""
    axis = V.unit(axis)
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = V.unit(V.sub(ref, V.mul(axis, V.dot(ref, axis))))
    e2 = V.cross(axis, e1)
    apo = r * math.cos(math.pi / n)
    out = []
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        nn = V.add(V.mul(e1, math.cos(t)), V.mul(e2, math.sin(t)))
        out.append(Plane(nn, V.dot(nn, c) + apo))
    return out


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
        # z >= z_floor; a whole sphere has no floor, so its plane goes far below.
        zf = d.z_floor - (4 * d.params.radius if d.closed else 0.0)
        self.floor = Plane((0.0, 0.0, -1.0), -zf)
        self.base = set(d.base)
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

    def bisector(self, f, e):
        """Half-space on face f's side of the plane through edge e that halves
        the angle between the two panels: both boards get the same bevel, half
        the dihedral."""
        key = ("b", f, e)
        if key not in self._radial:
            d = self.dome
            g = [x for x in d.edge_faces[e] if x != f][0]
            n = V.unit(V.sub(self.outer[f].n, self.outer[g].n))
            a = d.verts[e[0]]
            if V.dot(n, V.sub(d.face_centroid(f), a)) > 0:
                n = V.mul(n, -1)
            self._radial[key] = Plane(n, V.dot(n, a))
        return self._radial[key]

    def mating(self, f, e):
        """The plane face f's board on edge e lies against: the floor for a
        floor edge; otherwise the bisector of the two panels, or the radial
        plane. The bisector is only used where boards stop short of the hubs
        (tube hubs): right at a hub, bisectors do not split the panels cleanly."""
        if self.is_floor_edge(e):
            return self.floor
        if len(self.dome.edge_faces[e]) == 2 and self.fp.mating == "bisector" and self.tubes:
            return self.bisector(f, e)
        return self.radial(f, e)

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

    def inward(self, f, e):
        """Unit vector in face f's plane, square to edge e, into the panel."""
        d = self.dome
        a, b = d.verts[e[0]], d.verts[e[1]]
        sv = V.unit(V.cross(self.outer[f].n, V.sub(b, a)))
        if V.dot(sv, V.sub(d.face_centroid(f), a)) < 0:
            sv = V.mul(sv, -1)
        return sv

    def back(self, f, e, extra=0.0):
        """Half-space up to the back face of face f's board on edge e: square to
        the panel, ``thickness`` (plus ``extra``) in from the edge line."""
        sv = self.inward(f, e)
        return Plane(sv, V.dot(sv, self.dome.verts[e[0]]) + self._front(f, e) + self.fp.thickness
                     - (max(0.0, self._widening(f, e)) if self.ripped(f, e) else 0.0) + extra)

    def _front(self, f, e):
        """Square boards: how far in from the edge line the board's front face
        stands, so the whole board stays on its own side of the mating plane."""
        if self.ripped(f, e):
            return 0.0
        return max(0.0, -self._widening(f, e))

    def ripped(self, f, e):
        """Whether face f's board on edge e is ripped at the bevel (else square).
        Either way the board stays on its own side of the mating plane, so a
        ripped and a square board can share an edge."""
        rip = self.fp.rip
        if rip == "square":
            return False
        if rip == "bevel":
            return True
        return self.fp.thickness - abs(self._widening(f, e)) >= self.fp.rip_min * self.fp.thickness - 1e-9

    def front(self, f, e):
        """Square boards: the half-space behind the board's square front face."""
        sv = self.inward(f, e)
        return Plane(V.mul(sv, -1), -(V.dot(sv, self.dome.verts[e[0]]) + self._front(f, e)))

    def _widening(self, f, e):
        """How much wider than at the outside face a board would be at the inside
        face, if its mating face leans outward (then the back face moves in, so
        the board still comes from stock of ``thickness``)."""
        key = ("w", f, e)
        if key not in self._radial:
            d, fp = self.dome, self.fp
            a = d.verts[e[0]]
            sv = self.inward(f, e)
            m = self.mating(f, e)
            p0 = V.sub(a, V.mul(self.outer[f].n, fp.depth))
            den = V.dot(m.n, sv)
            k = 0.0 if abs(den) < 1e-12 else (m.d - V.dot(m.n, p0)) / den
            self._radial[key] = -k
        return self._radial[key]

    def hub_axis(self, v):
        """Square to the shell: radial, and horizontal at a floor hub (whose
        tube the floor cuts flat; the anchor bolt goes down through it)."""
        p = self.dome.verts[v]
        if v in self.base:
            return V.unit((p[0], p[1], 0.0))
        return V.unit(p)

    @property
    def tubes(self):
        return self.fp.connection == "tube hubs"

    def tube_radius(self):
        """Circumradius of the 24-sided prism standing in for the tube."""
        return self.fp.tube_diameter / 2 / math.cos(math.pi / 24)

    def along(self, v, e):
        """Unit direction square to the hub axis at v, towards the far end of edge e."""
        d = self.dome
        a = self.hub_axis(v)
        o = e[0] if e[1] == v else e[1]
        u = V.sub(d.verts[o], d.verts[v])
        return V.unit(V.sub(u, V.mul(a, V.dot(u, a))))

    def cutback(self, v, e, extra=0.0):
        """Half-space beyond the tube at hub v, for the boards on edge e: past
        the tube, and past the mitres of both boards at this hub, so each board
        end is one straight cut (in sharp corners the mitre reaches further out
        than the tube)."""
        w = self.along(v, e)
        c = self.board_end(v, e) + extra
        return Plane(V.mul(w, -1), -(V.dot(w, self.dome.verts[v]) + c))

    def board_end(self, v, e):
        """Distance from the hub axis (along ``along``) where the boards of edge
        e stop at hub v."""
        key = ("end", v, e)
        if key in self._radial:
            return self._radial[key]
        c = self.tube_radius() + self.fp.tube_gap
        w = self.along(v, e)
        p = self.dome.verts[v]
        for f in self.dome.edge_faces[e]:
            poly = self._board_planes_poly(f, e, cut=False)
            if poly is None:
                continue
            mit = self._mitre(f, e, v)
            if mit is None:
                continue
            for q in poly.verts:
                if abs(V.dot(mit.n, q) - mit.d) < 1e-6:
                    c = max(c, V.dot(w, V.sub(q, p)) + 5.0)
        self._radial[key] = c
        return c

    def face_edges(self, f):
        t = self.dome.faces[f]
        n = len(t)
        return [(min(t[i], t[(i + 1) % n]), max(t[i], t[(i + 1) % n])) for i in range(n)]

    def cone(self, f):
        """The panel's cone from the sphere centre, cut off at the floor."""
        return [self.radial(f, e) for e in self.face_edges(f)] + [self.floor]

    # ------------------------------------------------------------ parts

    def _mitre(self, f, e, v):
        """The mitre plane of face f's board on edge e at its end v."""
        others = [x for x in self.face_edges(f) if x != e]
        m = self.mating(f, e)
        e2 = [x for x in others if v in x][0]
        m2 = self.mating(f, e2)
        n = V.sub(m.n, m2.n)                         # keep the side nearer m than m2
        ln = V.length(n)
        if ln < 1e-9:
            return None
        return Plane(V.mul(n, -1 / ln), (m2.d - m.d) / ln)

    def board(self, f, e):
        """The frame board of face f along edge e."""
        return self._board_planes_poly(f, e, cut=self.tubes)

    def _board_planes_poly(self, f, e, cut):
        fp = self.fp
        out = self.outer[f]
        inner = out.flipped(fp.depth)                # n . x >= d - depth
        m = self.mating(f, e)
        planes = [out, inner, m, self.back(f, e), self.floor]
        if not self.ripped(f, e):
            planes.append(self.front(f, e))
        others = [x for x in self.face_edges(f) if x != e]
        planes += [self.radial(f, x) for x in others]
        if self.is_floor_edge(e):
            planes += [self.corner_plane(f, e, v) for v in e]
        # Mitres: at each end vertex, halve the angle with the other board there.
        for v in e:
            mit = self._mitre(f, e, v)
            if mit is not None:
                planes.append(mit)
        if cut:
            for v in e:
                # Where the panel's other board's arm needs this corner to
                # reach its tube, this board stops short of the arm: the same
                # straight end cut (still a mitre saw cut), further out.
                extra = 0.0
                e2 = [x for x in self.face_edges(f) if v in x and x != e][0]
                if self.owner(e2) == f and self.arm_blocked(v, e2):
                    arm = self.arm(v, e2)
                    hit = convex(planes + [self.cutback(v, e)] + arm.planes) if arm is not None else None
                    if hit is not None:
                        w, p = self.along(v, e), self.dome.verts[v]
                        reach = max(V.dot(w, V.sub(x, p)) for x in hit.verts)
                        extra = max(0.0, reach - self.board_end(v, e)) + 0.5
                planes.append(self.cutback(v, e, extra))
        return convex(planes, tag=("board", f, e))

    def thin_edge(self, f, e):
        """The board's thickness at its thin edge (the rip takes it from there)."""
        if not self.ripped(f, e):
            return self.fp.thickness
        return self.fp.thickness - abs(self._widening(f, e))

    def sheathing(self, f):
        out = self.outer[f]
        return convex([out.flipped(), Plane(out.n, out.d + self.fp.sheathing), self.floor] + self.cone(f),
                      tag=("sheathing", f))

    def glass(self, f):
        """A glazed unit filling the opening inside the frame, flush with the outside."""
        out = self.outer[f]
        planes = [out, out.flipped(self.fp.glass)] + self.cone(f)
        planes += [self.back(f, e).flipped() for e in self.face_edges(f)] + self.corner_clear(f)
        return convex(planes, tag=("glass", f))

    def insulation(self, f):
        """Insulation filling the panel between its boards, under the sheathing,
        held back from the boards by ``FrameParams.insulation``."""
        out = self.outer[f]
        planes = [out, out.flipped(self.fp.depth)] + self.cone(f)
        planes += [self.back(f, e, self.fp.insulation).flipped() for e in self.face_edges(f)]
        planes += self.corner_clear(f)
        return convex(planes, tag=("insulation", f))

    def hub(self, v):
        """Connector plate inside the frame at vertex v: a regular polygon square to
        the hub axis, set in just far enough to clear every board's inner face.
        Real connector designs are not published; this stands in for one."""
        fp, d = self.fp, self.dome
        p = d.verts[v]
        if v in self.base:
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

    def _faces_planes(self, v):
        """Below every outside face at hub v and above every inside face."""
        d, fp = self.dome, self.fp
        out = []
        for f in d.faces_at(v):
            o = self.outer[f]
            out += [o, o.flipped(fp.depth)]
        return out

    def tube(self, v):
        """The hub tube: a 24-sided prism along the hub axis, inside the frame
        layer (under every outside face and over every inside face at the hub)."""
        d = self.dome
        p = d.verts[v]
        a = self.hub_axis(v)
        planes = prism_planes(p, a, self.tube_radius(), 24) + self._faces_planes(v) + [self.floor]
        return convex(planes, tag=("tube", v))

    def owner(self, e):
        """The panel whose bay holds an edge's arm, bolt heads and so on."""
        return self.dome.edge_faces[e][0]

    def _arm_planes(self, v, e):
        """The arm's planes, and the two that keep it clear of the panel's
        other board at this hub (the mitred corner)."""
        d, fp = self.dome, self.fp
        f = self.owner(e)
        out = self.outer[f]
        w = self.along(v, e)
        p = d.verts[v]
        r0 = self.tube_radius()
        planes = [Plane(out.n, out.d - fp.arm_clear), out.flipped(fp.depth),
                  self.back(f, e).flipped(), self.back(f, e, fp.arm_thickness),
                  Plane(V.mul(w, -1), -(V.dot(w, p) + r0)),
                  Plane(w, V.dot(w, p) + self._arm_reach(v, e)), self.floor] + self.cone(f)
        # In its own half of the edge (the other hub's arm has the other half).
        o = e[0] if e[1] == v else e[1]
        ue = V.unit(V.sub(d.verts[o], p))
        mid = V.mul(V.add(p, d.verts[o]), 0.5)
        planes.append(Plane(ue, V.dot(ue, mid) - 2.0))
        e2 = [x for x in self.face_edges(f) if v in x and x != e][0]
        clear = [self.back(f, e2).flipped()]
        b1, b2 = self.back(f, e), self.back(f, e2)
        nn = V.sub(b1.n, b2.n)
        ln = V.length(nn)
        if ln > 1e-9:
            clear.append(Plane(V.mul(nn, 1 / ln), (b1.d - b2.d) / ln))
        return planes, clear

    def arm_blocked(self, v, e):
        """True where the panel's other board, mitred in a sharp corner, stands
        between the arm and the tube. That board's end cut then moves out past
        the arm (`_board_planes_poly`) and the arm runs on to the tube."""
        if not self.tubes or len(self.dome.edge_faces[e]) != 2:
            return False         # no arm on a floor edge
        key = (v, e)
        cache = self.__dict__.setdefault("_blocked", {})
        if key not in cache:
            planes, clear = self._arm_planes(v, e)
            q = convex(planes + clear)
            w, p = self.along(v, e), self.dome.verts[v]
            cache[key] = q is not None and \
                min(V.dot(V.sub(x, p), w) for x in q.verts) > self.tube_radius() + 1e-6
        return cache[key]

    def arm(self, v, e):
        """The flat arm welded to the tube at hub v for edge e: against the back
        face of the owner panel's board, from the tube to ``arm_length`` past
        the board end, clear of the glass layer. Tube and arms are one
        weldment (fused in FreeCAD)."""
        d = self.dome
        planes, clear = self._arm_planes(v, e)
        if not self.arm_blocked(v, e):
            planes += clear
        first = convex(planes, tag=("arm", v, e))
        if first is None:
            return None
        # The arm stands beside the edge line (against the board), where the
        # round tube's wall is nearer the axis than its circumradius: bring
        # its inner end in to the wall at its widest side offset, so the arm
        # is welded along its whole end (it stopped short by up to ~25 mm).
        w, p, r0 = self.along(v, e), d.verts[v], self.tube_radius()
        a = self.hub_axis(v)
        side = V.unit(V.cross(a, w))
        near = min(V.dot(V.sub(q, p), w) for q in first.verts)
        ends = [q for q in first.verts if V.dot(V.sub(q, p), w) < near + 1e-6]
        s_max = max(abs(V.dot(V.sub(q, p), side)) for q in ends)
        r_in = r0 * math.cos(math.pi / 24)
        if near > r0 + 1e-6 or s_max >= r_in:
            return first
        root = math.sqrt(r_in * r_in - s_max * s_max) - 1.0
        planes[4] = Plane(V.mul(w, -1), -(V.dot(w, p) + root))
        return convex(planes, tag=("arm", v, e))

    def _arm_reach(self, v, e):
        """How far the arm reaches from the hub axis: past its second bolt by
        the bolt end distance, and at least ``arm_length`` past the board end."""
        d, fp = self.dome, self.fp
        o = e[0] if e[1] == v else e[1]
        u = V.unit(V.sub(d.verts[o], d.verts[v]))
        cu = abs(V.dot(self.along(v, e), u))
        x2 = self.second_bolt(v, e)
        half = V.dist(d.verts[v], d.verts[o]) / 2 - 5.0
        return min(max(self.board_end(v, e) + fp.arm_length, (x2 + 50.0) * cu), half * cu)

    def second_bolt(self, v, e):
        """The arm's second bolt, 120 mm past the first, but in its own half of
        the edge (short edges get their bolts closer together)."""
        d = self.dome
        o = e[0] if e[1] == v else e[1]
        half = V.dist(d.verts[v], d.verts[o]) / 2
        x1 = self.first_bolt(v, e)
        x2 = max(x1, min(x1 + 120.0, half - 60.0))
        if x2 - x1 < self.fp.washer + 10.0:
            return x1        # too short for two: one bolt (the edges a flat cut makes at a sill)
        return x2

    def corner_clear(self, f):
        """Half-spaces keeping a panel's bay clear of the hub tubes."""
        if not self.tubes:
            return []
        d = self.dome
        out = []
        c = self.tube_radius() + self.fp.tube_gap
        for v in d.faces[f]:
            es = [e for e in self.face_edges(f) if v in e]
            w = V.unit(V.add(self.along(v, es[0]), self.along(v, es[1])))
            out.append(Plane(V.mul(w, -1), -(V.dot(w, d.verts[v]) + c)))
        return out

    def bolt_points(self, e):
        """Bolt centres on an inner edge: (point on the edge line, owner face)."""
        d, fp = self.dome, self.fp
        if len(d.edge_faces[e]) != 2:
            return []
        a, b = d.verts[e[0]], d.verts[e[1]]
        u = V.unit(V.sub(b, a))
        L = V.dist(a, b)
        if self.tubes:
            xs = []
            for v in e:
                x1, x2 = self.first_bolt(v, e), self.second_bolt(v, e)
                for x in sorted({x1, x2}):
                    xs.append(x if v == e[0] else L - x)
        elif fp.connection == "bolted panels":
            x0, x1 = self.first_bolt(e[0], e), L - self.first_bolt(e[1], e)
            span = x1 - x0
            if span <= 0:
                xs = [L / 2]
            else:
                k = max(1, math.ceil(span / fp.bolt_spacing - 1e-9))
                xs = [x0 + span * i / k for i in range(k + 1)]
        else:
            return []
        # Bolts closer than a washer and 10 mm (both hubs' bolts on an edge
        # a flat cut made short) become one.
        merged = []
        for x in sorted(xs):
            if merged and x - merged[-1][-1] < fp.washer + 10.0:
                merged[-1].append(x)
            else:
                merged.append([x])
        xs = [sum(g) / len(g) for g in merged]
        return [V.add(a, V.mul(u, x)) for x in xs]

    def _bolt_centre(self, e, p):
        fp = self.fp
        n0 = self.outer[self.owner(e)].n
        # Halfway down the room under the glass (and under the arm's top edge).
        depth = (fp.depth + fp.arm_clear) / 2 if self.tubes else (fp.depth + fp.glass + 6.0) / 2
        return V.sub(p, V.mul(n0, depth))

    def bolt_axis(self, e):
        """Square to the plane the two boards meet on, pointing into the owner
        panel: the tilt between the panels is shared by both sides."""
        f0 = self.owner(e)
        return V.mul(self.mating(f0, e).n, -1)

    def _hardware_centres(self, e, p):
        """Centres of the head and the nut of a bolt at point p of edge e."""
        d, fp = self.dome, self.fp
        f0, f1 = d.edge_faces[e]
        s0, s1 = self.inward(f0, e), self.inward(f1, e)
        c = self._bolt_centre(e, p)
        ax = self.bolt_axis(e)
        near = self.back(f0, e, fp.arm_thickness if self.tubes else 0.0).d
        far = self.back(f1, e).d
        head = V.add(c, V.mul(ax, (near + fp.head / 2 - V.dot(s0, c)) / V.dot(s0, ax)))
        nut = V.add(c, V.mul(ax, (far + fp.nut / 2 - V.dot(s1, c)) / V.dot(s1, ax)))
        return head, nut

    def first_bolt(self, v, e):
        """Distance from hub v along edge e to the first of an arm's two bolts:
        50 mm past the board end, or further where the bay corner is sharp, so
        that heads and nuts clear the panels' other boards at this hub."""
        key = ("fb", v, e)
        if key in self._radial:
            return self._radial[key]
        d, fp = self.dome, self.fp
        o = e[0] if e[1] == v else e[1]
        a, b = d.verts[v], d.verts[o]
        u = V.unit(V.sub(b, a))
        if self.tubes:
            cu = abs(V.dot(self.along(v, e), u))
            x = (self.board_end(v, e) + 50.0) / cu
            need = fp.washer / 2 + 5.0 + fp.arm_thickness + max(fp.head, fp.nut)
        else:
            x = fp.bolt_end
            need = fp.washer / 2 + 5.0 + max(fp.head, fp.nut)
        for _ in range(200):
            ok = True
            for c in self._hardware_centres(e, V.add(a, V.mul(u, x))):
                for f in d.edge_faces[e]:
                    e2 = [y for y in self.face_edges(f) if v in y and y != e][0]
                    bk = self.back(f, e2)
                    if V.dot(bk.n, c) - bk.d < need:
                        ok = False
            if ok:
                break
            x += 5.0
        self._radial[key] = x
        return x

    def bolts(self, e):
        """Shank, head and nut of every bolt on edge e, as convex parts. The
        shank passes through the boards (and the arm), which get holes."""
        d, fp = self.dome, self.fp
        pts = self.bolt_points(e)
        if not pts:
            return []
        f0, f1 = d.edge_faces[e]
        s0, s1 = self.inward(f0, e), self.inward(f1, e)
        ax = self.bolt_axis(e)
        if self.tubes:
            near = self.back(f0, e, fp.arm_thickness).d
        else:
            near = self.back(f0, e).d
        far = self.back(f1, e).d
        parts = []
        for i, p in enumerate(pts):
            c = self._bolt_centre(e, p)
            shank = prism_planes(c, ax, fp.bolt_diameter / 2, 12) + [
                Plane(s0, near + fp.head), Plane(s1, far + fp.nut)]
            head = prism_planes(c, ax, fp.washer / 2, 6) + [
                Plane(s0, near + fp.head), Plane(V.mul(s0, -1), -near)]
            nut = prism_planes(c, ax, fp.washer / 2, 6) + [
                Plane(s1, far + fp.nut), Plane(V.mul(s1, -1), -far)]
            for kind, planes in (("shank", shank), ("head", head), ("nut", nut)):
                q = convex(planes, tag=("bolt " + kind, e, i))
                if q is not None:
                    parts.append(q)
        return parts

    def connectors(self):
        """Every connector part for the chosen connection."""
        d, fp = self.dome, self.fp
        parts = []
        if fp.connection == "hub plates":
            parts += [h for h in (self.hub(v) for v in range(len(d.verts))) if h is not None]
        elif fp.connection == "tube hubs":
            for v in range(len(d.verts)):
                t = self.tube(v)
                if t is not None:
                    parts.append(t)
            for e in d.edges:
                if len(d.edge_faces[e]) == 2:
                    for v in e:
                        a = self.arm(v, e)
                        if a is not None:
                            parts.append(a)
        if fp.connection in ("tube hubs", "bolted panels"):
            for e in d.edges:
                parts += self.bolts(e)
        return parts

    def inner_planes(self, z0=None, z1=None):
        """Half-spaces whose intersection is the clear space inside the frame;
        with z0 and z1, only those of faces that reach between those heights
        (plenty for parts that stay between them, and much faster)."""
        out = []
        d = self.dome
        for f, o in enumerate(self.outer):
            if z0 is not None:
                zs = [d.verts[i][2] for i in d.faces[f]]
                if max(zs) < z0 or min(zs) > z1:
                    continue
            out.append(Plane(o.n, o.d - self.fp.depth))
        return out + [self.floor]


# ---------------------------------------------------------------- cut list numbers

def dihedral(panels, e):
    """Angle between the two panels at an edge (180 = flat), degrees."""
    fs = panels.dome.edge_faces[e]
    if len(fs) != 2:
        return None
    n1, n2 = panels.outer[fs[0]].n, panels.outer[fs[1]].n
    return 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, V.dot(n1, n2)))))
