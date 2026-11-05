"""Minimal openEMS smoke test, run with the openEMS venv interpreter.

Builds a free-space half-wave dipole at 865 MHz, runs a short FDTD solve and
reports whether the solver actually executed.
"""

import os
import tempfile

from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0

UNIT = 1e-3            # mm
F0 = 865e6
LAM = C0 / F0 / UNIT   # mm
ARM = LAM / 4          # quarter-wave arm
GAP = 2.0              # mm feed gap

sim_path = os.path.join(tempfile.gettempdir(), "openems_smoke_865")
os.makedirs(sim_path, exist_ok=True)

fdtd = openEMS(NrTS=200, EndCriteria=1e-4)
fdtd.SetGaussExcite(F0, 0.4e9)
fdtd.SetBoundaryCond(["PML_8"] * 6)

csx = ContinuousStructure()
fdtd.SetCSX(csx)

mesh = csx.GetGrid()
mesh.SetDeltaUnit(UNIT)
mesh.AddLine("x", [-ARM, 0, ARM])
mesh.AddLine("y", [-ARM, 0, ARM])
mesh.AddLine("z", [-ARM - 20, -ARM, -GAP / 2, GAP / 2, ARM, ARM + 20])

metal = csx.AddMetal("dipole")
metal.AddCylinder([0, 0, -ARM], [0, 0, -GAP / 2], 1.0)
metal.AddCylinder([0, 0, GAP / 2], [0, 0, ARM], 1.0)

excite = csx.AddExcitation("excite", 0, [0, 0, 1])
excite.AddBox([-1, -1, -GAP / 2], [1, 1, GAP / 2])

probe = csx.AddProbe("probe", 0)
probe.AddPoint([0, 0, ARM + 10])

fdtd.Run(sim_path, verbose=0)

print("openEMS smoke test: solve completed")
print("simulation directory:", sim_path)
