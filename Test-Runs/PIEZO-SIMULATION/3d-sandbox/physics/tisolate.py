"""tisolate.py — is the array gain coaxial coupling, or plate cross-talk?

tstudy.py measured total power growing as N^1.8 when grid size goes 1x1 -> 3x3.
That is NOT the linear scaling independent parallel channels would give, so
either

  (a) the transmitters add coherently through the plate (real gain), or
  (b) each receiver is picking up its neighbours, not just its coaxial partner
      (cross-talk being counted as signal).

These imply very different things for a real device, so measure it: drive ONE
transmitter and read every receiver. A local link shows a dominant coaxial
receiver; a cross-talk-dominated one shows comparable levels everywhere.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

import piezo3d
import tmesh

RESULTS = Path(__file__).resolve().parent.parent / "results"


def run(grid: int, n: int, f: float, q: float, z_load: float,
        drive: str | None) -> dict:
    L, pitch, patch = 0.24, 0.060, 0.035
    hw = patch / 2.0
    span = (grid - 1) * pitch
    x0 = L / 2.0 - span / 2.0
    specs, pairs = [], []
    k = 0
    for j in range(grid):
        for i in range(grid):
            x, y = x0 + i * pitch, x0 + j * pitch
            specs.append((f"TX{k}", x, y, tmesh.BOTTOM, hw))
            specs.append((f"RX{k}", x, y, tmesh.TOP, hw))
            pairs.append((f"TX{k}", f"RX{k}", x, y))
            k += 1

    lid = tmesh.ThroughLid(L=L, n=n, nz=4, r_patch=hw,
                           patch_specs=tuple(specs))
    mesh = tmesh.ThroughMesh(lid)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        return {"ok": False, "error": bad[0][0]}

    driven = {drive: 1.0} if drive else None
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=z_load, fix_sides="clamped", driven=driven)
    r = piezo3d.solve_prepared(prep, f=f, vin=1.0, z_load=z_load)

    v2 = {nm: abs(v) for nm, v in r["v2"].items()}
    centre = (grid * grid - 1) // 2
    return {
        "ok": True, "grid": grid, "n": n, "f": f, "q": q,
        "driven": drive or "all TX",
        "v2": v2, "p_total": r["p_load_total"],
        "coaxial_rx": f"RX{centre}", "pairs": pairs,
    }


def main() -> None:
    grid = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    f = float(sys.argv[3]) if len(sys.argv) > 3 else 16_250.0
    drive = sys.argv[4] if len(sys.argv) > 4 else None

    out = run(grid, n, f, 30.0, 50.0, drive)
    if not out.get("ok"):
        print("failed:", out.get("error"))
        return

    print(f"grid {grid}x{grid} · n={n} · f={f:.0f} Hz · "
          f"driven = {out['driven']}")
    print()
    print(f"  {'receiver':>10} {'V2 (V)':>12} {'dB vs best':>11}  coaxial?")
    best = max(out["v2"].values())
    for nm in sorted(out["v2"], key=lambda x: int(x[2:])):
        v = out["v2"][nm]
        d = 20 * math.log10(v / best) if best > 0 else 0
        flag = "  <-- COAXIAL" if nm == out["coaxial_rx"] else ""
        print(f"  {nm:>10} {v:12.4e} {d:11.1f}{flag}")

    # how much does the coaxial receiver dominate?
    coax = out["v2"][out["coaxial_rx"]]
    others = [v for k, v in out["v2"].items() if k != out["coaxial_rx"]]
    if others:
        mean_other = float(np.mean(others))
        print()
        print(f"  coaxial / mean-other = {coax / mean_other:.2f}x "
              f"({20*math.log10(coax/mean_other):+.1f} dB)")
        if coax / mean_other < 3:
            print("  VERDICT: cross-talk dominated — receivers are not "
                  "isolated from their neighbours.")
        else:
            print("  VERDICT: coaxial link dominates over cross-talk.")

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "tisolate.json").write_text(json.dumps(out, indent=2))
    print(f"\nwrote results/tisolate.json")


if __name__ == "__main__":
    main()
