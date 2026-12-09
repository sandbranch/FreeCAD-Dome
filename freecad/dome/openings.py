"""Openings in the shell: framing round the wing openings, and dormers (pure Python).

Wing openings. Where an extension wing joins the dome, its clear space (the
"void", the inner gable profile run out from the dome's axis) is cut out of
the shell. Instead of leaving cut boards, the opening is framed: every panel
the opening crosses gets a member along the cut, lying in the panel's frame
layer, ``header`` thick, against the void's face. A member under the void's
roof faces is a header, one beside its walls a trimmer. The members fill the
band just outside the void, with mitres where two void faces meet, so they
can never overlap each other; the frame, glass, insulation and connectors are
cut back by the void grown by that band (``void_planes(..., header)``).

Dormers. A dormer stands on one triangle that rests on its base (two hubs
low, one high): its window is the vertical plane through the base edge, its
cheeks are the triangle's two radial planes, and it closes in a ridge along
the line from the sphere centre through the top hub. All of it stays in the
triangle's own cone, so it cannot touch a neighbour. R.C.CORE patented such a
triangular-pyramid bay window for their dome house (JP2009235837A). The
triangle under it keeps its frame and loses its sheathing.
"""

import math
from dataclasses import dataclass, field

from . import vec as V
from .framing import Plane, convex


# ---------------------------------------------------------------- wing openings

def void_planes(dome, wp, frame, grow=0.0):
    """Half-spaces of one wing's clear space (from ``interior.wing_frames``),
    each face moved out by ``grow``. Returns [(plane, face name)]."""
    from .interior import wing_profile
    a, r0, r1, k = frame
    u = (math.cos(a), math.sin(a), 0.0)
    w = (-math.sin(a), math.cos(a), 0.0)
    prof = wing_profile(wp, inner=True)
    out = []
    n = len(prof)
    for i in range(n):
        (py, pz), (qy, qz) = prof[i], prof[(i + 1) % n]
        # Counter-clockwise profile in (across, up): outward normal (dz, -dy).
        ny, nz = qz - pz, -(qy - py)
        ln = math.hypot(ny, nz)
        ny, nz = ny / ln, nz / ln
        nrm = (w[0] * ny, w[1] * ny, nz)
        p = (w[0] * py, w[1] * py, dome.z_floor + pz)
        name = "floor" if abs(nz + 1) < 1e-9 else ("wall" if abs(nz) < 0.5 else "roof")
        out.append((Plane(nrm, V.dot(nrm, p) + grow), name))
    from .interior import is_passage
    out.append((Plane(V.mul(u, -1), grow), "end"))
    # A wing's end wall closes it; a passage is open to its other half.
    out.append((Plane(u, (r1 + 10.0 if is_passage(k) or wp.open_end else r1 - wp.inset - wp.wall) + grow),
                "end"))
    return out


def opening_members(panels, dome, wp, frames, t):
    """Headers and trimmers round every wing opening, panel by panel."""
    parts = []
    if t <= 0:
        return parts
    for fr in frames:
        vp = void_planes(dome, wp, fr)
        for f in range(len(dome.faces)):
            out = panels.outer[f]
            base = [out, out.flipped(panels.fp.depth), panels.floor] + panels.cone(f)
            for i, (P, name) in enumerate(vp):
                if name in ("floor", "end"):
                    continue
                planes = base + [P.flipped(), Plane(P.n, P.d + t)]
                for j, (Q, _) in enumerate(vp):
                    if j == i:
                        continue
                    # Outside Q by no more than outside P: the mitre.
                    nn = V.sub(Q.n, P.n)
                    ln = V.length(nn)
                    if ln > 1e-9:
                        planes.append(Plane(V.mul(nn, 1 / ln), (Q.d - P.d) / ln))
                q = convex(planes, tag=("header" if name == "roof" else "trimmer", f, fr[3], i))
                if q is not None and q.volume > 1000.0:
                    parts.append(q)
    return parts


# ---------------------------------------------------------------- dormers

@dataclass
class DormerParams:
    faces: list = field(default_factory=list)   # triangles to raise a dormer on
    wall: float = 90.0                          # cheek wall, framed and sheathed
    glass: float = 24.0


def dormer_ok(dome, f):
    """(base edge, top hub) if triangle f stands on its base, else None."""
    t = dome.faces[f]
    zs = sorted(t, key=lambda i: dome.verts[i][2])
    a, b, c = zs
    za, zb, zc = (dome.verts[i][2] for i in zs)
    if zc - zb < 0.2 * (zc - za) or abs(zb - za) > 0.25 * (zc - za):
        return None
    return (min(a, b), max(a, b)), c


def dormer_parts(panels, f, dp):
    """Two cheeks and the window of a dormer on triangle f, or ([], reason)."""
    d = panels.dome
    ok = dormer_ok(d, f)
    if ok is None:
        return [], f"triangle {f} does not stand on its base: no dormer"
    (a, b), c = ok
    A, B, C = d.verts[a], d.verts[b], d.verts[c]
    h = V.unit((-(B[1] - A[1]), B[0] - A[0], 0.0))
    if V.dot(h, (A[0], A[1], 0.0)) < 0:
        h = V.mul(h, -1)
    front = Plane(h, V.dot(h, A))
    if V.dot(h, C) > front.d - 200.0:
        return [], f"triangle {f} is too steep for a dormer"
    out = panels.outer[f]
    T = [out.flipped(), front, panels.floor] + panels.cone(f)
    # A triangular pyramid on the triangle (JP2009235837A's bay window): the
    # glass stands upright on the base edge, its top P level with the top hub
    # C, straight out from C; the two cheeks run from the sloping edges to P.
    # P lies inside the triangle's cone (below where the cone's edge planes
    # meet the front plane), so the dormer stays inside its own panel.
    P = V.add(C, V.mul(h, front.d - V.dot(h, C)))
    mid = V.mul(V.add(V.add(A, B), V.add(C, P)), 0.25)

    def cheek(p0, p1):
        n = V.unit(V.cross(V.sub(p1, p0), V.sub(P, p0)))
        if V.dot(n, V.sub(mid, p0)) > 0:
            n = V.mul(n, -1)
        return Plane(n, V.dot(n, p0))

    c1, c2 = cheek(A, C), cheek(B, C)
    parts = []
    for r, ro in ((c1, c2), (c2, c1)):
        nn = V.sub(r.n, ro.n)
        ln = V.length(nn)
        planes = T + [r, r.flipped(dp.wall)]
        if ln > 1e-9:
            planes.append(Plane(V.mul(nn, -1 / ln), (ro.d - r.d) / ln))
        q = convex(planes, tag=("dormer cheek", f))
        if q is not None:
            parts.append(q)
    g = convex(T + [front.flipped(dp.glass), Plane(c1.n, c1.d - dp.wall), Plane(c2.n, c2.d - dp.wall)],
               tag=("dormer glass", f))
    if g is not None:
        parts.append(g)
    return parts, None
