"""Ball and socket hubs: a moulded hub with five or six sockets round its
axis, a ball connector screwed to each stick end, the balls clamped in the
sockets. The defaults are the published dimensions of the Hubs product
(Build With Hubs Ltd, UK), from its part specs PDF (2017), drawings read on
2026-12-09; see docs/connector-catalogue.md, section 3.

From the drawings (verified):

- 5-way hub 52.6 mm across, 6-way 54.6 mm, both 14 mm high; hub centre to
  ball centre 18 mm (5-way) and 19 mm (6-way); 16 mm sockets; 6.1 mm centre
  hole for an M6 x 25 countersunk screw (head 12 mm).
- Ball connector: 16 mm ball, 30.4 mm overall (so the ball is cut flat
  5.4 mm past its centre), 25 mm from its base to the ball centre, a 16 mm
  base, 2 mm walls, a 4.8 mm screw hole; a 4.5 x 65 mm countersunk wood screw
  into the stick.
- Locking plate 30 mm across, 1.5 mm thick; M6 wing nut.

Read off the drawings by scale, not dimensioned there (marked as ours): the
neck about 9 mm across, the base flange about 3.3 mm thick, the socket mouth
12.5 mm (dimensioned, but what it spans is our reading). Which face the
locking plate goes on is our reading too; a 16 mm ball in a 14 mm hub stands
1 mm proud of each face, so the plate bears on the balls and clamps them.

Geometry. The hub's mid-plane is square to the hub axis, through the node.
Its sockets sit at fixed angles (72 or 60 degrees apart), so each stick runs
from ball centre to ball centre and the ball joint takes the rest: the
stick's tilt below the hub plane (the maker's calculator says 17 degrees on
2V) and any turn sideways from its socket. Both are reported; the maker
publishes no limit for them.
"""
import itertools
import math
from dataclasses import dataclass

from . import vec as V
from .framing import Plane, convex, prism_planes

PRODUCT = "Hubs (Build With Hubs Ltd, UK), dimensions from its part specs (2017)"


@dataclass
class BallHubParams:
    radius5: float = 18.0          # hub centre to ball centre, 5-way
    radius6: float = 19.0          # the same, 6-way
    outer5: float = 52.6           # hub diameter, 5-way
    outer6: float = 54.6
    height: float = 14.0
    ball: float = 16.0
    ball_flat: float = 5.4         # 30.4 overall less 25 base to centre
    base: float = 25.0             # ball centre to the connector's base (the stick end)
    neck: float = 9.0              # ours, read off the drawing by scale
    flange: float = 16.0
    flange_thickness: float = 3.3  # ours, read off the drawing by scale
    mouth: float = 12.5
    centre_hole: float = 6.1
    screw: float = 4.5             # wood screw into the stick
    screw_in_stick: float = 40.0   # 65 mm screw, head seated in the connector (ours); maker: pilot 35 mm
    hub_screw: float = 6.0
    hub_screw_length: float = 25.0
    hub_screw_head: float = 12.0
    plate: float = 30.0
    plate_thickness: float = 1.5
    max_stick: float = 32.0        # wider sticks must be tapered (booklet p. 10)
    max_diameter: float = 5500.0   # the maker's calculator warns above this


def sphere_planes(c, r, n=48):
    """A convex polyhedron round a sphere: n tangent planes, Fibonacci spread."""
    out = []
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        s = math.sqrt(1 - z * z)
        d = (s * math.cos(i * g), s * math.sin(i * g), z)
        out.append(Plane(d, V.dot(d, c) + r))
    return out


def _angle(x, y):
    return math.atan2(y, x)


class BallHub:
    def __init__(self, dome, spec):
        self.dome, self.spec = dome, spec
        self.p = spec.ballhub
        self.warnings = []
        self.edges_at = {v: [] for v in range(len(dome.verts))}
        for e in dome.edges:
            for v in e:
                self.edges_at[v].append(e)
        self.layout = {v: self._fit(v) for v in range(len(dome.verts))}

    # ---------------------------------------------------------------- layout
    def frame(self, v):
        """(p, a, x, y): node, hub axis and two directions in the hub plane."""
        p = self.dome.verts[v]
        a = V.unit(p)
        ref = (0.0, 0.0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.0, 0.0)
        x = V.unit(V.cross(ref, a))
        y = V.cross(a, x)
        return p, a, x, y

    def ways(self, v):
        return self.layout[v][0]

    def _fit(self, v):
        """The 5-way or 6-way hub, turned and with a socket for each stick,
        whose largest sideways turn of a stick from its socket is least (a
        4-strut base hub takes a 6-way, as in the maker's 2V kit). Returns
        (ways, turn of socket 0, {edge: socket})."""
        es = self.edges_at[v]
        fits = [self._fit_n(v, n) for n in (5, 6) if n >= len(es)] or [self._fit_n(v, 6)]
        res, n, t0, socks = min(fits, key=lambda f: f[0])
        return n, t0, socks

    def _fit_n(self, v, n):
        p, a, x, y = self.frame(v)
        es = self.edges_at[v]
        ang = {}
        for e in es:
            o = e[0] if e[1] == v else e[1]
            u = V.sub(self.dome.verts[o], p)
            ang[e] = _angle(V.dot(u, x), V.dot(u, y))
        es = sorted(es, key=lambda e: ang[e])
        step = 2 * math.pi / n
        best = None
        if len(es) > n:
            self.warnings.append(f"hub {v} has {len(es)} struts: ball hubs take at most 6")
            es = es[:n]
        best = None
        # The struts keep their order round the axis; choose which sockets.
        for socks in itertools.combinations(range(n), len(es)):
            for shift in range(len(es)):
                order = es[shift:] + es[:shift]
                diffs = [ang[e] - k * step for e, k in zip(order, socks)]
                # Circular mean of the offsets, then the worst residual.
                t0 = math.atan2(sum(math.sin(d) for d in diffs), sum(math.cos(d) for d in diffs))
                res = max(abs(math.remainder(d - t0, 2 * math.pi)) for d in diffs)
                if best is None or res < best[0]:
                    best = (res, t0, dict(zip(order, socks)))
        return best[0], n, best[1], best[2]

    def socket_dir(self, v, k):
        p, a, x, y = self.frame(v)
        n, t0, _ = self.layout[v]
        t = t0 + k * 2 * math.pi / n
        return V.add(V.mul(x, math.cos(t)), V.mul(y, math.sin(t)))

    def ball_centre(self, v, e=None, k=None):
        n, _, socks = self.layout[v]
        k = socks[e] if k is None else k
        r = self.p.radius5 if n == 5 else self.p.radius6
        return V.add(self.dome.verts[v], V.mul(self.socket_dir(v, k), r))

    def stick_axis(self, v, e):
        """Unit vector from this end's ball centre to the other end's."""
        o = e[0] if e[1] == v else e[1]
        return V.unit(V.sub(self.ball_centre(o, e), self.ball_centre(v, e)))

    def turns(self, v, e):
        """(tilt below the hub plane, sideways turn from the socket), degrees."""
        p, a, x, y = self.frame(v)
        u = self.stick_axis(v, e)
        tilt = math.degrees(math.asin(max(-1.0, min(1.0, -V.dot(u, a)))))
        s = self.socket_dir(v, self.layout[v][2][e])
        flat = V.unit(V.sub(u, V.mul(a, V.dot(u, a))))
        side = math.degrees(math.atan2(V.dot(V.cross(s, flat), a), V.dot(s, flat)))
        return tilt, side

    def stick_length(self, e):
        c0, c1 = self.ball_centre(e[0], e), self.ball_centre(e[1], e)
        return V.dist(c0, c1) - 2 * self.p.base

    # ---------------------------------------------------------------- parts
    def stick(self, e):
        sp = self.spec
        c0, c1 = self.ball_centre(e[0], e), self.ball_centre(e[1], e)
        u = V.unit(V.sub(c1, c0))
        k1 = V.cross(c0, c1)
        k1 = V.unit(k1) if V.length(k1) > 1e-9 else V.unit(V.cross(u, (0.0, 0.0, 1.0)))
        k2 = V.cross(u, k1)
        if V.dot(k2, V.add(c0, c1)) < 0:
            k2 = V.mul(k2, -1)
        if sp.section == "round":
            pl = prism_planes(c0, u, sp.width / 2 / math.cos(math.pi / 16), 16)
        else:
            pl = [Plane(k1, V.dot(k1, c0) + sp.width / 2), Plane(V.mul(k1, -1), -V.dot(k1, c0) + sp.width / 2),
                  Plane(k2, V.dot(k2, c0) + sp.depth / 2), Plane(V.mul(k2, -1), -V.dot(k2, c0) + sp.depth / 2)]
        b = self.p.base
        pl += [Plane(V.mul(u, -1), -(V.dot(u, c0) + b)), Plane(u, V.dot(u, c1) - b)]
        return convex(pl, tag=("strut", e))

    def hub_pieces(self, v):
        """The hub body (a core and one block per socket, fused in FreeCAD),
        and its cavities: a socket for every ball, a mouth along each stick,
        the centre hole."""
        P = self.p
        p, a, x, y = self.frame(v)
        n, _, socks = self.layout[v]
        rb = P.radius5 if n == 5 else P.radius6
        R = (P.outer5 if n == 5 else P.outer6) / 2
        h = P.height / 2
        top, bot = Plane(a, V.dot(a, p) + h), Plane(V.mul(a, -1), -V.dot(a, p) + h)
        core = convex(prism_planes(p, a, rb - P.ball / 2 + 2.0, 24) + [top, bot], tag=("hub", v, "core"))
        pieces = [core] if core is not None else []
        w = P.ball / 2 + 2.5
        for k in range(n):
            s = self.socket_dir(v, k)
            t = V.cross(a, s)
            q = convex([top, bot, Plane(s, V.dot(s, p) + R), Plane(V.mul(s, -1), -V.dot(s, p)),
                        Plane(t, V.dot(t, p) + w), Plane(V.mul(t, -1), -V.dot(t, p) + w)],
                       tag=("hub", v, "arm", k))
            if q is not None:
                pieces.append(q)
        cav = []
        for k in range(n):
            c = self.ball_centre(v, k=k)
            cav.append(convex(sphere_planes(c, P.ball / 2 + 0.6), tag=("socket", v, k)))
        for e, k in socks.items():
            c = self.ball_centre(v, e)
            u = self.stick_axis(v, e)
            cav.append(convex(prism_planes(c, u, P.mouth / 2, 16) +
                              [Plane(V.mul(u, -1), -V.dot(u, c)), Plane(u, V.dot(u, c) + 40.0)],
                              tag=("mouth", v, e)))
        cav.append(convex(prism_planes(p, a, P.centre_hole / 2, 12) +
                          [Plane(a, V.dot(a, p) + h + 1), Plane(V.mul(a, -1), -V.dot(a, p) + h + 1)],
                          tag=("centre hole", v)))
        return pieces, [c for c in cav if c is not None]

    def ball(self, v, e):
        """The ball connector at this end: ball (cut flat on the hub side),
        neck and base flange, as three convex pieces fused in FreeCAD."""
        P = self.p
        c = self.ball_centre(v, e)
        u = self.stick_axis(v, e)
        out = []
        q = convex(sphere_planes(c, P.ball / 2) + [Plane(V.mul(u, -1), -V.dot(u, c) + P.ball_flat)],
                   tag=("ball", v, e, "ball"))
        out.append(q)
        f0 = P.base - P.flange_thickness
        out.append(convex(prism_planes(c, u, P.neck / 2, 16) +
                          [Plane(V.mul(u, -1), -V.dot(u, c)), Plane(u, V.dot(u, c) + f0)],
                          tag=("ball", v, e, "neck")))
        out.append(convex(prism_planes(c, u, P.flange / 2, 24) +
                          [Plane(V.mul(u, -1), -(V.dot(u, c) + f0)), Plane(u, V.dot(u, c) + P.base)],
                          tag=("ball", v, e, "flange")))
        return [q for q in out if q is not None]

    def screw(self, v, e):
        """The wood screw from inside the connector into the stick end."""
        P = self.p
        c = self.ball_centre(v, e)
        u = self.stick_axis(v, e)
        s0, s1 = 4.0, P.base + P.screw_in_stick
        return convex(prism_planes(c, u, P.screw / 2, 12) +
                      [Plane(V.mul(u, -1), -(V.dot(u, c) + s0)), Plane(u, V.dot(u, c) + s1)],
                      tag=("wood screw", v, e))

    def hub_hardware(self, v):
        """Locking plate on the outer face, M6 screw through the axis, wing nut inside."""
        P = self.p
        p, a, _, _ = self.frame(v)
        h = P.height / 2
        z = V.dot(a, p)
        # A 16 mm ball in a 14 mm hub stands 1 mm proud of each face: the
        # plate bears on the balls and clamps them (our reading of the drawings).
        z0 = z + max(h, P.ball / 2) + 0.05
        plate = convex(prism_planes(p, a, P.plate / 2, 24) +
                       [Plane(V.mul(a, -1), -z0), Plane(a, z0 + P.plate_thickness)],
                       tag=("locking plate", v))
        head_top = z0 + P.plate_thickness + 3.5
        shank = convex(prism_planes(p, a, P.hub_screw / 2, 12) +
                       [Plane(a, head_top), Plane(V.mul(a, -1), -(head_top - P.hub_screw_length))],
                       tag=("hub screw", v))
        nut = convex(prism_planes(p, a, 6.5, 6) +
                     [Plane(a, z - h), Plane(V.mul(a, -1), -(z - h - 6.0))], tag=("wing nut", v))
        return [q for q in (plate, shank, nut) if q is not None]

    # ---------------------------------------------------------------- checks
    def check(self):
        sp, P = self.spec, self.p
        if max(sp.width, sp.depth if sp.section != "round" else 0) > P.max_stick:
            self.warnings.append(f"sticks wider than {P.max_stick:.0f} mm must be tapered at the ends "
                                 "to fit the socket (maker's booklet)")
        if 2 * self.dome.params.radius > P.max_diameter:
            self.warnings.append(f"a {2 * self.dome.params.radius / 1000:.1f} m dome is over the maker's "
                                 f"{P.max_diameter / 1000:.1f} m limit for these hubs")
        if any(len(f) > 3 for f in self.dome.faces):
            self.warnings.append("ball hubs are pin joints: struts on hexagons fold")

    def summary(self):
        tilts, sides = [], []
        for e in self.dome.edges:
            for v in e:
                t, s = self.turns(v, e)
                tilts.append(t)
                sides.append(abs(s))
        n5 = sum(1 for v in self.layout if self.layout[v][0] == 5)
        return {"five_way": n5, "six_way": len(self.layout) - n5, "balls": 2 * len(self.dome.edges),
                "tilt_deg": (min(tilts), max(tilts)), "side_deg": max(sides)}
