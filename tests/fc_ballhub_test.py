"""Headless FreeCAD check of ball hubs and the welded panel tube hubs.

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_ballhub_test.py
Log: tests/out/fc_ballhub_test.txt (success marker DOME_BALLHUB_OK).
"""
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_ballhub_test")
try:
    U.setup_path()
    import FreeCAD as App
    from freecad.dome import frame_features as FF

    doc = App.newDocument("BallHub")
    fr = FF.make_frame(doc=doc)
    for preset in ("2V hemisphere, 4 m, 32 x 32 sticks on ball hubs (Hubs, UK)",
                   "3V 5/8, 8 m, 2x8 on sleeve hubs (US4262461)",
                   "3V 5/8, 6 m, 45 x 95 on VikingDome STAR Classic",
                   "3V 5/8, 8 m, 2x6 panels on tube hubs"):
        fr.Preset = preset
        doc.recompute()
        parts = {p.Kind: p for p in FF.parts_of(fr)}
        sol = [((p.Kind, i), s) for p in parts.values() for i, s in enumerate(p.Shape.Solids)]
        log("counts", {k: len(p.Shape.Solids) for k, p in parts.items()})
        log.check(all(s.isValid() and s.Volume > 0 for _, s in sol), f"{preset}: {len(sol)} valid solids")
        t0 = time.time()
        total, worst, tested = U.interference(sol, log)
        log(f"{preset}: interference {total:.4f} mm3, worst {worst}, {tested} pairs ({time.time() - t0:.1f}s)")
        log.check(total < U.TOL_VOLUME, f"{preset}: zero interference")
        log(f"{preset}: warnings {list(fr.Warnings)}")
        if "ball" in preset:
            n = len(parts["Connectors"].Shape.Solids)
            log.check(n == 26 + 130, f"26 hubs and 130 ball connectors as separate solids ({n})")
        elif "STAR" in preset:
            log.check(str(fr.StarProduct) == "VikingDome STAR Classic", "the STAR product is set by the preset")
        elif "sleeve" in preset:
            n = len(parts["Connectors"].Shape.Solids)
            log.check(n == fr.Hubs + 2 * fr.Struts, f"one sleeve per hub and one channel per strut end ({n})")
        else:
            n = len(parts["Connectors"].Shape.Solids)
            log.check(n == fr.Hubs, f"one welded solid per hub: {n} for {fr.Hubs} hubs")
    log("DOME_BALLHUB_OK")
except Exception:
    log(traceback.format_exc())
    log("DOME_BALLHUB_FAILED")
