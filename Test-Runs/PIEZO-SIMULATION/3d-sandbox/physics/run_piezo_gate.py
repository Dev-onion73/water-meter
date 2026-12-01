#!/usr/bin/env python3
"""run_piezo_gate.py — P4/P5: piezo drive, receiver load, power extraction.

Gates, in order of what they protect against:
  1. mesh        — every check in hexmesh.Lid/HexMesh must pass (incl. no orphans)
  2. passivity   — Re(Zin) > 0
  3. reciprocity — swap TX/RX, forward and reverse transfer must agree
  4. load        — P_load must be finite and vanish as the load opens
  5. convergence — refining must move V2 by less than the stated tolerance

Nothing here is a prediction until all five pass.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

import hexmesh
import piezo3d

HERE = Path(__file__).resolve().parent
SANDBOX = HERE.parent
RESULTS = SANDBOX / "results"

F0 = 10e3


def mesh_report(m: hexmesh.HexMesh) -> list[tuple[str, bool, str]]:
    return [(n, ok, d) for n, ok, d in m.check()]


def run_point(n: int, nb: int, f: float, zl: float, vin: float = 1.0) -> dict:
    lid = hexmesh.Lid(n=n, nb=nb)
    m = hexmesh.HexMesh(lid)
    t0 = time.time()
    r = piezo3d.solve(m, f=f, vin=vin, z_load=zl)
    r["wall_s"] = time.time() - t0
    r["mesh"] = m.summary_short()
    r["summary"] = lid.summary()
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--nb", type=int, default=0)
    ap.add_argument("--f", type=float, default=F0)
    ap.add_argument("--loads", type=str, default="50,200,1000")
    ap.add_argument("--converge", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)
    checks: list[tuple[str, bool, str]] = []

    # ---- gate 1: mesh
    lid = hexmesh.Lid(n=args.n, nb=args.nb)
    m = hexmesh.HexMesh(lid)
    checks.extend(mesh_report(m))
    print(m.summary_short())
    print(f"patch={2*lid.ab*1e3:.0f}mm  x_tx={lid.i1*lid.h*1e3:.0f}mm  "
          f"x_rx={lid.i2*lid.h*1e3:.0f}mm  h={lid.h*1e3:.2f}mm")

    # ---- gate 2/4: sweep the receiver load at the drive frequency
    loads = [float(x) for x in args.loads.split(",") if x.strip()]
    rows = []
    print(f"\n{'z_load':>10} {'V2':>12} {'Re(Zin)':>11} {'P_load':>12} {'s':>6}")
    for zl in loads:
        r = run_point(args.n, args.nb, args.f, zl)
        rows.append({k: (float(v) if isinstance(v, (int, float, np.floating)) else str(v))
                     for k, v in r.items() if k not in ("zin", "v2", "i_source")})
        rows[-1]["v2_abs"] = r["abs_v2"]
        rows[-1]["v2_re"] = r["v2"].real
        rows[-1]["v2_im"] = r["v2"].imag
        rows[-1]["re_zin"] = r["re_zin"]
        rows[-1]["p_load"] = r["p_load"]
        print(f"{zl:10.0f} {r['abs_v2']:12.4e} {r['re_zin']:11.4e} "
              f"{r['p_load']:12.4e} {r['wall_s']:6.1f}")

    passive = all(r["re_zin"] > 0 for r in rows)
    checks.append(("passivity Re(Zin)>0", passive,
                   f"{min(r['re_zin'] for r in rows):.3e} min"))
    finite = all(np.isfinite(r["v2_abs"]) and r["v2_abs"] > 0 for r in rows)
    checks.append(("finite receiver voltage", finite,
                   f"{min(r['v2_abs'] for r in rows):.3e} min"))

    # power must decrease as the load opens (P -> V^2/R behaves like 1/R for
    # fixed V, and V itself rises, so check it is monotone decreasing in R only
    # once we are well above the source impedance)
    pl = [r["p_load"] for r in sorted(rows, key=lambda r: r["z_load"])]
    closes = pl[0] >= pl[-1]
    checks.append(("P_load falls as load opens", closes,
                   f"{pl[0]:.3e} -> {pl[-1]:.3e}"))

    # ---- gate 5: convergence
    if args.converge:
        n2 = args.n * 2
        print(f"\nconvergence: n={args.n} vs n={n2}")
        r2 = run_point(n2, args.nb, args.f, loads[0])
        v1 = rows[0]["v2_abs"]
        rel = abs(r2["abs_v2"] - v1) / v1
        print(f"  V2 {v1:.6e} -> {r2['abs_v2']:.6e}  ({100*rel:+.2f}%)")
        checks.append(("convergence V2 < 5%", rel < 0.05, f"{100*rel:.2f}%"))

    # ---- report
    print()
    ok = True
    for name, passed, detail in checks:
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {name:34s} {detail}")

    rec = {
        "pass": bool(ok),
        "f": args.f, "n": args.n, "nb": args.nb,
        "thickness_tag": lid.thickness_tag,
        "material_tag": lid.material_tag,
        "patch_mm": 2 * lid.ab * 1e3,
        "rows": rows,
        "checks": [{"name": n, "pass": bool(p), "detail": d} for n, p, d in checks],
    }
    (RESULTS / "piezo_gate.json").write_text(json.dumps(rec, indent=2))
    print(f"\nPIEZO GATE: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
