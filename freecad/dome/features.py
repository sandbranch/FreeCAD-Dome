"""Document objects: one Dome holding every parameter, one DomePart per kind.

The Dome's own Shape is the strut line diagram (hidden by default). Each
DomePart (Frame, Sheathing, Glazing, Insulation, Connectors, the roof layers,
Cupola, Dormers, Loft, Stair, Foundation, Extensions, Doors) is a compound of
solids, so kinds can be hidden, coloured and exported separately. Parts
rebuild from the Dome's values through one cache, so a recompute builds the
model once however many parts there are.
"""

import math

import FreeCAD as App
import Part

from . import geometry, model as M
from .framing import CONNECTIONS, LUMBER, RIPS, FrameParams
from .geodesic import CLASSES, POLYHEDRA, DomeParams, build_dome, summary
from .interior import WING_STYLES, CupolaParams, FoundationParams, LoftParams, StairParams, WingParams
from .openings import DormerParams
from .roof import RoofParams
from .struts import StrutParams


def _sphere_for_plan(plan):
    """Sphere diameter of the 3V 5/8 dome house whose cylinder wall gives a
    plan this wide across its corners."""
    d = build_dome(DomeParams(radius=1000.0, wall_mode="cylinder", wall_height=2650 / 4.1))
    w = 2 * max((x * x + y * y) ** 0.5 for x, y in d.floor_polygon)
    return round(plan * 2000.0 / w)


# Every preset sets every main value, so switching presets never leaves a
# value from the one before.
_BASE = dict(Frequency=3, BaseRing=5, WallExtension=0, WallHeight=0, WallMode="tangent",
             Polyhedron="icosahedron", Subdivision="I", Construction="panels",
             Connection="tube hubs", Rip="auto", Lumber="2x6 (38 x 140)", Extensions=[], Dormers=[],
             Cupola=False, Loft=False, Stair=False, Roof=False, Insulation=False, Foundation=True,
             DefaultGlazing=False)
_HOUSE = dict(_BASE, WallMode="cylinder", WallHeight=2650, Extensions=[0], Cupola=True, Loft=True,
              Stair=True, Roof=True, Insulation=True, DefaultGlazing=True, ExtensionStyle="leaning",
              ExtensionSnap=True)

PRESETS = {
    # The 3V 5/8 dome house on a 15-sided plan, after a modern example of the
    # type, the BESS DOME (bess-dome.com/product.html: sizes 8.2, 9.5 and
    # 11 m, frames in 2x6 or 2x10). R.C.CORE's patent JP2007291730A puts the
    # lowest row on a cylinder about 2.6 m high and gives "about 9.5 m" for a
    # plan 9.46 m across, so the sizes are read as plan widths here.
    "Dome house, 8.2 m": dict(_HOUSE, Diameter=_sphere_for_plan(8200)),
    "Dome house, 9.5 m": dict(_HOUSE, Diameter=_sphere_for_plan(9500)),
    # 2x10 is 235 deep: a rip at the steepest bevel would leave edges 7 mm
    # thin. Rip = auto (every preset) rips only the boards that keep 40 % of
    # their thickness and leaves the rest square, the V between them packed.
    "Dome house, 11 m": dict(_HOUSE, Diameter=_sphere_for_plan(11000), Lumber="2x10 (38 x 235)"),
    # The 3/8 dome's lowest panels lean in, so its sole plates bevel 17 degrees:
    # a rip would leave 2x4 10 mm thin, so those stay square under auto.
    "3V 3/8 dome, 6 m": dict(_BASE, Diameter=6000, BaseRing=4, Lumber="2x4 (38 x 89)"),
    "2V hemisphere, 5 m": dict(_BASE, Diameter=5000, Frequency=2, BaseRing=3, Lumber="2x4 (38 x 89)"),
    "4V hemisphere, 10 m": dict(_BASE, Diameter=10000, Frequency=4, BaseRing=6, Loft=True,
                                Lumber="2x6 (38 x 140)"),
    "Class II 4V dome, 8 m": dict(_BASE, Diameter=8000, Frequency=4, Subdivision="II", BaseRing=5,
                                  Lumber="2x6 (38 x 140)"),
    "Octahedral 4V hemisphere, 6 m": dict(_BASE, Diameter=6000, Frequency=4, Polyhedron="octahedron",
                                          BaseRing=4, Lumber="2x4 (38 x 89)"),
    "Whole sphere 3V, 4 m": dict(_BASE, Diameter=4000, BaseRing=9, Lumber="2x4 (38 x 89)",
                                 Foundation=False),
    "Greenhouse 2V, 4 m, printed hubs": dict(_BASE, Diameter=4000, Frequency=2, BaseRing=3,
                                             Construction="struts"),
    "Garden dome 3V 5/8, 5 m, printed hubs": dict(_BASE, Diameter=5000, BaseRing=5,
                                                  Construction="struts"),
}
PRESET_NAMES = ["Custom"] + list(PRESETS)


def is_type(obj, cls):
    return getattr(obj, "Proxy", None) is not None and type(obj.Proxy).__name__ == cls.__name__


def _restoring(obj):
    return "Restore" in getattr(obj, "State", [])


class Dome:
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

        add("App::PropertyEnumeration", "Preset", "Dome", "Set every main value at once")
        if not obj.getEnumerationsOfProperty("Preset"):
            obj.Preset = PRESET_NAMES
        add("App::PropertyLength", "Diameter", "Dome", "Sphere diameter", 8200)
        add("App::PropertyLength", "PlanDiameter", "Dome",
            "Size the dome by its floor plan, across the corners: setting it sets the sphere Diameter "
            "for the other values as they stand (0: not used)", 0)
        add("App::PropertyInteger", "Frequency", "Dome", "Geodesic frequency (1 to 8; class II: 2, 4, 6, 8)", 3)
        enum("Polyhedron", "Dome", "The solid the sphere is subdivided from", POLYHEDRA, "icosahedron")
        enum("Subdivision", "Dome", "Class I (alternate) or class II (triacon)", CLASSES, "I")
        add("App::PropertyInteger", "BaseRing", "Dome",
            "Cut below this ring of hubs, counted from the apex (3V: 4 = 3/8, 5 = 5/8 sphere; "
            "the last ring = the whole sphere)", 5)
        enum("WallMode", "Dome", "How the lowest row reaches the floor: straight on down the sphere's "
             "tangent, or on a vertical cylinder", ("tangent", "cylinder"), "tangent")
        add("App::PropertyLength", "WallExtension", "Dome",
            "Floor this far below the lowest base hub (when WallHeight is 0)", 900)
        add("App::PropertyLength", "WallHeight", "Dome",
            "Floor this far below the ring above the base (0 = use WallExtension)", 0)
        add("App::PropertyAngle", "Twist", "Dome", "Rotation about the vertical axis", 0)
        enum("Construction", "Dome", "Framed panels, or struts with printed hubs",
             M.CONSTRUCTIONS, "panels")

        add("App::PropertyEnumeration", "Lumber", "Frame", "Frame board size")
        if not obj.getEnumerationsOfProperty("Lumber"):
            obj.Lumber = list(LUMBER) + ["Custom"]
        add("App::PropertyLength", "BoardThickness", "Frame", "In the panel plane", 38)
        add("App::PropertyLength", "BoardDepth", "Frame", "Square to the panel", 140)
        add("App::PropertyLength", "Sheathing", "Frame", "Exterior panel thickness", 12)
        enum("Connection", "Frame", "How panels join: tube hubs with arms and bolts, hub plates, "
             "or panels bolted to each other", CONNECTIONS, "tube hubs")
        enum("Mating", "Frame", "Inner edges: boards meet on the plane halving the two panels "
             "(tube hubs only), or on the radial plane", ("bisector", "radial"), "bisector")
        enum("Rip", "Frame", "auto: rip each board that keeps RipMinimum of its thickness, the rest "
             "square; bevel: rip every board's mating face to meet its neighbour flat; "
             "square: no rip, a V gap stays between neighbours", RIPS, "auto")
        if list(obj.getEnumerationsOfProperty("Rip")) != list(RIPS):   # saved before auto existed
            keep = str(obj.Rip)
            obj.Rip = list(RIPS)
            obj.Rip = keep
        add("App::PropertyPercent", "RipMinimum", "Frame",
            "Rip = auto: rip a board only if its thin edge keeps this much of its thickness", 40)
        add("App::PropertyLength", "TubeDiameter", "Frame", "Hub tube", 114.3)
        add("App::PropertyLength", "ConnectorRadius", "Frame", "Hub plate, centre to corner", 110)
        add("App::PropertyBool", "BoltHoles", "Frame", "Drill the bolt holes through boards and arms", True)
        add("App::PropertyBool", "Insulation", "Frame", "Insulation between the boards of sheathed panels", True)
        add("App::PropertyLength", "HeaderThickness", "Frame",
            "Headers and trimmers round the wing openings (0 = boards just cut)", 76)

        enum("StrutSection", "Struts", "Strut section", ("square", "round"), "square")
        add("App::PropertyLength", "StrutSize", "Struts", "Side of a square strut, diameter of a round one", 45)
        add("App::PropertyLength", "SocketDepth", "Struts", "Strut length inside each printed socket", 50)
        add("App::PropertyLength", "PrintWall", "Struts", "Printed wall round each socket", 4)
        add("App::PropertyLength", "PrintClearance", "Struts", "Socket larger than the strut, all round", 0.4)

        add("App::PropertyBool", "Roof", "Roof", "Vent battens, roof boards and roofing over the sheathing", True)
        add("App::PropertyLength", "VentCavity", "Roof", "Batten thickness: the vented cavity", 24)
        add("App::PropertyLength", "RoofBoards", "Roof", "Outer skin over the battens", 12)
        add("App::PropertyLength", "Roofing", "Roof", "Shingles", 8)

        add("App::PropertyIntegerList", "GlazedPanels", "Openings",
            "Triangles glazed instead of sheathed (panel numbers); empty with "
            "DefaultGlazing = ten windows")
        add("App::PropertyBool", "DefaultGlazing", "Openings",
            "Use the default ten windows when GlazedPanels is empty", True)
        add("App::PropertyIntegerList", "Dormers", "Openings",
            "Triangles that get a dormer (each must stand on its base)")
        add("App::PropertyIntegerList", "Extensions", "Openings",
            "Extension wings, positions 0 to 4 around the plan", [0])
        add("App::PropertyAngle", "ExtensionAzimuth", "Openings", "Direction of position 0", 0)
        add("App::PropertyLength", "ExtensionWidth", "Openings", "", 2700)
        add("App::PropertyLength", "ExtensionProjection", "Openings", "Beyond the dome floor outline", 1800)
        add("App::PropertyLength", "ExtensionWallHeight", "Openings", "", 2400)
        add("App::PropertyAngle", "ExtensionPitch", "Openings", "Gable roof pitch", 30)
        add("App::PropertyAngle", "ExtensionLean", "Openings", "Side walls lean in this far from vertical", 0)
        add("App::PropertyLength", "ExtensionInset", "Openings",
            "The end wall stands this far back under the roof: a porch", 0)
        add("App::PropertyBool", "ExtensionOpenEnd", "Openings",
            "No end wall: a drive-in (carport) or a covered way", False)
        add("App::PropertyBool", "ExtensionSnap", "Openings",
            "Fit each wing to the lattice: on a floor hub, its walls along the struts to the eaves hubs, "
            "so the opening is three whole triangles (sets width, wall height and lean, or the A-frame's "
            "pitch)", False)
        enum("ExtensionStyle", "Openings", "Set the wing's shape: walls leaning in (as built on dome "
             "houses), a tall A-frame, or a plain gable", ["Custom"] + list(WING_STYLES), "Custom")
        add("App::PropertyBool", "ExtensionDoor", "Openings", "A door in the end of each wing", True)
        add("App::PropertyBool", "ExtensionWindows", "Openings", "A window in each side wall of each wing", True)
        add("App::PropertyFloatList", "PassageAzimuths", "Passages",
            "Direction of each passage to another dome, degrees in this dome's frame (Link domes)")
        add("App::PropertyFloatList", "PassageReaches", "Passages",
            "From this dome's axis to where each passage meets the other dome's half, mm")
        add("App::PropertyStringList", "PassageTo", "Passages", "The dome each passage leads to (its Name)")
        add("App::PropertyFloatList", "SeamPlanes", "Joins",
            "Per joined dome: nx, ny, d, half; this dome keeps nx x + ny y <= d - half (Join domes)")
        add("App::PropertyStringList", "SeamTo", "Joins", "The dome each seam joins (its Name)")

        add("App::PropertyBool", "Cupola", "Cupola", "Lift the apex triangles on five vented walls", True)
        add("App::PropertyLength", "CupolaHeight", "Cupola", "How far the apex triangles are lifted", 600)

        add("App::PropertyBool", "Loft", "Loft", "Upper floor on a centre column and radial beams", True)
        add("App::PropertyLength", "LoftHeight", "Loft", "Top of the loft floor above the ground floor", 2650)
        add("App::PropertyInteger", "LoftBeams", "Loft", "Radial beams (at most 360 / BeamSpacing)", 4)
        add("App::PropertyAngle", "BeamSpacing", "Loft", "Between beams", 72)
        add("App::PropertyLength", "BeamWidth", "Loft", "", 120)
        add("App::PropertyLength", "BeamDepth", "Loft", "", 300)
        add("App::PropertyLength", "ColumnSize", "Loft", "Square column, side", 180)
        add("App::PropertyAngle", "LoftVoidAzimuth", "Loft", "Centre of the open sector", 180)
        add("App::PropertyBool", "Stair", "Loft", "A spiral stair in the open sector", True)
        add("App::PropertyLength", "StairRadius", "Loft", "Pole centre to tread end", 800)

        add("App::PropertyBool", "Foundation", "Foundation", "Concrete slab under the dome", True)
        add("App::PropertyLength", "FoundationThickness", "Foundation", "", 300)

        for name, doc in (("Triangles", "Panels"), ("Struts", "Dome edges"), ("Hubs", "Dome vertices"),
                          ("PlanSides", "Sides of the floor plan"), ("BoardTypes", "Distinct frame boards")):
            add("App::PropertyInteger", name, "Report", doc)
        for name, doc in (("Height", "Floor to the apex frame line"),
                          ("PlanWidth", "Widest floor dimension"),
                          ("ThinnestEdge", "Thinnest board edge after the rip")):
            add("App::PropertyLength", name, "Report", doc)
        add("App::PropertyAngle", "LoftVoidAngle", "Report", "The sector the loft beams leave open")
        add("App::PropertyFloat", "SphereFraction", "Report", "Height of the cut sphere over its diameter")
        add("App::PropertyArea", "FloorArea", "Report", "Ground floor inside the frame line")
        add("App::PropertyStringList", "Classes", "Report", "Strut classes: count x length")
        add("App::PropertyStringList", "Warnings", "Report", "")
        for name in ("Triangles", "Struts", "Hubs", "PlanSides", "BoardTypes", "Height", "PlanWidth",
                     "ThinnestEdge", "LoftVoidAngle", "SphereFraction", "FloorArea", "Classes", "Warnings"):
            obj.setEditorMode(name, 1)

    def onDocumentRestored(self, obj):
        self.setup(obj)

    def onChanged(self, obj, prop):
        if _restoring(obj) or "PassageTo" not in obj.PropertiesList:
            return
        if prop == "Preset" and obj.Preset in PRESETS:
            for k, v in PRESETS[obj.Preset].items():
                setattr(obj, k, v)
        elif prop == "PlanDiameter" and float(obj.PlanDiameter.Value) > 0:
            obj.Diameter = sphere_for(spec_of(obj).dome, float(obj.PlanDiameter.Value))
        elif prop == "ExtensionStyle" and obj.ExtensionStyle in WING_STYLES:
            st = WING_STYLES[obj.ExtensionStyle]
            obj.ExtensionWidth, obj.ExtensionWallHeight = st["width"], st["wall_height"]
            obj.ExtensionLean, obj.ExtensionPitch = st["lean"], st["pitch"]
        elif prop == "Lumber" and obj.Lumber in LUMBER:
            t, d = LUMBER[obj.Lumber]
            obj.BoardThickness, obj.BoardDepth = t, d

    def execute(self, obj):
        shapes, model = geometry.build_shapes(spec_of(obj))
        d = model.dome
        s = summary(d)
        obj.Triangles, obj.Struts, obj.Hubs, obj.PlanSides = (
            s["triangles"], s["struts"], s["hubs"], s["plan_sides"])
        obj.Height, obj.PlanWidth = s["height"], s["plan_width"]
        obj.SphereFraction = round(s["sphere_fraction"], 4)
        obj.FloorArea = d.floor_area
        obj.Classes = [f"{k}: {n} x {L:.1f} mm" for k, (n, L) in s["edge_classes"].items()]
        obj.Warnings = model.warnings
        obj.LoftVoidAngle = model.spec.loft.void_angle
        if model.panels is not None:
            from . import cutlist
            obj.BoardTypes = len(cutlist.board_rows(model))
            p = model.panels
            obj.ThinnestEdge = max(0.0, min(p.thin_edge(f, e) for f in range(len(d.faces))
                                            for e in p.face_edges(f)))
        else:
            obj.BoardTypes, obj.ThinnestEdge = 0, 0
        off = App.Vector(0, 0, -d.z_floor)
        lines = [Part.makeLine(App.Vector(*d.verts[a]) + off, App.Vector(*d.verts[b]) + off)
                 for a, b in d.edges]
        shape = Part.makeCompound(lines)
        shape.Placement = obj.Placement
        obj.Shape = shape


def sphere_for(dp, plan):
    """Sphere diameter giving a floor plan ``plan`` wide across its corners,
    the other DomeParams as given (a few secant steps: with a cylinder wall
    the plan is proportional to the radius, with a tangent extension not
    quite)."""
    import dataclasses

    def width(r):
        d = build_dome(dataclasses.replace(dp, radius=r))
        return 2 * max((x * x + y * y) ** 0.5 for x, y in d.floor_polygon)
    r = dp.radius
    for _ in range(6):
        w = width(r)
        if abs(w - plan) < 0.01:
            break
        r *= plan / w
    return round(2 * r, 1)


def seams_of(obj):
    if "SeamPlanes" not in obj.PropertiesList:
        return ()
    v = [float(x) for x in obj.SeamPlanes]
    return tuple(tuple(v[i:i + 4]) for i in range(0, len(v) - len(v) % 4, 4))


def passages_of(obj):
    az, re = list(obj.PassageAzimuths), list(obj.PassageReaches)
    return [(float(a), float(r)) for a, r in zip(az, re)]


def spec_of(obj):
    v = lambda q: float(q.Value) if hasattr(q, "Value") else float(q)  # noqa: E731
    glazed = list(obj.GlazedPanels)
    if not glazed:
        glazed = None if obj.DefaultGlazing else []
    return M.Spec(
        dome=DomeParams(radius=v(obj.Diameter) / 2, frequency=int(obj.Frequency),
                        base_ring=int(obj.BaseRing), wall_extension=v(obj.WallExtension),
                        twist=v(obj.Twist), polyhedron=str(obj.Polyhedron),
                        subdivision=str(obj.Subdivision), wall_mode=str(obj.WallMode),
                        wall_height=v(obj.WallHeight)),
        frame=FrameParams(thickness=v(obj.BoardThickness), depth=v(obj.BoardDepth),
                          sheathing=v(obj.Sheathing), hub_radius=v(obj.ConnectorRadius),
                          connection=str(obj.Connection), mating=str(obj.Mating), rip=str(obj.Rip),
                          rip_min=int(obj.RipMinimum) / 100, tube_diameter=v(obj.TubeDiameter)),
        loft=LoftParams(enabled=bool(obj.Loft), height=v(obj.LoftHeight), beams=int(obj.LoftBeams),
                        beam_spacing=v(obj.BeamSpacing), beam_width=v(obj.BeamWidth),
                        beam_depth=v(obj.BeamDepth), column=v(obj.ColumnSize),
                        void_azimuth=v(obj.LoftVoidAzimuth)),
        cupola=CupolaParams(enabled=bool(obj.Cupola), height=v(obj.CupolaHeight)),
        wings=WingParams(positions=list(obj.Extensions), azimuth=v(obj.ExtensionAzimuth),
                         width=v(obj.ExtensionWidth), projection=v(obj.ExtensionProjection),
                         wall_height=v(obj.ExtensionWallHeight), pitch=v(obj.ExtensionPitch),
                         lean=v(obj.ExtensionLean), inset=v(obj.ExtensionInset),
                         open_end=bool(obj.ExtensionOpenEnd), snap=bool(obj.ExtensionSnap),
                         door=bool(obj.ExtensionDoor), windows=bool(obj.ExtensionWindows),
                         passages=passages_of(obj) if "PassageAzimuths" in obj.PropertiesList else []),
        foundation=FoundationParams(enabled=bool(obj.Foundation), thickness=v(obj.FoundationThickness)),
        roof=RoofParams(enabled=bool(obj.Roof), cavity=v(obj.VentCavity), boards=v(obj.RoofBoards),
                        roofing=v(obj.Roofing)),
        stair=StairParams(enabled=bool(obj.Stair), radius=v(obj.StairRadius)),
        dormers=DormerParams(faces=list(obj.Dormers)),
        struts=StrutParams(section=str(obj.StrutSection), size=v(obj.StrutSize),
                           socket=v(obj.SocketDepth), wall=v(obj.PrintWall),
                           clearance=v(obj.PrintClearance)),
        construction=str(obj.Construction),
        glazed=glazed, insulation=bool(obj.Insulation), header=v(obj.HeaderThickness),
        holes=bool(obj.BoltHoles), seams=seams_of(obj))


class DomePart:
    def __init__(self, obj, dome, kind):
        obj.Proxy = self
        obj.addProperty("App::PropertyLink", "Dome", "Dome", "The dome this part belongs to")
        obj.addProperty("App::PropertyString", "Kind", "Dome", "What this part holds")
        obj.addProperty("App::PropertyInteger", "Count", "Dome", "Solids in this part")
        obj.setEditorMode("Kind", 1)
        obj.setEditorMode("Count", 1)
        obj.Dome, obj.Kind = dome, kind

    def execute(self, obj):
        if obj.Dome is None:
            obj.Shape = Part.Shape()
            return
        shapes, model = geometry.build_shapes(spec_of(obj.Dome))
        solids = shapes.get(obj.Kind, [])
        obj.Count = len(solids)
        if not solids:
            obj.Shape = Part.Shape()
            return
        # The model has the sphere centre at the origin; put the floor there
        # instead (on each solid: a Part feature overrides the compound's own
        # placement with its Placement property), then follow the Dome.
        off = App.Vector(0, 0, -model.dome.z_floor)
        shape = Part.makeCompound([x.translated(off) for x in solids])
        if obj.Placement != obj.Dome.Placement:
            obj.Placement = obj.Dome.Placement
        shape.Placement = obj.Dome.Placement
        obj.Shape = shape


def parts_of(dome):
    return [o for o in dome.InList if is_type(o, DomePart)]


def make_dome(doc=None, preset="Dome house, 8.2 m", name="Dome"):
    doc = doc or App.ActiveDocument or App.newDocument("Dome")
    obj = doc.addObject("Part::FeaturePython", name)
    Dome(obj)
    if preset in PRESET_NAMES:
        obj.Preset = preset
    for kind in M.KINDS:
        p = doc.addObject("Part::FeaturePython", f"{name}{kind}")
        DomePart(p, obj, kind)
        p.Label = f"{obj.Label} {kind.lower()}"
    if App.GuiUp:
        from . import viewproviders
        viewproviders.attach(obj)
    doc.recompute()
    return obj


def _place(o):
    """(x, y, z, rotation about z in degrees) of a dome's floor centre."""
    pl = o.Placement
    ax, ang = pl.Rotation.Axis, math.degrees(pl.Rotation.Angle)
    if abs(ang) > 1e-6 and abs(abs(ax.z) - 1) > 1e-6:
        raise ValueError(f"{o.Label} is tilted: a passage needs both domes upright")
    return (pl.Base.x, pl.Base.y, pl.Base.z, ang * (1 if ax.z >= 0 else -1))


def link_domes(a, b):
    """Write the two halves of a passage between domes a and b into both,
    from their placements (replacing an earlier passage between them).
    Returns the warnings."""
    from . import cluster  # noqa: PLC0415
    (aa, ra), (ab, rb), gap, warnings = cluster.link(spec_of(a).dome, _place(a),
                                                     spec_of(b).dome, _place(b),
                                                     wall=140.0)
    for o, other, az, reach in ((a, b, aa, ra), (b, a, ab, rb)):
        to, azs, res = list(o.PassageTo), list(o.PassageAzimuths), list(o.PassageReaches)
        if other.Name in to:
            i = to.index(other.Name)
            azs[i], res[i] = az, reach
        else:
            to.append(other.Name)
            azs.append(az)
            res.append(reach)
        o.PassageTo, o.PassageAzimuths, o.PassageReaches = to, azs, res
    # One profile, so the halves meet flush.
    for prop in ("ExtensionWidth", "ExtensionWallHeight", "ExtensionPitch", "ExtensionLean"):
        if getattr(b, prop) != getattr(a, prop):
            setattr(b, prop, getattr(a, prop))
            warnings.append(f"{b.Label}: {prop} set to {a.Label}'s so the passage halves match")
    return warnings


# ---- joined domes (join.py)

class DomeSeam:
    """The flat wall in the seam plane between two joined domes, with a
    round-arched doorway in it framed by a casing (join.Seam)."""

    def __init__(self, obj, a, b):
        obj.Proxy = self
        self.setup(obj)
        obj.DomeA, obj.DomeB = a, b

    def setup(self, obj):
        def add(t, name, group, doc, value=None):
            if name not in obj.PropertiesList:
                obj.addProperty(t, name, group, doc)
                if value is not None:
                    setattr(obj, name, value)
        add("App::PropertyLink", "DomeA", "Seam", "One dome")
        add("App::PropertyLink", "DomeB", "Seam", "The other dome")
        add("App::PropertyLength", "DoorWidth", "Doorway", "Clear width; 0 = the widest that fits", 0)
        add("App::PropertyLength", "SpringHeight", "Doorway",
            "Where the arch springs from the posts; 0 = as high as fits", 0)
        add("App::PropertyInteger", "ArchSegments", "Doorway", "Straight segments in the round arch", 6)
        add("App::PropertyLength", "Casing", "Doorway", "Width of the casing round the doorway", 140)
        add("App::PropertyLength", "ClearWidth", "Report", "The doorway's width")
        add("App::PropertyLength", "ClearHeight", "Report", "The doorway's height at its crown")
        add("App::PropertyStringList", "Warnings", "Report", "")
        for n in ("ClearWidth", "ClearHeight", "Warnings"):
            obj.setEditorMode(n, 1)

    def onDocumentRestored(self, obj):
        self.setup(obj)

    def execute(self, obj):
        from . import join as J  # noqa: PLC0415
        a, b = obj.DomeA, obj.DomeB
        if a is None or b is None:
            obj.Shape = Part.Shape()
            return
        _, ma = geometry.build_shapes(spec_of(a))
        _, mb = geometry.build_shapes(spec_of(b))
        pa, pb = _place(a), _place(b)
        plane, crossings, warnings = J.seam_plane(ma.dome, pa, mb.dome, pb)
        t = 2 * _seam_half(a, b.Name)
        casing, wall, sm = J.seam_parts(ma, pa, mb, pb, plane, t, crossings=crossings,
                                        casing=float(obj.Casing.Value), width=float(obj.DoorWidth.Value),
                                        spring=float(obj.SpringHeight.Value), segments=int(obj.ArchSegments))
        obj.ClearWidth, obj.ClearHeight = sm.width, sm.clear_height if sm.width > 0 else 0.0
        obj.Warnings = warnings + sm.warnings
        from .geometry import poly_solid  # noqa: PLC0415
        solids = [poly_solid(q) for q in casing]
        if wall:
            ws = [poly_solid(q) for q in wall]
            fused = ws[0].fuse(ws[1:]).removeSplitter() if len(ws) > 1 else ws[0]
            solids += fused.Solids
        obj.Shape = Part.makeCompound(solids)


def _seam_half(dome, other_name):
    to = list(dome.SeamTo)
    if other_name in to:
        return seams_of(dome)[to.index(other_name)][3]
    return float(dome.BoardDepth.Value) / 2


def seams_between(a, b):
    return [o for o in a.InList if is_type(o, DomeSeam) and {o.DomeA, o.DomeB} == {a, b}]


def join_domes(a, b):
    """Join two overlapping domes: write each one's seam plane into it (its
    own frame) and make the seam object between them if there is none.
    Returns the warnings."""
    from . import join as J  # noqa: PLC0415
    pa, pb = _place(a), _place(b)
    da, db = build_dome(spec_of(a).dome), build_dome(spec_of(b).dome)
    plane, _, warnings = J.seam_plane(da, pa, db, pb)
    half = max(float(a.BoardDepth.Value), float(b.BoardDepth.Value)) / 2
    for o, other, dome, place, pl in ((a, b, da, pa, plane), (b, a, db, pb, plane.flipped())):
        m = J.plane_from_world(pl, place, dome.z_floor)
        row = [m.n[0], m.n[1], m.d, half]
        to, v = list(o.SeamTo), [float(x) for x in o.SeamPlanes]
        if other.Name in to:
            i = to.index(other.Name)
            v[4 * i:4 * i + 4] = row
        else:
            to.append(other.Name)
            v += row
        o.SeamTo, o.SeamPlanes = to, v
    if not seams_between(a, b):
        doc = a.Document
        obj = doc.addObject("Part::FeaturePython", "Seam")
        DomeSeam(obj, a, b)
        obj.Label = f"Seam {a.Label} / {b.Label}"
        if App.GuiUp:
            obj.ViewObject.Proxy = 0
            obj.ViewObject.ShapeColor = (0.62, 0.45, 0.27)
    return warnings


def unjoin_domes(a, b):
    """Take the seam out of both domes and delete the seam object."""
    for o, other in ((a, b), (b, a)):
        to, v = list(o.SeamTo), [float(x) for x in o.SeamPlanes]
        if other.Name in to:
            i = to.index(other.Name)
            del to[i]
            del v[4 * i:4 * i + 4]
            o.SeamTo, o.SeamPlanes = to, v
    for s in seams_between(a, b):
        a.Document.removeObject(s.Name)


def fit_domes(a, b):
    """Resize and move dome b (nearest to its own size and place) so the two
    floor outlines cross exactly at a floor hub of each dome, then join them.
    Returns the warnings, the first saying what changed."""
    from . import join as J  # noqa: PLC0415
    pa, pb = _place(a), _place(b)
    da, db = build_dome(spec_of(a).dome), build_dome(spec_of(b).dome)
    sc, place, info = J.fit(da, pa, db, pb)
    plan0 = 2 * max(math.hypot(x, y) for x, y in db.floor_polygon)
    d0 = float(b.Diameter.Value)
    if float(b.PlanDiameter.Value) > 0:
        b.PlanDiameter = plan0 * sc
    b.Diameter = d0 * sc                 # exact: on a cylinder wall the plan scales with the sphere
    b.Placement = App.Placement(App.Vector(place[0], place[1], place[2]),
                                App.Rotation(App.Vector(0, 0, 1), place[3]))
    note = (f"{b.Label}: plan {plan0:.0f} -> {plan0 * sc:.0f} mm, moved {info['moved']:.0f} mm, turned "
            f"{info['turn']:.0f} degrees, so the seam ends on a floor hub of each dome ({info['span_a']} "
            f"bays of {a.Label}, {info['span_b']} of {b.Label})")
    return [note] + join_domes(a, b)
