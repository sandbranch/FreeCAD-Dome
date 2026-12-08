"""Document objects: one Dome holding every parameter, one DomePart per kind.

The Dome's own Shape is the strut line diagram (hidden by default). Each
DomePart (Frame, Sheathing, Glazing, Connectors, Cupola, Loft, Foundation,
Extensions) is a compound of solids, so kinds can be hidden, coloured and
exported separately. Parts rebuild from the Dome's values through one cache,
so a recompute builds the model once however many parts there are.
"""

import FreeCAD as App
import Part

from . import geometry, model as M
from .framing import FrameParams, LUMBER
from .geodesic import DomeParams, summary
from .interior import CupolaParams, FoundationParams, LoftParams, WingParams

PRESETS = {
    # The 3V 5/8 dome house on a 15-sided plan. Sizes and boards follow a modern
    # example of the type, the BESS DOME (bess-dome.com/product.html): diameters
    # 8.2, 9.5 and 11 m, frames in 2x6 or 2x10. Whether that diameter is the
    # sphere or the plan is not stated; here it is the sphere. 2x10 on the 11 m
    # size is this workbench's choice (the example offers 2x10 for larger plans
    # and snow regions).
    "Dome house, 8.2 m": dict(Diameter=8200, Frequency=3, BaseRing=5, WallExtension=900,
                              Lumber="2x6 (38 x 140)"),
    "Dome house, 9.5 m": dict(Diameter=9500, Frequency=3, BaseRing=5, WallExtension=900,
                              Lumber="2x6 (38 x 140)"),
    "Dome house, 11 m": dict(Diameter=11000, Frequency=3, BaseRing=5, WallExtension=900,
                             Lumber="2x10 (38 x 235)"),
    "3V 3/8 dome, 6 m": dict(Diameter=6000, Frequency=3, BaseRing=4, WallExtension=0,
                             Lumber="2x4 (38 x 89)"),
    "2V hemisphere, 5 m": dict(Diameter=5000, Frequency=2, BaseRing=3, WallExtension=0,
                               Lumber="2x4 (38 x 89)"),
    "4V hemisphere, 10 m": dict(Diameter=10000, Frequency=4, BaseRing=6, WallExtension=0,
                                Lumber="2x6 (38 x 140)"),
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

        add("App::PropertyEnumeration", "Preset", "Dome", "Set every main value at once")
        if not obj.getEnumerationsOfProperty("Preset"):
            obj.Preset = PRESET_NAMES
        add("App::PropertyLength", "Diameter", "Dome", "Sphere diameter", 8200)
        add("App::PropertyInteger", "Frequency", "Dome", "Geodesic frequency (1 to 8)", 3)
        add("App::PropertyInteger", "BaseRing", "Dome",
            "Cut below this ring of hubs, counted from the apex (3V: 4 = 3/8, 5 = 5/8 sphere)", 5)
        add("App::PropertyLength", "WallExtension", "Dome",
            "Floor this far below the lowest base hub; the lowest row of triangles is "
            "extended down to it", 900)
        add("App::PropertyAngle", "Twist", "Dome", "Rotation about the vertical axis", 0)

        add("App::PropertyEnumeration", "Lumber", "Frame", "Frame board size")
        if not obj.getEnumerationsOfProperty("Lumber"):
            obj.Lumber = list(LUMBER) + ["Custom"]
        add("App::PropertyLength", "BoardThickness", "Frame", "In the panel plane", 38)
        add("App::PropertyLength", "BoardDepth", "Frame", "Square to the panel", 140)
        add("App::PropertyLength", "Sheathing", "Frame", "Exterior panel thickness", 12)
        add("App::PropertyBool", "Connectors", "Frame", "Connector plates at the hubs", True)
        add("App::PropertyLength", "ConnectorRadius", "Frame", "Connector plate, centre to corner", 110)

        add("App::PropertyIntegerList", "GlazedPanels", "Openings",
            "Triangles glazed instead of sheathed (panel numbers); empty with "
            "DefaultGlazing = ten windows")
        add("App::PropertyBool", "DefaultGlazing", "Openings",
            "Use the default ten windows when GlazedPanels is empty", True)
        add("App::PropertyIntegerList", "Extensions", "Openings",
            "Extension wings, positions 0 to 4 around the plan", [0])
        add("App::PropertyAngle", "ExtensionAzimuth", "Openings", "Direction of position 0", 0)
        add("App::PropertyLength", "ExtensionWidth", "Openings", "", 2700)
        add("App::PropertyLength", "ExtensionProjection", "Openings", "Beyond the dome floor outline", 1800)
        add("App::PropertyLength", "ExtensionWallHeight", "Openings", "", 2400)
        add("App::PropertyAngle", "ExtensionPitch", "Openings", "Gable roof pitch", 30)
        add("App::PropertyBool", "ExtensionDoor", "Openings", "A door in the end of each wing", True)

        add("App::PropertyBool", "Cupola", "Cupola", "A vented cupola on the apex", True)
        add("App::PropertyLength", "CupolaRadius", "Cupola", "Centre to corner", 650)
        add("App::PropertyLength", "CupolaHeight", "Cupola", "Walls above the roof at the apex", 450)

        add("App::PropertyBool", "Loft", "Loft", "Upper floor on a centre column and radial beams", True)
        add("App::PropertyLength", "LoftHeight", "Loft", "Top of the loft floor above the ground floor", 2700)
        add("App::PropertyInteger", "LoftBeams", "Loft", "Radial beams, evenly spaced", 10)
        add("App::PropertyLength", "BeamWidth", "Loft", "", 120)
        add("App::PropertyLength", "BeamDepth", "Loft", "", 240)
        add("App::PropertyLength", "ColumnDiameter", "Loft", "", 240)
        add("App::PropertyAngle", "LoftVoidAngle", "Loft", "Open to the roof over this sector", 144)
        add("App::PropertyAngle", "LoftVoidAzimuth", "Loft", "Centre of the open sector", 0)

        add("App::PropertyBool", "Foundation", "Foundation", "Concrete slab under the dome", True)
        add("App::PropertyLength", "FoundationThickness", "Foundation", "", 300)

        for name, doc in (("Triangles", "Panels"), ("Struts", "Dome edges"), ("Hubs", "Dome vertices"),
                          ("PlanSides", "Sides of the floor plan")):
            add("App::PropertyInteger", name, "Report", doc)
        for name, doc in (("Height", "Floor to the apex frame line"),
                          ("PlanWidth", "Widest floor dimension")):
            add("App::PropertyLength", name, "Report", doc)
        add("App::PropertyFloat", "SphereFraction", "Report", "Height of the cut sphere over its diameter")
        add("App::PropertyArea", "FloorArea", "Report", "Ground floor inside the frame line")
        add("App::PropertyStringList", "Classes", "Report", "Strut classes: count x length")
        add("App::PropertyStringList", "Warnings", "Report", "")
        for name in ("Triangles", "Struts", "Hubs", "PlanSides", "Height", "PlanWidth",
                     "SphereFraction", "FloorArea", "Classes", "Warnings"):
            obj.setEditorMode(name, 1)

    def onDocumentRestored(self, obj):
        self.setup(obj)

    def onChanged(self, obj, prop):
        if _restoring(obj) or "FoundationThickness" not in obj.PropertiesList:
            return
        if prop == "Preset" and obj.Preset in PRESETS:
            for k, v in PRESETS[obj.Preset].items():
                setattr(obj, k, v)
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
        off = App.Vector(0, 0, -d.z_floor)
        lines = [Part.makeLine(App.Vector(*d.verts[a]) + off, App.Vector(*d.verts[b]) + off)
                 for a, b in d.edges]
        shape = Part.makeCompound(lines)
        shape.Placement = obj.Placement
        obj.Shape = shape


def spec_of(obj):
    v = lambda q: float(q.Value) if hasattr(q, "Value") else float(q)  # noqa: E731
    glazed = list(obj.GlazedPanels)
    if not glazed:
        glazed = None if obj.DefaultGlazing else []
    return M.Spec(
        dome=DomeParams(radius=v(obj.Diameter) / 2, frequency=int(obj.Frequency),
                        base_ring=int(obj.BaseRing), wall_extension=v(obj.WallExtension),
                        twist=v(obj.Twist)),
        frame=FrameParams(thickness=v(obj.BoardThickness), depth=v(obj.BoardDepth),
                          sheathing=v(obj.Sheathing), hub_radius=v(obj.ConnectorRadius)),
        loft=LoftParams(enabled=bool(obj.Loft), height=v(obj.LoftHeight), beams=int(obj.LoftBeams),
                        beam_width=v(obj.BeamWidth), beam_depth=v(obj.BeamDepth),
                        column=v(obj.ColumnDiameter), void_angle=v(obj.LoftVoidAngle),
                        void_azimuth=v(obj.LoftVoidAzimuth)),
        cupola=CupolaParams(enabled=bool(obj.Cupola), radius=v(obj.CupolaRadius),
                            height=v(obj.CupolaHeight)),
        wings=WingParams(positions=list(obj.Extensions), azimuth=v(obj.ExtensionAzimuth),
                         width=v(obj.ExtensionWidth), projection=v(obj.ExtensionProjection),
                         wall_height=v(obj.ExtensionWallHeight), pitch=v(obj.ExtensionPitch),
                         door=bool(obj.ExtensionDoor)),
        foundation=FoundationParams(enabled=bool(obj.Foundation), thickness=v(obj.FoundationThickness)),
        glazed=glazed, connectors=bool(obj.Connectors))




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
