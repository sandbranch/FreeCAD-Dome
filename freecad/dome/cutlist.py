"""Cut list: struts, boards with saw settings, panels, connectors, glass (pure Python)."""

import csv
import io
from collections import Counter

from . import vec as V
from .framing import board_cuts, dihedral
from .geodesic import summary


def board_rows(model):
    """One row per distinct board: count, edge and panel class, length, bevel, end cuts."""
    p, d = model.panels, model.dome
    c = Counter()
    for f in range(len(d.faces)):
        for e in p.face_edges(f):
            k = board_cuts(p, f, e)
            ends = tuple(sorted(k["ends"]))
            c[(k["edge"], k["face"], round(k["length"], 0), round(k["bevel"], 1), ends)] += 1
    rows = []
    for (edge, face, length, bevel, ends), n in sorted(c.items()):
        rows.append({"count": n, "edge": edge, "panel": face, "length_mm": int(length),
                     "rip_bevel_deg": bevel,
                     "end1_mitre_deg": ends[0][0], "end1_tilt_deg": ends[0][1],
                     "end2_mitre_deg": ends[1][0], "end2_tilt_deg": ends[1][1]})
    return rows


def strut_rows(model):
    d, p = model.dome, model.panels
    by = {}
    for e in d.edges:
        k = d.edge_class[e]
        r = by.setdefault(k, {"class": k, "count": 0, "length_mm": round(V.dist(*(d.verts[i] for i in e)), 1),
                              "dihedral_deg": None})
        r["count"] += 1
        di = dihedral(p, e)
        if di is not None and r["dihedral_deg"] is None:
            r["dihedral_deg"] = round(di, 2)
    return [by[k] for k in sorted(by)]


def panel_rows(model):
    d = model.dome
    gl = set(model.glazed)
    c = Counter((d.face_class[f], f in gl) for f in range(len(d.faces)))
    return [{"panel": k, "glazed": g, "count": n} for (k, g), n in sorted(c.items())]


def hub_rows(model):
    d = model.dome
    c = Counter()
    for v in range(len(d.verts)):
        floor = abs(d.verts[v][2] - d.z_floor) < 1e-6
        c[(d.valence(v), "floor" if floor else "dome")] += 1
    return [{"valence": k[0], "where": k[1], "count": n} for k, n in sorted(c.items())]


def report_text(model):
    s = summary(model.dome)
    out = [f"{s['frequency']}V dome: {s['triangles']} triangles, {s['struts']} struts, "
           f"{s['hubs']} hubs, {s['plan_sides']}-sided plan",
           f"sphere fraction {s['sphere_fraction']:.3f}, height {s['height']:.0f} mm, "
           f"plan width {s['plan_width']:.0f} mm, ground floor {s['floor_area_m2']:.1f} m2",
           "", "Struts (frame line, hub centre to hub centre):"]
    for r in strut_rows(model):
        di = f", panels meet at {r['dihedral_deg']} deg" if r["dihedral_deg"] else ", floor edge"
        out.append(f"  {r['class']}: {r['count']} x {r['length_mm']} mm{di}")
    out += ["", "Frame boards (two per inner edge, one per panel):"]
    for r in board_rows(model):
        out.append(f"  {r['count']:3d} x {r['length_mm']} mm  edge {r['edge']} of panel {r['panel']}, "
                   f"rip {r['rip_bevel_deg']} deg, ends {r['end1_mitre_deg']}/{r['end1_tilt_deg']} and "
                   f"{r['end2_mitre_deg']}/{r['end2_tilt_deg']} deg (mitre/tilt)")
    out += ["", "Panels:"]
    for r in panel_rows(model):
        out.append(f"  {r['count']:3d} x {r['panel']}{' glazed' if r['glazed'] else ''}")
    out += ["", "Hubs:"]
    for r in hub_rows(model):
        out.append(f"  {r['count']:3d} x {r['valence']}-way ({r['where']})")
    return "\n".join(out)


def to_csv(model):
    buf = io.StringIO()
    for title, rows in (("Struts", strut_rows(model)), ("Boards", board_rows(model)),
                        ("Panels", panel_rows(model)), ("Hubs", hub_rows(model))):
        buf.write(f"# {title}\n")
        if rows:
            w = csv.DictWriter(buf, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        buf.write("\n")
    return buf.getvalue()
