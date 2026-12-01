"""tstudy.py — through-thickness array study.

Tests how transmission through the 6 mm plate behaves as the number of
coaxial transducer pairs grows: 1x1, 2x2, 3x3 (and any grid the plate fits).

Two questions this answers, which the lateral model could not:

  1. Does a coaxial pair actually link through the thickness, and with what IL?
  2. Do N pairs give N times the power (incoherent addition) or N^2
     (coherent), or neither, given they share one plate and one ground?

Electrical note
---------------
Each receiver is an independent loaded electrode, so the model reports per-
receiver power. With all receivers loaded at the same z_load the TOTAL
delivered power is what matters for a harvesting claim; per-receiver V2 is what
matters for a signal claim. Both are reported.

Usage
    python3 tstudy.py --list
    python3 tstudy.py --grid 1 --n 48
    python3 tstudy.py --grid 1 2 3 --n 48 --json ../results/tstudy.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import piezo3d
import tmesh

RESULTS = Path(__file__).resolve().parent.parent / "results"

# plate size must leave room for the largest grid plus a lateral margin
PLATE_MM = 240.0
PITCH_MM = 60.0
PATCH_MM = 35.0


def build(grid: int, n: int, nz: int = 4, t_pzt_mm: float = 0.69,
          plate_mm: float = PLATE_MM, pitch_mm: float = PITCH_MM,
          patch_mm: float = PATCH_MM) -> tuple:
    """Return (lid, mesh) for an n x n coaxial array."""
    L = plate_mm * 1e-3
    pitch = pitch_mm * 1e-3
    hw = patch_mm * 2000.0 * 1e-3 / 2.0 / 1e-3  # half-width in m
    hw = patch_mm / 2000.0

    span = (grid - 1) * pitch
    x0 = L / 2.0 - span / 2.0
    specs = []
    k = 0
    for j in range(grid):
        for i in range(grid):
            x = x0 + i * pitch
            y = x0 + j * pitch
            specs.append((f"TX{k}", x, y, tmesh.BOTTOM, hw))
            specs.append((f"RX{k}", x, y, tmesh.TOP, hw))
            k += 1
    lid = tmesh.ThroughLid(L=L, n=n, nz=nz, t_pzt=t_pzt_mm * 1e-3,
                           r_patch=hw, patch_specs=tuple(specs))
    return lid, tmesh.ThroughMesh(lid)


def run_case(grid: int, n: int, nz: int, freqs, q: float, z_load: float,
             t_pzt_mm: float, drive_v: float) -> dict:
    t0 = time.time()
    lid, mesh = build(grid, n, nz, t_pzt_mm)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        return {"ok": False, "grid": grid, "n": n,
                "error": f"mesh check failed: {bad[0][0]} ({bad[0][2]})"}

    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=z_load, fix_sides="clamped")
    rows = []
    for f in freqs:
        r = piezo3d.solve_prepared(prep, f=float(f), vin=drive_v,
                                   z_load=z_load)
        p_in = 0.5 * abs(r["i_source"]) * drive_v
        p_tot = r["p_load_total"]
        v2 = r["v2_all"]
        rows.append({
            "f": float(f),
            "v2_per_rx": {k: float(v) for k, v in v2.items()},
            "v2_min": float(min(v2.values())) if v2 else 0.0,
            "v2_max": float(max(v2.values())) if v2 else 0.0,
            "p_total": float(p_tot),
            "p_in": float(p_in),
            "il_db": (10 * math.log10(p_in / p_tot)
                      if p_tot > 0 and p_in > 0 else float("inf")),
            "re_zin": float(r["re_zin"]),
            "abs_zin": float(abs(r["zin"])),
        })

    il = np.array([x["il_db"] for x in rows if np.isfinite(x["il_db"])])
    v2m = np.array([np.mean(list(x["v2_per_rx"].values())) for x in rows])
    pt = np.array([x["p_total"] for x in rows])

    return {
        "ok": True, "grid": grid, "n": n, "nz": nz, "q": q,
        "patch_mm": PATCH_MM, "pitch_mm": PITCH_MM,
        "plate_mm": PLATE_MM, "z_load": z_load, "drive_v": drive_v,
        "t_pzt_mm": t_pzt_mm,
        "n_pairs": grid * grid,
        "n_rx": len(lid.names()) // 2,
        "nhex": len(mesh.hexes), "nv": len(mesh.nodes),
        "il_mean": float(il.mean()) if len(il) else float("inf"),
        "v2_mean": float(v2m.mean()),
        "p_total_mean": float(pt.mean()),
        "re_zin_min": float(min(x["re_zin"] for x in rows)),
        "rows": rows,
        "wall_s": time.time() - t0,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--nz", type=int, default=4)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--z-load", type=float, default=50.0)
    ap.add_argument("--t-pzt-mm", type=float, default=0.69)
    ap.add_argument("--drive-v", type=float, default=1.0)
    ap.add_argument("--band", type=float, nargs=3,
                    metavar=("LO", "HI", "NPTS"), default=[5000, 20000, 7])
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)
    lo, hi, npts = args.band
    freqs = np.linspace(lo, hi, int(npts))

    print(f"through-thickness array study")
    print(f"  plate {PLATE_MM:.0f} mm · patch {PATCH_MM:.0f} mm · "
          f"pitch {PITCH_MM:.0f} mm · t_pzt {args.t_pzt_mm:.2f} mm")
    print(f"  n={args.n} nz={args.nz} Q={args.q:.0f} Z_load={args.z_load:.0f} Ω "
          f"drive {args.drive_v:g} V")
    print(f"  band {lo:.0f}-{hi:.0f} Hz, {int(npts)} points\n")

    print(f"  {'grid':>5} {'pairs':>6} {'nhex':>7} {'<IL> dB':>9} "
          f"{'<V2>':>11} {'<P_tot> W':>12} {'vs 1x1':>8} {'s':>6}")
    print("  " + "-" * 74)

    out = []
    base_p = None
    for g in args.grid:
        r = run_case(g, args.n, args.nz, freqs, args.q, args.z_load,
                     args.t_pzt_mm, args.drive_v)
        if not r.get("ok"):
            print(f"  {g:5d}  FAILED: {r.get('error')}")
            out.append(r)
            continue
        if base_p is None:
            base_p = r["p_total_mean"]
        gain = (r["p_total_mean"] / base_p) if base_p else float("nan")
        print(f"  {g:5d} {r['n_pairs']:6d} {r['nhex']:7d} {r['il_mean']:9.1f} "
              f"{r['v2_mean']:11.3e} {r['p_total_mean']:12.3e} "
              f"{gain:7.2f}x {r['wall_s']:6.1f}")
        out.append(r)

    ok = [r for r in out if r.get("ok")]
    if len(ok) >= 2:
        print()
        print("  === scaling ===")
        base = ok[0]
        for r in ok[1:]:
            n_ratio = r["n_pairs"] / base["n_pairs"]
            p_ratio = r["p_total_mean"] / base["p_total_mean"]
            print(f"  {base['n_pairs']}->{r['n_pairs']} pairs: "
                  f"power x{p_ratio:.2f}  (linear would be x{n_ratio:.2f})")
            print(f"      exponent = log({p_ratio:.2f})/log({n_ratio:.2f}) "
                  f"= {math.log(p_ratio)/math.log(n_ratio):.2f}")

    path = args.json or (RESULTS / "tstudy.json")
    Path(path).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
