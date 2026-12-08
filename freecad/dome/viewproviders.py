"""View providers: the Dome claims its parts in the tree; parts get colours."""

import os

ICON = os.path.join(os.path.dirname(__file__), "resources", "icons", "dome.svg")

COLOURS = {
    "Frame": (0.80, 0.60, 0.36),
    "Sheathing": (0.86, 0.74, 0.55),
    "Glazing": (0.62, 0.80, 0.92),
    "Insulation": (0.95, 0.86, 0.45),
    "Connectors": (0.25, 0.27, 0.30),
    "Battens": (0.70, 0.52, 0.32),
    "RoofBoards": (0.82, 0.70, 0.50),
    "Roofing": (0.30, 0.32, 0.35),
    "Cupola": (0.55, 0.40, 0.26),
    "Dormers": (0.86, 0.74, 0.55),
    "Loft": (0.74, 0.55, 0.33),
    "Stair": (0.58, 0.40, 0.24),
    "Foundation": (0.70, 0.70, 0.68),
    "Extensions": (0.80, 0.68, 0.50),
    "Doors": (0.45, 0.30, 0.20),
}


class ViewProviderDome:
    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def getIcon(self):
        return ICON

    def claimChildren(self):
        from .features import parts_of
        return parts_of(self.Object)

    def dumps(self):
        return None

    def loads(self, state):
        return None


class ViewProviderPart:
    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def getIcon(self):
        return ICON

    def dumps(self):
        return None

    def loads(self, state):
        return None


def attach(dome):
    from .features import parts_of
    ViewProviderDome(dome.ViewObject)
    dome.ViewObject.Visibility = False
    for p in parts_of(dome):
        ViewProviderPart(p.ViewObject)
        c = COLOURS.get(p.Kind)
        if c:
            p.ViewObject.ShapeColor = c
        if p.Kind == "Glazing":
            p.ViewObject.Transparency = 55
        p.ViewObject.LineWidth = 1


FRAME_COLOURS = {"Members": (0.80, 0.60, 0.36), "Connectors": (0.25, 0.27, 0.30),
                 "Hardware": (0.62, 0.64, 0.66)}


class ViewProviderFrame(ViewProviderDome):
    def claimChildren(self):
        from .frame_features import parts_of
        return parts_of(self.Object)


def attach_frame(frame):
    from .frame_features import parts_of
    ViewProviderFrame(frame.ViewObject)
    frame.ViewObject.Visibility = False
    for p in parts_of(frame):
        ViewProviderPart(p.ViewObject)
        c = FRAME_COLOURS.get(p.Kind)
        if c:
            p.ViewObject.ShapeColor = c
        p.ViewObject.LineWidth = 1
