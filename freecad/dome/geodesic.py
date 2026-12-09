"""Geodesic dome geometry, pure Python (no FreeCAD import).

The sphere is an icosahedron with one vertex straight up, so the dome has a
five-fold axis: the apex is a pentagon hub (where a cupola sits) and every
ring counted from the apex is a ring of 5, 10 or 15 hubs. Each icosahedron
face is cut into frequency**2 triangles by the class I ("alternate") method
and the new points are pushed out to the sphere. Distances are in mm and the
sphere centre is the origin; ``Dome.z_floor`` is where the floor sits.

A dome is cut below one ring of hubs (``base_ring``, counted from 0 at the
apex). The dome house is the 3V dome cut below ring 5: a 5/8 sphere of 105
triangles on a 15-sided plan, as in a modern example of the type, the BESS
DOME (bess-dome.com/product.html). Its ground floor
gets height by extending the lowest row of triangles downwards; here each base
hub slides down the sphere's tangent, straight on from the curve, until it
reaches the floor plane (``wall_extension`` below the lowest base hub).
"""

import math
from dataclasses import dataclass, field

from . import vec as V

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


POLYHEDRA = ("icosahedron", "octahedron")
CLASSES = ("I", "II")


@dataclass
class DomeParams:
    radius: float = 4100.0          # sphere radius, mm
    frequency: int = 3              # 1 to 8 (class II: 2, 4, 6, 8)
    base_ring: int = 5              # cut below this ring of hubs (0 = apex); the last ring = whole sphere
    wall_extension: float = 900.0   # floor this far below the lowest base hub, mm
    twist: float = 0.0              # rotation about the vertical axis, degrees
    polyhedron: str = "icosahedron"  # or "octahedron" (four-fold, flat at every hemisphere)
    pattern: str = "triangles"      # or "hexagons": the Goldberg dual (see build_dual)
    subdivision: str = "I"          # class I (alternate) or class II (triacon)
    wall_mode: str = "tangent"      # how the lowest row reaches the floor: "tangent" or "cylinder"
    wall_height: float = 0.0        # if > 0: floor this far below the ring above the base
                                    # (the lowest hub of it), instead of wall_extension


@dataclass
class Dome:
    params: DomeParams
    verts: list            # [(x, y, z)] mm, sphere centre at the origin
    faces: list            # [(i, j, k)] counter-clockwise seen from outside
    ring: list             # ring index of each vertex (0 = apex)
    base: list             # vertex ids on the floor, in order around the plan (empty: sphere)
    z_floor: float         # the floor plane; for a whole sphere, the bottom hub
    edges: list = field(default_factory=list)       # [(i, j)] i < j
    edge_faces: dict = field(default_factory=dict)  # (i, j) -> [face ids]
    edge_class: dict = field(default_factory=dict)  # (i, j) -> "A".."
    face_class: list = field(default_factory=list)  # per face: "T1".."
    class_lengths: dict = field(default_factory=dict)  # "A" -> mm

    # Derived facts used in reports and tests.
    @property
    def apex_z(self):
        return max(v[2] for v in self.verts)

    @property
    def height(self):
        """Floor to the outside of the apex hub (frame line), mm."""
        return self.apex_z - self.z_floor

    @property
    def closed(self):
        """A whole sphere: no floor edge, no base ring."""
        return not self.base

    @property
    def sphere_fraction(self):
        """Height of the cut sphere (unextended base ring) over the diameter."""
        r = self.params.radius
        zb = min(self._unextended_base_z)
        return (r - zb) / (2 * r)

    @property
    def floor_polygon(self):
        return [(self.verts[i][0], self.verts[i][1]) for i in self.base]

    @property
    def floor_area(self):
        p = self.floor_polygon
        return 0.5 * abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1]
                             for i in range(len(p))))

    def face_normal(self, f):
        """Outward unit normal (Newell's method: exact for a flat polygon)."""
        pts = [self.verts[i] for i in self.faces[f]]
        n = [0.0, 0.0, 0.0]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            n[0] += (p[1] - q[1]) * (p[2] + q[2])
            n[1] += (p[2] - q[2]) * (p[0] + q[0])
            n[2] += (p[0] - q[0]) * (p[1] + q[1])
        return V.unit(tuple(n))

    def face_centroid(self, f):
        return V.centroid([self.verts[i] for i in self.faces[f]])

    def boundary_edges(self):
        return [e for e in self.edges if len(self.edge_faces[e]) == 1]

    def valence(self, i):
        return sum(1 for e in self.edges if i in e)

    def faces_at(self, i):
        return [f for f, t in enumerate(self.faces) if i in t]


def icosahedron():
    """Unit icosahedron, vertex 0 straight up, vertex 1 at azimuth 0."""
    z = 1 / math.sqrt(5)
    r = 2 / math.sqrt(5)
    verts = [(0.0, 0.0, 1.0)]
    verts += [(r * math.cos(k * 2 * math.pi / 5), r * math.sin(k * 2 * math.pi / 5), z)
              for k in range(5)]
    verts += [(r * math.cos((k + 0.5) * 2 * math.pi / 5),
               r * math.sin((k + 0.5) * 2 * math.pi / 5), -z) for k in range(5)]
    verts.append((0.0, 0.0, -1.0))
    U = lambda k: 1 + k % 5   # noqa: E731
    L = lambda k: 6 + k % 5   # noqa: E731
    faces = []
    for k in range(5):
        faces.append((0, U(k), U(k + 1)))
        faces.append((U(k), L(k), U(k + 1)))
        faces.append((U(k + 1), L(k), L(k + 1)))
        faces.append((11, L(k + 1), L(k)))
    return verts, [_outward(verts, f) for f in faces]


def octahedron():
    """Unit octahedron, vertex 0 straight up, vertex 1 at azimuth 0."""
    verts = [(0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0),
             (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)]
    faces = []
    for k in range(4):
        a, b = 1 + k, 1 + (k + 1) % 4
        faces.append((0, a, b))
        faces.append((5, b, a))
    return verts, [_outward(verts, f) for f in faces]


def base_polyhedron(name):
    if name == "icosahedron":
        return icosahedron()
    if name == "octahedron":
        return octahedron()
    raise ValueError(f"unknown polyhedron {name!r}")


def _outward(verts, f):
    a, b, c = (verts[i] for i in f)
    n = V.cross(V.sub(b, a), V.sub(c, a))
    return f if V.dot(n, V.centroid([a, b, c])) > 0 else (f[0], f[2], f[1])


def geodesic_sphere(frequency, polyhedron="icosahedron", subdivision="I"):
    """Subdivide a polyhedron and project it to the unit sphere.

    Class I ("alternate") cuts every face into frequency**2 triangles on lines
    parallel to its edges. Class II ("triacon") lays the triangular grid at 30
    degrees to the face edges, with grid lines across the face's corners; it
    is the Goldberg-Coxeter (m, m) subdivision with m = frequency / 2, so the
    frequency must be even. Its points are triangulated as their convex hull,
    which on a sphere is the triangulation of the grid itself."""
    if not 1 <= frequency <= 8:
        raise ValueError("frequency must be between 1 and 8")
    if subdivision == "II":
        if frequency % 2:
            raise ValueError("class II needs an even frequency (2, 4, 6 or 8)")
        return _class_two(frequency // 2, polyhedron)
    if subdivision != "I":
        raise ValueError(f"unknown subdivision class {subdivision!r}")
    iv, ifaces = base_polyhedron(polyhedron)
    n = frequency
    index, verts, faces = {}, [], []

    def point(p):
        p = V.unit(p)
        key = tuple(round(c, 9) for c in p)
        if key not in index:
            index[key] = len(verts)
            verts.append(p)
        return index[key]

    for f in ifaces:
        A, B, C = (iv[i] for i in f)
        idx = {}
        for i in range(n + 1):
            for j in range(n + 1 - i):
                k = n - i - j
                idx[i, j] = point(V.add(V.add(V.mul(A, i / n), V.mul(B, j / n)), V.mul(C, k / n)))
        for i in range(n):
            for j in range(n - i):
                faces.append((idx[i, j], idx[i + 1, j], idx[i, j + 1]))
                if i + j < n - 1:
                    faces.append((idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    return verts, [_outward(verts, f) for f in faces]


def _class_two(m, polyhedron):
    """Goldberg-Coxeter (m, m): grid points of every face, then the hull."""
    iv, ifaces = base_polyhedron(polyhedron)
    # Lattice basis e1 = (1, 0), e2 = (1/2, sqrt3/2). The face's corners in
    # lattice coordinates are 0, P1 = (m, m) and P2 = P1 turned 60 degrees,
    # which is (-m, 2m).
    s3 = math.sqrt(3)
    def xy(i, j):
        return (i + 0.5 * j, s3 / 2 * j)
    P0, P1, P2 = xy(0, 0), xy(m, m), xy(-m, 2 * m)
    det = (P1[0] - P0[0]) * (P2[1] - P0[1]) - (P2[0] - P0[0]) * (P1[1] - P0[1])
    pts, index = [], {}
    for f in ifaces:
        A, B, C = (iv[i] for i in f)
        for i in range(-2 * m, 2 * m + 1):
            for j in range(0, 2 * m + 1):
                x, y = xy(i, j)
                l1 = ((x - P0[0]) * (P2[1] - P0[1]) - (P2[0] - P0[0]) * (y - P0[1])) / det
                l2 = ((P1[0] - P0[0]) * (y - P0[1]) - (x - P0[0]) * (P1[1] - P0[1])) / det
                l0 = 1 - l1 - l2
                if min(l0, l1, l2) < -1e-9:
                    continue
                p = V.unit(V.add(V.add(V.mul(A, l0), V.mul(B, l1)), V.mul(C, l2)))
                key = tuple(round(c, 9) for c in p)
                if key not in index:
                    index[key] = len(pts)
                    pts.append(p)
    faces = convex_hull(pts)
    return pts, [_outward(pts, f) for f in faces]


def convex_hull(pts, eps=1e-10):
    """Triangles of the convex hull of points on a sphere (incremental).

    Every point must end up a vertex; four or more points on one circle would
    make the triangulation ambiguous, and that is reported, not guessed."""
    n = len(pts)
    a, b = 0, 1
    c = max(range(n), key=lambda i: V.length(V.cross(V.sub(pts[b], pts[a]), V.sub(pts[i], pts[a]))))
    nrm = V.cross(V.sub(pts[b], pts[a]), V.sub(pts[c], pts[a]))
    d = max(range(n), key=lambda i: abs(V.dot(nrm, V.sub(pts[i], pts[a]))))
    faces = []

    def add(i, j, k):
        nn = V.cross(V.sub(pts[j], pts[i]), V.sub(pts[k], pts[i]))
        faces.append([i, j, k, V.unit(nn), None])
        faces[-1][4] = V.dot(faces[-1][3], pts[i])

    centre = V.centroid([pts[a], pts[b], pts[c], pts[d]])
    for t in ((a, b, c), (a, b, d), (a, c, d), (b, c, d)):
        i, j, k = t
        nn = V.cross(V.sub(pts[j], pts[i]), V.sub(pts[k], pts[i]))
        if V.dot(nn, V.sub(centre, pts[i])) > 0:
            j, k = k, j
        add(i, j, k)
    for p in range(n):
        if p in (a, b, c, d):
            continue
        q = pts[p]
        vis = [f for f in faces if V.dot(f[3], q) - f[4] > eps]
        if not vis:
            raise ValueError("point inside the hull: the points are not all on a sphere")
        edges = {}
        for f in vis:
            for u, w in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                edges[(u, w)] = edges.get((u, w), 0) + 1
        horizon = [(u, w) for (u, w) in edges if (w, u) not in edges]
        faces = [f for f in faces if not any(f is g for g in vis)]
        for u, w in horizon:
            add(u, w, p)
    for f in faces:
        for i in range(n):
            if i not in f[:3] and abs(V.dot(f[3], pts[i]) - f[4]) < 1e-9:
                raise ValueError("four points on one circle: the triangulation is ambiguous")
    return [tuple(f[:3]) for f in faces]


def _edges(faces):
    ef = {}
    for fi, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1]):
            ef.setdefault((min(a, b), max(a, b)), []).append(fi)
    return ef


def _rings(verts, edges):
    """Ring index of each vertex: breadth-first distance from the apex."""
    nverts = len(verts)
    top = max(range(nverts), key=lambda i: verts[i][2])
    nb = [[] for _ in range(nverts)]
    for a, b in edges:
        nb[a].append(b)
        nb[b].append(a)
    ring = [-1] * nverts
    ring[top] = 0
    todo = [top]
    while todo:
        nxt = []
        for i in todo:
            for j in nb[i]:
                if ring[j] < 0:
                    ring[j] = ring[i] + 1
                    nxt.append(j)
        todo = nxt
    return ring


def ring_count(frequency, polyhedron="icosahedron", subdivision="I"):
    """Rings of hubs below the apex on the full sphere (the bottom pole is the
    last ring; ``base_ring`` equal to it gives the whole sphere)."""
    verts, faces = geodesic_sphere(frequency, polyhedron, subdivision)
    return max(_rings(verts, _edges(faces)))


def build_dome(p=None):
    p = p or DomeParams()
    if p.radius <= 0:
        raise ValueError("radius must be positive")
    if p.pattern == "hexagons":
        return build_dual(p)
    if p.pattern != "triangles":
        raise ValueError(f"unknown pattern {p.pattern!r}")
    sv, sf = geodesic_sphere(p.frequency, p.polyhedron, p.subdivision)
    ring = _rings(sv, _edges(sf))
    last = max(ring)
    if not 1 <= p.base_ring <= last:
        raise ValueError(f"base_ring must be between 1 and {last} ({last} = the whole sphere)")
    tw = math.radians(p.twist)
    if p.base_ring == last:
        verts = [V.rotate_z(V.mul(v, p.radius), tw) for v in sv]
        d = Dome(params=p, verts=verts, faces=list(sf), ring=list(ring), base=[],
                 z_floor=min(v[2] for v in verts))
        d._unextended_base_z = [d.z_floor]
        _classify(d)
        return d
    keep = [f for f in sf if max(ring[i] for i in f) <= p.base_ring]
    used = sorted({i for f in keep for i in f})
    remap = {old: new for new, old in enumerate(used)}
    verts = [V.rotate_z(V.mul(sv[i], p.radius), tw) for i in used]
    faces = [tuple(remap[i] for i in f) for f in keep]
    rings = [ring[i] for i in used]
    base = [i for i, r in enumerate(rings) if r == p.base_ring]
    base.sort(key=lambda i: V.azimuth(verts[i]))
    unext = [verts[i][2] for i in base]
    above = [i for i, r in enumerate(rings) if r == p.base_ring - 1]

    if p.wall_height > 0:
        z_floor = min(verts[i][2] for i in above) - p.wall_height
        if z_floor > min(unext) - 1e-6:
            raise ValueError("wall_height is lower than the dome's own lowest row")
    else:
        z_floor = min(unext) - max(0.0, p.wall_extension)
    if p.wall_mode == "cylinder":
        # The lowest row stands on a vertical cylinder: the hubs of the base ring
        # and of the ring above go out (or in) to the mean horizontal radius of
        # those two rings, and the base hubs drop straight to the floor. This is
        # the wall of R.C.CORE's patent JP2007291730A (lowest row on a cylinder
        # of 0.985 R, which is that mean on the 3V sphere).
        band = base + above
        rc = sum(math.hypot(verts[i][0], verts[i][1]) for i in band) / len(band)
        for i in band:
            x, y, z = verts[i]
            h = math.hypot(x, y)
            verts[i] = (x * rc / h, y * rc / h, z_floor if i in base else z)
        d = Dome(params=p, verts=verts, faces=faces, ring=rings, base=base, z_floor=z_floor)
        d._unextended_base_z = unext
        _classify(d)
        return d
    if p.wall_mode != "tangent":
        raise ValueError(f"unknown wall mode {p.wall_mode!r}")
    down = (0.0, 0.0, -1.0)
    for i in base:
        b = verts[i]
        r = V.unit(b)
        t = V.sub(down, V.mul(r, V.dot(down, r)))
        if V.length(t) < 1e-9 or t[2] > -1e-9:
            raise ValueError("base ring too close to the bottom pole to extend")
        t = V.unit(t)
        s = (b[2] - z_floor) / -t[2]
        verts[i] = V.add(b, V.mul(t, s))

    d = Dome(params=p, verts=verts, faces=faces, ring=rings, base=base, z_floor=z_floor)
    d._unextended_base_z = unext
    _classify(d)
    return d


def dual_ring_count(frequency, polyhedron="icosahedron", subdivision="I"):
    """For the hexagon pattern: rings of faces; base_ring one more than this
    gives the whole closed sphere."""
    return ring_count(frequency, polyhedron, subdivision)


STUB = 0.15     # a cut closer than this share of an edge to a node is a stub


def _clearance(zc, pts, faces):
    """The least share of a cut edge between the plane z = zc and the
    nearer of its nodes, leaving out upper nodes with two edges going down
    (`_snap_down` removes their stubs exactly)."""
    nb = {}
    for f in faces:
        for t0, t1 in zip(f, f[1:] + f[:1]):
            nb.setdefault(t0, set()).add(t1)
            nb.setdefault(t1, set()).add(t0)
    c = 1.0
    for t0, ns in nb.items():
        for t1 in ns:
            z0, z1 = pts[t0][2], pts[t1][2]
            if not z1 < zc < z0:
                continue
            u = (z0 - zc) / (z0 - z1)              # share at the upper node
            c = min(c, 1 - u)
            if sum(1 for n in nb[t0] if pts[n][2] < zc) != 2:
                c = min(c, u)
    return c


def _clear_cut(z0, pts, faces, size):
    """The flat cut, moved if it leaves a stub that `_snap_down` cannot
    remove (a node just under the cut, or just over it with one edge
    going down): then
    the nearest height within half of `size` of it whose clearance is at
    least STUB, or failing that the best one."""
    if _clearance(z0, pts, faces) >= STUB:
        return z0
    hs = sorted(set(round(q[2], 6) for q in pts))
    cands = [m for m in ((a + b) / 2 for a, b in zip(hs, hs[1:])) if abs(m - z0) <= 0.5 * size]
    grid = sorted({z0 + size * k / 40 for k in range(-20, 21)} | set(cands), key=lambda m: abs(m - z0))
    ok = [m for m in grid if _clearance(m, pts, faces) >= STUB]
    return ok[0] if ok else max(grid, key=lambda m: _clearance(m, pts, faces))


def _snap_down(zc, pts, faces, normals):
    """Nodes just above the cut (a downward edge cut within STUB of them)
    slide down to the cut along the line where their two upper faces meet:
    both stay flat, and the face below, which kept only a sliver, loses
    it. Returns the moved points."""
    pts = list(pts)
    at = {}
    for fi, f in enumerate(faces):
        for t in f:
            at.setdefault(t, []).append(fi)
    nb = {}
    for f in faces:
        for t0, t1 in zip(f, f[1:] + f[:1]):
            nb.setdefault(t0, set()).add(t1)
            nb.setdefault(t1, set()).add(t0)
    for t, q in enumerate(list(pts)):
        if q[2] <= zc or t not in at or len(at[t]) != 3:
            continue
        down = [u for u in nb[t] if pts[u][2] < zc]
        if len(down) != 2 or min((q[2] - zc) / (q[2] - pts[u][2]) for u in down) >= STUB:
            continue
        lower = [fi for fi in at[t] if all(u in faces[fi] for u in down)]
        if len(lower) != 1:
            continue
        a, b = [normals[fi] for fi in at[t] if fi != lower[0]]
        d = V.cross(a, b)
        if abs(d[2]) < 1e-9:
            continue
        pts[t] = V.add(q, V.mul(d, (zc - q[2]) / d[2]))
    return pts


def build_dual(p):
    """The Goldberg dual of the geodesic sphere: one face per geodesic hub
    (12 pentagons, or 6 squares on the octahedron, and hexagons), one node
    per geodesic triangle, every node three-way.

    Every face lies exactly in the plane tangent to the sphere at its
    geodesic hub, and each node is where its three faces' planes meet, so
    every panel is exactly flat (nodes on the sphere would warp the
    hexagons). ``radius`` is the radius of that tangent sphere; the nodes
    stand a little outside it. The dome is cut flat by the horizontal plane
    through the geodesic hubs of ring ``base_ring`` (rings counted from the
    top, as for triangles), so the faces of that ring are cut through the
    middle and the base is level; base_ring = the last ring + 1 is the
    closed sphere. wall_extension, wall_mode and wall_height do not apply."""
    sv, sf = geodesic_sphere(p.frequency, p.polyhedron, p.subdivision)
    ring_v = _rings(sv, _edges(sf))
    last = max(ring_v)
    if not 1 <= p.base_ring <= last + 1:
        raise ValueError(f"base_ring must be between 1 and {last + 1} ({last + 1} = the whole sphere)")
    tw = math.radians(p.twist)
    nodes = []
    for f in sf:
        n = [V.unit(sv[i]) for i in f]
        nodes.append(_solve3(n, (1.0, 1.0, 1.0)))
    around = {}
    for t, f in enumerate(sf):
        for i in f:
            around.setdefault(i, []).append(t)
    faces = []
    for v in range(len(sv)):
        a = V.unit(sv[v])
        ref = V.unit(V.sub(nodes[around[v][0]], V.mul(a, V.dot(a, nodes[around[v][0]]))))
        side = V.cross(a, ref)
        faces.append(sorted(around[v], key=lambda t: math.atan2(V.dot(side, nodes[t]),
                                                               V.dot(ref, nodes[t]))))
    pts = [V.rotate_z(V.mul(q, p.radius), tw) for q in nodes]
    if p.base_ring == last + 1:
        verts, faces = pts, [tuple(f) for f in faces]
        edges = _edges(faces)
        d = Dome(params=p, verts=verts, faces=faces, ring=_rings(verts, edges), base=[],
                 z_floor=min(v[2] for v in verts))
        d._unextended_base_z = [d.z_floor]
        _classify(d)
        return d
    # A flat cut: the plane through the geodesic hubs of ring base_ring (the
    # middle of that ring of faces), each face clipped by it. A clipped face
    # stays flat; where the plane crosses an edge a new node stands, and the
    # cut makes the sill.
    zc = sum(sv[v][2] for v in range(len(sv)) if ring_v[v] == p.base_ring) / \
        sum(1 for v in range(len(sv)) if ring_v[v] == p.base_ring) * p.radius
    zc = _clear_cut(zc, pts, faces, p.radius / p.frequency)
    pts = _snap_down(zc, pts, faces, [V.unit(q) for q in sv])
    verts, index = [], {}

    def node(key, q):
        if key not in index:
            index[key] = len(verts)
            verts.append(q)
        return index[key]

    out = []
    for f in faces:
        poly = []
        for t0, t1 in zip(f, f[1:] + f[:1]):
            q0, q1 = pts[t0], pts[t1]
            in0, in1 = q0[2] >= zc - 1e-9, q1[2] >= zc - 1e-9
            if in0:
                poly.append(node(("n", t0), q0))
            if in0 != in1 and abs(q0[2] - zc) > 1e-9 and abs(q1[2] - zc) > 1e-9:
                s_ = (zc - q0[2]) / (q1[2] - q0[2])
                q = V.add(q0, V.mul(V.sub(q1, q0), s_))
                poly.append(node(("c", min(t0, t1), max(t0, t1)), (q[0], q[1], zc)))
        poly = [x for k, x in enumerate(poly) if x != poly[k - 1]]
        if len(poly) >= 3:
            out.append(tuple(poly))
    faces = out
    edges = _edges(faces)
    base = sorted({i for i, q in enumerate(verts) if abs(q[2] - zc) < 1e-6},
                  key=lambda i: V.azimuth(verts[i]))
    d = Dome(params=p, verts=verts, faces=faces, ring=_rings(verts, edges), base=base, z_floor=zc)
    d._unextended_base_z = [zc] * len(base)
    _classify(d)
    return d


def _solve3(n, d):
    """x with n[k] . x = d[k] for three planes (Cramer's rule)."""
    det = V.dot(n[0], V.cross(n[1], n[2]))
    return V.mul(V.add(V.add(V.mul(V.cross(n[1], n[2]), d[0]), V.mul(V.cross(n[2], n[0]), d[1])),
                       V.mul(V.cross(n[0], n[1]), d[2])), 1.0 / det)


def _classify(d):
    """Edge classes A, B, ... by length (shortest first); face classes by edges."""
    d.edge_faces = _edges(d.faces)
    d.edges = sorted(d.edge_faces)
    r = d.params.radius
    lengths = {e: V.dist(d.verts[e[0]], d.verts[e[1]]) for e in d.edges}
    keys = sorted({round(L / r, 6) for L in lengths.values()})
    # Merge keys that differ only by float noise.
    groups = []
    for k in keys:
        if groups and k - groups[-1][-1] < 2e-6:
            groups[-1].append(k)
        else:
            groups.append([k])
    letter = {}
    for gi, g in enumerate(groups):
        name = LETTERS[gi] if gi < 26 else f"Z{gi}"
        for k in g:
            letter[k] = name
    d.edge_class = {e: letter[round(L / r, 6)] for e, L in lengths.items()}
    d.class_lengths = {}
    for e, L in lengths.items():
        d.class_lengths.setdefault(d.edge_class[e], L)
    fkeys = []
    for f in d.faces:
        es = [(min(a, b), max(a, b)) for a, b in zip(f, f[1:] + f[:1])]
        fkeys.append("".join(sorted(d.edge_class[e] for e in es)))
    order = sorted(set(fkeys), key=lambda k: (k, ))
    names = {k: k for k in order}
    d.face_class = [names[k] for k in fkeys]


def chord_factors(frequency, polyhedron="icosahedron", subdivision="I"):
    """Distinct edge lengths of the full geodesic sphere of radius 1, shortest first."""
    verts, faces = geodesic_sphere(frequency, polyhedron, subdivision)
    ls = sorted({round(V.dist(verts[a], verts[b]), 5) for a, b in _edges(faces)})
    return ls


def summary(d):
    """Counts and sizes for the report panel and the tests."""
    from collections import Counter

    ec = Counter(d.edge_class.values())
    fc = Counter(d.face_class)
    hubs = Counter(d.valence(i) for i in range(len(d.verts)))
    return {
        "frequency": d.params.frequency,
        "triangles": len(d.faces),
        "struts": len(d.edges),
        "hubs": len(d.verts),
        "plan_sides": len(d.base),
        "sphere_fraction": d.sphere_fraction,
        "height": d.height,
        "floor_area_m2": d.floor_area / 1e6,
        "plan_width": (2 * max(math.hypot(x, y) for x, y in d.floor_polygon) if d.base
                       else 2 * d.params.radius),
        "edge_classes": {k: (ec[k], d.class_lengths[k]) for k in sorted(ec)},
        "face_classes": dict(sorted(fc.items())),
        "hub_valences": dict(sorted(hubs.items())),
    }
