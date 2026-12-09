"""An illustration under xvfb: a carport in the dome-house style, a small
open dome with a leaning wing open at its end, and a car-sized block in it
for scale (a plain stand-in, not a model of any car).
Log: tests/out/fc_carport_gui.txt (DOME_CARPORT_GUI_OK).
"""
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_carport_gui")
OUT = U.OUT

try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.dome.init_gui  # noqa: F401
    Gui.activateWorkbench("DomeWorkbench")
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("ShowNaviCube", False)
except Exception:
    log(traceback.format_exc())

SKIN = ("Sheathing", "RoofBoards", "Roofing", "Battens", "Insulation", "Glazing", "Extensions", "Doors",
        "Cupola", "Dormers")




def car(Part, App):
    """A plain car-sized stand-in, 4.5 x 1.8 m, along -y from y = -400."""
    body = Part.makeBox(1800, 4500, 750, App.Vector(-900, -4900, 300))
    cabin = Part.makeBox(1600, 2400, 650, App.Vector(-800, -4100, 1050))
    wheels = []
    for x in (-900, 760):
        for y in (-1100, -4200):
            wheels.append(Part.makeCylinder(330, 140, App.Vector(x, y, 330), App.Vector(1, 0, 0)))
    return body.fuse([cabin] + wheels).removeSplitter()


def shoot():
    try:
        import Part
        from pivy import coin
        from freecad.dome import features
        mw = Gui.getMainWindow()
        mw.resize(1600, 1000)
        mw.showMaximized()

        def look(view, name, target, eye, up=(0, 0, 1)):
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(*up))
            for _ in range(3):
                Gui.updateGui()
            view.saveImage(os.path.join(OUT, name), 1600, 1000, "White")
            log("saved", name)

        doc = App.newDocument("CarportGui")
        o = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Carport")
        o.WallHeight = 2400
        o.PlanDiameter = 6500
        o.Cupola, o.Loft, o.Stair, o.Insulation, o.DefaultGlazing = False, True, False, False, False
        # The loft (David: storage in the top): its column stands at the
        # centre, behind the car, which stops 400 mm short of it.
        o.ExtensionStyle = "leaning"
        o.ExtensionWidth = 3600
        o.ExtensionProjection = 1500
        o.ExtensionOpenEnd = True
        o.ExtensionWindows = False
        o.ExtensionAzimuth = 270
        doc.recompute()
        # Glass on the two sides of the car (David): the two lowest rows of
        # triangles facing +x and -x.
        import math
        from freecad.dome import geodesic as G
        d = G.build_dome(features.spec_of(o).dome)
        base = d.params.base_ring
        side = []
        for f, t in enumerate(d.faces):
            cx = sum(d.verts[i][0] for i in t) / 3
            cy = sum(d.verts[i][1] for i in t) / 3
            if max(d.ring[i] for i in t) >= base - 1 and abs(cx) > 0.8 * math.hypot(cx, cy):
                side.append(f)
        o.GlazedPanels = side
        doc.recompute()
        log("glazed", len(side), "triangles")
        c = doc.addObject("Part::Feature", "Car")
        c.Shape = car(Part, App)
        c.ViewObject.ShapeColor = (0.55, 0.62, 0.70)
        doc.recompute()
        log("warnings", list(o.Warnings))
        for x in doc.Objects:
            if x.State and "Invalid" in x.State:
                log("FAIL", x.Label, x.State)
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        view.fitAll()
        look(view, "carport.png", (0, -2500, 1800), (8500, -14000, 4500))
        look(view, "carport_side.png", (0, -1500, 1500), (15000, -2500, 3000))
        look(view, "carport_in.png", (0, 1500, 1900), (-1200, -9000, 1600))
        log("DOME_CARPORT_GUI_OK")
    except Exception:
        log(traceback.format_exc())
    finally:
        Gui.getMainWindow().close()
        os._exit(0)


from PySide import QtCore  # noqa: E402
QtCore.QTimer.singleShot(1500, shoot)
