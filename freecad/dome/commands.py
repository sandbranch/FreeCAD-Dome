"""GUI commands."""

import math
import os

import FreeCAD as App
import FreeCADGui as Gui

from . import features
from .init_gui import ICON


def _fit():
    if Gui.ActiveDocument and Gui.ActiveDocument.ActiveView:
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")


class DomeHouseCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Dome house",
                "ToolTip": "A 3V 5/8 timber dome house on a 15-sided plan: "
                "105 framed triangles on tube hubs, the lowest row standing on a cylinder as the "
                "ground floor wall, a vented roof under shingles, the apex lifted as a cupola, a "
                "loft on a centre column with a spiral stair, one entrance wing. "
                "Every value stays editable in the properties"}

    def IsActive(self):
        return True

    def Activated(self):
        doc = App.ActiveDocument or App.newDocument("Dome")
        doc.openTransaction("Dome house")
        features.make_dome(doc=doc, preset="Dome house, 8.2 m")
        doc.commitTransaction()
        _fit()


class NewDomeCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Dome from a preset",
                "ToolTip": "Choose a preset: a dome house of 8.2, 9.5 or 11 m, a plain geodesic dome "
                "(class I or II, icosahedral or octahedral, cut at any ring or a whole sphere), or a "
                "strut dome with printed hubs; everything stays editable"}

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


class FrameCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Dome framework",
                "ToolTip": "A geodesic dome framework: members and connectors only. Choose a preset "
                "(struts on strap tube hubs or printed hubs, or framed panels); geometry, members "
                "and connector stay editable"}

    def IsActive(self):
        return True

    def Activated(self):
        from PySide import QtGui
        from . import frame_features as FF
        names = FF.PRESET_NAMES[1:]
        name, ok = QtGui.QInputDialog.getItem(Gui.getMainWindow(), "Dome framework", "Preset:", names, 0,
                                              False)
        if not ok:
            return
        doc = App.ActiveDocument or App.newDocument("Dome")
        doc.openTransaction("Dome framework")
        FF.make_frame(doc=doc, preset=name)
        doc.commitTransaction()
        _fit()


def _selected_frame():
    from . import frame_features as FF
    for o in Gui.Selection.getSelection():
        if FF.is_type(o, FF.DomeFrame):
            return o
        if FF.is_type(o, FF.DomeFramePart):
            return o.Frame
    return None


class CutListCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Cut list",
                "ToolTip": "Struts, frame boards with saw settings, panels and hubs of the selected "
                "dome: printed to the report view and saved as CSV"}

    def IsActive(self):
        return self._dome() is not None or _selected_frame() is not None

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
        frame = _selected_frame()
        if frame is not None:
            from . import frame_features as FF, framework as F
            _, fw = FF.build_cached(FF.spec_of(frame))
            App.Console.PrintMessage(F.report(fw) + "\n")
            return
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


class ExportHubsCommand(CutListCommand):
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Export printed hubs",
                "ToolTip": "For a strut dome or framework on printed hubs: one STL per hub type, "
                "each standing on its axis and named with how many to print"}

    def IsActive(self):
        f = _selected_frame()
        if f is not None:
            return str(f.Connector) == "printed"
        d = self._dome()
        return d is not None and str(d.Construction) == "struts"

    def Activated(self):
        from PySide import QtGui
        from . import geometry
        frame = _selected_frame()
        owner = frame if frame is not None else self._dome()
        start = os.path.dirname(owner.Document.FileName or os.path.expanduser("~/x"))
        folder = QtGui.QFileDialog.getExistingDirectory(Gui.getMainWindow(), "Folder for the hub STL files",
                                                        start)
        if not folder:
            return
        if frame is not None:
            from . import frame_features as FF
            _, fw = FF.build_cached(FF.spec_of(frame))
            paths = FF.export_hubs(fw, folder)
        else:
            _, model = geometry.build_shapes(features.spec_of(owner))
            paths = geometry.export_hubs(model, folder)
        App.Console.PrintMessage(f"Wrote {len(paths)} hub files to {folder}\n")


class CheckStructureCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Check structure",
                "ToolTip": "Self weight, covering and snow (Swedish rules) on the selected framework, "
                "every strut checked in compression or tension (EN 1995-1-1): a first look, "
                "printed to the report view"}

    def IsActive(self):
        return _selected_frame() is not None

    def Activated(self):
        from . import frame_features as FF, structure as S
        frame = _selected_frame()
        _, fw = FF.build_cached(FF.spec_of(frame))
        ls = FF.load_spec(frame)
        ck = S.check(fw, ls)
        frame.Utilisation = min(100, int(round(100 * ck.governing.get("utilisation", 0.0))))
        App.Console.PrintMessage(S.report(ck, ls) + "\n")


class LinkDomesCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Link domes",
                "ToolTip": "Two dome houses selected: join them with a passage, half from each, meeting "
                "halfway between them. Nothing selected: update every passage after domes were moved. "
                "To remove a passage, clear its entries in the domes' Passages properties."}

    def IsActive(self):
        return App.ActiveDocument is not None

    def Activated(self):
        sel = [o for o in Gui.Selection.getSelection() if features.is_type(o, features.Dome)]
        doc = App.ActiveDocument
        pairs = []
        if len(sel) == 2:
            pairs = [(sel[0], sel[1])]
        elif not sel:
            seen = set()
            for o in doc.Objects:
                if features.is_type(o, features.Dome) and "PassageTo" in o.PropertiesList:
                    for n in o.PassageTo:
                        other = doc.getObject(n)
                        key = tuple(sorted((o.Name, n)))
                        if other is not None and key not in seen:
                            seen.add(key)
                            pairs.append((o, other))
        else:
            App.Console.PrintWarning("Link domes: select two dome houses, or nothing to update all passages\n")
            return
        doc.openTransaction("Link domes")
        try:
            for a, b in pairs:
                for w in features.link_domes(a, b):
                    App.Console.PrintWarning(f"Link domes ({a.Label}, {b.Label}): {w}\n")
        except ValueError as e:
            App.Console.PrintError(f"Link domes: {e}\n")
        doc.commitTransaction()
        doc.recompute()


class JoinDomesCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Join domes",
                "ToolTip": "Two overlapping dome houses selected: join them so they open straight into "
                "each other, cut back to one seam plane with a wall and an arch in it. Nothing selected: "
                "update every seam after domes were moved."}

    def IsActive(self):
        return App.ActiveDocument is not None

    def Activated(self):
        sel = [o for o in Gui.Selection.getSelection() if features.is_type(o, features.Dome)]
        doc = App.ActiveDocument
        pairs = []
        if len(sel) == 2:
            pairs = [(sel[0], sel[1])]
        elif not sel:
            seen = set()
            for o in doc.Objects:
                if features.is_type(o, features.Dome) and "SeamTo" in o.PropertiesList:
                    for n in o.SeamTo:
                        other = doc.getObject(n)
                        key = tuple(sorted((o.Name, n)))
                        if other is not None and key not in seen:
                            seen.add(key)
                            pairs.append((o, other))
        else:
            App.Console.PrintWarning("Join domes: select two dome houses, or nothing to update all seams\n")
            return
        doc.openTransaction("Join domes")
        try:
            for a, b in pairs:
                for w in features.join_domes(a, b):
                    App.Console.PrintWarning(f"Join domes ({a.Label}, {b.Label}): {w}\n")
        except ValueError as e:
            App.Console.PrintError(f"Join domes: {e}\n")
        doc.commitTransaction()
        doc.recompute()


class FitDomesCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Fit and join domes",
                "ToolTip": "Two overlapping dome houses selected: resize and move the second (as little as "
                "possible) so the seam ends on a floor hub of each dome at both ends, then join them."}

    def IsActive(self):
        return App.ActiveDocument is not None

    def Activated(self):
        sel = [o for o in Gui.Selection.getSelection() if features.is_type(o, features.Dome)]
        if len(sel) != 2:
            App.Console.PrintWarning("Fit and join domes: select two dome houses, the one to keep first\n")
            return
        doc = App.ActiveDocument
        doc.openTransaction("Fit and join domes")
        try:
            for w in features.fit_domes(sel[0], sel[1]):
                App.Console.PrintWarning(f"Fit and join domes: {w}\n")
        except ValueError as e:
            App.Console.PrintError(f"Fit and join domes: {e}\n")
        doc.commitTransaction()
        doc.recompute()


Gui.addCommand("Dome_House", DomeHouseCommand())
Gui.addCommand("Dome_FitJoin", FitDomesCommand())
Gui.addCommand("Dome_Join", JoinDomesCommand())
Gui.addCommand("Dome_Link", LinkDomesCommand())
Gui.addCommand("Dome_CheckStructure", CheckStructureCommand())
Gui.addCommand("Dome_New", NewDomeCommand())
Gui.addCommand("Dome_Frame", FrameCommand())
Gui.addCommand("Dome_CutList", CutListCommand())
Gui.addCommand("Dome_ExportHubs", ExportHubsCommand())
