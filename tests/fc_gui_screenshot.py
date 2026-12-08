"""GUI check under xvfb: register the workbench, run the Dome house command,
save screenshots.

Run (never on the desktop): see run_freecad_tests.sh, which also gives
FreeCAD a throwaway home under tests/out/fchome so a version-migration
prompt (FreeCAD 26.3 asks once per new version) never blocks the run and
the user's own FreeCAD settings are never touched.
Log: tests/out/fc_gui_screenshot.txt (success marker DOME_GUI_OK).
Images: tests/out/dome_*.png
"""
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_gui_screenshot")
OUT = U.OUT
# Watchdog: if one step hangs, dump every thread's stack here (re-armed per step).
import faulthandler
_HANG = open(os.path.join(OUT, "fc_gui_hang.txt"), "w")


def arm(what):
    log("step", what)
    faulthandler.dump_traceback_later(180, repeat=True, file=_HANG)


try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.dome.init_gui  # noqa: F401  registers DomeWorkbench

    log("GuiUp", App.GuiUp)
    Gui.activateWorkbench("DomeWorkbench")
    # Pictures without the navigation cube (this is the throwaway test home).
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("ShowNaviCube", False)
    log("workbench", Gui.activeWorkbench().name())
    doc = App.newDocument("DomeGui")
    Gui.runCommand("Dome_House")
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
        from freecad.dome import geometry, vec as V
        mw = Gui.getMainWindow()
        mw.resize(1600, 1000)
        mw.showMaximized()
        for _ in range(5):
            Gui.updateGui()
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")

        def look(name, target, eye, w=1600, h=1000):
            arm("look " + name)
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(0, 0, 1))
            for _ in range(3):
                Gui.updateGui()
            view.saveImage(os.path.join(OUT, name), w, h, "White")
            log("saved", name)

        def show(*hide):
            for k, p in parts.items():
                p.ViewObject.Visibility = k not in hide
            Gui.updateGui()

        def rebuild(**values):
            arm("rebuild " + repr(values))
            for k, v in values.items():
                setattr(dome, k, v)
            doc.recompute()
            Gui.updateGui()
            view.fitAll()      # resets the clipping planes to the new scene
            Gui.updateGui()

        def hub_point(ring, az_deg):
            _, model = geometry.build_shapes(features.spec_of(dome))
            d = model.dome
            best = min((i for i, r in enumerate(d.ring) if r == ring),
                       key=lambda i: abs((V.azimuth(d.verts[i]) - math.radians(az_deg) + math.pi)
                                         % (2 * math.pi) - math.pi))
            x, y, z = d.verts[best]
            return (x, y, z - d.z_floor)

        OUTER = ("Sheathing", "Battens", "RoofBoards", "Roofing", "Insulation", "Glazing", "Extensions",
                 "Doors", "Dormers")
        rebuild(Dormers=[98, 63])
        show()
        # Exterior, three quarters from the entrance side (wing at azimuth 0).
        look("dome_exterior.png", (900, 0, 2700), (11500, -8200, 5200))
        # Low, straight at the entrance wing.
        look("dome_entrance.png", (2000, 0, 2300), (11500, 3800, 1500))
        # The cupola: the apex triangles lifted on five walls.
        look("dome_cupola.png", (0, 0, 6300), (3200, -2600, 7800))
        # The frame and its tube hubs: every layer outside the frame hidden.
        show(*OUTER)
        look("dome_frame.png", (0, 0, 2700), (10500, -7800, 6000))
        # A tube hub close up from inside: tube, arms, bolts, the boards' cut ends.
        hx, hy, hz = hub_point(3, -40)
        look("dome_hub.png", (hx, hy, hz), (hx * 0.72, hy * 0.72 - 250, hz - 450))
        # The wall build-up from inside, on a sheathed triangle: insulation, sheathing.
        show("Glazing", "Extensions", "Doors", "Loft", "Stair")
        look("dome_wall.png", (hx, hy, hz - 600), (hx * 0.55, hy * 0.55 - 900, hz - 1500))
        # Inside: column, beams, joists, deck and the spiral stair, from above.
        show(*(OUTER + ("Cupola",)))
        look("dome_loft.png", (-1500, 0, 1700), (3000, -2300, 1300))
        # A strut greenhouse with printed hubs, and one hub close up.
        rebuild(Preset="Greenhouse 2V, 4 m, printed hubs")
        show()
        look("dome_greenhouse.png", (0, 0, 1000), (5200, -4200, 3000))
        hx, hy, hz = hub_point(1, 0)
        look("dome_printed_hub.png", (hx, hy, hz), (hx * 1.5 + 250, hy * 1.5 - 250, hz + 250))
        rebuild(Preset="Whole sphere 3V, 4 m")
        show()
        look("dome_sphere.png", (0, 0, 2000), (6200, -5000, 4200))
        rebuild(Preset="Class II 4V dome, 8 m")
        show()
        look("dome_class2.png", (0, 0, 2000), (10500, -8500, 6500))
        log("DOME_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
