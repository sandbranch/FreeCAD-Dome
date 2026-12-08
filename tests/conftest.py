# The fc_*.py scripts run inside FreeCAD (see run_freecad_tests.sh); keep
# pytest to the pure-Python test_*.py files.
import os
import sys

collect_ignore_glob = ["fc_*.py"]
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
