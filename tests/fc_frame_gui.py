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
        def hub_view(name, v, dist=700, side=1):
            _, fw = FF.build_cached(FF.spec_of(fr))
            d = fw.dome
            p = d.verts[v]
            r = (p[0] ** 2 + p[1] ** 2 + p[2] ** 2) ** 0.5
            n = (p[0] / r, p[1] / r, p[2] / r)
            hx, hy, hz = p[0], p[1], p[2] - d.z_floor
            look(name, (hx, hy, hz), (hx + side * n[0] * dist + 300, hy + side * n[1] * dist - 300,
                                      hz + side * n[2] * dist + 200))

        rebuild(Preset="2V hemisphere, 5 m, 2x4 on strap tubes")
        look("frame_2v.png", (0, 0, 1200), (6200, -5000, 3800))
        rebuild(Preset="4V hemisphere, 10 m, 2x6 on strap tubes")
        look("frame_4v.png", (0, 0, 2500), (12500, -10000, 7500))
        rebuild(Preset="3V 5/8, 6 m, 2x6 on strap tubes")
        fr.Subdivision, fr.Frequency, fr.BaseRing, fr.Diameter = "II", 4, 5, 8000
        doc.recompute()
        view.fitAll()
        look("frame_class2.png", (0, 0, 2000), (10000, -8000, 6000))
        _, fw = FF.build_cached(FF.spec_of(fr))
        hub = F.StrapTube(fw.dome, fw.spec)
        big = max(range(len(fw.dome.verts)), key=hub.tube_radius)
        hub_view("frame_class2_big_tube.png", big, 900)
        fr.Subdivision, fr.Frequency = "I", 3
        fr.Polyhedron, fr.Frequency, fr.BaseRing, fr.Diameter = "octahedron", 4, 4, 6000
        doc.recompute()
        view.fitAll()
        look("frame_octa.png", (0, 0, 1500), (7500, -6000, 4500))
        fr.Polyhedron = "icosahedron"
        rebuild(Preset="2V greenhouse, 4 m, printed hubs")
        look("frame_printed.png", (0, 0, 1200), (5000, -4000, 3000))
        hub_view("frame_printed_hub.png", 0, 350)
        rebuild(Preset="3V 5/8, 4 m, 25 mm dowels on printed hubs")
        look("frame_sticks.png", (0, 0, 1100), (4700, -3800, 2500))
        hub_view("frame_sticks_hub.png", 7, 260)
        rebuild(Preset="3V 5/8, 8 m, 2x6 panels on tube hubs")
        look("frame_panels.png", (0, 0, 2000), (10000, -8000, 6000))
        hub_view("frame_panel_hub.png", 1, 800, -1)
        rebuild(Preset="3V 5/8, 5 m, 70 x 70 on star plates")
        look("frame_star.png", (0, 0, 1500), (6500, -5300, 3800))
        hub_view("frame_star_hub.png", 7, 450)
        hub_view("frame_star_hub_in.png", 7, 450, -1)
        rebuild(Preset="Hexagon dome 4V, 22 m: framed panels on hub plates")
        look("frame_hexagon_22m.png", (0, 0, 3000), (26000, -21000, 13000))
        rebuild(Preset="Hexagon dome 4V, 8 m: framed panels on hub plates")
        look("frame_hexagon_8m.png", (0, 0, 1200), (9500, -7700, 4800))
        hub_view("frame_hexagon_hub.png", 3, 900, -1)
        rebuild(Preset="Extended dome, 8.2 m plan: 2x6 panels on tube hubs")
        look("frame_extended.png", (0, 0, 2600), (10500, -8500, 5200))
        _, fw = FF.build_cached(FF.spec_of(fr))
        d = fw.dome
        b = d.base[3]
        q = d.verts[b]
        look("frame_extended_wall.png", (q[0] * 0.92, q[1] * 0.92, 1500),
             (q[0] * 0.25 - 900, q[1] * 0.25 + 700, 1500))
        log("DOME_FRAME_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
