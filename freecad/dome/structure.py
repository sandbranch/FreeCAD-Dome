"""Loads on a dome frame and its Eurocode 5 member check (Sweden).

Every value and rule here is in docs/loads-and-eurocode5.md with its
source. What this is: a first structural check of a framework, the frame
as a pin-jointed truss (analysis.py) under self weight, a covering load and
snow, each strut checked as an axial member. What it is not: a design.
Bending in the struts (loads between hubs, stiff joints), the connections
and the foundations are not checked; wind is not in yet. It says so in its
report.

Units: mm, N, MPa inside; kN/m2 for area loads as they are given.

Snow on a dome (EN 1991-1-3 has no dome rule):
- balanced: mu = 0.8 on faces sloping at most 60 degrees, 0 beyond
  (5.3.5 case (i), the slope limit of 5.3.5 and Table 5.2);
- drifted, along each of several wind directions: the cylindrical-roof
  drift of 5.3.5 case (ii) along the wind, mu3 = 0.2 + 10 h/b capped at
  1.6 (the Swedish cap, EKS 14 §), with ISO 4355's taper (1 - a/r) across
  it for domes;
- partial: the balanced load on one half only (ISO 4355 3.3: partial
  loading should always be considered for domes).
"""

import math
from dataclasses import dataclass, field

from . import analysis as A
from . import vec as V

from . import materials as M

# Grades the check offers: solid timber and glulam (struts as axial members).
GRADES = tuple(n for n, m in M.ALL.items() if m["kind"] in ("solid", "glulam") and "E005" in m)
GAMMA_D = {1: 0.83, 2: 0.91, 3: 1.00}   # safety classes SK1 to SK3
STEEL_DENSITY = 7850.0


def psi0_snow(s0):
    """BFS 2024:6 Table 3:6, by snow zone."""
    return 0.6 if s0 < 2.0 else 0.7 if s0 < 3.0 else 0.8


@dataclass
class LoadSpec:
    s0: float = 2.0                 # ground snow load, kN/m2 (Boverket's map or API)
    ce: float = 1.0                 # exposure, at least 1.0 in Sweden
    ct: float = 1.0                 # thermal
    covering: float = 0.5           # permanent load on the shell surface, kN/m2 (sheathing, roofing)
    snow_guards: bool = False       # mu3 capped at 2.0 instead of 1.6
    winds: int = 2                  # drift directions tried (spread over the dome's symmetry)
    safety_class: int = 2
    service_class: int = 2
    grade: str = "C24"

    def __post_init__(self):
        if self.ce < 1.0:
            raise ValueError("Ce is at least 1.0 in Sweden (BFS 2024:6 4 kap. 29 §)")


@dataclass
class Check:
    rows: list                      # per edge: dict
    cases: dict                     # case name -> Result
    governing: dict                 # the worst row
    warnings: list = field(default_factory=list)
    notes: list = field(default_factory=list)


def _plan_radius(dome):
    fp = dome.floor_polygon
    return max(math.hypot(x, y) for x, y in fp) if fp else dome.params.radius


def snow_faces(dome, ls, case, wind_az=0.0):
    """{face: vertical load N} for a snow case: 'balanced', 'drift' or 'half'."""
    rp = _plan_radius(dome)
    # ls: the plan width where the slope is at most 60 degrees; h/b of the dome.
    h = dome.apex_z - dome.z_floor
    b = 2 * rp
    mu3 = min(0.2 + 10 * h / b, 2.0 if ls["guards"] else 1.6)
    w = ls["width"]
    out = {}
    c, s = math.cos(wind_az), math.sin(wind_az)
    for f in range(len(dome.faces)):
        if A.face_slope(dome, f) > 60.0:
            continue
        q = dome.face_centroid(f)
        if case == "balanced":
            mu = 0.8
        elif case == "half":
            mu = 0.8 if q[0] * c + q[1] * s >= 0 else 0.0
        elif case == "drift":
            x = q[0] * c + q[1] * s            # along the wind (+ = leeward)
            a = abs(-q[0] * s + q[1] * c)      # across it
            xr = x / (w / 2) if w > 0 else 0.0
            if abs(xr) > 1:
                continue
            tri = 1 - abs(abs(xr) * 2 - 1)     # 0 at the middle and the edge, 1 at a quarter
            mu = tri * (mu3 if x > 0 else 0.5 * mu3) * max(0.0, 1 - a / rp)
        else:
            raise ValueError(case)
        out[f] = mu * ls["s"] * A.projected_area(dome, f) * 1e-3     # kN/m2 * mm2 -> N
    return out


def _snow_width(dome):
    """Plan width of the part of the dome sloping at most 60 degrees."""
    r = 0.0
    for f in range(len(dome.faces)):
        if A.face_slope(dome, f) <= 60.0:
            q = dome.face_centroid(f)
            r = max(r, math.hypot(q[0], q[1]))
    return 2 * r


def check(fw, ls=None):
    """Self weight, covering and snow on a framework; each strut checked
    in compression (with buckling) or tension, EN 1995-1-1."""
    ls = ls or LoadSpec()
    d, spec = fw.dome, fw.spec
    mat = M.get(ls.grade)
    kind = mat["kind"]
    gamma_m = M.GAMMA_M[kind]
    beta_c = M.BETA_C[kind]
    warnings, notes = [], []
    panels = spec.system == "panels"
    # Section per edge: a strut, or for panels the two boards of an inner edge.
    w, dd = spec.width, spec.depth
    round_ = spec.section == "round"

    def section(e):
        n = 2 if panels and len(d.edge_faces[e]) == 2 else 1
        if round_:
            a = math.pi * w * w / 4
            i_min = math.pi * w ** 4 / 64
        else:
            a = w * dd
            i_min = min(w ** 3 * dd, dd ** 3 * w) / 12
            if n == 2:      # two boards side by side, acting together about the weak axis
                i_min = min((2 * w) ** 3 * dd, dd ** 3 * 2 * w) / 12
        return n * a, i_min

    hexagons = any(len(f) > 3 for f in d.faces)
    panel_ea = None
    if hexagons:
        # A three-way pinned net folds: the panels must carry the shear.
        # Stand-in: diagonals across each panel, as stiff as a member (an
        # assumption to be replaced by a measured panel stiffness).
        panel_ea = mat["E0mean"] * w * dd
        notes.append("hexagon pattern: the panels' shear stiffness is assumed (diagonals as stiff "
                     "as a member); measure it before trusting these forces (docs/gridforge.md)")
    t = A.dome_truss(d, lambda e: mat["E0mean"] * section(e)[0], panel_ea=panel_ea)

    # Permanent: members by length and section, covering by surface area.
    g_nodes = {}
    rho = mat["rhomean"] * 9.81e-9      # N/mm3
    for e in d.edges:
        L = V.dist(d.verts[e[0]], d.verts[e[1]])
        wt = section(e)[0] * L * rho
        for v in e:
            g_nodes[v] = g_nodes.get(v, 0.0) + wt / 2
    steel = sum(q.volume for q in fw.parts.get("Connectors", []) + fw.parts.get("Hardware", []))
    if steel:
        hub_wt = steel * STEEL_DENSITY * 9.81e-12 / len(d.verts)
        for v in range(len(d.verts)):
            g_nodes[v] = g_nodes.get(v, 0.0) + hub_wt
    cov = {f: ls.covering * A.face_area(d, f) * 1e-3 for f in range(len(d.faces))}
    G = {v: (0.0, 0.0, -fz) for v, fz in g_nodes.items()}
    for v, q in A.lumped({f: (0.0, 0.0, -fz) for f, fz in cov.items()}, d).items():
        G[v] = tuple(a + b for a, b in zip(G.get(v, (0.0, 0.0, 0.0)), q))

    snow = dict(guards=ls.snow_guards, width=_snow_width(d), s=ls.ce * ls.ct * ls.s0)
    sym = 5 if d.params.polyhedron == "icosahedron" else 4
    cases_s = {"snow balanced": snow_faces(d, snow, "balanced")}
    for k in range(max(1, ls.winds)):
        az = math.pi / sym * k / max(1, ls.winds) + math.radians(d.params.twist)
        cases_s[f"snow drift {math.degrees(az):.0f} deg"] = snow_faces(d, snow, "drift", az)
    cases_s["snow on one half"] = snow_faces(d, snow, "half", math.radians(d.params.twist))

    gd = GAMMA_D[ls.safety_class]
    results = {}

    def combine(gf, sf, sload):
        out = {}
        for v, q in G.items():
            out[v] = tuple(gd * gf * c for c in q)
        if sload:
            for v, q in A.lumped({f: (0.0, 0.0, -fz) for f, fz in sload.items()}, d).items():
                out[v] = tuple(a + gd * sf * b for a, b in zip(out.get(v, (0.0, 0.0, 0.0)), q))
        return out

    combos = {"LK2: 1.35 G": (1.35, 0.0, None, "P")}
    for name, sl in cases_s.items():
        combos[f"LK1: 1.2 G + 1.5 {name}"] = (1.2, 1.5, sl, "M")
    for name, (gf, sf, sl, dur) in combos.items():
        res = A.solve(t, combine(gf, sf, sl))
        if not res.rank_ok:
            warnings.append("the frame is a mechanism under its supports: no member check")
            return Check([], {}, {}, warnings, notes)
        results[name] = (res, dur)

    rows = []
    for k, e in enumerate(d.edges):
        a, i_min = section(e)
        L = V.dist(d.verts[e[0]], d.verts[e[1]])
        lam = L / math.sqrt(i_min / a)
        lam_rel = lam / math.pi * math.sqrt(mat["fc0"] / mat["E005"])
        kk = 0.5 * (1 + beta_c * (lam_rel - 0.3) + lam_rel ** 2)
        kc = 1.0 if lam_rel <= 0.3 else 1 / (kk + math.sqrt(kk * kk - lam_rel * lam_rel))
        worst = None
        for name, (res, dur) in results.items():
            N = res.force[k]
            kmod = M.kmod(ls.grade, ls.service_class, dur)
            if N < 0:
                u = -N / a / (kc * kmod * mat["fc0"] / gamma_m)
            else:
                u = N / a / (kmod * mat["ft0"] / gamma_m)
            if worst is None or u > worst["utilisation"]:
                worst = dict(edge=e, cls=d.edge_class[e], length_mm=round(L), force_kN=round(N / 1e3, 2),
                             utilisation=u, case=name, kc=round(kc, 3), slenderness=round(lam, 1))
        rows.append(worst)
    gov = max(rows, key=lambda r: r["utilisation"])
    if gov["utilisation"] > 1.0:
        warnings.append(f"members over capacity: the worst, class {gov['cls']}, at "
                        f"{gov['utilisation']:.0%} under {gov['case']}")
    notes.append("checked: struts in axial compression (with buckling, EN 1995-1-1 6.3.2) or tension; "
                 "not checked: bending, connections, foundations, wind")
    return Check(rows, {k: v[0] for k, v in results.items()}, gov, warnings, notes)


def report(ck, ls):
    out = [f"Structural check (first look): {ls.grade}, service class {ls.service_class}, "
           f"safety class SK{ls.safety_class}, S0 {ls.s0} kN/m2, covering {ls.covering} kN/m2"]
    if not ck.rows:
        return "\n".join(out + ck.warnings)
    by = {}
    for r in ck.rows:
        b = by.setdefault(r["cls"], r)
        if r["utilisation"] > b["utilisation"]:
            by[r["cls"]] = r
    out.append("Worst member of each length class:")
    for c in sorted(by):
        r = by[c]
        out.append(f"  {c}: {r['utilisation']:6.0%}  N = {r['force_kN']:8.2f} kN  L = {r['length_mm']} mm  "
                   f"kc {r['kc']}  ({r['case']})")
    out += [f"Warning: {w}" for w in ck.warnings] + [f"Note: {n}" for n in ck.notes]
    return "\n".join(out)
