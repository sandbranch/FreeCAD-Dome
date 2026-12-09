"""Headless FreeCAD test of the framework objects (DomeFrame).

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_frame_test.py
Log: tests/out/fc_frame_test.txt (success marker DOME_FRAME_OK).
"""
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_frame_test")
try:
    U.setup_path()
    import FreeCAD as App
    from freecad.dome import frame_features as FF, framework as F

    log("FreeCAD", ".".join(App.Version()[:3]))
    doc = App.newDocument("FrameTest")

    def solids(frame):
        return [((p.Kind, i), s) for p in FF.parts_of(frame) for i, s in enumerate(p.Shape.Solids)]

    def check(name, frame, drilled):
        sol = solids(frame)
        log.check(all(s.isValid() and s.Volume > 0 for _, s in sol),
                  f"{name}: all {len(sol)} solids valid with positive volume")
        t0 = time.time()
        total, worst, tested = U.interference(sol, log)
        log(f"{name}: interference {total:.4f} mm3, worst {worst}, {tested} pairs ({time.time() - t0:.1f}s)")
        log.check(total < U.TOL_VOLUME, f"{name}: zero interference")
        log(f"{name}: warnings {list(frame.Warnings)}")
        if drilled:
            # Drilled members lose exactly the bolt holes' volume.
            _, fw = FF.build_cached(FF.spec_of(frame))
            members = {p.Kind: p for p in FF.parts_of(frame)}["Members"]
            raw = sum(q.volume for q in fw.parts["Members"])
            got = sum(s.Volume for s in members.Shape.Solids)
            log.check(got < raw - 1, f"{name}: members drilled ({raw - got:.0f} mm3 of holes)")

    t0 = time.time()
    fr = FF.make_frame(doc=doc)
    log(f"built in {time.time() - t0:.1f}s")
    parts = {p.Kind: p for p in FF.parts_of(fr)}
    log.check(sorted(parts) == sorted(F.KINDS), f"{len(F.KINDS)} parts")
    log("counts", {k: p.Count for k, p in parts.items()})
    log.check(fr.Struts == 165 and fr.Hubs == 61 and parts["Members"].Count == 165,
              "3V 5/8: 165 struts on 61 hubs")
    log.check(abs(fr.Placement.Base.z) < 1e-9 and min(s.BoundBox.ZMin for s in parts["Connectors"].Shape.Solids) < 0,
              "base plane at the origin")
    check("3V 5/8 strap tubes", fr, True)

    for preset in FF.PRESET_NAMES[2:]:
        fr.Preset = preset
        doc.recompute()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State]
        log.check(not bad, f"{preset}: recomputed ({bad})")
        log("counts", {p.Kind: p.Count for p in FF.parts_of(fr)}, "connector", fr.Connector)
        if fr.Struts <= 120 or str(fr.BaseRow) != "none" or str(fr.Section) == "round" \
                or str(fr.Pattern) == "hexagons" or str(fr.Connector) == "star plates":
            check(preset, fr, fr.Connector in ("strap tube", "tube hubs", "star plates"))

    from freecad.dome import structure as S
    fr.Preset = "Extended dome, 8.2 m plan: 2x6 panels on tube hubs"
    doc.recompute()
    _, fw = FF.build_cached(FF.spec_of(fr))
    ck = S.check(fw, FF.load_spec(fr))
    log(S.report(ck, FF.load_spec(fr)))
    log.check(0 < ck.governing["utilisation"] < 1, "structure check runs on the extended dome")

    fr.Preset = "2V hemisphere, 3 m, 34 x 34 sticks on printed hubs"
    doc.recompute()
    _, fw = FF.build_cached(FF.spec_of(fr))
    folder = os.path.join(U.OUT, "frame_hubs")
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        os.remove(os.path.join(folder, f))
    paths = FF.export_hubs(fw, folder)
    import Mesh
    closed = all(Mesh.Mesh(p).isSolid() for p in paths)
    log.check(len(paths) == len(F.hub_rows(fw)) and closed,
              f"sticks on printed hubs: {len(paths)} hub STL files, all closed solids")

    fr.Preset = "3V 5/8, 6 m, 2x6 on strap tubes"
    fr.Subdivision, fr.Frequency, fr.BaseRing, fr.Diameter = "II", 4, 5, 8000
    doc.recompute()
    log.check(any("tubes are made larger" in w for w in fr.Warnings), "class II: crowded hubs warned")
    check("class II 4V strap tubes", fr, True)

    path = os.path.join(U.OUT, "frame_test.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    fr = [o for o in doc.Objects if FF.is_type(o, FF.DomeFrame)][0]
    doc.recompute()
    log.check(fr.Subdivision == "II" and len(FF.parts_of(fr)) == 3, "saved and reopened")
    log("DOME_FRAME_OK")
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())
