"""Document objects for the framework (``framework.py``): one DomeFrame
holding every value, and one DomeFramePart each for Members, Connectors and
Hardware. Separate from the dome house objects (``features.py``)."""

from collections import OrderedDict

import FreeCAD as App
import Part

from . import framework as F
from .framing import LUMBER, RIPS, FrameParams
from .geodesic import CLASSES, POLYHEDRA, DomeParams
from .geometry import poly_solid

_CACHE = OrderedDict()

CONNECTOR_DOC = ("Struts: strap tube (boards on edge between paired straps welded to a tube, "
                 "two bolts each; Timberline, US4491437) or printed (struts in printed sockets). "
                 "Panels: tube hubs, hub plates or bolted panels")

PRESETS = {
    "3V 5/8, 6 m, 2x6 on strap tubes": dict(System="struts", Connector="strap tube", Diameter=6000,
                                            Frequency=3, BaseRing=5, Lumber="2x6 (38 x 140)"),
    "2V hemisphere, 5 m, 2x4 on strap tubes": dict(System="struts", Connector="strap tube",
                                                   Diameter=5000, Frequency=2, BaseRing=3,
                                                   Lumber="2x4 (38 x 89)"),
    "4V hemisphere, 10 m, 2x6 on strap tubes": dict(System="struts", Connector="strap tube",
                                                    Diameter=10000, Frequency=4, BaseRing=6,
                                                    Lumber="2x6 (38 x 140)"),
    "2V greenhouse, 4 m, printed hubs": dict(System="struts", Connector="printed", Diameter=4000,
                                             Frequency=2, BaseRing=3, Section="rect",
                                             MemberWidth=45, MemberDepth=45),
    "3V 5/8, 8 m, 2x6 panels on tube hubs": dict(System="panels", Connector="tube hubs",
                                                 Diameter=8000, Frequency=3, BaseRing=5,
                                                 Lumber="2x6 (38 x 140)"),
}
PRESET_NAMES = ["Custom"] + list(PRESETS)


def is_type(obj, cls):
    return getattr(obj, "Proxy", None) is not None and type(obj.Proxy).__name__ == cls.__name__


def _restoring(obj):
    return "Restore" in getattr(obj, "State", [])


class DomeFrame:
    def __init__(self, obj):
        obj.Proxy = self
        self.setup(obj)

    def setup(self, obj):
        def add(t, name, group, doc, value=None):
            if name not in obj.PropertiesList:
                obj.addProperty(t, name, group, doc)
                if value is not None:
                    setattr(obj, name, value)

        def enum(name, group, doc, values, value):
            if name not in obj.PropertiesList:
                obj.addProperty("App::PropertyEnumeration", name, group, doc)
                setattr(obj, name, list(values))
                setattr(obj, name, value)

        enum("Preset", "Framework", "Set the main values at once", PRESET_NAMES, "Custom")
        add("App::PropertyLength", "Diameter", "Geometry", "Sphere diameter", 6000)
        add("App::PropertyInteger", "Frequency", "Geometry", "Subdivision frequency (class II: even)", 3)
        enum("Polyhedron", "Geometry", "Base polyhedron", POLYHEDRA, "icosahedron")
        enum("Subdivision", "Geometry", "Class I (alternate) or class II (triacon)", CLASSES, "I")
        add("App::PropertyInteger", "BaseRing", "Geometry",
            "Cut below this ring of hubs (0 = apex; the last ring = a whole sphere). "
            "The base hubs are levelled onto one plane", 5)
        add("App::PropertyAngle", "Twist", "Geometry", "Turn about the vertical axis", 0)

        enum("System", "Members", "struts: one member per edge, a connector at every hub; "
             "panels: every triangle framed by its own boards", F.SYSTEMS, "struts")
        enum("Connector", "Members", CONNECTOR_DOC, F.STRUT_CONNECTORS, "strap tube")
        enum("Section", "Members", "Member section (round: printed hubs only)", ("rect", "round"), "rect")
        enum("Lumber", "Members", "Sets width and depth", list(LUMBER) + ["Custom"], "2x6 (38 x 140)")
        add("App::PropertyLength", "MemberWidth", "Members", "Across the edge's radial plane", 38)
        add("App::PropertyLength", "MemberDepth", "Members", "In the radial plane, square to the member", 140)

        add("App::PropertyLength", "TubeDiameter", "Strap tube", "Least tube diameter (crowded hubs get more)",
            114.3)
        add("App::PropertyLength", "TubeLength", "Strap tube", "Along the hub axis", 120)
        add("App::PropertyLength", "StrapThickness", "Strap tube", "", 6)
        add("App::PropertyLength", "StrapWidth", "Strap tube", "Across the member's depth", 64)
        add("App::PropertyLength", "StrapReach", "Strap tube", "Along the member past its end", 250)
        add("App::PropertyLength", "EndGap", "Strap tube", "Member end clear of the tube and other straps", 6)
        add("App::PropertyLength", "BoltDiameter", "Strap tube", "", 12)
        add("App::PropertyLength", "BoltFirst", "Strap tube", "Member end to the first bolt", 60)
        add("App::PropertyLength", "BoltSpacing", "Strap tube", "Between the two bolts", 120)

        add("App::PropertyLength", "SocketDepth", "Printed", "Member length inside each socket", 50)
        add("App::PropertyLength", "PrintWall", "Printed", "Wall round each socket", 4)
        add("App::PropertyLength", "PrintClearance", "Printed", "Socket larger than the member, all round", 0.4)

        enum("Rip", "Panels", "auto, bevel or square (see the dome house)", RIPS, "auto")
        add("App::PropertyBool", "BoltHoles", "Framework", "Drill the bolt holes", True)

        for name, doc in (("Struts", "Dome edges"), ("Hubs", "Dome vertices"), ("Triangles", ""),
                          ("StrutTypes", "Distinct cut members"), ("HubTypes", "Distinct hubs")):
            add("App::PropertyInteger", name, "Report", doc)
        add("App::PropertyLength", "Height", "Report", "Base plane to the apex hub point")
        add("App::PropertyLength", "BaseWidth", "Report", "Widest base dimension, hub points")
        add("App::PropertyStringList", "Warnings", "Report", "")
        for name in ("Struts", "Hubs", "Triangles", "StrutTypes", "HubTypes", "Height", "BaseWidth",
                     "Warnings"):
            obj.setEditorMode(name, 1)

    def onDocumentRestored(self, obj):
        self.setup(obj)

    def onChanged(self, obj, prop):
        if _restoring(obj) or "Warnings" not in obj.PropertiesList:
            return
        if prop == "Preset" and obj.Preset in PRESETS:
            vals = PRESETS[obj.Preset]
            if "System" in vals:
                obj.System = vals["System"]
            for k, v in vals.items():
                if k != "System":
                    setattr(obj, k, v)
        elif prop == "System":
            want = F.STRUT_CONNECTORS if obj.System == "struts" else F.PANEL_CONNECTORS
            if list(obj.getEnumerationsOfProperty("Connector")) != list(want):
                obj.Connector = list(want)
                obj.Connector = want[0]
        elif prop == "Lumber" and obj.Lumber in LUMBER:
            obj.MemberWidth, obj.MemberDepth = LUMBER[obj.Lumber]

    def execute(self, obj):
        fw = build_cached(spec_of(obj))[1]
        d = fw.dome
        obj.Struts, obj.Hubs, obj.Triangles = len(d.edges), len(d.verts), len(d.faces)
        obj.StrutTypes = len(F.member_rows(fw))
        obj.HubTypes = len(F.hub_rows(fw))
        obj.Height = d.apex_z - d.z_floor
        obj.BaseWidth = (2 * max((x * x + y * y) ** 0.5 for x, y in d.floor_polygon)
                         if d.floor_polygon else 2 * d.params.radius)
        obj.Warnings = fw.warnings
        off = App.Vector(0, 0, -d.z_floor)
        lines = [Part.LineSegment(App.Vector(*d.verts[a]) + off, App.Vector(*d.verts[b]) + off).toShape()
                 for a, b in d.edges]
        obj.Shape = Part.makeCompound(lines)


def spec_of(obj):
    v = lambda q: float(q.Value) if hasattr(q, "Value") else float(q)  # noqa: E731
    system = str(obj.System)
    conn = str(obj.Connector)
    if conn not in (F.STRUT_CONNECTORS if system == "struts" else F.PANEL_CONNECTORS):
        conn = (F.STRUT_CONNECTORS if system == "struts" else F.PANEL_CONNECTORS)[0]
    return F.Spec(
        dome=DomeParams(radius=v(obj.Diameter) / 2, frequency=int(obj.Frequency),
                        base_ring=int(obj.BaseRing), wall_extension=0.0, twist=v(obj.Twist),
                        polyhedron=str(obj.Polyhedron), subdivision=str(obj.Subdivision)),
        system=system, connector=conn, section=str(obj.Section),
        width=v(obj.MemberWidth), depth=v(obj.MemberDepth),
        strap=F.StrapTubeParams(tube_diameter=v(obj.TubeDiameter), tube_length=v(obj.TubeLength),
                                strap_thickness=v(obj.StrapThickness), strap_width=v(obj.StrapWidth),
                                strap_reach=v(obj.StrapReach), gap=v(obj.EndGap),
                                bolt_diameter=v(obj.BoltDiameter), bolt_first=v(obj.BoltFirst),
                                bolt_spacing=v(obj.BoltSpacing)),
        printed=F.PrintedParams(socket=v(obj.SocketDepth), wall=v(obj.PrintWall),
                                clearance=v(obj.PrintClearance)),
        frame=FrameParams(rip=str(obj.Rip)),
    ), bool(obj.BoltHoles)


def build_cached(spec_holes):
    """({kind: [solid]}, framework), cached by the spec's values."""
    spec, holes = spec_holes
    key = (spec.key(), holes)
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    fw = F.build(spec)
    shapes = solids_of(fw, holes)
    _CACHE[key] = (shapes, fw)
    while len(_CACHE) > 8:
        _CACHE.popitem(last=False)
    return shapes, fw


def solids_of(fw, holes=True):
    """Every part as an OCCT solid, bolt holes drilled and printed hubs fused
    and socketed."""
    drills = F.drilled_by(fw) if holes else {}
    shapes = {}
    for kind, polys in fw.parts.items():
        out = []
        for q in polys:
            s = poly_solid(q)
            hs = drills.get(q.tag)
            if hs:
                hs = [poly_solid(h) for h in hs]
                hs = [h for h in hs if h.BoundBox.intersect(s.BoundBox)]
                if hs:
                    r = s.cut(Part.makeCompound(hs))
                    out.extend(r.Solids)
                    continue
            out.append(s)
        shapes[kind] = out
    if fw.sockets:
        hubs = {}
        for q in fw.parts["Connectors"]:
            hubs.setdefault(q.tag[1], []).append(poly_solid(q))
        out = []
        for v, ss in sorted(hubs.items()):
            s = ss[0].fuse(ss[1:]) if len(ss) > 1 else ss[0]
            s = s.removeSplitter()
            cav = fw.sockets.get(v)
            if cav:
                s = s.cut(Part.makeCompound([poly_solid(c) for c in cav]))
            out.extend(s.Solids)
        shapes["Connectors"] = out
    return shapes


class DomeFramePart:
    def __init__(self, obj, frame, kind):
        obj.Proxy = self
        obj.addProperty("App::PropertyLink", "Frame", "Framework", "The framework this part belongs to")
        obj.addProperty("App::PropertyString", "Kind", "Framework", "What this part holds")
        obj.addProperty("App::PropertyInteger", "Count", "Framework", "Solids in this part")
        obj.setEditorMode("Kind", 1)
        obj.setEditorMode("Count", 1)
        obj.Frame, obj.Kind = frame, kind

    def execute(self, obj):
        if obj.Frame is None:
            obj.Shape = Part.Shape()
            return
        shapes, fw = build_cached(spec_of(obj.Frame))
        solids = shapes.get(obj.Kind, [])
        obj.Count = len(solids)
        if not solids:
            obj.Shape = Part.Shape()
            return
        # Base plane at the origin (on each solid: see the placement note in features.py).
        off = App.Vector(0, 0, -fw.dome.z_floor)
        shape = Part.makeCompound([x.translated(off) for x in solids])
        if obj.Placement != obj.Frame.Placement:
            obj.Placement = obj.Frame.Placement
        shape.Placement = obj.Frame.Placement
        obj.Shape = shape


def parts_of(frame):
    return [o for o in frame.InList if is_type(o, DomeFramePart)]


def make_frame(doc=None, preset="3V 5/8, 6 m, 2x6 on strap tubes", name="DomeFrame"):
    doc = doc or App.ActiveDocument or App.newDocument("Dome")
    obj = doc.addObject("Part::FeaturePython", name)
    DomeFrame(obj)
    if preset in PRESETS:
        obj.Preset = preset
    for kind in F.KINDS:
        p = doc.addObject("Part::FeaturePython", f"{name}{kind}")
        DomeFramePart(p, obj, kind)
        p.Label = f"{obj.Label} {kind.lower()}"
    if App.GuiUp:
        from . import viewproviders
        viewproviders.attach_frame(obj)
    doc.recompute()
    return obj
