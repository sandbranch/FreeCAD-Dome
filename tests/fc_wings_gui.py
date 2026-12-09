"""Pictures under xvfb: the wing styles read off photos of built dome houses
(walls leaning in, the leaning wing with a porch, the alpine A-frame).
Run like fc_frame_gui.py. Log: tests/out/fc_wings_gui.txt (DOME_WINGS_GUI_OK).
"""
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_wings_gui")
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


STYLES = [("wing_leaning.png", "leaning", 0), ("wing_porch.png", "leaning", 1200),
          ("wing_aframe.png", "A-frame", 900)]


def shoot():
    try:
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

        doc = App.newDocument("WingsGui")
        houses = []
        for i, (name, style, inset) in enumerate(STYLES):
            o = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name=f"House{i}")
            o.ExtensionStyle = style
            o.ExtensionInset = inset
            o.ExtensionAzimuth = 270             # the wing faces the camera (-y)
            o.Placement = App.Placement(App.Vector(14000 * i, 0, 0), App.Rotation())
            houses.append(o)
        doc.recompute()
        for o in doc.Objects:
            if o.State and "Invalid" in o.State:
                log("FAIL", o.Label, o.State)
        for o in houses:
            log(o.Label, o.ExtensionStyle, "inset", o.ExtensionInset.Value, "warnings", list(o.Warnings))
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        view.fitAll()
        for i, (name, _, _) in enumerate(STYLES):
            x = 14000 * i
            look(view, name, (x + 600, -1500, 2400), (x + 6500, -13500, 5000))
        look(view, "wing_all.png", (14000, -2000, 2500), (14000, -38000, 13000))
        log("DOME_WINGS_GUI_OK")
    except Exception:
        log(traceback.format_exc())
    finally:
        Gui.getMainWindow().close()
        os._exit(0)


from PySide import QtCore  # noqa: E402
QtCore.QTimer.singleShot(1500, shoot)
