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


@dataclass
class DomeParams:
    radius: float = 4100.0          # sphere radius, mm
    frequency: int = 3              # 1 to 8
    base_ring: int = 5              # cut below this ring of hubs (0 = apex)
    wall_extension: float = 900.0   # floor this far below the lowest base hub, mm
    twist: float = 0.0              # rotation about the vertical axis, degrees


@dataclass
class Dome:
    params: DomeParams
    verts: list            # [(x, y, z)] mm, sphere centre at the origin
    faces: list            # [(i, j, k)] counter-clockwise seen from outside
    ring: list             # ring index of each vertex (0 = apex)
    base: list             # vertex ids on the floor, in order around the plan
    z_floor: float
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
        a, b, c = (self.verts[i] for i in self.faces[f])
        return V.unit(V.cross(V.sub(b, a), V.sub(c, a)))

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


def _outward(verts, f):
    a, b, c = (verts[i] for i in f)
    n = V.cross(V.sub(b, a), V.sub(c, a))
    return f if V.dot(n, V.centroid([a, b, c])) > 0 else (f[0], f[2], f[1])


def geodesic_sphere(frequency):
    """Class I subdivision of the icosahedron, projected to the unit sphere."""
    if not 1 <= frequency <= 8:
        raise ValueError("frequency must be between 1 and 8")
    iv, ifaces = icosahedron()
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


def _edges(faces):
    ef = {}
    for fi, f in enumerate(faces):
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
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


def ring_count(frequency):
    """Rings of hubs below the apex on the full sphere (the bottom pole is the last)."""
    verts, faces = geodesic_sphere(frequency)
    return max(_rings(verts, _edges(faces)))


def build_dome(p=None):
    p = p or DomeParams()
    if p.radius <= 0:
        raise ValueError("radius must be positive")
    sv, sf = geodesic_sphere(p.frequency)
    ring = _rings(sv, _edges(sf))
    last = max(ring)
    if not 1 <= p.base_ring < last:
        raise ValueError(f"base_ring must be between 1 and {last - 1} for {p.frequency}V")
    keep = [f for f in sf if max(ring[i] for i in f) <= p.base_ring]
    used = sorted({i for f in keep for i in f})
    remap = {old: new for new, old in enumerate(used)}
    tw = math.radians(p.twist)
    verts = [V.rotate_z(V.mul(sv[i], p.radius), tw) for i in used]
    faces = [tuple(remap[i] for i in f) for f in keep]
    rings = [ring[i] for i in used]
    base = [i for i, r in enumerate(rings) if r == p.base_ring]
    base.sort(key=lambda i: V.azimuth(verts[i]))
    unext = [verts[i][2] for i in base]

    z_floor = min(unext) - max(0.0, p.wall_extension)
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
        es = [(min(a, b), max(a, b)) for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))]
        fkeys.append("".join(sorted(d.edge_class[e] for e in es)))
    order = sorted(set(fkeys), key=lambda k: (k, ))
    names = {k: k for k in order}
    d.face_class = [names[k] for k in fkeys]


def chord_factors(frequency):
    """Distinct edge lengths of the full geodesic sphere of radius 1, shortest first."""
    verts, faces = geodesic_sphere(frequency)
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
        "plan_width": 2 * max(math.hypot(x, y) for x, y in d.floor_polygon),
        "edge_classes": {k: (ec[k], d.class_lengths[k]) for k in sorted(ec)},
        "face_classes": dict(sorted(fc.items())),
        "hub_valences": dict(sorted(hubs.items())),
    }
