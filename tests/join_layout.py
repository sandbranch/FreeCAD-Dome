"""The joined-domes layout of David's sketch, shared by fc_join_test.py and
fc_join_gui.py: a big dome house (11 m plan) with a smaller one joined on
each side, the small ones without a cupola, each about 7.5 m, fitted so the seam ends on
a floor hub of both domes (Fit and join domes)."""
import math


def build(App, features, doc, log=None):
    big = features.make_dome(doc=doc, preset="Dome house, 11 m", name="Big")
    left = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Left")
    right = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Right")
    big.ExtensionAzimuth = 80            # the entrance faces away from the two small domes
    big.ExtensionStyle = "A-frame"       # the alpine entrance (David's photo), a porch under it
    big.ExtensionInset = 900
    for o, az in ((left, 200), (right, 320)):
        o.WallHeight = 2300
        o.PlanDiameter = 7500
        o.Extensions = []
        o.Cupola = False                 # the small domes keep a plain apex (David)
        o.Placement = App.Placement(App.Vector(6300 * math.cos(math.radians(az)),
                                               6300 * math.sin(math.radians(az)), 0),
                                    App.Rotation(App.Vector(0, 0, 1), 0))
    doc.recompute()
    for o in (left, right):
        for w in features.fit_domes(big, o):
            if log is not None:
                log(f"fit {o.Label}: {w}")
    doc.recompute()
    return big, left, right
