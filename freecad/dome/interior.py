"""Loft, centre column, cupola, foundation and extension wings (pure Python).

From a modern example of the type (the BESS DOME, bess-dome.com/product.html): the upper floor is carried by beams radiating
from one column in the middle of the ground floor and by the outer wall frame,
so no other structural wall is needed (2階部分については、1階中央の柱から放射状に
渡された梁と外壁フレームで支える); a cupola at the top vents the wall cavity
(キューポラ, 通気工法); extensions can be added radially in five directions from
the 15-sided plan (放射状に5方向に向けてエクステンション). Sizes of beams, column,
cupola and wings are not published: every size here is a default to edit.
"""

import math
from dataclasses import dataclass, field

from . import vec as V
from .framing import Plane, Poly, convex, plane_through


@dataclass
class LoftParams:
    enabled: bool = True
    height: float = 2700.0        # top of the loft floor above the ground floor
    beams: int = 10               # radial beams, evenly spaced
    beam_width: float = 120.0
    beam_depth: float = 240.0
    board: float = 30.0           # floor boards
    column: float = 240.0         # round column diameter
    head: float = 300.0           # radius of the column head the beams bear on
    void_angle: float = 144.0     # open to the roof over this sector (degrees)
    void_azimuth: float = 0.0     # centre of the open sector (degrees)


@dataclass
class CupolaParams:
    enabled: bool = True
    radius: float = 650.0         # centre to corner of the pentagon
    height: float = 450.0         # walls above the roof surface at the apex
    overhang: float = 120.0
    pitch: float = 25.0           # roof pitch, degrees


@dataclass
class WingParams:
    positions: list = field(default_factory=lambda: [0])   # of 0..4
    azimuth: float = 0.0          # direction of position 0, degrees
    width: float = 2700.0
    projection: float = 1800.0    # beyond the dome floor outline
    wall_height: float = 2400.0
    pitch: float = 30.0
    wall: float = 140.0
    roof: float = 150.0
    door: bool = True
    door_width: float = 900.0
    door_height: float = 2050.0


@dataclass
class FoundationParams:
    enabled: bool = True
    thickness: float = 300.0
    outset: float = 150.0


# ---------------------------------------------------------------- helpers

def prism(poly2d, z0, z1, tag=None):
    """Convex prism over a counter-clockwise convex polygon."""
    n = len(poly2d)
    verts = [(x, y, z0) for x, y in poly2d] + [(x, y, z1) for x, y in poly2d]
    faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    p = Poly(verts, faces, [])
    p.tag = tag
    return p


def clip(poly, a, b, c):
    """Keep the part of a 2D polygon with a*x + b*y <= c (Sutherland-Hodgman)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def section(planes, z, big=1e6):
    """Horizontal section at height z of the intersection of half-spaces."""
    poly = [(-big, -big), (big, -big), (big, big), (-big, big)]
    for pl in planes:
        a, b, c = pl.n[0], pl.n[1], pl.d - pl.n[2] * z
        if abs(a) < 1e-12 and abs(b) < 1e-12:
            if c < 0:
                return []
            continue
        poly = clip(poly, a, b, c)
        if len(poly) < 3:
            return []
    return poly


def exit_distance(planes, p0, u):
    """How far a ray from p0 along unit u stays inside the half-spaces."""
    t = math.inf
    for pl in planes:
        nu = V.dot(pl.n, u)
        if nu > 1e-12:
            t = min(t, (pl.d - V.dot(pl.n, p0)) / nu)
    return t


def _angle_in(a, lo, span):
    return (a - lo) % (2 * math.pi) <= span + 1e-9


# ---------------------------------------------------------------- loft

def loft_parts(dome, inner, lp, clear=10.0):
    """Column, column head, radial beams and floor boards.

    ``inner`` are the half-spaces of the clear space inside the frame; every
    part stays inside them, so nothing touches the dome boards except by
    contact at the beam ends (minus ``clear``)."""
    if not lp.enabled:
        return []
    zf = dome.z_floor
    z_top = zf + lp.height
    z_beam_top = z_top - lp.board
    z_beam_bot = z_beam_top - lp.beam_depth
    parts = []
    # Column: a 24-sided prism, close enough to round for a column.
    r = lp.column / 2
    circ = [(r * math.cos(2 * math.pi * k / 24), r * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    parts.append(prism(circ, zf, z_beam_bot, tag=("column",)))
    # Column head: a polygon with one flat face per beam direction (apothem
    # ``head``), so each beam bears flat against it.
    nb = max(6, lp.beams)
    a0 = math.radians(lp.void_azimuth) + math.pi
    rc = lp.head / math.cos(math.pi / nb)
    head = [(rc * math.cos(a0 + (k + 0.5) * 2 * math.pi / nb), rc * math.sin(a0 + (k + 0.5) * 2 * math.pi / nb))
            for k in range(nb)]
    parts.append(prism(head, z_beam_bot, z_beam_top, tag=("column head",)))
    void_lo = math.radians(lp.void_azimuth - lp.void_angle / 2)
    void = math.radians(lp.void_angle)
    floor_lo, floor_span = void_lo + void, 2 * math.pi - void
    hw = lp.beam_width / 2
    for k in range(max(0, lp.beams)):
        a = math.radians(lp.void_azimuth) + math.pi + 2 * math.pi * k / lp.beams
        a = (a + math.pi) % (2 * math.pi) - math.pi
        if lp.void_angle > 0 and not _angle_in(a, floor_lo, floor_span):
            continue
        u = (math.cos(a), math.sin(a), 0.0)
        w = (-math.sin(a), math.cos(a), 0.0)
        t = math.inf
        for sy in (-hw, hw):
            for z in (z_beam_bot, z_beam_top):
                p0 = V.add((0.0, 0.0, z), V.mul(w, sy))
                t = min(t, exit_distance(inner, p0, u))
        t -= clear
        r0 = lp.head if nb == lp.beams else rc
        if t <= r0 + 100:
            continue
        pl = [plane_through(V.mul(u, t), u), plane_through(V.mul(u, r0), V.mul(u, -1)),
              plane_through(V.mul(w, hw), w), plane_through(V.mul(w, -hw), V.mul(w, -1)),
              Plane((0, 0, 1.0), z_beam_top), Plane((0, 0, -1.0), -z_beam_bot)]
        b = convex(pl, tag=("beam", k))
        if b:
            parts.append(b)
    # Floor boards: the floor sector, split into convex pieces of at most 90 degrees.
    if floor_span > 1e-6:
        pieces = max(1, math.ceil(floor_span / (math.pi / 2) - 1e-9))
        step = floor_span / pieces
        for i in range(pieces):
            a0, a1 = floor_lo + i * step, floor_lo + (i + 1) * step
            planes = [Plane(p.n, p.d - clear) for p in inner if p.n[2] > -0.999999]
            # Keep the wedge between the rays at a0 and a1 (counter-clockwise).
            planes.append(Plane((math.sin(a0), -math.cos(a0), 0.0), 0.0))
            planes.append(Plane((-math.sin(a1), math.cos(a1), 0.0), 0.0))
            poly = section(planes, z_top)
            sec2 = section(planes, z_beam_top)
            for j in range(len(sec2)):
                p, q = sec2[j], sec2[(j + 1) % len(sec2)]
                poly = clip(poly, q[1] - p[1], p[0] - q[0], (q[1] - p[1]) * p[0] + (p[0] - q[0]) * p[1])
            if len(poly) >= 3:
                parts.append(prism(_dedupe(poly), z_beam_top, z_top, tag=("floor", i)))
    return parts


def _dedupe(poly):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) < 1e-6:
        out.pop()
    return out


# ---------------------------------------------------------------- cupola

def cupola_parts(dome, panels, cp):
    """A pentagonal vented cupola on the apex hub: five wedges standing on the
    five apex panels' sheathing, and a pyramid roof."""
    if not cp.enabled:
        return []
    d = dome
    apex = max(range(len(d.verts)), key=lambda i: d.verts[i][2])
    faces = d.faces_at(apex)
    nb = sorted({j for f in faces for j in d.faces[f] if j != apex},
                key=lambda j: V.azimuth(d.verts[j]))
    n = len(nb)
    az = [V.azimuth(d.verts[j]) for j in nb]
    corners = [(cp.radius * math.cos(a), cp.radius * math.sin(a)) for a in az]
    # Clear of the apex panels: the cupola must fit inside them.
    reach = min(math.hypot(d.verts[j][0], d.verts[j][1]) for j in nb)
    if cp.radius >= 0.9 * reach:
        raise ValueError(f"cupola radius must be below {0.9 * reach:.0f} mm for this dome")
    side = []
    for i in range(n):
        p, q = corners[i], corners[(i + 1) % n]
        nrm = V.unit((q[1] - p[1], p[0] - q[0], 0.0))
        side.append(plane_through((p[0], p[1], 0.0), nrm))
    z_top = d.verts[apex][2] + panels.fp.sheathing + cp.height
    parts = []
    for f in faces:
        out = panels.outer[f]
        planes = side + panels.cone(f) + [Plane(V.mul(out.n, -1), -(out.d + panels.fp.sheathing)),
                                          Plane((0.0, 0.0, 1.0), z_top)]
        w = convex(planes, tag=("cupola wall", f))
        if w:
            parts.append(w)
    # Roof: a pentagonal pyramid lid with an overhang.
    ro = cp.radius + cp.overhang / math.cos(math.pi / n)
    rise = ro * math.cos(math.pi / n) * math.tan(math.radians(cp.pitch))
    top = (0.0, 0.0, z_top + rise)
    planes = [Plane((0.0, 0.0, -1.0), -z_top)]
    for i in range(n):
        a0, a1 = az[i], az[(i + 1) % n]
        p = (ro * math.cos(a0), ro * math.sin(a0), z_top)
        q = (ro * math.cos(a1), ro * math.sin(a1), z_top)
        nrm = V.unit(V.cross(V.sub(q, p), V.sub(top, p)))
        if V.dot(nrm, (p[0], p[1], 0.0)) < 0:
            nrm = V.mul(nrm, -1)
        planes.append(plane_through(p, nrm))
    lid = convex(planes, tag=("cupola roof",))
    if lid:
        parts.append(lid)
    return parts


# ---------------------------------------------------------------- foundation

def foundation_parts(dome, fdp):
    if not fdp.enabled:
        return []
    poly = []
    for x, y in dome.floor_polygon:
        r = math.hypot(x, y)
        s = (r + fdp.outset) / r
        poly.append((x * s, y * s))
    return [prism(poly, dome.z_floor - fdp.thickness, dome.z_floor, tag=("foundation",))]


# ---------------------------------------------------------------- wings

def wing_frames(dome, wp):
    """Per wing: (azimuth, start radius, end radius). The wing runs from well
    inside the dome (the overlap is cut away later) to ``projection`` past
    the floor outline in its direction."""
    out = []
    poly = dome.floor_polygon
    for k in sorted(set(int(p) for p in wp.positions if 0 <= int(p) <= 4)):
        a = math.radians(wp.azimuth + 72.0 * k)
        u = (math.cos(a), math.sin(a), 0.0)
        # Floor outline radius in this direction.
        r_edge = math.inf
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            nrm = (q[1] - p[1], p[0] - q[0])
            nu = nrm[0] * u[0] + nrm[1] * u[1]
            if nu > 1e-12:
                r_edge = min(r_edge, (nrm[0] * p[0] + nrm[1] * p[1]) / nu)
        out.append((a, 0.45 * r_edge, r_edge + wp.projection, k))
    return out


def wing_profile(wp, inner=False):
    """Gable profile in the wing's (across, up) plane, floor at 0. The inner
    profile is the clear space: walls ``wall`` thick, roof ``roof`` thick."""
    hw = wp.width / 2
    tp = math.tan(math.radians(wp.pitch))
    ridge = wp.wall_height + hw * tp
    if not inner:
        return [(-hw, 0.0), (hw, 0.0), (hw, wp.wall_height), (0.0, ridge), (-hw, wp.wall_height)]
    hi = hw - wp.wall
    ri = ridge - wp.roof / math.cos(math.radians(wp.pitch))
    eave = ri - hi * tp
    return [(-hi, 0.0), (hi, 0.0), (hi, eave), (0.0, ri), (-hi, eave)]
