"""Pictures of the catalogue hubs under xvfb.

Run like fc_gui_screenshot.py (see run_freecad_tests.sh), never on the desktop.
Log: tests/out/fc_frame_gui.txt (success marker DOME_HUBS_GUI_OK).
Images: tests/out/frame_*.png
"""
import faulthandler
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_hubs_gui")
OUT = U.OUT
_HANG = open(os.path.join(OUT, "fc_hubs_gui_hang.txt"), "w")


def arm(what):
    log("step", what)
    faulthandler.dump_traceback_later(180, repeat=True, file=_HANG)


try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.dome.init_gui  # noqa: F401
    Gui.activateWorkbench("DomeWorkbench")
    # Pictures without the navigation cube (this is the throwaway test home).
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("ShowNaviCube", False)
    doc = App.newDocument("FrameGui")
    from freecad.dome import frame_features as FF, framework as F
    fr = FF.make_frame(doc=doc)
    parts = {p.Kind: p for p in FF.parts_of(fr)}
    log("parts", {k: p.Count for k, p in parts.items()})
    log("tree children", [o.Name for o in fr.ViewObject.claimChildren()])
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

        def look(name, target, eye):
            arm("look " + name)
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(0, 0, 1))
            for _ in range(3):
                Gui.updateGui()
            view.saveImage(os.path.join(OUT, name), 1600, 1000, "White")
            log("saved", name)

        def rebuild(**values):
            arm("rebuild " + repr(values))
            for k, v in values.items():
                setattr(fr, k, v)
            doc.recompute()
            view.fitAll()
            Gui.updateGui()

        def hub_view(name, v, dist=700, side=1, sx=300, sy=-300, sz=200):
            _, fw = FF.build_cached(FF.spec_of(fr))
            d = fw.dome
            p = d.verts[v]
            r = (p[0] ** 2 + p[1] ** 2 + p[2] ** 2) ** 0.5
            n = (p[0] / r, p[1] / r, p[2] / r)
            hx, hy, hz = p[0], p[1], p[2] - d.z_floor
            look(name, (hx, hy, hz), (hx + side * n[0] * dist + sx, hy + side * n[1] * dist + sy,
                                      hz + side * n[2] * dist + sz))

        rebuild(Preset="2V hemisphere, 4 m, 32 x 32 sticks on ball hubs (Hubs, UK)")
        look("frame_ballhub.png", (0, 0, 1000), (5000, -4000, 2800))
        hub_view("frame_ballhub_hub.png", 7, 120, 1, 60, -60, 40)
        hub_view("frame_ballhub_in.png", 7, 120, -1, 60, -60, 0)
        rebuild(Preset="3V 5/8, 8 m, 2x8 on sleeve hubs (US4262461)")
        look("frame_sleeve.png", (0, 0, 2000), (10000, -8000, 6000))
        hub_view("frame_sleeve_hub.png", 7, 500, 1, 250, -250, 150)
        hub_view("frame_sleeve_hub_in.png", 7, 500, -1, 250, -250, 0)
        rebuild(Preset="3V 5/8, 6 m, 45 x 95 on VikingDome STAR Classic")
        hub_view("frame_star_classic_in.png", 7, 450, -1, 250, -250, 0)
        rebuild(Preset="3V 5/8, 8 m, 2x6 panels on tube hubs")
        hub_view("frame_panel_hub.png", 1, 800, -1)
        rebuild(Preset="Hexagon dome 4V, 8 m, 2/3 sphere: framed panels on hub plates")
        look("frame_hexagon_2_3.png", (0, 0, 2000), (9500, -7700, 5200))
        rebuild(Preset="Hexagon dome 6V, 10 m, hemisphere: framed panels on hub plates")
        look("frame_hexagon_6v.png", (0, 0, 2000), (12000, -9700, 6500))
        log("DOME_HUBS_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
