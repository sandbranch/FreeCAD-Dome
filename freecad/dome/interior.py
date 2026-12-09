"""Loft, centre column, stair, cupola, foundation and extension wings (pure Python).

From a modern example of the type (the BESS DOME, bess-dome.com/product.html): the upper floor is carried by beams radiating
from one column in the middle of the ground floor and by the outer wall frame,
so no other structural wall is needed (2階部分については、1階中央の柱から放射状に
渡された梁と外壁フレームで支える); a cupola at the top vents the wall cavity
(キューポラ, 通気工法); extensions can be added radially in five directions from
the 15-sided plan (放射状に5方向に向けてエクステンション).

R.C.CORE's patents add (JP2014066113A, JP2014066114A): the column is square
glulam with a steel head; at most five floor beams meet the head, 72 degrees
apart, so three, four or five beams leave a void of 216, 144 or 72 degrees;
the column's top is at the top of the lowest row of triangles; the floor is
plywood on joists. And (JP5799477B2) the cupola is the dome's own top: the
five apex triangles stand on five rectangular walls rising from the apex
pentagon. Sizes are not published: every size here is a default to edit.
"""

import dataclasses
import math
from dataclasses import dataclass, field

from . import vec as V
from .framing import Plane, Poly, convex, plane_through


@dataclass
class LoftParams:
    enabled: bool = True
    height: float = 2650.0        # top of the loft floor above the ground floor
    beams: int = 4                # radial beams
    beam_spacing: float = 72.0    # degrees between beams
    beam_width: float = 120.0
    beam_depth: float = 300.0
    board: float = 28.0           # plywood deck
    joist_width: float = 45.0
    joist_depth: float = 200.0
    joist_spacing: float = 455.0
    column: float = 180.0         # square column, side
    head: float = 250.0           # column head, centre to each flat
    void_azimuth: float = 180.0   # centre of the open sector (degrees)

    @property
    def void_angle(self):
        """The sector the beams leave open, degrees."""
        if self.beams < 2:
            return 360.0
        return max(0.0, 360.0 - (self.beams - 1) * self.beam_spacing)


@dataclass
class CupolaParams:
    enabled: bool = True
    height: float = 600.0         # the apex triangles are raised this far
    wall: float = 90.0            # the five walls (vented: louvres not modelled)


@dataclass
class StairParams:
    enabled: bool = True
    radius: float = 800.0         # spiral stair, centre of the pole to tread end
    pole: float = 100.0
    tread_angle: float = 30.0     # degrees per tread
    tread: float = 40.0           # tread thickness
    rise: float = 200.0           # most rise per step


@dataclass
class WingParams:
    positions: list = field(default_factory=lambda: [0])   # of 0..4
    azimuth: float = 0.0          # direction of position 0, degrees
    width: float = 2700.0
    projection: float = 1800.0    # beyond the dome floor outline
    wall_height: float = 2400.0   # to the knee where wall meets roof; 0 = an A-frame
    pitch: float = 30.0
    lean: float = 0.0             # side walls lean in this far from vertical, degrees
    inset: float = 0.0            # the end wall stands this far back: a porch under the roof
    open_end: bool = False        # no end wall: a drive-in (a carport) or a covered way
    snap: bool = False            # fit the wing to the dome's lattice (snap_wings)
    eaves: float = 0.0            # set by snap_wings: the eaves hubs' height above the floor
    wall: float = 140.0
    roof: float = 150.0
    door: bool = True
    door_width: float = 900.0
    door_height: float = 2050.0
    door_leaf: float = 40.0
    # Passages to other domes: (azimuth in degrees, reach), the reach being
    # the distance from this dome's axis to the plane where it meets the
    # other dome's half (written by the Link domes command). Open at that
    # end, no door; same profile as the wings.
    passages: list = field(default_factory=list)
    windows: bool = True          # one in each side wall
    window_width: float = 900.0
    window_height: float = 1100.0
    sill: float = 900.0
    glass: float = 24.0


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
    c = (sum(x for x, _ in poly2d) / n, sum(y for _, y in poly2d) / n, (z0 + z1) / 2)
    planes = []
    for f in faces:
        a, b, cc = (verts[i] for i in f[:3])
        nn = V.unit(V.cross(V.sub(b, a), V.sub(cc, a)))
        if V.dot(nn, V.sub(a, c)) < 0:
            nn = V.mul(nn, -1)
        planes.append(Plane(nn, V.dot(nn, a)))
    p = Poly(verts, faces, planes)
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

def beam_angles(lp):
    """Azimuths of the loft beams (radians), centred opposite the void."""
    n = min(max(0, lp.beams), int(round(360.0 / lp.beam_spacing)))
    sp = math.radians(lp.beam_spacing)
    c = math.radians(lp.void_azimuth) + math.pi
    return [c + (k - (n - 1) / 2) * sp for k in range(n)]


def loft_parts(dome, inner, lp, clear=10.0):
    """Column, column head, radial beams, joists and the deck.

    ``inner`` are the half-spaces of the clear space inside the frame; every
    part stays inside them, so nothing touches the dome boards except by
    contact at the beam ends (minus ``clear``)."""
    if not lp.enabled or lp.beams < 1:
        return []
    zf = dome.z_floor
    z_top = zf + lp.height
    z_beam_top = z_top - lp.board
    z_beam_bot = z_beam_top - lp.beam_depth
    parts = []
    angles = beam_angles(lp)
    a0 = angles[0]
    # Column: square, turned with the beams.
    h = lp.column / 2
    sq = [(h * math.sqrt(2) * math.cos(a0 + math.pi / 4 + k * math.pi / 2),
           h * math.sqrt(2) * math.sin(a0 + math.pi / 4 + k * math.pi / 2)) for k in range(4)]
    parts.append(prism(sq, zf, z_beam_bot, tag=("column",)))
    # Column head: one flat face every beam_spacing, so each beam bears flat.
    nb = max(3, int(round(360.0 / lp.beam_spacing)))
    rc = lp.head / math.cos(math.pi / nb)
    head = [(rc * math.cos(a0 + (k + 0.5) * 2 * math.pi / nb), rc * math.sin(a0 + (k + 0.5) * 2 * math.pi / nb))
            for k in range(nb)]
    parts.append(prism(head, z_beam_bot, z_beam_top, tag=("column head",)))
    r0 = lp.head if abs(nb * lp.beam_spacing - 360.0) < 1e-6 else rc
    hw = lp.beam_width / 2
    for k, a in enumerate(angles):
        u = (math.cos(a), math.sin(a), 0.0)
        w = (-math.sin(a), math.cos(a), 0.0)
        t = math.inf
        for sy in (-hw, hw):
            for z in (z_beam_bot, z_beam_top):
                p0 = V.add((0.0, 0.0, z), V.mul(w, sy))
                t = min(t, exit_distance(inner, p0, u))
        t -= clear
        if t <= r0 + 100:
            continue
        pl = [plane_through(V.mul(u, t), u), plane_through(V.mul(u, r0), V.mul(u, -1)),
              plane_through(V.mul(w, hw), w), plane_through(V.mul(w, -hw), V.mul(w, -1)),
              Plane((0, 0, 1.0), z_beam_top), Plane((0, 0, -1.0), -z_beam_bot)]
        b = convex(pl, tag=("beam", k))
        if b:
            parts.append(b)
    if len(angles) < 2:
        return parts
    walls = [Plane(p.n, p.d - clear) for p in inner if p.n[2] > -0.999999]
    # Joists: across each sector between two beams, beam side to beam side,
    # flush with the beam tops.
    for k in range(len(angles) - 1):
        a1, a2 = angles[k], angles[k + 1]
        w1 = (-math.sin(a1), math.cos(a1), 0.0)
        w2 = (math.sin(a2), -math.cos(a2), 0.0)
        bm = (a1 + a2) / 2
        bu = (math.cos(bm), math.sin(bm), 0.0)
        r = r0 + 150.0
        j = 0
        while r < 20 * dome.params.radius:
            planes = walls + [Plane(V.mul(w1, -1), -hw), Plane(V.mul(w2, -1), -hw),
                              Plane(V.mul(bu, -1), -r), Plane(bu, r + lp.joist_width),
                              Plane((0, 0, 1.0), z_beam_top), Plane((0, 0, -1.0), -(z_beam_top - lp.joist_depth))]
            q = convex(planes, tag=("joist", k, j))
            if q is None:
                if r > dome.params.radius:
                    break
            else:
                parts.append(q)
            r += lp.joist_spacing
            j += 1
    # Deck: the floor sector, one piece between each pair of beams.
    for i in range(len(angles) - 1):
        lo, hi = angles[i], angles[i + 1]
        planes = list(walls)
        planes.append(Plane((math.sin(lo), -math.cos(lo), 0.0), 0.0))
        planes.append(Plane((-math.sin(hi), math.cos(hi), 0.0), 0.0))
        poly = section(planes, z_top)
        sec2 = section(planes, z_beam_top)
        for j in range(len(sec2)):
            p, q = sec2[j], sec2[(j + 1) % len(sec2)]
            poly = clip(poly, q[1] - p[1], p[0] - q[0], (q[1] - p[1]) * p[0] + (p[0] - q[0]) * p[1])
        poly = _dedupe(poly)
        if len(poly) >= 3:
            parts.append(prism(poly, z_beam_top, z_top, tag=("deck", i)))
    return parts


def stair_parts(dome, lp, sp, clear=50.0):
    """A spiral stair in the loft's open sector, up to the deck edge.

    It stands off the centre, as far out as it must to clear the column head
    and the beams on both sides of the void, and its top tread points at the
    nearer deck edge."""
    if not (sp.enabled and lp.enabled) or lp.beams < 2:
        return [], None
    angles = beam_angles(lp)
    void = math.radians(lp.void_angle)
    if void < math.radians(40):
        return [], "the loft's open sector is too narrow for a spiral stair"
    nb = max(3, int(round(360.0 / lp.beam_spacing)))
    rc = lp.head / math.cos(math.pi / nb)
    Rs = sp.radius
    D = max((Rs + lp.beam_width / 2 + clear) / math.sin(min(void, math.pi) / 2), Rs + rc + clear)
    va = math.radians(lp.void_azimuth)
    C = (D * math.cos(va), D * math.sin(va))
    # The deck edge on the first beam's line: point the top tread at it.
    a = angles[-1]
    ex, ey = math.cos(a), math.sin(a)
    t = C[0] * ex + C[1] * ey
    foot = (ex * t, ey * t)
    phi_top = math.atan2(foot[1] - C[1], foot[0] - C[0])
    zf = dome.z_floor
    H = lp.height
    n = max(2, math.ceil(H / sp.rise - 1e-9))
    rise = H / n
    th = math.radians(sp.tread_angle)
    parts = []
    # The inner edge is a chord: keep it clear of the 16-sided pole.
    r_in = (sp.pole / 2 / math.cos(math.pi / 16)) / math.cos(th / 2) + 1.0
    for i in range(1, n):
        phi = phi_top - (n - 1 - i) * th
        z = zf + i * rise
        p0, p1 = phi - th / 2, phi + th / 2
        poly = [(C[0] + r_in * math.cos(p0), C[1] + r_in * math.sin(p0)),
                (C[0] + Rs * math.cos(p0), C[1] + Rs * math.sin(p0)),
                (C[0] + Rs * math.cos(phi), C[1] + Rs * math.sin(phi)),
                (C[0] + Rs * math.cos(p1), C[1] + Rs * math.sin(p1)),
                (C[0] + r_in * math.cos(p1), C[1] + r_in * math.sin(p1))]
        parts.append(prism(poly, z - sp.tread, z, tag=("tread", i)))
    rp = sp.pole / 2
    circ = [(C[0] + rp / math.cos(math.pi / 16) * math.cos(2 * math.pi * (k + 0.5) / 16),
             C[1] + rp / math.cos(math.pi / 16) * math.sin(2 * math.pi * (k + 0.5) / 16)) for k in range(16)]
    # The pole stops under the first tread's inner corners and rises to rail
    # height above the deck; treads wrap round it.
    parts.append(prism(circ, zf, zf + H + 900.0, tag=("stair pole",)))
    return parts, None


def _dedupe(poly):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) < 1e-6:
        out.pop()
    # Drop corners on a straight line (a clip can land on a straight edge):
    # a prism takes each face's normal from its first three corners.
    changed = True
    while changed and len(out) >= 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(cr) < 1e-6 * max(math.dist(a, c), 1.0):
                out.pop(i)
                changed = True
                break
    return out


# ---------------------------------------------------------------- cupola

def apex_cap(dome):
    """(apex hub, the faces round it, the edges of its pentagon)."""
    d = dome
    apex = max(range(len(d.verts)), key=lambda i: d.verts[i][2])
    faces = d.faces_at(apex)
    ring = sorted({j for f in faces for j in d.faces[f] if j != apex})
    rim = [e for e in d.edges if e[0] in ring and e[1] in ring]
    return apex, faces, rim


def cupola_walls(dome, panels, cp):
    """The cupola's walls: the apex triangles are lifted by ``height`` (the
    model moves their parts), and each stands on a vertical wall along its
    pentagon edge, from where the triangle was to under its lifted frame."""
    if not cp.enabled:
        return []
    d = dome
    apex, faces, rim = apex_cap(d)
    parts = []
    for f in faces:
        e = [x for x in panels.face_edges(f) if x in rim][0]
        p, q = d.verts[e[0]], d.verts[e[1]]
        h = V.unit((q[1] - p[1], -(q[0] - p[0]), 0.0))
        if V.dot(h, (p[0], p[1], 0.0)) < 0:
            h = V.mul(h, -1)
        out = panels.outer[f]
        top = out.d + cp.height * out.n[2] - panels.fp.depth
        planes = [Plane(h, V.dot(h, p)), Plane(V.mul(h, -1), -(V.dot(h, p) - cp.wall)),
                  out.flipped(), Plane(out.n, top)] + panels.cone(f)
        w = convex(planes, tag=("cupola wall", f))
        if w:
            parts.append(w)
    return parts


def lift(poly, dz):
    """A convex part moved up by dz."""
    verts = [(x, y, z + dz) for x, y, z in poly.verts]
    planes = [Plane(pl.n, pl.d + pl.n[2] * dz) for pl in poly.planes]
    q = Poly(verts, poly.faces, planes)
    q.tag = getattr(poly, "tag", None)
    return q


# ---------------------------------------------------------------- foundation

def foundation_parts(dome, fdp):
    if not fdp.enabled or dome.closed:
        return []
    poly = []
    for x, y in dome.floor_polygon:
        r = math.hypot(x, y)
        s = (r + fdp.outset) / r
        poly.append((x * s, y * s))
    return [prism(poly, dome.z_floor - fdp.thickness, dome.z_floor, tag=("foundation",))]


# ---------------------------------------------------------------- wings

def is_passage(k):
    """Frame key of a passage half (wings are keyed 0 to 4)."""
    return isinstance(k, str) and k.startswith("p")


def floor_edge(dome, a):
    """Distance from the dome's axis to its floor outline at azimuth a (radians)."""
    u = (math.cos(a), math.sin(a))
    poly = dome.floor_polygon
    r_edge = math.inf
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        nrm = (q[1] - p[1], p[0] - q[0])
        nu = nrm[0] * u[0] + nrm[1] * u[1]
        if nu > 1e-12:
            r_edge = min(r_edge, (nrm[0] * p[0] + nrm[1] * p[1]) / nu)
    return r_edge


def _apart(dome, wp, a1, a2):
    """Two openings (wings or passages) at azimuths a1, a2 (radians) stay
    apart where they leave the dome: at the floor outline their axes are at
    least the width (walls included) and 100 mm apart."""
    d = abs((a1 - a2 + math.pi) % (2 * math.pi) - math.pi)
    if d >= math.pi / 2:
        return True
    r = min(floor_edge(dome, a1), floor_edge(dome, a2))
    return r * math.sin(d) >= wp.width + 100.0


def _passage_kept(dome, wp):
    """Per passage: None if it is built, else why not."""
    wings = [math.radians(wp.azimuth + 72.0 * k) for k in sorted(set(int(p) for p in wp.positions
                                                                     if 0 <= int(p) <= 4))]
    kept, why = [], []
    for i, (az, reach) in enumerate(wp.passages):
        a = math.radians(az)
        if reach <= floor_edge(dome, a) + wp.wall:
            why.append(f"passage {i} (azimuth {az:.1f} degrees) ends inside the dome's own outline: "
                       "the domes are too close or overlap; left out")
        elif not all(_apart(dome, wp, a, b) for b in wings):
            why.append(f"passage {i} (azimuth {az:.1f} degrees) runs into a wing: turn the wings "
                       "(ExtensionAzimuth) or the dome (Placement); left out")
        elif not all(_apart(dome, wp, a, b) for b in kept):
            why.append(f"passage {i} (azimuth {az:.1f} degrees) runs into another passage: the two "
                       "domes it leads to are in nearly the same direction; left out")
        else:
            kept.append(a)
            why.append(None)
    return why


def wing_frames(dome, wp):
    """Per wing: (azimuth, start radius, end radius, key). The wing runs from
    well inside the dome (the overlap is cut away later) to ``projection``
    past the floor outline in its direction; a passage half (key "p0",
    "p1", ...) runs to its reach. Passages that would end inside the floor
    outline or run into a wing or another passage are left out
    (`passage_problems` says which)."""
    out = []
    for k in sorted(set(int(p) for p in wp.positions if 0 <= int(p) <= 4)):
        a = math.radians(wp.azimuth + 72.0 * k)
        r_edge = floor_edge(dome, a)
        out.append((a, 0.45 * r_edge, r_edge + wp.projection, k))
    for i, ((az, reach), why) in enumerate(zip(wp.passages, _passage_kept(dome, wp))):
        if why is None:
            a = math.radians(az)
            out.append((a, 0.45 * floor_edge(dome, a), reach, f"p{i}"))
    return out


def passage_problems(dome, wp):
    return [w for w in _passage_kept(dome, wp) if w]


WING_STYLES = {
    # Read off photographs of built dome houses (David's pictures, 2026-12-09):
    # the porch and side house with walls leaning in about 14 degrees to a
    # knee at about 2.7 m and a low gable, measured on a front-on photo
    # (door about 0.9 m wide for scale); the tall A-frame entrance of the
    # alpine type, about 70 degrees; the plain gable of step 1.
    "leaning": dict(width=3300.0, wall_height=2600.0, lean=14.0, pitch=20.0),
    "A-frame": dict(width=4200.0, wall_height=0.0, lean=0.0, pitch=70.0),
    "gable": dict(width=2700.0, wall_height=2400.0, lean=0.0, pitch=30.0),
}


def snap_wings(dome, wp):
    """The wing fitted to the dome's lattice (David, 2026-12-09: wings off the
    lattice cut triangles anywhere and left holes). The wing stands on a
    floor hub at one of the five-fold positions (azimuth a multiple of 72
    degrees from a symmetric hub), and each leaning wall runs in the plane
    through the strut from the next floor hub up to the eaves hub: the wing's
    section is then three whole wall-row triangles pushed straight out, the
    down triangle on the hub and the two upright ones beside it, and the
    opening's edges run along struts. Leaning style: the knee at the eaves
    hubs, the gable at ``pitch``. A-frame: those strut lines carried up to a
    ridge. Gable (lean 0): only the azimuth snaps. Returns new WingParams."""
    if dome.closed or not dome.floor_polygon:
        return wp
    hubs = dome.base
    pos = {i: dome.verts[i] for i in hubs}
    az = math.radians(wp.azimuth)
    # The five symmetric floor hubs (with a neighbour at the same distance on
    # each side) lie every 72 degrees from azimuth 0; take the nearest.
    a = math.radians(round(math.degrees(az) / 72.0) * 72.0)
    hub = min(hubs, key=lambda i: abs((math.atan2(pos[i][1], pos[i][0]) - a + math.pi) % (2 * math.pi) - math.pi))
    ah = math.atan2(pos[hub][1], pos[hub][0])
    u = (math.cos(ah), math.sin(ah))
    w = (-u[1], u[0])
    zf = dome.z_floor
    ring = dome.ring
    base = dome.params.base_ring
    # The floor hubs either side, and the eaves hubs of the down triangle on this hub.
    floor_n = [i for f in dome.faces if hub in f for i in f if i in pos and i != hub]
    eaves = [i for f in dome.faces if hub in f for i in f if ring[i] == base - 1]
    if len(set(floor_n)) != 2 or len(set(eaves)) < 2:
        return dataclasses.replace(wp, azimuth=math.degrees(ah))
    across = lambda p: p[0] * w[0] + p[1] * w[1]  # noqa: E731
    wf = sum(abs(across(pos[i])) for i in set(floor_n)) / 2
    # The two eaves hubs on the down triangle: the pair nearest the axis.
    ev = sorted(set(eaves), key=lambda i: abs(across(dome.verts[i])))[:2]
    we = sum(abs(across(dome.verts[i])) for i in ev) / 2
    he = sum(dome.verts[i][2] for i in ev) / 2 - zf
    slope = he / (wf - we)
    if wp.wall_height <= 0:            # A-frame on the strut lines
        new = dict(width=2 * wf, pitch=math.degrees(math.atan(slope)))
    elif wp.lean > 0:                  # leaning walls along the struts, knee at the eaves
        new = dict(width=2 * wf, wall_height=he, lean=math.degrees(math.atan((wf - we) / he)))
    else:
        new = {}
    return dataclasses.replace(wp, azimuth=math.degrees(ah) % 360.0, eaves=he, **new)


def _offset(poly, t):
    """A counter-clockwise convex polygon with edge i moved in by t[i]."""
    n = len(poly)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ln = math.hypot(x2 - x1, y2 - y1)
        nx, ny = (y2 - y1) / ln, -(x2 - x1) / ln          # outward
        lines.append((nx, ny, nx * x1 + ny * y1 - t[i]))
    out = []
    for i in range(n):
        a1, b1, c1 = lines[i - 1]
        a2, b2, c2 = lines[i]
        det = a1 * b2 - a2 * b1
        out.append(((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det))
    return out


def wing_profile(wp, inner=False):
    """The wing's section in its (across, up) plane, floor at 0: walls
    leaning in by ``lean`` to the knee at ``wall_height``, then a gable at
    ``pitch``; with no wall height an A-frame. The inner profile is the clear
    space: walls ``wall`` thick, roof ``roof`` thick, square to their faces."""
    hw = wp.width / 2
    tp = math.tan(math.radians(wp.pitch))
    if wp.wall_height > 0:
        kx = hw - wp.wall_height * math.tan(math.radians(wp.lean))
        ridge = wp.wall_height + kx * tp
        poly = [(-hw, 0.0), (hw, 0.0), (kx, wp.wall_height), (0.0, ridge), (-kx, wp.wall_height)]
        t = [0.0, wp.wall, wp.roof, wp.roof, wp.wall]
    else:
        poly = [(-hw, 0.0), (hw, 0.0), (0.0, hw * tp)]
        t = [0.0, wp.roof, wp.roof]
    return _offset(poly, t) if inner else poly
