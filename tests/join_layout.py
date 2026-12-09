"""The joined-domes layout of David's sketch, shared by fc_join_test.py and
fc_join_gui.py: a big dome house with a smaller one joined on each side."""
import math


def build(App, features, doc):
    big = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Big")
    left = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Left")
    right = features.make_dome(doc=doc, preset="Dome house, 8.2 m", name="Right")
    big.ExtensionAzimuth = 80            # the entrance faces away from the two small domes
    for o, az, rot in ((left, 200, 15), (right, 320, -10)):
        o.WallHeight = 2300
        o.PlanDiameter = 6500
        o.Extensions = []
        o.Placement = App.Placement(App.Vector(6000 * math.cos(math.radians(az)),
                                               6000 * math.sin(math.radians(az)), 0),
                                    App.Rotation(App.Vector(0, 0, 1), rot))
    doc.recompute()
    for o in (left, right):
        features.join_domes(big, o)
    doc.recompute()
    return big, left, right
