"""Document objects for the framework (``framework.py``): one DomeFrame
holding every value, and one DomeFramePart each for Members, Connectors and
Hardware. Separate from the dome house objects (``features.py``)."""

from collections import OrderedDict

import FreeCAD as App
import Part

from . import framework as F
from .framing import LUMBER, RIPS, FrameParams
from .geodesic import CLASSES, POLYHEDRA, DomeParams
from .features import _sphere_for_plan
from .geometry import poly_solid

_CACHE = OrderedDict()

CONNECTOR_DOC = ("Struts: strap tube (boards on edge between paired straps welded to a tube, "
                 "two bolts each; Timberline, US4491437), star plates, printed (struts in printed sockets) "
                 "ball hubs (sticks on ball connectors in moulded sockets; the Hubs product, UK) "
                 "or sleeve hub (bolted U-channels locked into a sleeve by tongues and pins; US4262461, expired). "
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
    "3V 5/8, 4 m, 25 mm dowels on printed hubs": dict(System="struts", Connector="printed",
                                                      Diameter=4000, Frequency=3, BaseRing=5,
                                                      Section="round", MemberWidth=25, MemberDepth=25,
                                                      SocketDepth=40, PrintWall=3.5),
    "2V hemisphere, 3 m, 34 x 34 sticks on printed hubs": dict(System="struts", Connector="printed",
                                                               Diameter=3000, Frequency=2, BaseRing=3,
                                                               Section="rect", MemberWidth=34,
                                                               MemberDepth=34, SocketDepth=45),
    "2V hemisphere, 4 m, 32 x 32 sticks on ball hubs (Hubs, UK)": dict(
        System="struts", Connector="ball hubs", Diameter=4000, Frequency=2, BaseRing=3,
        Section="rect", MemberWidth=32, MemberDepth=32),
    "3V 5/8, 6 m, 45 x 95 on VikingDome STAR Classic": dict(
        System="struts", Connector="star plates", Diameter=6000, Frequency=3, BaseRing=5,
        Section="rect", MemberWidth=45, MemberDepth=95, StarProduct="VikingDome STAR Classic"),
    "3V 5/8, 8 m, 2x8 on sleeve hubs (US4262461)": dict(
        System="struts", Connector="sleeve hub", Diameter=8000, Frequency=3, BaseRing=5,
        Section="rect", MemberWidth=38, MemberDepth=184),
    "3V 5/8, 5 m, 70 x 70 on star plates": dict(System="struts", Connector="star plates",
                                                 Diameter=5000, Frequency=3, BaseRing=5,
                                                 Section="rect", MemberWidth=70, MemberDepth=70),
    # Hexagons: the Goldberg dual, flat panels, cut flat. Sized as the
    # Roskilde Dome 2012 (4V class II, outer sphere 11.9 m, base 22.4 m,
    # height 7.8 m; Almegaard, IASS 2013): framed hexagon panels here, where
    # Roskilde used plywood box girders along the edges.
    "Hexagon dome 4V, 22 m: framed panels on hub plates": dict(
        System="panels", Connector="hub plates", Diameter=23200, Frequency=4, Subdivision="II",
        Pattern="hexagons", BaseRing=4, MemberWidth=45, MemberDepth=220),
    "Hexagon dome 4V, 8 m: framed panels on hub plates": dict(
        System="panels", Connector="hub plates", Diameter=8000, Frequency=4, Subdivision="II",
        Pattern="hexagons", BaseRing=4, Lumber="2x6 (38 x 140)"),
    # Rounder: the same pattern cut lower (2/3 of the sphere's height, the
    # lowest panels leaning in), and a finer 6V hemisphere.
    "Hexagon dome 4V, 8 m, 2/3 sphere: framed panels on hub plates": dict(
        System="panels", Connector="hub plates", Diameter=8000, Frequency=4, Subdivision="II",
        Pattern="hexagons", BaseRing=6, Lumber="2x6 (38 x 140)"),
    "Hexagon dome 6V, 10 m, hemisphere: framed panels on hub plates": dict(
        System="panels", Connector="hub plates", Diameter=10000, Frequency=6, Subdivision="I",
        Pattern="hexagons", BaseRing=9, Lumber="2x6 (38 x 140)"),
    "3V 5/8, 8 m, 2x6 panels on tube hubs": dict(System="panels", Connector="tube hubs",
                                                 Diameter=8000, Frequency=3, BaseRing=5,
                                                 Lumber="2x6 (38 x 140)"),
    # An extended dome: the lowest row extended down to stand on a cylinder
    # as the ground floor wall (the dome house's frame, see features.py),
    # 8.2 m across the plan.
    "Extended dome, 8.2 m plan: 2x6 panels on tube hubs": dict(
        System="panels", Connector="tube hubs", Diameter=_sphere_for_plan(8200), Frequency=3,
        BaseRing=5, BaseRow="cylinder", WallHeight=2650, Lumber="2x6 (38 x 140)"),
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
        enum("Pattern", "Geometry", "triangles: the geodesic dome; hexagons: its Goldberg dual, flat "
             "hexagon and pentagon panels, three struts at every node (as the Roskilde Dome)",
             ("triangles", "hexagons"), "triangles")
        add("App::PropertyInteger", "BaseRing", "Geometry",
            "Cut below this ring of hubs (0 = apex; the last ring = a whole sphere). "
            "The base hubs are levelled onto one plane", 5)
        add("App::PropertyAngle", "Twist", "Geometry", "Turn about the vertical axis", 0)
        enum("BaseRow", "Geometry", "none: the base hubs levelled onto one plane; tangent or cylinder: "
             "the lowest row extended down by WallHeight as a wall (down the sphere's tangent, or "
             "standing on a vertical cylinder)", ("none", "tangent", "cylinder"), "none")
        add("App::PropertyLength", "WallHeight", "Geometry",
            "BaseRow tangent or cylinder: base plane this far below the ring above the base", 2650)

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

        add("App::PropertyLength", "StarThickness", "Star plates", "Steel star thickness", 3)
        add("App::PropertyLength", "StarArm", "Star plates", "Arm length past the strut end", 200)
        add("App::PropertyLength", "StarGap", "Star plates", "Least gap between strut ends at a node", 10)
        enum("StarLayers", "Star plates", "A star on the outer face, the inner face, or both",
             ("outer", "inner", "both"), "both")
        enum("StarProduct", "Star plates",
             "Our own star plate, or a VikingDome STAR strength: its published screw pattern, screws "
             "(Classic) and limits; plate sizes the maker does not publish stay ours",
             ["own"] + list(F.STAR_PRODUCTS), "own")
        add("App::PropertyLength", "StarScrew", "Star plates", "Screw diameter", 6)
        add("App::PropertyLength", "StarScrewLength", "Star plates", "", 60)
        add("App::PropertyLength", "SocketDepth", "Printed", "Member length inside each socket", 50)
        add("App::PropertyLength", "PrintWall", "Printed", "Wall round each socket", 4)
        add("App::PropertyLength", "PrintClearance", "Printed", "Socket larger than the member, all round", 0.4)
        add("App::PropertyLength", "ScrewHole", "Printed",
            "Hole through each sleeve for one wood screw into the stick (0 = none)", 4.5)

        enum("Rip", "Panels", "auto, bevel or square (see the dome house)", RIPS, "auto")

        add("App::PropertyFloat", "GroundSnow", "Structure",
            "S0, kN/m2: Boverket's snow map (BFS 2024:6, 1.0 to 5.5)", 2.0)
        add("App::PropertyFloat", "Covering", "Structure",
            "Permanent load on the shell surface, kN/m2 (sheathing, roofing)", 0.5)
        enum("SafetyClass", "Structure", "SK1 to SK3 (gamma_d 0.83, 0.91, 1.00)", ("SK1", "SK2", "SK3"), "SK2")
        enum("ServiceClass", "Structure", "EN 1995-1-1 service class", ("1", "2", "3"), "2")
        from .structure import GRADES
        enum("Grade", "Structure", "Timber: EN 338 solid or EN 14080 glulam class", GRADES, "C24")
        add("App::PropertyPercent", "Utilisation", "Report",
            "Worst member, from the last Check structure (axial only: see its notes)")
        add("App::PropertyBool", "BoltHoles", "Framework", "Drill the bolt holes", True)

        for name, doc in (("Struts", "Dome edges"), ("Hubs", "Dome vertices"), ("Triangles", ""),
                          ("StrutTypes", "Distinct cut members"), ("HubTypes", "Distinct hubs")):
            add("App::PropertyInteger", name, "Report", doc)
        add("App::PropertyLength", "Height", "Report", "Base plane to the apex hub point")
        add("App::PropertyLength", "BaseWidth", "Report", "Widest base dimension, hub points")
        add("App::PropertyStringList", "Warnings", "Report", "")
        for name in ("Struts", "Hubs", "Triangles", "StrutTypes", "HubTypes", "Height", "BaseWidth",
                     "Warnings", "Utilisation"):
            obj.setEditorMode(name, 1)

    def onDocumentRestored(self, obj):
        self.setup(obj)
        # Documents saved before newer choices existed: widen their lists.
        for name, want in (("StarLayers", ("outer", "inner", "both")),
                           ("Connector", F.STRUT_CONNECTORS if str(obj.System) == "struts" else F.PANEL_CONNECTORS)):
            have = list(obj.getEnumerationsOfProperty(name))
            if have != list(want):
                cur = str(getattr(obj, name))
                setattr(obj, name, list(want))
                setattr(obj, name, cur if cur in want else want[0])

    def onChanged(self, obj, prop):
        if _restoring(obj) or "Warnings" not in obj.PropertiesList:
            return
        if prop == "Preset" and obj.Preset in PRESETS:
            vals = PRESETS[obj.Preset]
            if "System" in vals:
                obj.System = vals["System"]
            if "BaseRow" not in vals:
                obj.BaseRow = "none"
            if "Pattern" not in vals:
                obj.Pattern = "triangles"
            if "Subdivision" not in vals:
                obj.Subdivision = "I"
            if "StarProduct" not in vals:
                obj.StarProduct = "own"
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
                        polyhedron=str(obj.Polyhedron), subdivision=str(obj.Subdivision),
                        pattern=str(getattr(obj, "Pattern", "triangles")),
                        wall_mode="tangent" if str(obj.BaseRow) == "none" else str(obj.BaseRow),
                        wall_height=0.0 if str(obj.BaseRow) == "none" else v(obj.WallHeight)),
        system=system, connector=conn, section=str(obj.Section),
        width=v(obj.MemberWidth), depth=v(obj.MemberDepth),
        strap=F.StrapTubeParams(tube_diameter=v(obj.TubeDiameter), tube_length=v(obj.TubeLength),
                                strap_thickness=v(obj.StrapThickness), strap_width=v(obj.StrapWidth),
                                strap_reach=v(obj.StrapReach), gap=v(obj.EndGap),
                                bolt_diameter=v(obj.BoltDiameter), bolt_first=v(obj.BoltFirst),
                                bolt_spacing=v(obj.BoltSpacing)),
        star=F.StarParams(thickness=v(obj.StarThickness), arm=v(obj.StarArm), gap=v(obj.StarGap),
                          layers=str(obj.StarLayers), screw=v(obj.StarScrew),
                          product=str(getattr(obj, "StarProduct", "own")),
                          screw_length=v(obj.StarScrewLength)),
        printed=F.PrintedParams(socket=v(obj.SocketDepth), wall=v(obj.PrintWall),
                                clearance=v(obj.PrintClearance), screw=v(obj.ScrewHole)),
        frame=FrameParams(rip=str(obj.Rip)),
    ), bool(obj.BoltHoles)


def load_spec(obj):
    from . import structure as S
    return S.LoadSpec(s0=float(obj.GroundSnow), covering=float(obj.Covering),
                      safety_class=int(str(obj.SafetyClass)[2]), service_class=int(str(obj.ServiceClass)),
                      grade=str(obj.Grade))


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
    if fw.sockets or fw.spec.connector in ("strap tube", "star plates", "tube hubs"):
        # One piece per hub: a printed hub's core and sleeves, socketed; a
        # moulded ball hub with its sockets; or a tube and its straps or arms,
        # welded, then drilled for the bolts. A ball connector is a piece of
        # its own (ball, neck and flange).
        pieces = {}
        for q in fw.parts["Connectors"]:
            if q.tag[0] == "ball":
                key = ("ball", q.tag[1], q.tag[2])
            elif q.tag[0] in ("channel", "tongue"):
                key = ("channel", q.tag[1], q.tag[2])     # a sleeve hub's bent channel with its tongues
            else:
                key = q.tag[1]
            pieces.setdefault(key, []).append(q)
        out = []
        fw.hub_solids = {}
        for v, qs in sorted(pieces.items(), key=lambda t: str(t[0])):
            ss = [poly_solid(q) for q in qs]
            s = ss[0].fuse(ss[1:]) if len(ss) > 1 else ss[0]
            s = s.removeSplitter()
            cav = [] if isinstance(v, tuple) else [poly_solid(c) for c in fw.sockets.get(v, [])]
            shanks = {id(h): h for q in qs for h in drills.get(q.tag, [])}
            cav += [poly_solid(h) for h in shanks.values()]
            if cav:
                s = s.cut(Part.makeCompound(cav))
            if not isinstance(v, tuple):
                fw.hub_solids[v] = s
            out.extend(s.Solids)
        shapes["Connectors"] = out
    return shapes


def export_hubs(fw, folder):
    """Printed hubs: one STL per hub type, standing on its axis (z up), its
    first socket along x, named with how many to print. Returns the paths."""
    import os

    import MeshPart
    from .struts import hub_frame
    paths = []
    for r in F.hub_rows(fw):
        v = r["first"]
        o, x, y, z = hub_frame(fw.dome, v)
        m = App.Matrix(x[0], x[1], x[2], 0, y[0], y[1], y[2], 0, z[0], z[1], z[2], 0, 0, 0, 0, 1)
        s = fw.hub_solids[v].translated(App.Vector(*o).negative()).transformGeometry(m)
        s.translate(App.Vector(0, 0, -s.BoundBox.ZMin))
        mesh = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2)
        path = os.path.join(folder, r["print"])
        mesh.write(path)
        paths.append(path)
    return paths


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
