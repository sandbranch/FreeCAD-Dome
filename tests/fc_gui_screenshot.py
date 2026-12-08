"""GUI check under xvfb: register the workbench, run the BESS style command,
save screenshots.

Run (never on the desktop): see run_freecad_tests.sh, which also gives
FreeCAD a throwaway home under tests/out/fchome so a version-migration
prompt (FreeCAD 26.3 asks once per new version) never blocks the run and
the user's own FreeCAD settings are never touched.
Log: tests/out/fc_gui_screenshot.txt (success marker DOME_GUI_OK).
Images: tests/out/dome_*.png
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_gui_screenshot")
OUT = U.OUT
try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.dome.init_gui  # noqa: F401  registers DomeWorkbench

    log("GuiUp", App.GuiUp)
    Gui.activateWorkbench("DomeWorkbench")
    log("workbench", Gui.activeWorkbench().name())
    doc = App.newDocument("DomeGui")
    Gui.runCommand("Dome_BessStyle")
    from freecad.dome import features

    dome = [o for o in doc.Objects if features.is_type(o, features.Dome)][0]
    parts = {p.Kind: p for p in features.parts_of(dome)}
    log("parts", {k: p.Count for k, p in parts.items()})
    log("tree children", [o.Name for o in dome.ViewObject.claimChildren()])
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())


def shoot():
    try:
        from pivy import coin
        mw = Gui.getMainWindow()
        mw.resize(1600, 1000)
        mw.showMaximized()
        for _ in range(5):
            Gui.updateGui()
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")

        def look(name, target, eye, w=1600, h=1000):
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(0, 0, 1))
            for _ in range(3):
                Gui.updateGui()
            view.saveImage(os.path.join(OUT, name), w, h, "White")
            log("saved", name)

        def show(**vis):
            for k, p in parts.items():
                p.ViewObject.Visibility = vis.get(k, True)
            Gui.updateGui()

        show()
        # Exterior, three quarters from the entrance side (wing at azimuth 0).
        look("dome_exterior.png", (900, 0, 2500), (10500, -7600, 4600))
        # Low, straight at the entrance wing.
        look("dome_entrance.png", (2000, 0, 2300), (11000, 3600, 1500))
        # The frame alone: sheathing and glass hidden.
        show(Sheathing=False, Glazing=False, Extensions=False)
        look("dome_frame.png", (0, 0, 2500), (9800, -7200, 5600))
        # Inside: column, radial beams and the loft floor, from above through the frame.
        show(Sheathing=False, Glazing=False, Extensions=False, Cupola=False, Connectors=True)
        look("dome_loft.png", (0, 0, 1800), (6200, -5600, 8800))
        # A frame corner close up: boards, mitres and a connector plate from inside.
        show(Sheathing=False, Glazing=False, Extensions=False, Cupola=False, Loft=False,
             Foundation=False)
        look("dome_hub.png", (0, 0, 5000), (1200, -900, 2600))
        log("DOME_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
