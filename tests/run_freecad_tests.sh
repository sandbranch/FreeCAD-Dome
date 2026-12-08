#!/bin/sh
# Pure tests, then the FreeCAD-side tests against the Flatpak FreeCAD, each
# capped in memory. Results land in tests/out/.
#
# The GUI test runs under xvfb-run, never on the desktop: WAYLAND_DISPLAY and
# DISPLAY are cleared and Qt is forced to xcb. FreeCAD gets its own home in
# tests/out/fchome: FreeCAD 26.3 opens a "Welcome to FreeCAD 26.3" settings
# migration dialog on the first start of a new version, which would block a
# headless run, and answering it would change the user's real settings.
set -u
cd "$(dirname "$0")/.."
CAP="systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0"
HOME_FC="$PWD/tests/out/fchome"
mkdir -p "$HOME_FC"
status=0

python3 -m pytest -q tests || status=1

timeout 900 $CAP flatpak run --env=FREECAD_USER_HOME="$HOME_FC" --command=FreeCADCmd \
    org.freecad.FreeCAD tests/fc_headless_test.py >/dev/null 2>&1
cat tests/out/fc_headless_test.txt
grep -q DOME_HEADLESS_OK tests/out/fc_headless_test.txt || status=1

timeout 900 $CAP flatpak run --env=FREECAD_USER_HOME="$HOME_FC" --command=FreeCADCmd \
    org.freecad.FreeCAD tests/fc_frame_test.py >/dev/null 2>&1
cat tests/out/fc_frame_test.txt
grep -q DOME_FRAME_OK tests/out/fc_frame_test.txt || status=1

env -u WAYLAND_DISPLAY -u DISPLAY timeout 400 xvfb-run -a -s "-screen 0 1920x1200x24" \
    flatpak run --socket=x11 --nosocket=wayland --env=QT_QPA_PLATFORM=xcb \
    --env=FREECAD_USER_HOME="$HOME_FC" org.freecad.FreeCAD tests/fc_gui_screenshot.py \
    >/dev/null 2>&1
cat tests/out/fc_gui_screenshot.txt
grep -q DOME_GUI_OK tests/out/fc_gui_screenshot.txt || status=1

env -u WAYLAND_DISPLAY -u DISPLAY timeout 400 xvfb-run -a -s "-screen 0 1920x1200x24" \
    flatpak run --socket=x11 --nosocket=wayland --env=QT_QPA_PLATFORM=xcb \
    --env=FREECAD_USER_HOME="$HOME_FC" org.freecad.FreeCAD tests/fc_frame_gui.py \
    >/dev/null 2>&1
cat tests/out/fc_frame_gui.txt
grep -q DOME_FRAME_GUI_OK tests/out/fc_frame_gui.txt || status=1

exit $status
