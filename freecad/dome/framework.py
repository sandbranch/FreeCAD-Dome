"""The geodesic dome framework: geometry, members and connectors (pure Python).

This is the first of the workbench's two parts: the frame of any geodesic
dome, built by any of the construction systems in
``docs/construction-systems.md``. The second part, the finished dome house
(walls, roof, loft, wings; ``model.py``), is separate and comes later.

A framework is a dome (``geodesic.DomeParams``), a member system and a
connector:

* ``struts``: one member per dome edge, a connector at every hub.
  Connectors: ``strap tube`` (boards on edge between paired steel straps
  welded to a tube, after US4491437) and ``printed`` (struts in the sockets
  of a printed hub).
* ``panels``: every triangle is a panel framed by its own three boards, two
  boards on every inner edge. Connectors: ``tube hubs``, ``hub plates``,
  ``bolted panels`` (see ``framing.py``).

``build(spec)`` gives a ``Framework``: parts by kind (``Members``,
``Connectors``, ``Hardware``), each a list of convex solids, plus what the
FreeCAD layer needs for its booleans (which bolt drills which part, the
printed hubs' sockets).

A strut lies in its edge's radial plane (the plane through the sphere
centre and both hub points). Every hub axis runs through the sphere centre,
so the radial plane of an edge holds the axes of both its hubs: a strut's
mid-plane, its straps and its bolts' directions all follow from that plane.
"""

import math
from dataclasses import dataclass, field

from . import vec as V
from .framing import FrameParams, Panels, Plane, convex, prism_planes
from .geodesic import DomeParams, build_dome

SYSTEMS = ("struts", "panels")
STRUT_CONNECTORS = ("strap tube", "printed")
PANEL_CONNECTORS = ("tube hubs", "hub plates", "bolted panels")
CONNECTORS = STRUT_CONNECTORS + PANEL_CONNECTORS
KINDS = ("Members", "Connectors", "Hardware")


@dataclass
class StrapTubeParams:
    """The strap tube hub (Timberline Geodesics, US4491437). The patent gives
    the form and no sizes; these defaults are a 4 in pipe and 1/4 in straps."""
    tube_diameter: float = 114.3   # outside; a 4 in pipe takes six 2x struts round it
    tube_wall: float = 6.0         # shown solid; reported only
    tube_length: float = 120.0     # boards may stand past the tube (the patent allows it)
    strap_thickness: float = 6.0
    strap_width: float = 64.0      # across the strut's depth; narrower than the strut
    strap_reach: float = 250.0     # how far the straps run along the strut past its end
    gap: float = 6.0               # strut end clear of the tube and of the other struts
    bolt_diameter: float = 12.0
    bolt_first: float = 60.0       # strut end to the first bolt
    bolt_spacing: float = 120.0    # between the two bolts
    head: float = 8.0
    nut: float = 10.0
    washer: float = 30.0


@dataclass
class PrintedParams:
    socket: float = 50.0
    wall: float = 4.0
    clearance: float = 0.4
    core: float = 12.0
    screw: float = 4.5             # hole through each sleeve for a wood screw into the stick; 0 = none


@dataclass
class Spec:
    dome: DomeParams = field(default_factory=lambda: DomeParams(radius=3000.0, wall_extension=0.0))
    system: str = "struts"
    connector: str = "strap tube"
    section: str = "rect"          # "rect" or "round" (round: printed hubs only)
    width: float = 38.0            # across the radial plane (2x = 38 mm)
    depth: float = 140.0           # in the radial plane, square to the strut (2x6 = 140 mm)
    strap: StrapTubeParams = field(default_factory=StrapTubeParams)
    printed: PrintedParams = field(default_factory=PrintedParams)
    frame: FrameParams = field(default_factory=FrameParams)   # panels: the rest of the panel values

    def key(self):
        def flat(o):
            return tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in sorted(vars(o).items()))
        return (flat(self.dome), self.system, self.connector, self.section, self.width, self.depth,
                flat(self.strap), flat(self.printed), flat(self.frame))


@dataclass
class Framework:
    spec: Spec
    dome: object
    parts: dict                      # kind -> [Poly]
    warnings: list
    drills: list = field(default_factory=list)    # (shank Poly, [tags it passes through])
    sockets: dict = field(default_factory=dict)   # printed: v -> [cavity Poly]
    setbacks: dict = field(default_factory=dict)  # (v, e) -> hub point to strut end, mm
    panels: object = None

    @property
    def connector(self):
        return self.spec.connector


# ------------------------------------------------------------------ struts

def strut_frame(dome, e):
    """(a, b, u, k1, k2) of edge e: u along it from a to b, k1 square to its
    radial plane, k2 in that plane square to u, pointing out of the sphere."""
    a, b = dome.verts[e[0]], dome.verts[e[1]]
    u = V.unit(V.sub(b, a))
    k1 = V.unit(V.cross(a, b))
    k2 = V.cross(u, k1)
    if V.dot(k2, V.add(a, b)) < 0:
        k2 = V.mul(k2, -1)
    return a, b, u, k1, k2


def leaving(dome, v, e):
    """Unit vector from hub v along edge e."""
    o = e[0] if e[1] == v else e[1]
    return V.unit(V.sub(dome.verts[o], dome.verts[v]))


def hub_axis(dome, v):
    return V.unit(dome.verts[v])


def radial_out(dome, v, e):
    """Unit vector square to the hub axis at v, in edge e's radial plane,
    towards the strut: the direction the strut's straps leave the tube."""
    a = hub_axis(dome, v)
    u = leaving(dome, v, e)
    return V.unit(V.sub(u, V.mul(a, V.dot(u, a))))


def section_planes(c, u, k1, k2, w, d, round_=False):
    """Side planes of a strut section about the line through c along u:
    ``w`` across k1, ``d`` along k2 (round: diameter w)."""
    if round_:
        return prism_planes(c, u, w / 2 / math.cos(math.pi / 16), 16)
    return [Plane(k1, V.dot(k1, c) + w / 2), Plane(V.mul(k1, -1), -V.dot(k1, c) + w / 2),
            Plane(k2, V.dot(k2, c) + d / 2), Plane(V.mul(k2, -1), -V.dot(k2, c) + d / 2)]


def strut(dome, e, w, d, s0, s1, round_=False, tag=None):
    """The strut on edge e, square cut ``s0`` from its first hub point and
    ``s1`` from its second."""
    a, b, u, k1, k2 = strut_frame(dome, e)
    pl = section_planes(a, u, k1, k2, w, d, round_)
    pl += [Plane(V.mul(u, -1), -(V.dot(u, a) + s0)), Plane(u, V.dot(u, b) - s1)]
    return convex(pl, tag=tag or ("strut", e))


def _pair_angles(dome, v):
    """Angles about the hub axis between neighbouring struts at v (radians)."""
    a = hub_axis(dome, v)
    ref = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = V.unit(V.sub(ref, V.mul(a, V.dot(ref, a))))
    e2 = V.cross(a, e1)
    az = sorted(math.atan2(V.dot(r, e2), V.dot(r, e1))
                for r in (radial_out(dome, v, e) for e in dome.edges if v in e))
    return [((az[(i + 1) % len(az)] - az[i]) % (2 * math.pi)) or 2 * math.pi for i in range(len(az))]


# ------------------------------------------------------------- strap tube

class StrapTube:
    """Boards on edge, each between a pair of flat straps welded to a tube on
    the hub axis, two bolts through straps and board. Strut ends are square;
    each stops clear of the tube and of the next strut's straps."""

    def __init__(self, dome, spec):
        self.d, self.s, self.p = dome, spec, spec.strap
        self.half = spec.width / 2 + self.p.strap_thickness   # board plus a strap, each side
        self.rc = self.p.tube_diameter / 2 / math.cos(math.pi / 24)   # 24-gon circumradius
        self.warnings = []
        self._setback = {}

    def tube_radius(self, v):
        """Circumradius of the tube at hub v: ``TubeDiameter``, or more where
        the struts crowd it, so neighbouring straps still clear each other at
        the tube wall (they are welded to it)."""
        r = self.rc
        for th in _pair_angles(self.d, v):
            if th < math.pi:
                r = max(r, self.half / math.sin(th / 2) + 0.01)
        return r

    def strap_root(self, v):
        """Where a strap's inner end stands, out from the hub axis: far enough
        in that its outer corner is inside the tube wall too (the tube is
        round, the strap stands off the strut's mid-plane), so every strap
        is welded along its whole end. Tube and straps are one weldment."""
        r_in = self.tube_radius(v) * math.cos(math.pi / 24)
        return math.sqrt(max(r_in * r_in - self.half * self.half, 0.0)) - 1.0

    def clear_radius(self, v):
        """Distance from the hub axis, square to it, beyond which a strut end
        clears the tube and the neighbouring struts' straps."""
        need = self.tube_radius(v) + self.p.gap
        for th in _pair_angles(self.d, v):
            if th < math.pi:
                need = max(need, (self.half + self.p.gap / 2) / math.sin(th / 2))
        return need

    def setback(self, v, e):
        """Hub point to the strut end along the strut: every corner of the end
        stands ``clear_radius`` out from the hub axis."""
        key = (v, e)
        if key not in self._setback:
            d = self.d
            p = d.verts[v]
            u = leaving(d, v, e)
            _, _, _, k1, k2 = strut_frame(d, e)
            rr = radial_out(d, v, e)
            need = self.clear_radius(v)
            ur = V.dot(u, rr)
            s = 0.0
            for y in (-self.s.depth / 2, self.s.depth / 2):
                s = max(s, (need - y * V.dot(k2, rr)) / ur)
            self._setback[key] = s
        return self._setback[key]

    def tube(self, v):
        d, p = self.d, self.d.verts[v]
        a = hub_axis(d, v)
        h = self.p.tube_length / 2
        pl = prism_planes(p, a, self.tube_radius(v), 24)
        pl += [Plane(a, V.dot(a, p) + h), Plane(V.mul(a, -1), -V.dot(a, p) + h)]
        return convex(pl, tag=("tube", v))

    def straps(self, v, e):
        d, p = self.d, self.d.verts[v]
        u = leaving(d, v, e)
        _, _, _, k1, k2 = strut_frame(d, e)
        rr = radial_out(d, v, e)
        s = self.setback(v, e)
        w2, t = self.s.width / 2, self.p.strap_thickness
        out = []
        for side, sg in (("+", 1), ("-", -1)):
            n = V.mul(k1, sg)
            pl = [Plane(V.mul(n, -1), -(V.dot(n, p) + w2)), Plane(n, V.dot(n, p) + w2 + t),
                  Plane(k2, V.dot(k2, p) + self.p.strap_width / 2),
                  Plane(V.mul(k2, -1), -V.dot(k2, p) + self.p.strap_width / 2),
                  Plane(V.mul(rr, -1), -(V.dot(rr, p) + self.strap_root(v))),   # into the tube wall
                  Plane(u, V.dot(u, p) + s + self.p.strap_reach)]
            q = convex(pl, tag=("strap", v, e, side))
            if q is not None:
                out.append(q)
        return out

    def bolts(self, v, e):
        """Two bolts square to the radial plane: shank, head, nut each."""
        d, p = self.d, self.d.verts[v]
        u = leaving(d, v, e)
        _, _, _, k1, _ = strut_frame(d, e)
        s = self.setback(v, e)
        w2, t, P = self.s.width / 2, self.p.strap_thickness, self.p
        out = []
        for i in range(2):
            c = V.add(p, V.mul(u, s + P.bolt_first + i * P.bolt_spacing))
            reach = w2 + t + P.nut + 2.0
            sh = prism_planes(c, k1, P.bolt_diameter / 2 / math.cos(math.pi / 12), 12)
            sh += [Plane(k1, V.dot(k1, c) + reach), Plane(V.mul(k1, -1), -V.dot(k1, c) + w2 + t + P.head)]
            out.append(convex(sh, tag=("bolt shank", (v, e), i)))
            for kind, sg, h in (("bolt nut", 1, P.nut), ("bolt head", -1, P.head)):
                n = V.mul(k1, sg)
                hp = prism_planes(c, k1, P.washer / 2 / math.cos(math.pi / 6), 6)
                hp += [Plane(V.mul(n, -1), -(V.dot(n, c) + w2 + t)), Plane(n, V.dot(n, c) + w2 + t + h)]
                out.append(convex(hp, tag=(kind, (v, e), i)))
        return [q for q in out if q is not None]

    def check(self):
        """Warnings: straps longer than the strut, bolts past the strap."""
        P = self.p
        if P.bolt_first + P.bolt_spacing + P.washer / 2 > P.strap_reach:
            self.warnings.append("the second bolt's washer runs past the strap end: "
                                 "lengthen StrapReach or move the bolts in")
        for e in self.d.edges:
            L = V.length(V.sub(self.d.verts[e[1]], self.d.verts[e[0]]))
            s0, s1 = self.setback(e[0], e), self.setback(e[1], e)
            if s0 + s1 + 2 * P.strap_reach > L:
                self.warnings.append(f"straps from both hubs meet on edge {e}: shorten StrapReach")
                break
        big = [self.tube_radius(v) for v in range(len(self.d.verts)) if self.tube_radius(v) > self.rc + 1e-6]
        if big:
            dmax = 2 * max(big) * math.cos(math.pi / 24)
            self.warnings.append(
                f"{len(big)} hubs crowd their struts too close for a {self.p.tube_diameter:.1f} mm tube: "
                f"their tubes are made larger, up to {dmax:.0f} mm (or set TubeDiameter to that)")


def _screw_hole(dome, v, e, r, sp, d):
    """A hole of diameter d square to the shell through the middle of a
    printed sleeve: one wood screw from outside fixes the stick."""
    p = dome.verts[v]
    u = leaving(dome, v, e)
    _, _, _, _, k2 = strut_frame(dome, e)
    c = V.add(p, V.mul(u, r + sp.socket / 2))
    h = sp.size / 2 + sp.clearance + sp.wall + 2.0
    pl = prism_planes(c, k2, d / 2 / math.cos(math.pi / 12), 12)
    pl += [Plane(k2, V.dot(k2, c) + h), Plane(V.mul(k2, -1), -V.dot(k2, c))]   # outer wall only
    return convex(pl, tag=("screw hole", v, e))


def _build_struts(spec, dome):
    parts = {k: [] for k in KINDS}
    fw = Framework(spec, dome, parts, [])
    round_ = spec.section == "round"
    if spec.connector == "printed":
        from . import struts as S
        sp = S.StrutParams(section="round" if round_ else "square", size=spec.width,
                           socket=spec.printed.socket, wall=spec.printed.wall,
                           clearance=spec.printed.clearance, core=spec.printed.core)
        r = S.reach(dome, sp)
        floor = None
        if not dome.closed:
            floor = Plane((0.0, 0.0, -1.0), -(dome.z_floor - sp.size / 2 - sp.wall - sp.clearance))
        for e in dome.edges:
            q = strut(dome, e, spec.width, spec.width, r, r, round_)
            if q is not None:
                parts["Members"].append(q)
            fw.setbacks[(e[0], e)] = fw.setbacks[(e[1], e)] = r
        for v in range(len(dome.verts)):
            pieces, cav = S.hub_pieces(dome, sp, r, v, floor)
            parts["Connectors"] += pieces
            if spec.printed.screw > 0:
                cav += [_screw_hole(dome, v, e, r, sp, spec.printed.screw) for e in dome.edges if v in e]
            fw.sockets[v] = cav
        if spec.depth != spec.width:
            fw.warnings.append("printed hubs take square or round struts: depth set to the width")
        return fw
    if spec.connector != "strap tube":
        raise ValueError(f"unknown strut connector {spec.connector!r}")
    if round_:
        fw.warnings.append("strap tube hubs hold boards: section taken as rectangular")
    hub = StrapTube(dome, spec)
    for e in dome.edges:
        s0, s1 = hub.setback(e[0], e), hub.setback(e[1], e)
        fw.setbacks[(e[0], e)], fw.setbacks[(e[1], e)] = s0, s1
        q = strut(dome, e, spec.width, spec.depth, s0, s1)
        if q is None:
            fw.warnings.append(f"edge {e} is too short for its hubs: no strut")
            continue
        parts["Members"].append(q)
    for v in range(len(dome.verts)):
        q = hub.tube(v)
        if q is not None:
            parts["Connectors"].append(q)
        for e in (x for x in dome.edges if v in x):
            parts["Connectors"] += hub.straps(v, e)
            hw = hub.bolts(v, e)
            parts["Hardware"] += hw
            for q in hw:
                if q.tag[0] == "bolt shank":
                    fw.drills.append((q, [("strut", e), ("strap", v, e, "+"), ("strap", v, e, "-"),
                                          ("bolt head",) + q.tag[1:], ("bolt nut",) + q.tag[1:]]))
    hub.check()
    fw.warnings += hub.warnings
    return fw


# ------------------------------------------------------------------ panels

def _build_panels(spec, dome):
    fp = FrameParams(**{**vars(spec.frame), "thickness": spec.width, "depth": spec.depth,
                        "connection": spec.connector})
    panels = Panels(dome, fp)
    parts = {k: [] for k in KINDS}
    fw = Framework(spec, dome, parts, [], panels=panels)
    for f in range(len(dome.faces)):
        for e in panels.face_edges(f):
            b = panels.board(f, e)
            if b is None:
                fw.warnings.append(f"panel {f}: board on edge {e} is empty (boards too thick?)")
            else:
                parts["Members"].append(b)
    for q in panels.connectors():
        (parts["Hardware"] if q.tag[0].startswith("bolt") else parts["Connectors"]).append(q)
    for q in parts["Hardware"]:
        if q.tag[0] == "bolt shank":
            e = q.tag[1]
            fw.drills.append((q, [("board", f, e) for f in dome.edge_faces[e]] +
                              [("arm", v, e) for v in e] + [("bolt head",) + q.tag[1:],
                                                            ("bolt nut",) + q.tag[1:]]))
    return fw


def build(spec=None):
    spec = spec or Spec()
    dome = build_dome(spec.dome)
    if spec.system == "struts":
        if spec.connector not in STRUT_CONNECTORS:
            raise ValueError(f"{spec.connector!r} is not a strut connector ({', '.join(STRUT_CONNECTORS)})")
        return _build_struts(spec, dome)
    if spec.system == "panels":
        if spec.connector not in PANEL_CONNECTORS:
            raise ValueError(f"{spec.connector!r} is not a panel connector ({', '.join(PANEL_CONNECTORS)})")
        return _build_panels(spec, dome)
    raise ValueError(f"unknown system {spec.system!r}")


def drilled_by(framework):
    """{tag: [shank]}: for each part, the bolt shanks that pass through it."""
    out = {}
    for shank, tags in framework.drills:
        for t in tags:
            out.setdefault(t, []).append(shank)
    return out


# --------------------------------------------------------------- schedules

def hub_signature(dome, v, digits=1):
    """What a hub is, up to a turn about its axis: for each strut in turn
    round the axis, (angle to the next strut about the axis, the strut's
    tilt out of the plane square to the axis), degrees. Mirror images
    count as different."""
    a = hub_axis(dome, v)
    ref = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = V.unit(V.sub(ref, V.mul(a, V.dot(ref, a))))
    e2 = V.cross(a, e1)
    items = []
    for e in dome.edges:
        if v in e:
            u = leaving(dome, v, e)
            az = math.degrees(math.atan2(V.dot(u, e2), V.dot(u, e1))) % 360
            items.append((az, math.degrees(math.asin(max(-1.0, min(1.0, V.dot(u, a)))))))
    items.sort()
    n = len(items)
    gaps = [((items[(i + 1) % n][0] - items[i][0]) % 360, items[i][1]) for i in range(n)]
    rots = [tuple((round(g, digits), round(t, digits)) for g, t in gaps[i:] + gaps[:i]) for i in range(n)]
    return min(rots)


def member_rows(fw):
    """Struts: one row per distinct cut piece (edge class and cut length)."""
    if fw.spec.system != "struts":
        return []
    d, sp = fw.dome, fw.spec
    rows = {}
    for e in d.edges:
        L = V.length(V.sub(d.verts[e[1]], d.verts[e[0]]))
        s0, s1 = fw.setbacks.get((e[0], e), 0.0), fw.setbacks.get((e[1], e), 0.0)
        key = (d.edge_class[e], round(L - s0 - s1))
        r = rows.setdefault(key, {"class": key[0], "cut_length_mm": key[1], "count": 0,
                                  "chord_mm": round(L, 1)})
        r["count"] += 1
    out = sorted(rows.values(), key=lambda r: (r["class"], r["cut_length_mm"]))
    sec = (f"{sp.width:.0f} round" if sp.section == "round" else
           f"{sp.width:.0f} x {sp.width if sp.connector == 'printed' else sp.depth:.0f}")
    for r in out:
        r["section_mm"] = sec
        r["ends"] = "square"
        if sp.connector == "strap tube":
            P = sp.strap
            r["holes_from_each_end_mm"] = f"{P.bolt_first:.0f}, {P.bolt_first + P.bolt_spacing:.0f}"
    return out


def hub_rows(fw):
    """Strut systems: one row per hub type, with what it takes to make one."""
    if fw.spec.system != "struts":
        return []
    d = fw.dome
    groups = {}
    for v in range(len(d.verts)):
        groups.setdefault(hub_signature(d, v), []).append(v)
    hub = StrapTube(d, fw.spec) if fw.spec.connector == "strap tube" else None
    rows = []
    for i, (sig, vs) in enumerate(sorted(groups.items(), key=lambda t: (len(t[0]), t[0]))):
        r = {"hub": f"H{i + 1}", "count": len(vs), "struts": len(sig),
             "angles_deg": "; ".join(f"{g:.1f} tilt {t:+.1f}" for g, t in sig)}
        if fw.spec.connector == "printed":
            r["print"] = f"hub_{r['hub']}_x{len(vs)}.stl"
            r["first"] = vs[0]
        if hub is not None:
            r["tube_mm"] = round(2 * max(hub.tube_radius(v) for v in vs) * math.cos(math.pi / 24), 1)
            r["tube_length_mm"] = fw.spec.strap.tube_length
            r["strap_pairs"] = len(sig)
        rows.append(r)
    return rows


def report(fw):
    """Plain text: members to cut, hubs to make."""
    sp = fw.spec
    out = [f"Framework: {sp.system}, {sp.connector}; {len(fw.dome.edges)} edges, "
           f"{len(fw.dome.verts)} hubs, {len(fw.dome.faces)} triangles"]
    mem = member_rows(fw)
    if mem:
        out += ["", "Struts (cut lengths, square ends):"]
        for r in mem:
            extra = f", bolt holes at {r['holes_from_each_end_mm']} mm from each end" \
                if "holes_from_each_end_mm" in r else ""
            sec = r["section_mm"].replace(" round", " mm round") if "round" in r["section_mm"] \
                else r["section_mm"] + " mm"
            out.append(f"  {r['class']}: {r['count']:3d} x {r['cut_length_mm']} mm "
                       f"({sec}, chord {r['chord_mm']} mm){extra}")
    hubs = hub_rows(fw)
    if hubs:
        out += ["", "Hubs (per strut round the axis: angle to the next strut, the strut's tilt "
                "out of the plane square to the axis):"]
        for r in hubs:
            tube = f", tube {r['tube_mm']} x {r['tube_length_mm']:.0f} mm, {r['strap_pairs']} strap pairs" \
                if "tube_mm" in r else ""
            out.append(f"  {r['hub']}: {r['count']:3d} x {r['struts']} struts{tube}; {r['angles_deg']}")
    if fw.warnings:
        out += ["", "Warnings:"] + [f"  {w}" for w in fw.warnings]
    return "\n".join(out)
