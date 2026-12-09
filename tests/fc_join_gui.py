"""Pictures under xvfb: joined domes, David's sketch (a big dome house with a
smaller one joined on each side). Run like fc_frame_gui.py.
Log: tests/out/fc_join_gui.txt (success marker DOME_JOIN_GUI_OK).
"""
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_join_gui")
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


def shoot():
    try:
        from pivy import coin
        from freecad.dome import features
        from join_layout import build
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

        doc = App.newDocument("JoinGui")
        big, left, right = build(App, features, doc)
        doc.recompute()
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        view.fitAll()
        look(view, "join.png", (-1500, -1500, 2000), (12000, -20000, 13000))
        look(view, "join_back.png", (-1500, -1500, 2000), (-20000, -15000, 9000))
        look(view, "join_above.png", (-1500, -1500, 0), (-1500, -1400, 32000), (0, 1, 0))
        # Inside the big dome, looking through the opening into the left one
        # (from beside the loft column, not behind it).
        p = left.Placement.Base
        u = (p.x / p.Length, p.y / p.Length)
        side = (-u[1], u[0])
        look(view, "join_opening.png", (p.x * 0.7, p.y * 0.7, 1500),
             (-u[0] * 1500 + side[0] * 1800, -u[1] * 1500 + side[1] * 1800, 1600))
        # The seam's frame: skins, glass, loft and stair hidden.
        for o in doc.Objects:
            if getattr(o, "Kind", None) in SKIN + ("Loft", "Stair"):
                o.ViewObject.Visibility = False
        look(view, "join_seam_frame.png", (p.x * 0.7, p.y * 0.7, 1800),
             (-u[0] * 2500 + side[0] * 2500, -u[1] * 2500 + side[1] * 2500, 2200))
        look(view, "join_seam_out.png", (p.x * 0.7, p.y * 0.7, 1800), (p.x * 1.1 + 2500, p.y * 1.0 - 6000, 4500))
        log("DOME_JOIN_GUI_OK")
    except Exception:
        log(traceback.format_exc())
    finally:
        Gui.getMainWindow().close()
        os._exit(0)


from PySide import QtCore  # noqa: E402
QtCore.QTimer.singleShot(1500, shoot)
