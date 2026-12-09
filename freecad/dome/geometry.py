"""Model parts to OCCT solids, plus the boolean work: extension wings, wing
openings, bolt holes and printed hub sockets."""

import math
from collections import OrderedDict

import FreeCAD as App
import Part

from . import model as M
from .framing import convex
from .interior import floor_edge, is_passage, wing_profile
from .openings import void_planes

_CACHE = OrderedDict()

# Kinds in the frame layer (cut by the opening grown by the headers) and
# outside it (cut by the opening itself).
FRAME_LAYER = ("Frame", "Glazing", "Insulation", "Connectors")
OUTER_LAYER = ("Sheathing", "Battens", "RoofBoards", "Roofing", "Cupola", "Dormers")
SKINS = ("Sheathing", "Battens", "RoofBoards", "Roofing")


def poly_solid(p):
    faces = []
    for loop in p.faces:
        pts = [App.Vector(*p.verts[i]) for i in loop]
        faces.append(Part.Face(Part.makePolygon(pts + [pts[0]])))
    s = Part.Solid(Part.Shell(faces))
    if s.Volume < 0:
        s.reverse()
    return s


def hull_solid(dome):
    """The dome's frame line as one solid: every triangle plus the floor."""
    faces = []
    for t in dome.faces:
        pts = [App.Vector(*dome.verts[i]) for i in t]
        faces.append(Part.Face(Part.makePolygon(pts + [pts[0]])))
    fl = [App.Vector(*dome.verts[i]) for i in dome.base]
    faces.append(Part.Face(Part.makePolygon(fl + [fl[0]])))
    s = Part.Solid(Part.Shell(faces))
    if s.Volume < 0:
        s.reverse()
    return s


def _prism_along(profile, u, w, r0, r1, z0):
    """Extrude a profile in the (w, z) plane from radius r0 to r1 along u."""
    pts = [App.Vector(*(u * r0 + w * y)) + App.Vector(0, 0, z0 + z) for y, z in profile]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face.extrude(u * (r1 - r0))


def _box(u, w, ur, wr, zr, z0):
    """A box in a wing's frame: u from ur[0] to ur[1], w across, z up from z0."""
    rect = [(wr[0], zr[0]), (wr[1], zr[0]), (wr[1], zr[1]), (wr[0], zr[1])]
    return _prism_along(rect, u, w, ur[0], ur[1], z0)


def void_solid(model, frame, grow=0.0):
    return poly_solid(convex([p for p, _ in void_planes(model.dome, model.spec.wings, frame, grow)]))


def wing_shapes(model, outer_layers):
    """(wing walls and roofs, window glass, door leaves, slabs) for every wing."""
    d, wp = model.dome, model.spec.wings
    if not model.wings:
        return [], [], [], []
    hull = hull_solid(d)
    wings, glass, doors, slabs = [], [], [], []
    fd = model.spec.foundation
    main = poly_solid(model.parts["Foundation"][0]) if model.parts["Foundation"] else None
    hw = wp.width / 2
    for a, r0, r1, k in model.wings:
        u = App.Vector(math.cos(a), math.sin(a), 0)
        w = App.Vector(-math.sin(a), math.cos(a), 0)
        passage = is_passage(k)
        outer = _prism_along(wing_profile(wp), u, w, r0, r1, d.z_floor)
        prof_in = wing_profile(wp, inner=True)
        re = r1 - wp.inset                   # the end wall's outer face
        open_end = passage or wp.inset > 0 or wp.open_end
        passage = passage or wp.open_end         # no end wall, no door
        inner = _prism_along(prof_in, u, w, r0 - 10, r1 + 10 if open_end else r1 - wp.wall, d.z_floor)
        shell = outer.cut(inner)
        if wp.inset > 0 and not passage:
            # The end wall stands back under the roof: a porch.
            shell = shell.fuse(_prism_along(prof_in, u, w, re - wp.wall, re, d.z_floor)).removeSplitter()
        mid = re - wp.wall / 2
        if wp.door and not passage:
            dw = wp.door_width / 2
            shell = shell.cut(_box(u, w, (re - wp.wall - 5, re + 5), (-dw, dw), (0.0, wp.door_height),
                                   d.z_floor))
            doors.append(_box(u, w, (mid - wp.door_leaf / 2, mid + wp.door_leaf / 2), (-dw, dw),
                              (0.0, wp.door_height), d.z_floor))
        if wp.windows and wp.wall_height > 0:
            r_edge = floor_edge(d, a)
            rm = (r_edge + re - wp.wall) / 2
            ur = (rm - wp.window_width / 2, rm + wp.window_width / 2)
            zr = (wp.sill, wp.sill + wp.window_height)
            if ur[0] > r_edge + 50 and ur[1] < re - wp.wall - 50 and zr[1] < wp.wall_height - 100:
                tl = math.tan(math.radians(wp.lean))
                cl = math.cos(math.radians(wp.lean))
                # The wall's mid line, leaning in: across = xm(z).
                xm = lambda z: hw - (wp.wall / 2) / cl - z * tl  # noqa: E731
                g = wp.glass / 2 / cl
                for sgn in (-1, 1):
                    wr = sorted((sgn * (hw + 5), sgn * (xm(zr[1]) - wp.wall / cl - 5)))
                    shell = shell.cut(_box(u, w, ur, wr, zr, d.z_floor))
                    pane = [(sgn * (xm(z) + o), z) for z, o in ((zr[0], -g), (zr[0], g), (zr[1], g), (zr[1], -g))]
                    if sgn < 0:
                        pane.reverse()
                    glass.append(_prism_along(pane, u, w, ur[0], ur[1], d.z_floor))
        shell = shell.cut(hull)
        near = [s for s in outer_layers if s.BoundBox.intersect(shell.BoundBox)]
        if near:
            shell = shell.cut(Part.makeCompound(near))
        wings.extend(shell.Solids)
        if main is not None:
            # The wing's floor slab, from the dome's slab out to the wing end.
            sw = wp.width / 2 + fd.outset
            rect = [(-sw, 0.0), (sw, 0.0), (sw, fd.thickness), (-sw, fd.thickness)]
            # A passage's slab stops at the meeting plane, flush with its other half.
            end = r1 if passage else r1 + fd.outset
            slab = _prism_along(rect, u, w, r0, end, d.z_floor - fd.thickness).cut(main)
            slabs.extend(slab.Solids)
    return wings, glass, doors, slabs


def _cut_by(items, voids, keep=0.25):
    """Cut the openings out of (tag, solid) items. Pieces under ``keep`` of
    the part they came from are dropped: slivers that would hang in the
    opening. Returns (items, number of parts cut)."""
    if not voids:
        return items, 0
    out, cut = [], 0
    for tag, s in items:
        hit = [v for v in voids if v.BoundBox.intersect(s.BoundBox) and s.common(v).Volume > 1e-6]
        if not hit:
            out.append((tag, s))
            continue
        cut += 1
        r = s
        for v in hit:
            r = r.cut(v)
        out.extend((tag, x) for x in r.Solids if x.Volume > max(keep * s.Volume, 1e-3))
    return out, cut


def _weld(items):
    """Each hub's tube and arms as one weldment (the arms reach into the
    tube wall). The cupola's rim hubs have a second, lifted tube with the
    lifted arms: one hub, two pieces."""
    hubs, rest = {}, []
    for tag, s in items["Connectors"]:
        if tag and tag[0] in ("tube", "arm"):
            hubs.setdefault(tag[1], []).append(s)
        else:
            rest.append((tag, s))
    for v, ss in sorted(hubs.items()):
        w = ss[0].fuse(ss[1:]).removeSplitter() if len(ss) > 1 else ss[0]
        rest.extend((("hub", v), x) for x in w.Solids)
    items["Connectors"] = rest


def _drill(items):
    """Cut every bolt shank out of the boards and arms of its edge, and out
    of its own nut and head, so a bolt's parts never overlap."""
    shanks, own = {}, {}
    for tag, s in items["Connectors"]:
        if tag and tag[0] == "bolt shank":
            shanks.setdefault(tag[1], []).append(s)
            own[tag[1:]] = s
    if not shanks:
        return

    def ring(t, s):
        h = own.get(t[1:])
        if h is None or not h.BoundBox.intersect(s.BoundBox):
            return s
        r = s.cut(h)
        return r.Solids[0] if len(r.Solids) == 1 else r

    def drill(tag, s, e):
        hs = [h for h in shanks.get(e, []) if h.BoundBox.intersect(s.BoundBox)]
        if not hs:
            return s
        r = s.cut(Part.makeCompound(hs))
        return r.Solids[0] if len(r.Solids) == 1 else r

    items["Frame"] = [(t, drill(t, s, t[2]) if t and t[0] == "board" else s) for t, s in items["Frame"]]
    items["Connectors"] = [(t, drill(t, s, t[2]) if t and t[0] == "arm" else
                            ring(t, s) if t and t[0] in ("bolt nut", "bolt head") else s)
                           for t, s in items["Connectors"]]


def _printed_hubs(model):
    out = []
    model.hub_solids = {}
    for v, (pieces, sockets) in sorted(model.hubs.items()):
        solids = [poly_solid(p) for p in pieces]
        s = solids[0].fuse(solids[1:]) if len(solids) > 1 else solids[0]
        s = s.removeSplitter()
        if sockets:
            s = s.cut(Part.makeCompound([poly_solid(c) for c in sockets]))
        model.hub_solids[v] = s
        out.extend(s.Solids)
    return out


def export_hubs(model, folder):
    """One STL per printed hub type, standing on the hub's axis (z up) with
    its first socket along x, ready for a slicer. Returns the file paths."""
    import os

    import MeshPart
    from . import cutlist, struts as S
    if not getattr(model, "hub_solids", None):
        return []
    rows, _ = cutlist.printed_hub_rows(model)
    names = {}
    for v in sorted(model.hub_solids):
        names.setdefault(S.hub_signature(model.dome, v), v)
    order = sorted(names.items(), key=lambda t: (len(t[0]), t[0]))
    paths = []
    for i, (sig, v) in enumerate(order):
        o, x, y, z = S.hub_frame(model.dome, v)
        m = App.Matrix(x[0], x[1], x[2], 0, y[0], y[1], y[2], 0, z[0], z[1], z[2], 0, 0, 0, 0, 1)
        s = model.hub_solids[v].translated(App.Vector(*o).negative()).transformGeometry(m)
        s.translate(App.Vector(0, 0, -s.BoundBox.ZMin))
        mesh = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2)
        n = rows[i]["count"] if i < len(rows) else 0
        path = os.path.join(folder, f"hub_H{i + 1}_x{n}.stl")
        mesh.write(path)
        paths.append(path)
    return paths


def build_shapes(spec):
    """{kind: [solid]} and the model, cached by the spec's values."""
    key = spec.key()
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    model = M.build(spec)
    items = {k: [(getattr(p, "tag", None), poly_solid(p)) for p in v] for k, v in model.parts.items()}
    if model.panels is None:
        shapes = {k: [s for _, s in v] for k, v in items.items()}
        shapes["Connectors"] = _printed_hubs(model)
        return _store(key, shapes, model)
    if spec.holes:
        _drill(items)
    _weld(items)
    outer = [s for k in ("Sheathing", "Battens", "RoofBoards", "Roofing") for _, s in items[k]]
    wings, glass, doors, slabs = wing_shapes(model, outer)
    cut = M.cut_frames(model)
    if cut:
        voids = [void_solid(model, fr) for fr in cut]
        grown = [void_solid(model, fr, spec.header) for fr in cut] if spec.header > 0 else voids
        for k in OUTER_LAYER:
            # Skins keep every piece: a dropped sliver leaves a hole in the
            # envelope (an empty triangle above the hall, David 2026-12-09).
            items[k], _ = _cut_by(items[k], voids, keep=0.0 if k in SKINS else 0.25)
        for k in FRAME_LAYER:
            members = [(t, s) for t, s in items[k] if t and t[0] in ("header", "trimmer")]
            rest = [(t, s) for t, s in items[k] if not (t and t[0] in ("header", "trimmer"))]
            rest, n = _cut_by(rest, grown)
            items[k] = rest + members
            if k == "Frame" and n and spec.header <= 0:
                model.warnings.append(f"{n} frame boards cut by extension openings: the openings need "
                                      "headers and trimmers (HeaderThickness is 0)")
    shapes = {k: [s for _, s in v] for k, v in items.items()}
    shapes["Extensions"] = wings
    shapes["Glazing"] = shapes["Glazing"] + glass
    shapes["Doors"] = doors
    shapes["Foundation"] = shapes["Foundation"] + slabs
    return _store(key, shapes, model)


def _store(key, shapes, model):
    _CACHE[key] = (shapes, model)
    while len(_CACHE) > 8:
        _CACHE.popitem(last=False)
    return shapes, model
