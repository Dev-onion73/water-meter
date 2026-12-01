"""load_sweep.py — how much power can a wake-up circuit actually take?

A zero-standby tag needs to be woken by the arriving acoustic signal alone. That
requires knowing the power available at the receiver terminals, and specifically
the power at the OPTIMAL load, not at an arbitrary 50 ohm.

The model applies a resistive load z_load across the receiver. That load sits in
parallel with the receiver's own clamping capacitance (~13 nF, i.e. ~1.2 kohm of
reactance at 10 kHz), so a small resistive load is badly mismatched. This sweep
finds the resistive optimum and reports the Thevenin-equivalent available power.

Note: a purely resistive optimum is a LOWER BOUND on what is achievable. A tuned
receiver (series or parallel inductance cancelling C0) can extract more. That is
not modelled here and would need a reactive load term.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
import hexmesh
import piezo3d

RESULTS = Path(__file__).resolve().parent.parent / "results"


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    patch_mm = float(sys.argv[2]) if len(sys.argv) > 2 else 35.0
    f = float(sys.argv[3]) if len(sys.argv) > 3 else 10_000.0
    q = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0

    lid = hexmesh.Lid(n=n, nz=4, r_patch=patch_mm / 2000.0, t_pzt=0.69e-3)
    mesh = hexmesh.HexMesh(lid)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        print(f"mesh failed: {bad[0]}")
        return

    # one preparation, reused for every load: the big factorisation depends on
    # the mesh and frequency, not on the receiver load.
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=50.0, fix_sides="clamped")

    loads = [1, 5, 10, 22, 47, 100, 220, 470, 1000, 2200, 4700, 10000, 47000]
    rows = []
    print(f"n={n}  patch={patch_mm:.0f}mm  f={f:.0f} Hz  Q={q:.0f}  vin=1 V")
    print(f"  {'z_load':>9} {'V2 (V)':>12} {'P_load (W)':>13} {'pin (W)':>12}")
    for zl in loads:
        r = piezo3d.solve_prepared(prep, f=f, vin=1.0, z_load=float(zl))
        p = r["p_load_total"]
        pin = 0.5 * abs(r["i_source"])
        rows.append({"z_load": zl, "v2": r["abs_v2"], "p_load": p, "pin": pin})
        print(f"  {zl:9.0f} {r['abs_v2']:12.4e} {p:13.4e} {pin:12.4e}")

    best = max(rows, key=lambda r: r["p_load"])
    print()
    print(f"  optimal resistive load : {best['z_load']:.0f} ohm")
    print(f"  power there            : {best['p_load']:.4e} W "
          f"= {best['p_load']*1e9:.1f} nW")
    print(f"  voltage there          : {best['v2']*1e3:.3f} mV")

    # Thevenin estimate: at matched load, P_avail = V_oc^2/(8 R_s).
    # Recover V_oc from two loads using the divider relation.
    a = next(r for r in rows if r["z_load"] == 50)
    b = next(r for r in rows if r["z_load"] == 1000)
    v50, v1000 = a["v2"], b["v2"]
    # V = Voc * R/(R+Rs)  ->  solve for Rs then Voc
    ratio = v1000 / v50
    Rs = (ratio - 1.0) * 50 * 1000 / (1000 - ratio * 50)
    Voc = v50 * (50 + Rs) / 50
    print()
    print(f"  Thevenin fit from 50/1000 ohm : Rs={Rs:.0f} ohm  Voc={Voc*1e3:.3f} mV")
    print(f"  matched-load available power  : "
          f"{Voc**2/(8*Rs)*1e9:.1f} nW  (check vs sweep: "
          f"{best['p_load']*1e9:.1f} nW)")

    # scaling to rated drive
    print()
    print("  === scaling to the 30 Vpp (15 V amplitude) rating of a 35 mm buzzer ===")
    scale = 15.0 ** 2
    print(f"    available power at rated drive: "
          f"{Voc**2/(8*Rs)*scale*1e6:.3f} uW")

    (RESULTS / "load_sweep.json").write_text(json.dumps(
        {"n": n, "patch_mm": patch_mm, "f": f, "q": q, "rows": rows,
         "best": best, "Rs_thevenin": Rs, "Voc": Voc}, indent=2))
    print("\nwrote results/load_sweep.json")


if __name__ == "__main__":
    main()
