"""Dome workbench registration (loaded by FreeCAD as freecad.dome.init_gui)."""

import os

import FreeCADGui as Gui

ICON = os.path.join(os.path.dirname(__file__), "resources", "icons", "dome.svg")


class DomeWorkbench(Gui.Workbench):
    MenuText = "Dome"
    ToolTip = "Geodesic timber dome houses and other geodesic domes"
    Icon = ICON

    def Initialize(self):
        from . import commands  # noqa: F401  registers the commands

        cmds = ["Dome_Frame", "Dome_House", "Dome_New", "Dome_Link", "Dome_Join", "Dome_FitJoin", "Dome_CutList", "Dome_CheckStructure", "Dome_ExportHubs"]
        self.appendToolbar("Dome", cmds)
        self.appendMenu("Dome", cmds)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(DomeWorkbench())
