import os
import sys

sys.path.insert(0, os.path.expanduser("~/.local/share/FreeCAD/Mod/EMStudio"))

from emstudio.setup import solvers

print("EMStudio solver detection")
print("-" * 60)

for key in ("openems", "openems_python", "palace", "nec2c", "gmsh",
            "fasthenry", "fastcap", "openfoam"):
    try:
        info = solvers.find_backend(key)
        print(f"{key:16} -> {info}")
    except Exception as exc:
        print(f"{key:16} -> ERROR {type(exc).__name__}: {exc}")

print("-" * 60)
try:
    print("detect_all:", solvers.detect_all())
except Exception as exc:
    print("detect_all ERROR:", exc)
