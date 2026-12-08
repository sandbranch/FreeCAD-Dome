"""Cut list: struts, boards with saw settings, panels, connectors, glass (pure Python)."""

import csv
import io
from collections import Counter

from . import vec as V
from . import saw
from . import struts as S
from .framing import dihedral
from .geodesic import summary


def _cut_text(c):
    return (f"{c['mitre']:.1f} mitre (long {c['mitre_long']}) / {c['tilt']:.1f} tilt "
            f"(long {c['tilt_long']})")


def board_rows(model):
    """One row per distinct board: what to cut, and how (see ``saw``)."""
    p, d = model.panels, model.dome
    if p is None:
        return []
    c = Counter()
    for f in range(len(d.faces)):
        for e in p.face_edges(f):
            s = saw.board_saw(p, f, e)
            L = s["length"]
            fwd = tuple(tuple((round(x["mitre"], 1), x["mitre_long"], round(x["tilt"], 1),
                               x["tilt_long"], round(x["at"], 0)) for x in end) for end in s["ends"])
            # The same board read from its other end: ends swapped, positions
            # measured from the other end. Count it once.
            rev = tuple(tuple((a, b, c_, d_, round(L - at, 0)) for a, b, c_, d_, at in end)
                        for end in (s["ends"] and fwd[::-1]))
            ends = min(fwd, rev)
            c[(d.edge_class[e], d.face_class[f], round(s["length"], 0), round(s["bevel"], 1),
               round(s["thin"], 0), s["full_at"], s["ripped"], s["stance"], s["on_mitre_saw"], ends)] += 1
    rows = []
    for (edge, face, length, bevel, thin, full_at, ripped, stance, ok, ends), n in sorted(c.items()):
        texts = []
        for k, end in enumerate(ends):
            parts = []
            for mitre, ml, tilt, tl, at in end:
                cut = {"mitre": mitre, "mitre_long": ml, "tilt": tilt, "tilt_long": tl}
                where = "" if (k == 0 and at == 0) or (k == 1 and at == length) else f" at {at:.0f}"
                parts.append(_cut_text(cut) + where)
            texts.append(" + ".join(parts))
        rows.append({"count": n, "edge": edge, "panel": face, "length_mm": int(length),
                     "rip_bevel_deg": bevel, "thin_edge_mm": int(thin), "full_thickness_at": full_at,
                     "ripped": ripped, "stance": stance, "saw": "mitre saw" if ok else "band saw or jig",
                     "end1": texts[0], "end2": texts[1]})
    return rows


def strut_rows(model):
    d, p = model.dome, model.panels
    by = {}
    if p is None:
        from .framing import Panels
        p = Panels(d)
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
    if model.panels is None:
        return []
    gl = set(model.glazed)
    c = Counter((d.face_class[f], f in gl) for f in range(len(d.faces)))
    return [{"panel": k, "glazed": g, "count": n} for (k, g), n in sorted(c.items())]


def hub_rows(model):
    d = model.dome
    c = Counter()
    for v in range(len(d.verts)):
        floor = v in set(d.base)
        c[(d.valence(v), "floor" if floor else "dome")] += 1
    return [{"valence": k[0], "where": k[1], "count": n} for k, n in sorted(c.items())]


def _extent(poly):
    """The longest distance between two vertices: a member's overall length."""
    vs = poly.verts
    return max(V.dist(a, b) for i, a in enumerate(vs) for b in vs[i + 1:])


def connector_rows(model):
    c = Counter()
    for q in model.parts["Connectors"]:
        k = q.tag[0] if getattr(q, "tag", None) else "part"
        if k in ("sleeve", "core"):
            continue
        c[k] += 1
    names = {"tube": "hub tube", "arm": "arm (welded to its tube)", "bolt shank": "bolt",
             "hub": "hub plate"}
    rows = [{"item": names[k], "count": n} for k, n in sorted(c.items()) if k in names]
    if model.panels is not None and model.panels.tubes and not model.dome.closed:
        rows.append({"item": "anchor bolt (one per floor hub)", "count": len(model.dome.base)})
    if model.panels is not None and any(r["item"] == "bolt" for r in rows):
        fp = model.panels.fp
        rows.append({"item": f"bolts are M{fp.bolt_diameter:.0f} with washers and nuts", "count": 0})
    return rows


def member_rows(model, kinds=("header", "trimmer")):
    """Opening members (headers and trimmers), by kind and length."""
    c = Counter()
    for q in model.parts["Frame"]:
        t = getattr(q, "tag", None)
        if t and t[0] in kinds:
            c[(t[0], int(round(_extent(q), -1)))] += 1
    return [{"member": k, "length_mm": L, "count": n} for (k, L), n in sorted(c.items())]


def loft_rows(model):
    c = Counter()
    for q in model.parts["Loft"] + model.parts["Stair"]:
        t = q.tag[0]
        if t in ("beam", "joist"):
            c[(t, int(round(_extent(q) if t == "joist" else _beam_length(q), -1)))] += 1
        elif t == "tread":
            c[("stair tread", 0)] += 1
        elif t in ("column", "stair pole"):
            zs = [v[2] for v in q.verts]
            c[(t, int(round(max(zs) - min(zs), -1)))] += 1
    return [{"member": k, "length_mm": L, "count": n} for (k, L), n in sorted(c.items())]


def _beam_length(q):
    xs = [(v[0] ** 2 + v[1] ** 2) ** 0.5 for v in q.verts]
    return max(xs) - min(xs)


def layer_rows(model):
    """Sheet and fill materials: areas from volume over thickness."""
    out = []
    if model.panels is None:
        return out
    fp, rp = model.panels.fp, model.spec.roof
    for kind, t, name in (("Sheathing", fp.sheathing, "sheathing"), ("RoofBoards", rp.boards, "roof boards"),
                          ("Roofing", rp.roofing, "roofing (shingles)")):
        if model.parts[kind] and t > 0:
            out.append({"layer": name, "area_m2": round(sum(q.volume for q in model.parts[kind]) / t / 1e6, 1)})
    if model.parts["Insulation"]:
        out.append({"layer": "insulation", "area_m2": round(
            sum(q.volume for q in model.parts["Insulation"]) / fp.depth / 1e6, 1)})
    if model.parts["Battens"]:
        L = sum(_extent(q) for q in model.parts["Battens"])
        out.append({"layer": f"vent battens {rp.batten_width:.0f} x {rp.cavity:.0f}, metres", "area_m2": round(L / 1000, 1)})
    return out


def printed_hub_rows(model):
    """Printed hubs by type (same strut directions up to a turn), and the
    cut length of every strut class."""
    if not model.hubs:
        return [], []
    d = model.dome
    c = Counter(S.hub_signature(d, v) for v in model.hubs)
    names = {sig: f"H{i + 1}" for i, (sig, _) in enumerate(sorted(c.items(), key=lambda t: (len(t[0]), t[0])))}
    hubs = [{"hub": names[sig], "sockets": len(sig), "count": n} for sig, n in
            sorted(c.items(), key=lambda t: names[t[0]])]
    by = {}
    for e in d.edges:
        k = d.edge_class[e]
        L = V.dist(d.verts[e[0]], d.verts[e[1]]) - 2 * model.reach
        r = by.setdefault(k, {"class": k, "count": 0, "cut_length_mm": round(L, 1)})
        r["count"] += 1
    return hubs, [by[k] for k in sorted(by)]


def report_text(model):
    s = summary(model.dome)
    out = [f"{s['frequency']}V dome: {s['triangles']} triangles, {s['struts']} struts, "
           f"{s['hubs']} hubs" + (f", {s['plan_sides']}-sided plan" if s["plan_sides"] else ", whole sphere"),
           f"sphere fraction {s['sphere_fraction']:.3f}, height {s['height']:.0f} mm, "
           f"plan width {s['plan_width']:.0f} mm, ground floor {s['floor_area_m2']:.1f} m2",
           "", "Struts (frame line, hub centre to hub centre):"]
    for r in strut_rows(model):
        di = f", panels meet at {r['dihedral_deg']} deg" if r["dihedral_deg"] else ", floor edge"
        out.append(f"  {r['class']}: {r['count']} x {r['length_mm']} mm{di}")
    hubs, cuts = printed_hub_rows(model)
    if hubs:
        sp = model.spec.struts
        out += ["", f"Struts to cut ({sp.section} {sp.size:.0f} mm, square ends, {model.reach:.0f} mm "
                "short of each hub point):"]
        out += [f"  {r['class']}: {r['count']} x {r['cut_length_mm']} mm" for r in cuts]
        out += ["", "Printed hubs (Export printed hubs writes one STL per type):"]
        out += [f"  {r['hub']}: {r['count']} x {r['sockets']} sockets" for r in hubs]
    rows = board_rows(model)
    if rows:
        fp = model.panels.fp
        how = {"bevel": "Rip the mating face at the bevel; the board keeps its full thickness at one face.",
               "square": "Square boards, no rip: a V gap stays between neighbours.",
               "auto": f"Boards whose thin edge keeps {fp.rip_min * 100:.0f} % of the stock are ripped "
                       "at the bevel (full thickness at one face); the rest stay square, with a V gap "
                       "to pack."}[fp.rip]
        out += ["", f"Frame boards from {fp.thickness:.0f} x {fp.depth:.0f} stock (two per inner edge, "
                f"one per panel). {how} Lengths run along the arris of the outside face and the "
                "back face. Stance flat: board on its back face, outside face to the fence; on edge: "
                "board on its outside face, back face to the fence."]
    for r in rows:
        rip = (f"rip {r['rip_bevel_deg']} deg (thin edge {r['thin_edge_mm']} mm, full at the "
               f"{r['full_thickness_at']})" if r["ripped"] else "square, no rip")
        out.append(f"  {r['count']:3d} x {r['length_mm']} mm  edge {r['edge']} of panel {r['panel']}: "
                   f"{rip}, {r['stance']} on a {r['saw']}; end 1 {r['end1']}; end 2 {r['end2']}")
    mem = member_rows(model)
    if mem:
        out += ["", "Opening members (headers and trimmers round the wing openings; cut to fit):"]
        out += [f"  {r['count']:3d} x {r['member']} about {r['length_mm']} mm" for r in mem]
    con = connector_rows(model)
    if con:
        out += ["", "Connectors:"]
        out += [f"  {r['count']:4d} x {r['item']}" if r["count"] else f"  ({r['item']})" for r in con]
    if model.panels is not None:
        out += ["", "Panels:"]
        for r in panel_rows(model):
            out.append(f"  {r['count']:3d} x {r['panel']}{' glazed' if r['glazed'] else ''}")
    lay = layer_rows(model)
    if lay:
        out += ["", "Layers:"]
        out += [f"  {r['layer']}: {r['area_m2']}" + ("" if "metres" in r["layer"] else " m2") for r in lay]
    lo = loft_rows(model)
    if lo:
        out += ["", "Loft and stair:"]
        out += [f"  {r['count']:3d} x {r['member']}" + (f" {r['length_mm']} mm" if r["length_mm"] else "")
                for r in lo]
    out += ["", "Hubs:"]
    for r in hub_rows(model):
        out.append(f"  {r['count']:3d} x {r['valence']}-way ({r['where']})")
    return "\n".join(out)


def to_csv(model):
    buf = io.StringIO()
    hubs, cuts = printed_hub_rows(model)
    for title, rows in (("Struts", strut_rows(model)), ("Strut cuts", cuts), ("Printed hubs", hubs),
                        ("Boards", board_rows(model)), ("Opening members", member_rows(model)),
                        ("Connectors", connector_rows(model)), ("Panels", panel_rows(model)),
                        ("Layers", layer_rows(model)), ("Loft and stair", loft_rows(model)),
                        ("Hubs", hub_rows(model))):
        if not rows:
            continue
        buf.write(f"# {title}\n")
        w = csv.DictWriter(buf, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
        buf.write("\n")
    return buf.getvalue()
