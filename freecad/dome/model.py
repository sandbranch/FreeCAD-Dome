"""Everything a dome is made of, as convex solids, from one parameter set (pure Python).

``build(spec)`` returns a ``Model``: the dome geometry, the panel planes and
lists of convex parts by kind. The FreeCAD layer turns these into Part solids
and only adds the boolean work: the extension wings, the wing openings, bolt
holes and printed hub sockets.

Two constructions:

* ``panels``: every triangle is a framed panel (the dome house).
* ``struts``: one strut per edge and a printed hub at every hub.
"""

import dataclasses
import math
from dataclasses import dataclass, field

from . import vec as V
from . import openings as O
from . import roof as R
from . import struts as S
from .framing import FrameParams, Panels, Plane, convex
from .geodesic import DomeParams, build_dome
from .interior import (CupolaParams, FoundationParams, LoftParams, StairParams, WingParams,
                       apex_cap, cupola_walls, foundation_parts, lift, loft_parts, prism,
                       stair_parts, wing_frames, passage_problems, snap_wings, is_passage)

KINDS = ["Frame", "Sheathing", "Glazing", "Insulation", "Connectors", "Battens", "RoofBoards",
         "Roofing", "Cupola", "Dormers", "Loft", "Stair", "Foundation", "Extensions", "Doors"]
CONSTRUCTIONS = ("panels", "struts")


@dataclass
class Spec:
    dome: DomeParams = field(default_factory=DomeParams)
    frame: FrameParams = field(default_factory=FrameParams)
    loft: LoftParams = field(default_factory=LoftParams)
    cupola: CupolaParams = field(default_factory=CupolaParams)
    wings: WingParams = field(default_factory=WingParams)
    foundation: FoundationParams = field(default_factory=FoundationParams)
    roof: R.RoofParams = field(default_factory=R.RoofParams)
    stair: StairParams = field(default_factory=StairParams)
    dormers: O.DormerParams = field(default_factory=O.DormerParams)
    struts: S.StrutParams = field(default_factory=S.StrutParams)
    construction: str = "panels"
    glazed: list = None          # face ids; None = the default pattern
    insulation: bool = True
    header: float = 76.0         # opening members (headers, trimmers); 0 = boards just cut
    holes: bool = True           # drill bolt holes (FreeCAD layer)
    # Joined domes (join.py): per seam (nx, ny, d, half): this dome keeps
    # nx x + ny y <= d - half, its slab nx x + ny y <= d (model frame).
    seams: tuple = ()

    def key(self):
        def flat(o):
            return tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in sorted(vars(o).items()))
        return (flat(self.dome), flat(self.frame), flat(self.loft), flat(self.cupola),
                flat(self.wings), flat(self.foundation), flat(self.roof), flat(self.stair),
                flat(self.dormers), flat(self.struts), self.construction,
                None if self.glazed is None else tuple(self.glazed), self.insulation, self.header,
                self.holes, tuple(tuple(x) for x in self.seams))


@dataclass
class Model:
    spec: Spec
    dome: object
    panels: object
    parts: dict                  # kind -> [Poly]
    glazed: list
    warnings: list
    wings: list = field(default_factory=list)      # wing frames (see interior.wing_frames)
    hubs: dict = field(default_factory=dict)       # struts: v -> (pieces, sockets)
    reach: float = 0.0                             # struts: hub point to strut end
    open_faces: set = field(default_factory=set)   # triangles left out for snapped wings


def default_glazing(dome, wings):
    """One tall window in the wall band, centred in each fifth between the
    wing positions, and above it the triangle pointing down onto its apex,
    so the two read as one window (David, 2026-12-09): ten triangles in all."""
    out = []
    if dome.closed:
        return out
    rings = dome.ring
    base = dome.params.base_ring
    for k in range(5):
        target = math.radians(wings.azimuth + 72.0 * k + 36.0)
        best, bd = None, math.inf
        for f, t in enumerate(dome.faces):
            # Standing on its base: two hubs in the lowest ring.
            if max(rings[i] for i in t) != base or sum(1 for i in t if rings[i] == base) != 2:
                continue
            a = V.azimuth(dome.face_centroid(f))
            dd = abs((a - target + math.pi) % (2 * math.pi) - math.pi)
            if dd < bd:
                best, bd = f, dd
        if best is None:
            continue
        out.append(best)
        apex = [i for i in dome.faces[best] if rings[i] == base - 1]
        if len(apex) != 1:
            continue
        # Pointing down onto that apex: its lowest hub is the apex, two above.
        up = [f for f, t in enumerate(dome.faces)
              if apex[0] in t and sum(1 for i in t if rings[i] == base - 2) == 2]
        if up:
            ab = V.azimuth(dome.face_centroid(best))
            out.append(min(up, key=lambda f: abs((V.azimuth(dome.face_centroid(f)) - ab + math.pi)
                                                 % (2 * math.pi) - math.pi)))
    return sorted(set(out))


def build(spec=None):
    spec = spec or Spec()
    dome = build_dome(spec.dome)
    if spec.construction == "struts":
        return _build_struts(spec, dome)
    if spec.construction != "panels":
        raise ValueError(f"unknown construction {spec.construction!r}")
    if spec.wings.snap:
        spec = dataclasses.replace(spec, wings=snap_wings(dome, spec.wings))
    panels = Panels(dome, spec.frame)
    warnings = []
    nf = len(dome.faces)
    glazed = default_glazing(dome, spec.wings) if spec.glazed is None else \
        sorted({int(f) for f in spec.glazed if 0 <= int(f) < nf})
    if spec.seams:
        # Glass is never cut: a glazed triangle the seam would cut is clad instead.
        near = {f for f in glazed for nx, ny, d, half in spec.seams
                if any(nx * dome.verts[i][0] + ny * dome.verts[i][1] > d - half - 200.0
                       for i in dome.faces[f])}
        if near:
            warnings.append(f"{len(near)} glazed triangles at the seam are clad instead")
            glazed = [f for f in glazed if f not in near]
    gl = set(glazed)
    parts = {k: [] for k in KINDS}

    # Dormers first: their triangles keep the frame and lose everything else.
    dormer_faces = set()
    for f in sorted({int(x) for x in spec.dormers.faces if 0 <= int(x) < nf}):
        ps, why = O.dormer_parts(panels, f, spec.dormers)
        if why:
            warnings.append(why)
            continue
        dormer_faces.add(f)
        for q in ps:
            (parts["Glazing"] if q.tag[0] == "dormer glass" else parts["Dormers"]).append(q)

    cap, rim, apex, dz = set(), set(), None, 0.0
    if spec.cupola.enabled and not dome.closed:
        apex, faces, rim_edges = apex_cap(dome)
        cap, rim, dz = set(faces), set(rim_edges), spec.cupola.height
        if cap & dormer_faces:
            warnings.append("a dormer on the cupola's triangles is left out")

    def put(kind, q, f=None):
        if q is None:
            return
        parts[kind].append(lift(q, dz) if f in cap else q)

    thin = []
    for f in range(nf):
        for e in panels.face_edges(f):
            b = panels.board(f, e)
            if b is None:
                warnings.append(f"panel {f}: board on edge {e} is empty (boards too thick?)")
            else:
                put("Frame", b, f)
                thin.append(panels.thin_edge(f, e))
        if f in dormer_faces:
            continue
        if f in gl:
            g = panels.glass(f)
            if g is None:
                warnings.append(f"panel {f}: too small to glaze inside its frame")
            put("Glazing", g, f)
            continue
        put("Sheathing", panels.sheathing(f), f)
        if spec.insulation:
            put("Insulation", panels.insulation(f), f)
        for q in R.battens(panels, f, spec.roof):
            put("Battens", q, f)
        put("RoofBoards", R.roof_boards(panels, f, spec.roof), f)
        put("Roofing", R.roofing(panels, f, spec.roof), f)
    t = spec.frame.thickness
    n_thin = sum(1 for x in thin if x < 0.4 * t)
    if n_thin:
        warnings.append(f"{n_thin} boards rip to under {0.4 * t:.0f} mm at their thin edge "
                        f"(thinnest {min(thin):.0f} mm): set Rip to auto or square (no rip, a V gap to pack) or use thicker stock")

    # Connectors, with the cupola's share lifted or doubled.
    for q in panels.connectors():
        kind = q.tag[0]
        if not cap:
            parts["Connectors"].append(q)
            continue
        if kind in ("tube", "hub"):
            v = q.tag[1]
            if v == apex:
                parts["Connectors"].append(lift(q, dz))
            elif any(v in e for e in rim):
                parts["Connectors"].append(q)
                if kind == "tube":       # a plate there would sit in the cupola wall
                    parts["Connectors"].append(lift(q, dz))
            else:
                parts["Connectors"].append(q)
            continue
        e = q.tag[2] if kind == "arm" else q.tag[1]
        fs = set(dome.edge_faces[e])
        if e in rim:
            continue                     # the cupola walls join the rim instead
        parts["Connectors"].append(lift(q, dz) if fs <= cap else q)
    parts["Cupola"] = cupola_walls(dome, panels, spec.cupola) if cap else []

    lp = spec.loft
    if lp.enabled and not dome.closed:
        zl = dome.z_floor + lp.height
        if zl + 1800 > dome.apex_z - spec.frame.depth:
            warnings.append(f"loft at {lp.height:.0f} mm leaves under 1.8 m to the apex")
        zt = dome.z_floor + lp.height
        near = panels.inner_planes(zt - lp.board - lp.beam_depth - 600.0, zt + 600.0)
        # Keep the loft clear of connectors that reach in past the frame (hub
        # plates sit under the boards' inside faces).
        reach = 0.0
        for q in parts["Connectors"]:
            if q.tag[0] == "hub":
                for f in dome.faces_at(q.tag[1]):
                    o = panels.outer[f]
                    reach = max(reach, max(o.d - spec.frame.depth - V.dot(o.n, x) for x in q.verts))
        if reach > 0:
            near = [Plane(pl.n, pl.d - reach) if pl.n[2] > -0.999999 else pl for pl in near]
        parts["Loft"] = loft_parts(dome, near, lp)
        st, why = stair_parts(dome, lp, spec.stair)
        parts["Stair"] = st
        if why:
            warnings.append(why)
    if not dome.closed:
        parts["Foundation"] = foundation_parts(dome, spec.foundation)
    m = Model(spec, dome, panels, parts, glazed, warnings)
    if not dome.closed:
        m.wings = wing_frames(dome, spec.wings)
        warnings += passage_problems(dome, spec.wings)
        if spec.wings.snap and m.wings:
            _open_wings(m)
        cut = cut_frames(m)
        if cut and spec.header > 0:
            parts["Frame"] += O.opening_members(panels, dome, spec.wings, cut, spec.header)
    elif spec.wings.positions or spec.wings.passages:
        warnings.append("a whole sphere has no floor: extension wings left out")
    if spec.seams:
        cut_by_seams(m)
    return m


def _seam_group(q):
    """Hardware that is left out whole when the seam would cut it: a hub's
    tube, arms or plate (by hub), a bolt's shank, nut, head and washers."""
    tag = getattr(q, "tag", None) or ()
    if tag and tag[0] in ("tube", "arm", "hub"):
        return ("hub", tag[1])
    if tag and str(tag[0]).startswith("bolt"):
        return ("bolt",) + tuple(tag[1:])
    return ("one", id(q))


def cut_by_seams(m, keep=0.05):
    """Cut every part back to this dome's side of each seam (join.py).
    Parts cut to under ``keep`` of their volume are dropped; hardware that
    would be cut is left out whole; glass is never cut."""
    dome = m.dome
    for nx, ny, d, half in m.spec.seams:
        n = (nx, ny, 0.0)
        pl, at = Plane(n, d - half), Plane(n, d)

        def out_of(q, p):
            return any(V.dot(p.n, x) > p.d + 1e-6 for x in q.verts)
        gone = {_seam_group(q) for q in m.parts.get("Connectors", []) if out_of(q, pl)}
        m.parts["Connectors"] = [q for q in m.parts.get("Connectors", []) if _seam_group(q) not in gone]
        n_hubs = sum(1 for g in gone if g[0] == "hub")
        if n_hubs:
            m.warnings.append(f"{n_hubs} hubs at the seam are left out: the boards there bear on the "
                              "seam's arch and wall (their fixings are not modelled)")
        n_glass = 0
        for kind in list(m.parts):
            if kind == "Connectors":
                continue
            p = at if kind == "Foundation" else pl
            kept = []
            for q in m.parts[kind]:
                if not out_of(q, p):
                    kept.append(q)
                    continue
                if kind == "Glazing":
                    n_glass += 1
                    continue
                r = convex(list(q.planes) + [p], tag=getattr(q, "tag", None))
                # A skin keeps any piece: a dropped corner would leave a hole.
                small = 0.0 if kind in ("Sheathing", "Insulation", "RoofBoards", "Roofing") else keep
                if r is not None and r.volume > small * q.volume:
                    kept.append(r)
                    if kind == "Loft" and getattr(q, "tag", None) and q.tag[0] == "column":
                        m.warnings.append("the seam cuts the loft column: move the domes apart "
                                          "or the loft")
                elif kind == "Cupola":
                    m.warnings.append("the seam reaches the cupola")
            m.parts[kind] = kept
        if n_glass:
            m.warnings.append(f"{n_glass} glazed panels cross the seam and are left out: "
                              "glaze other triangles")
        for a, r0, r1, k in m.wings:
            tip = (r1 * math.cos(a), r1 * math.sin(a), dome.z_floor)
            if V.dot(n, tip) > d - half:
                m.warnings.append(f"the wing at {math.degrees(a) % 360:.0f} degrees runs into the seam: "
                                  "turn it away from the joined dome")


def cut_frames(m):
    """The wing frames whose openings are cut through the shell: passages,
    and wings not fitted to the lattice. A snapped wing's opening is whole
    triangles left out instead (_open_wings)."""
    return [fr for fr in m.wings if not (m.spec.wings.snap and not is_passage(fr[3]))]


_FACE_TAGS = {"board", "sheathing", "glass", "insulation", "batten", "roof board", "roofing"}


def _open_wings(m):
    """Snapped wings (interior.snap_wings): the three triangles round the
    wing's floor hub are left out whole, their boards, skins and glass, the
    hub they share and the arms and bolts of edges no kept panel has. The
    opening's edges are then the neighbouring panels' own boards, along the
    struts: nothing is sliced and no header is needed. Each wing starts at
    the chord between the opening's two outer floor hubs."""
    d = m.dome
    faces_of, edge_faces = {}, {}
    for f, t in enumerate(d.faces):
        for i in t:
            faces_of.setdefault(i, set()).add(f)
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edge_faces.setdefault((min(a, b), max(a, b)), set()).add(f)
    frames, open_ = [], set()
    for a, r0, r1, k in m.wings:
        if is_passage(k):
            frames.append((a, r0, r1, k))
            continue
        hub = min(d.base, key=lambda i: abs((math.atan2(d.verts[i][1], d.verts[i][0]) - a + math.pi)
                                            % (2 * math.pi) - math.pi))
        fs = faces_of[hub]
        open_ |= fs
        ub = min(d.verts[i][0] * math.cos(a) + d.verts[i][1] * math.sin(a) for f in fs for i in d.faces[f])
        frames.append((a, ub, r1, k))
    m.wings, m.open_faces = frames, open_

    def edge(e):
        fs = edge_faces.get((min(e), max(e)), set())
        return bool(fs) and fs <= open_

    def gone(t):
        if not t:
            return False
        if t[0] in _FACE_TAGS:
            return t[1] in open_
        if t[0] == "tube":
            return faces_of.get(t[1], set()) <= open_
        if t[0] == "arm":
            return edge(t[2])
        if str(t[0]).startswith("bolt"):
            return edge(t[1])
        return False
    for kind in m.parts:
        m.parts[kind] = [p for p in m.parts[kind] if not gone(getattr(p, "tag", None))]
    m.glazed = [f for f in m.glazed if f not in open_]


def _build_struts(spec, dome):
    sp = spec.struts
    warnings = []
    parts = {k: [] for k in KINDS}
    r = S.reach(dome, sp)
    parts["Frame"] = S.struts(dome, sp, r)
    floor = None
    if not dome.closed:
        floor = Plane((0.0, 0.0, -1.0), -(dome.z_floor - sp.size / 2 - sp.wall - sp.clearance))
    hubs = {}
    for v in range(len(dome.verts)):
        pieces, cav = S.hub_pieces(dome, sp, r, v, floor)
        hubs[v] = (pieces, cav)
        parts["Connectors"] += pieces
    if not dome.closed and spec.foundation.enabled:
        # The struts on the floor ring are centred on the frame line, so the
        # slab sits under the hubs' lowest point.
        drop = sp.size / 2 + sp.wall + sp.clearance
        poly = []
        for x, y in dome.floor_polygon:
            rr = math.hypot(x, y)
            s = (rr + spec.foundation.outset) / rr
            poly.append((x * s, y * s))
        top = dome.z_floor - drop
        parts["Foundation"] = [prism(poly, top - spec.foundation.thickness, top, tag=("foundation",))]
    if (spec.wings.positions or spec.wings.passages) and not dome.closed:
        warnings.append("extension wings belong to the panel construction: left out")
    return Model(spec, dome, None, parts, [], warnings, hubs=hubs, reach=r)
