"""Saw settings for every frame board, and a rebuild of the board from them.

The cut list must be enough to make each board on real machines, so this
module describes a board the way it is cut, and ``rebuild`` makes the board
again from that description alone. A test compares the rebuilt board with
the exact one for every board of every preset: if the two differ, the cut
list is wrong or incomplete.

How a board is cut, from stock of the frame's thickness and depth:

1. Rip the mating face at the rip bevel along the whole length. The board
   keeps the full stock thickness at one face (outside or inside) and is
   ``thin`` thick at the other. The cut is ``depth`` deep, more than a common
   table saw reaches with the blade tilted; a band saw with a tilting table
   does it.
2. Cut each end on a compound mitre saw, in one of two stances:
   "flat", the board on its back face (the square, unripped face) with the
   outside face against the fence; or "on edge", the board on its outside
   face with the back face against the fence (this needs a saw that cuts the
   full depth upright). Flat is used when every cut fits the saw's range
   (``MITRE_MAX``, ``TILT_MAX``), else on edge; a board that fits neither is
   marked for a band saw. Mitre is the turn of the saw in the table plane
   away from square; tilt is the lean of the blade away from vertical. "Long
   point" says which side of the board comes out longer, which fixes the
   direction of each.
3. Every cut is placed by where it crosses the arris of the outside face and
   the back face; ``length`` is that arris between the two main end cuts.
   An end can need two cuts (a compound end), and both are listed.
"""

import math

from . import vec as V
from .framing import Plane, convex

END = 1e-6  # |q . u| above this: a face across the board, not along it


def board_frame(panels, f, e):
    """(origin, u, s, n): origin on the edge line at e[0], u along the edge,
    s square to it in the panel (inward), n the panel's outward normal."""
    d = panels.dome
    a, b = d.verts[e[0]], d.verts[e[1]]
    u = V.unit(V.sub(b, a))
    return a, u, panels.inward(f, e), panels.outer[f].n


def _local(p, fr):
    o, u, s, n = fr
    q = V.sub(p, o)
    return (V.dot(q, u), V.dot(q, s), V.dot(q, n))


def _local_plane(pl, fr):
    o, u, s, n = fr
    nn = (V.dot(pl.n, u), V.dot(pl.n, s), V.dot(pl.n, n))
    return Plane(nn, pl.d - V.dot(pl.n, o))


MITRE_MAX = 50.0   # a common sliding compound mitre saw turns about this far
TILT_MAX = 45.0    # and tilts about this far

# Which axis and sign a "long point" side means, in the board frame (u, s, n).
SIDES = {"inside": (2, 1), "outside": (2, -1), "mating": (1, 1), "back": (1, -1)}


def _setting(q, stance):
    """(mitre, mitre long side, tilt, tilt long side) of a cut with outward
    normal q = (along, inward, outward) in the board frame.

    Stance "flat": the board lies on its back face, outside face against the
    fence (the mitre turns in the u-n plane, the blade tilts towards s).
    Stance "on edge": the board stands on its outside face, back face against
    the fence (the mitre turns in the u-s plane, the blade tilts towards n)."""
    table, fence = (1, 2) if stance == "flat" else (2, 1)
    names = {1: ("mating", "back"), 2: ("inside", "outside")}
    mitre = math.degrees(math.atan2(abs(q[fence]), abs(q[0])))
    tilt = math.degrees(math.asin(min(1.0, abs(q[table]))))
    ml = names[fence][0] if q[fence] > 1e-12 else names[fence][1]
    tl = names[table][0] if q[table] > 1e-12 else names[table][1]
    return mitre, ml, tilt, tl


def board_saw(panels, f, e):
    """The saw description of one board (see the module text)."""
    poly = panels.board(f, e)
    fr = board_frame(panels, f, e)
    if not panels.ripped(f, e):
        m = _local_plane(panels.front(f, e), fr)
    else:
        m = _local_plane(panels.mating(f, e), fr)
    bk = _local_plane(panels.back(f, e), fr)
    bevel = math.degrees(math.asin(min(1.0, abs(m.n[2]))))
    front_y = m.d / m.n[1] if abs(m.n[1]) > 1e-12 else 0.0
    wid = panels._widening(f, e)
    full_at = "inside" if wid > 1e-9 else "outside"
    yb = bk.d / bk.n[1]
    # Faces of the polytope that run across the board: the end cuts.
    ends = {0: [], 1: []}
    for face in poly.faces:
        pts = [poly.verts[i] for i in face]
        nrm = _face_normal(pts, poly)
        q = (V.dot(nrm, fr[1]), V.dot(nrm, fr[2]), V.dot(nrm, fr[3]))
        if abs(q[0]) > END:
            dq = V.dot(q, _local(pts[0], fr))
            # Where the cut meets the reference arris (y = back face, z = 0).
            x = (dq - q[1] * yb) / q[0]
            ends[1 if q[0] > 0 else 0].append({"_q": q, "x": x, "area": _area(pts)})
    for k in (0, 1):
        ends[k].sort(key=lambda c: -c["area"])
    x0 = ends[0][0]["x"]
    qs = [c["_q"] for k in (0, 1) for c in ends[k]]
    stance = None
    for st in ("flat", "on edge"):
        if all(_setting(q, st)[0] <= MITRE_MAX + 1e-9 and _setting(q, st)[2] <= TILT_MAX + 1e-9
               for q in qs):
            stance = st
            break
    if stance is None:
        # Neither fits: name the stance closest to the saw's range (a band saw
        # or a jig does it).
        def over(st):
            return max(max(_setting(q, st)[0] - MITRE_MAX, _setting(q, st)[2] - TILT_MAX) for q in qs)
        use = min(("flat", "on edge"), key=over)
    else:
        use = stance
    out = []
    for k in (0, 1):
        cuts = []
        for c in ends[k]:
            mitre, ml, tilt, tl = _setting(c["_q"], use)
            cuts.append({"mitre": mitre, "mitre_long": ml, "tilt": tilt, "tilt_long": tl,
                         "at": c["x"] - x0, "area": c["area"], "_q": c["_q"]})
        out.append(cuts)
    return {"length": out[1][0]["at"], "x0": x0, "bevel": bevel, "full_at": full_at,
            "ripped": panels.ripped(f, e), "thin": panels.thin_edge(f, e), "back_y": yb, "front_y": front_y, "ends": out, "stance": use,
            "on_mitre_saw": stance is not None,
            "compound": any(len(c) > 1 for c in out), "mating": m}


def _face_normal(pts, poly):
    c = V.centroid(poly.verts)
    n = V.unit(V.cross(V.sub(pts[1], pts[0]), V.sub(pts[2], pts[0])))
    if V.dot(n, V.sub(pts[0], c)) < 0:
        n = V.mul(n, -1)
    return n


def _area(pts):
    a = (0.0, 0.0, 0.0)
    for i in range(1, len(pts) - 1):
        a = V.add(a, V.cross(V.sub(pts[i], pts[0]), V.sub(pts[i + 1], pts[0])))
    return V.length(a) / 2


def rebuild(saw, fp):
    """The board made only from its saw description, in the board frame
    (x from the first end along the arris, y inward, z outward)."""
    depth = fp.depth
    b = math.radians(saw["bevel"])
    yb = saw["back_y"]
    m = saw["mating"]
    # The rip: a plane through the edge line (y = 0, z = 0) at the bevel,
    # leaning the way the saw description says the thin edge lies.
    sz = math.copysign(math.sin(b), m.n[2]) if abs(m.n[2]) > 1e-12 else 0.0
    planes = [Plane((0.0, 0.0, 1.0), 0.0), Plane((0.0, 0.0, -1.0), depth),
              Plane((0.0, 1.0, 0.0), yb),
              Plane((0.0, -math.cos(b), sz), -math.cos(b) * saw.get("front_y", 0.0))]
    table, fence = (1, 2) if saw["stance"] == "flat" else (2, 1)
    for k in (0, 1):
        for c in saw["ends"][k]:
            mi, ti = math.radians(c["mitre"]), math.radians(c["tilt"])
            q = [0.0, 0.0, 0.0]
            q[0] = math.cos(ti) * math.cos(mi) * (1 if k else -1)
            ax, sg = SIDES[c["mitre_long"]]
            assert ax == fence
            q[ax] = math.cos(ti) * math.sin(mi) * sg
            ax, sg = SIDES[c["tilt_long"]]
            assert ax == table
            q[ax] = math.sin(ti) * sg
            # Through its point on the arris, (at, yb, 0).
            planes.append(Plane(tuple(q), q[0] * c["at"] + q[1] * yb))
    return convex(planes)


def check_board(panels, f, e, tol=1e-3):
    """(ok, volume difference) of the rebuilt board against the exact one."""
    saw = board_saw(panels, f, e)
    poly = panels.board(f, e)
    fr = board_frame(panels, f, e)
    exact = [_local(p, fr) for p in poly.verts]
    exact = [(x - saw["x0"], y, z) for x, y, z in exact]
    r = rebuild(saw, panels.fp)
    if r is None:
        return False, poly.volume
    dv = abs(r.volume - poly.volume)
    inside = all(all(pl.inside(p, 1e-4) for pl in r.planes) for p in exact)
    return inside and dv < tol * poly.volume, dv
