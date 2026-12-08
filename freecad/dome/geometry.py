"""Model parts to OCCT solids, plus the boolean work of the extension wings."""

import math
from collections import OrderedDict

import FreeCAD as App
import Part

from . import model as M
from .interior import wing_frames, wing_profile

_CACHE = OrderedDict()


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


def wing_shapes(model):
    """(wing solids, voids, slabs) for every extension wing."""
    d, wp = model.dome, model.spec.wings
    if not wp.positions:
        return [], [], []
    hull = hull_solid(d)
    sheath = [poly_solid(p) for p in model.parts["Sheathing"]]
    wings, voids, slabs = [], [], []
    fd = model.spec.foundation
    main = poly_solid(model.parts["Foundation"][0]) if model.parts["Foundation"] else None
    for a, r0, r1, k in wing_frames(d, wp):
        u = App.Vector(math.cos(a), math.sin(a), 0)
        w = App.Vector(-math.sin(a), math.cos(a), 0)
        outer = _prism_along(wing_profile(wp), u, w, r0, r1, d.z_floor)
        inner = _prism_along(wing_profile(wp, inner=True), u, w, r0 - 10, r1 - wp.wall, d.z_floor)
        shell = outer.cut(inner)
        if wp.door:
            hw = wp.door_width / 2
            door = [(-hw, 0.0), (hw, 0.0), (hw, wp.door_height), (-hw, wp.door_height)]
            shell = shell.cut(_prism_along(door, u, w, r1 - wp.wall - 5, r1 + 5, d.z_floor))
        shell = shell.cut(hull)
        near = [s for s in sheath if s.BoundBox.intersect(shell.BoundBox)]
        if near:
            shell = shell.cut(Part.makeCompound(near))
        wings.extend(shell.Solids)
        voids.append(_prism_along(wing_profile(wp, inner=True), u, w, 0.0, r1 - wp.wall, d.z_floor))
        if main is not None:
            # The wing's floor slab, from the dome's slab out to the wing end.
            hw = wp.width / 2 + fd.outset
            rect = [(-hw, 0.0), (hw, 0.0), (hw, fd.thickness), (-hw, fd.thickness)]
            slab = _prism_along(rect, u, w, r0, r1 + fd.outset, d.z_floor - fd.thickness).cut(main)
            slabs.extend(slab.Solids)
    return wings, voids, slabs


def _cut_by(solids, voids, keep=0.25):
    """Cut the wing openings out of shell parts. Pieces under ``keep`` of the
    part they came from are dropped: slivers that would hang in the opening.
    Returns (solids, number of parts cut)."""
    if not voids:
        return solids, 0
    out, cut = [], 0
    for s in solids:
        hit = [v for v in voids if v.BoundBox.intersect(s.BoundBox) and s.common(v).Volume > 1e-6]
        if not hit:
            out.append(s)
            continue
        cut += 1
        r = s
        for v in hit:
            r = r.cut(v)
        out.extend(x for x in r.Solids if x.Volume > keep * s.Volume)
    return out, cut


def build_shapes(spec):
    """{kind: [solid]} and the model, cached by the spec's values."""
    key = spec.key()
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    model = M.build(spec)
    shapes = {k: [poly_solid(p) for p in v] for k, v in model.parts.items()}
    wings, voids, slabs = wing_shapes(model)
    for k in ("Frame", "Sheathing", "Glazing", "Connectors"):
        shapes[k], n = _cut_by(shapes[k], voids)
        if k == "Frame" and n:
            model.warnings.append(f"{n} frame boards cut by extension openings: the openings need "
                                  "headers and trimmers, which are not modelled")
    shapes["Extensions"] = wings
    shapes["Foundation"] = shapes["Foundation"] + slabs
    _CACHE[key] = (shapes, model)
    while len(_CACHE) > 8:
        _CACHE.popitem(last=False)
    return shapes, model
