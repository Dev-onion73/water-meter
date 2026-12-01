"""phase_scan.py — find where the transducer is actually driven at resonance.

The test for a driven resonance is NOT an IL minimum. It is the frequency at
which the input impedance becomes resistive, i.e. the phase crosses zero and
Re(Z) peaks. IL minima can be produced by antiresonance or by transmission
nulls with no resonance present at all.

This scans phase and Re(Z) over a band and reports every zero crossing, so the
claim "the design point sits in a trough between resonances at 6 and 11 kHz"
can be confirmed or refuted rather than inferred.
"""

from __future__ import annotations

import sys

import numpy as np

sys.path.insert(0, ".")
import hexmesh
import piezo3d


def scan(n: int, nz: int, band: tuple[float, float], npts: int,
         patch_mm: float, q: float) -> list[dict]:
    lid = hexmesh.Lid(n=n, r_patch=patch_mm / 2000.0, t_pzt=0.69e-3)
    mesh = hexmesh.HexMesh(lid)
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=50.0, fix_sides="clamped")

    out = []
    for f in np.linspace(band[0], band[1], npts):
        r = piezo3d.solve_prepared(prep, f=float(f), vin=1.0, z_load=50.0)
        Z = r["zin"]
        out.append({
            "f": float(f),
            "re": Z.real,
            "im": Z.imag,
            "phase_deg": float(np.degrees(np.angle(Z))),
            "abs_z": abs(Z),
            "v2": r["abs_v2"],
            "p_in_apparent": 0.5 * abs(r["i_source"]),
            "p_in_real": 0.5 * r["i_source"].real,
            "p_load": r["p_load"],
        })
    return out


def crossings(rows: list[dict]) -> list[float]:
    """Frequencies where the impedance phase changes sign."""
    out = []
    for a, b in zip(rows, rows[1:]):
        if a["phase_deg"] == 0 or b["phase_deg"] == 0:
            continue
        if np.sign(a["phase_deg"]) != np.sign(b["phase_deg"]):
            t = a["phase_deg"] / (a["phase_deg"] - b["phase_deg"])
            out.append(a["f"] + t * (b["f"] - a["f"]))
    return out


def report(rows: list[dict], label: str) -> None:
    phases = [r["phase_deg"] for r in rows]
    res = [r["re"] for r in rows]
    print(f"\n=== {label} ===")
    print(f"  phase range : {min(phases):+7.1f} .. {max(phases):+7.1f} deg")
    print(f"  Re(Z) range : {min(res):7.1f} .. {max(res):7.1f} ohm")
    x = crossings(rows)
    if x:
        print(f"  PHASE ZERO CROSSINGS: {len(x)}")
        for f in x:
            print(f"     {f:8.1f} Hz   <- driven resonance here")
    else:
        print("  PHASE ZERO CROSSINGS: none")
        print("  -> the transducer is reactive at EVERY sampled frequency.")
        print("     no driven resonance in this band.")
    i = int(np.argmax(res))
    print(f"  Re(Z) peak  : {res[i]:.1f} ohm at {rows[i]['f']:.0f} Hz")
    pf = [abs(r["p_in_real"]) / r["p_in_apparent"] if r["p_in_apparent"] else 0
          for r in rows]
    print(f"  power factor: {min(pf):.4f} .. {max(pf):.4f}")


if __name__ == "__main__":
    import json
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    lo = float(sys.argv[2]) if len(sys.argv) > 2 else 1000.0
    hi = float(sys.argv[3]) if len(sys.argv) > 3 else 20000.0
    npts = int(sys.argv[4]) if len(sys.argv) > 4 else 40

    rows = scan(n, 4, (lo, hi), npts, 35.0, 30.0)
    report(rows, f"n={n}, {lo:.0f}-{hi:.0f} Hz, {npts} pts, 35mm, Q=30")
    with open(f"../results/phase_scan_n{n}.json", "w") as fh:
        json.dump(rows, fh, indent=1)
    print(f"\nwrote results/phase_scan_n{n}.json")
