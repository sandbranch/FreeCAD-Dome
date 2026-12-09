"""Linear static analysis of a dome frame as a pin-jointed space truss.

Every hub is a pin, every strut an axial bar. That is the usual first model
of a triangulated geodesic dome: its triangles make it stiff without
bending in the joints, so the struts carry the load as axial force. A frame
whose faces are not triangles (a hexagon dome) is a mechanism as a truss;
there the panels carry the shear, and diagonals across each panel stand
in for it (an approximation, said where used).

Units: mm, N, MPa (N/mm2). Loads are given in kN/m2 and turned into node
forces here. The supports are the base hubs, pinned (all three directions
held), or for a whole sphere the lowest hubs.

The load model (snow on each face by its slope, the load cases) lives in
`loads.py`; this module only solves.
"""

import math
from dataclasses import dataclass, field

import numpy as np

from . import vec as V


@dataclass
class Truss:
    nodes: list                      # [(x, y, z)] mm
    bars: list                       # [(i, j)]
    ea: list                         # axial stiffness per bar, N
    supports: set                    # node ids held in x, y and z
    tags: list = field(default_factory=list)   # per bar: what it is (edge, or ("panel", f))


@dataclass
class Result:
    force: list          # axial force per bar, N (+ tension, - compression)
    disp: list           # [(dx, dy, dz)] per node, mm
    reaction: dict       # node -> (rx, ry, rz) N
    rank_ok: bool        # False: the truss is a mechanism under these supports


def solve(t, loads):
    """Axial forces, displacements and reactions under node loads
    {node: (fx, fy, fz)} in N."""
    n = len(t.nodes)
    K = np.zeros((3 * n, 3 * n))
    units = []
    for (i, j), ea in zip(t.bars, t.ea):
        d = V.sub(t.nodes[j], t.nodes[i])
        L = V.length(d)
        u = np.array(d) / L
        k = ea / L * np.outer(u, u)
        for a, b, s in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
            K[3 * a:3 * a + 3, 3 * b:3 * b + 3] += s * k
        units.append((u, L))
    F = np.zeros(3 * n)
    for v, f in loads.items():
        F[3 * v:3 * v + 3] += f
    free = [k for k in range(3 * n) if k // 3 not in t.supports]
    Kf = K[np.ix_(free, free)]
    # A mechanism shows as a singular stiffness: check the conditioning
    # before trusting the solve.
    s = np.linalg.svd(Kf, compute_uv=False)
    rank_ok = s[-1] > s[0] * 1e-12
    x = np.zeros(3 * n)
    x[free] = np.linalg.lstsq(Kf, F[free], rcond=None)[0] if not rank_ok else np.linalg.solve(Kf, F[free])
    force = []
    for ((i, j), ea), (u, L) in zip(zip(t.bars, t.ea), units):
        du = x[3 * j:3 * j + 3] - x[3 * i:3 * i + 3]
        force.append(float(ea / L * u @ du))
    R = K @ x - F
    reaction = {v: tuple(float(c) for c in R[3 * v:3 * v + 3]) for v in sorted(t.supports)}
    disp = [tuple(float(c) for c in x[3 * v:3 * v + 3]) for v in range(n)]
    return Result(force, disp, reaction, bool(rank_ok))


def dome_truss(dome, ea, supports=None, panel_ea=None):
    """The truss of a dome: its hubs and struts, pinned at the base hubs.
    ea: axial stiffness of a strut, N (one value or a function of the edge).
    panel_ea: if given, every face that is not a triangle gets diagonals
    from one corner, standing in for a panel stiff in its own plane."""
    nodes = list(dome.verts)
    bars = list(dome.edges)
    f_ea = ea if callable(ea) else (lambda e: ea)
    eas = [f_ea(e) for e in bars]
    tags = list(bars)
    if panel_ea is not None:
        # A panel stiff in its own plane: diagonals from its first corner
        # (a fan to a centre node in the panel's plane would leave that node
        # free to move out of the plane).
        for f, face in enumerate(dome.faces):
            for i in face[2:-1]:
                bars.append((face[0], i))
                eas.append(panel_ea)
                tags.append(("panel", f))
    if supports is None:
        supports = set(dome.base) if dome.base else _lowest(dome)
    return Truss(nodes, bars, eas, set(supports), tags)


def _lowest(dome):
    z0 = min(p[2] for p in dome.verts)
    return {i for i, p in enumerate(dome.verts) if p[2] < z0 + 1.0}


def lumped(face_loads, dome, nodes=None):
    """Spread loads on faces over their hubs, equally.
    face_loads: {face: (fx, fy, fz)} N, the face's total."""
    out = {}
    for f, q in face_loads.items():
        face = dome.faces[f]
        for i in face:
            a = out.setdefault(i, [0.0, 0.0, 0.0])
            for k in range(3):
                a[k] += q[k] / len(face)
    return {i: tuple(a) for i, a in out.items()}


def face_area(dome, f):
    """Area of a planar (or nearly planar) face, mm2."""
    pts = [dome.verts[i] for i in dome.faces[f]]
    c = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    a = 0.0
    for p, q in zip(pts, pts[1:] + pts[:1]):
        a += V.length(V.cross(V.sub(p, c), V.sub(q, c))) / 2
    return a


def face_slope(dome, f):
    """The face's slope from horizontal, degrees (0 = flat roof, 90 = wall)."""
    n = dome.face_normal(f)
    return math.degrees(math.acos(min(1.0, abs(n[2]))))


def projected_area(dome, f):
    """The face's area seen from above (plan), mm2."""
    return face_area(dome, f) * math.cos(math.radians(face_slope(dome, f)))
