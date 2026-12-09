"""Pictures under xvfb: the rounder hexagon domes and a cluster of three
dome houses joined by passages. Run like fc_frame_gui.py.
Log: tests/out/fc_cluster_gui.txt (success marker DOME_CLUSTER_GUI_OK).
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_cluster_gui")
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


def shoot():
    try:
        from pivy import coin
        from freecad.dome import features, frame_features as FF
        mw = Gui.getMainWindow()
        mw.resize(1600, 1000)
        mw.showMaximized()

        def look(view, name, target, eye):
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(0, 0, 1))
            for _ in range(3):
                Gui.updateGui()
            view.saveImage(os.path.join(OUT, name), 1600, 1000, "White")
            log("saved", name)

        doc = App.newDocument("HexGui")
        fr = FF.make_frame(doc=doc)
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        fr.Preset = "Hexagon dome 4V, 8 m, 2/3 sphere: framed panels on hub plates"
        doc.recompute()
        view.fitAll()
        look(view, "frame_hexagon_2_3.png", (0, 0, 2400), (10500, -8500, 4500))
        fr.Preset = "Hexagon dome 6V, 10 m, hemisphere: framed panels on hub plates"
        doc.recompute()
        view.fitAll()
        look(view, "frame_hexagon_6v.png", (0, 0, 2000), (12500, -10000, 6000))

        doc = App.newDocument("ClusterGui")
        a = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Big")
        b = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Small")
        c = features.make_dome(doc=doc, preset="Dome house, 9.5 m", name="Middle")
        a.ExtensionWidth = 2400       # a corridor, narrower than a wing room
    a.ExtensionAzimuth = 210
        b.WallHeight = 2300
        b.PlanDiameter = 6500
        b.Extensions = []
        c.Extensions = []
        b.Placement = App.Placement(App.Vector(11500, 0, 0), App.Rotation(App.Vector(0, 0, 1), 20))
        c.Placement = App.Placement(App.Vector(5200, 11800, 0), App.Rotation(App.Vector(0, 0, 1), -10))
        doc.recompute()
        for x, y in ((a, b), (a, c), (b, c)):
            features.link_domes(x, y)
        doc.recompute()
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        view.fitAll()
        look(view, "cluster.png", (5500, 4500, 2500), (-9000, -14000, 11000))
        look(view, "cluster_other_side.png", (5500, 4500, 2500), (23000, 20000, 9000))
        look(view, "cluster_passage.png", (6000, -200, 1500), (5500, -7500, 3200))
        # Inside: the roof layers and cladding hidden, the frame round the opening.
        for o in doc.Objects:
            if getattr(o, "Kind", None) in ("Sheathing", "Roof boards", "Roofing", "Battens", "Insulation",
                                            "Glazing", "Extensions", "RoofBoards", "Vents"):
                o.ViewObject.Visibility = False
        log("kinds", sorted({getattr(o, "Kind", "") for o in doc.Objects}))
        look(view, "cluster_passage_frame.png", (4500, 0, 1500), (4000, -6000, 3600))
        log("DOME_CLUSTER_GUI_OK")
    except Exception:
        log(traceback.format_exc())
    finally:
        Gui.getMainWindow().close()
        App.closeDocument(App.ActiveDocument.Name) if App.ActiveDocument else None
        os._exit(0)


from PySide import QtCore  # noqa: E402
QtCore.QTimer.singleShot(1500, shoot)
