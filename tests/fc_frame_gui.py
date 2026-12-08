"""GUI check of the framework under xvfb: run Dome_Frame's object, save views.

Run like fc_gui_screenshot.py (see run_freecad_tests.sh), never on the desktop.
Log: tests/out/fc_frame_gui.txt (success marker DOME_FRAME_GUI_OK).
Images: tests/out/frame_*.png
"""
import faulthandler
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_frame_gui")
OUT = U.OUT
_HANG = open(os.path.join(OUT, "fc_frame_gui_hang.txt"), "w")


def arm(what):
    log("step", what)
    faulthandler.dump_traceback_later(180, repeat=True, file=_HANG)


try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.dome.init_gui  # noqa: F401
    Gui.activateWorkbench("DomeWorkbench")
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

        view.fitAll()
        look("frame_overview.png", (0, 0, 1500), (7500, -6000, 5000))
        # A five-way hub in the upper dome, from outside and from inside.
        _, fw = FF.build_cached(FF.spec_of(fr))
        d = fw.dome
        v = [i for i in range(len(d.verts)) if d.ring[i] == 1][0]
        p = d.verts[v]
        hx, hy, hz = p[0], p[1], p[2] - d.z_floor
        n = (p[0] / 3000, p[1] / 3000, p[2] / 3000)
        look("frame_hub_out.png", (hx, hy, hz), (hx + n[0] * 700 + 300, hy + n[1] * 700 - 300, hz + n[2] * 700 + 200))
        look("frame_hub_in.png", (hx, hy, hz), (hx - n[0] * 700 + 250, hy - n[1] * 700 - 250, hz - n[2] * 700))
        # A base hub.
        b = d.base[0]
        q = d.verts[b]
        look("frame_base_hub.png", (q[0], q[1], 0), (q[0] * 1.25 + 300, q[1] * 1.25 - 400, 450))
        rebuild(Preset="2V greenhouse, 4 m, printed hubs")
        look("frame_printed.png", (0, 0, 1200), (5000, -4000, 3000))
        rebuild(Preset="3V 5/8, 8 m, 2x6 panels on tube hubs")
        look("frame_panels.png", (0, 0, 2000), (10000, -8000, 6000))
        log("DOME_FRAME_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
