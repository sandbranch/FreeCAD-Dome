"""GUI commands."""

import os

import FreeCAD as App
import FreeCADGui as Gui

from . import features
from .init_gui import ICON


def _fit():
    if Gui.ActiveDocument and Gui.ActiveDocument.ActiveView:
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")


class BessStyleCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "BESS style dome",
                "ToolTip": "A 3V 5/8 timber dome on a 15-sided plan, the shape of the BESS DOME: "
                "105 framed triangles, the lowest row extended to make the ground floor wall, "
                "a vented cupola, a loft on a centre column with radial beams, one entrance wing. "
                "Every value stays editable in the properties"}

    def IsActive(self):
        return True

    def Activated(self):
        doc = App.ActiveDocument or App.newDocument("Dome")
        doc.openTransaction("BESS style dome")
        features.make_dome(doc=doc, preset="BESS style, 8.2 m")
        doc.commitTransaction()
        _fit()


class NewDomeCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Dome from a preset",
                "ToolTip": "Choose a preset (BESS style 8.2, 9.5 or 11 m, or a plain geodesic "
                "dome); everything stays editable"}

    def IsActive(self):
        return True

    def Activated(self):
        from PySide import QtGui
        names = features.PRESET_NAMES[1:]
        name, ok = QtGui.QInputDialog.getItem(Gui.getMainWindow(), "Dome", "Preset:", names, 0, False)
        if not ok:
            return
        doc = App.ActiveDocument or App.newDocument("Dome")
        doc.openTransaction("Dome")
        features.make_dome(doc=doc, preset=name)
        doc.commitTransaction()
        _fit()


class CutListCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Cut list",
                "ToolTip": "Struts, frame boards with saw settings, panels and hubs of the selected "
                "dome: printed to the report view and saved as CSV"}

    def IsActive(self):
        return self._dome() is not None

    def _dome(self):
        for o in Gui.Selection.getSelection():
            if features.is_type(o, features.Dome):
                return o
            if features.is_type(o, features.DomePart):
                return o.Dome
        doc = App.ActiveDocument
        if doc:
            for o in doc.Objects:
                if features.is_type(o, features.Dome):
                    return o
        return None

    def Activated(self):
        from PySide import QtGui
        from . import cutlist, geometry
        dome = self._dome()
        _, model = geometry.build_shapes(features.spec_of(dome))
        App.Console.PrintMessage(cutlist.report_text(model) + "\n")
        start = os.path.join(os.path.dirname(dome.Document.FileName or os.path.expanduser("~/x")),
                             f"{dome.Label}-cutlist.csv")
        path, _ = QtGui.QFileDialog.getSaveFileName(Gui.getMainWindow(), "Save cut list", start,
                                                    "CSV (*.csv)")
        if path:
            with open(path, "w", newline="") as f:
                f.write(cutlist.to_csv(model))


Gui.addCommand("Dome_BessStyle", BessStyleCommand())
Gui.addCommand("Dome_New", NewDomeCommand())
Gui.addCommand("Dome_CutList", CutListCommand())
