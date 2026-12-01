#!/usr/bin/env python3
"""Receiver-load sweep for the 600 mm b35 configuration at one mesh."""
from __future__ import annotations

import argparse
import csv
import json
import pathlib

from run_mesh import BANDS, run_band

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
HERE = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM"
LOADS = [50.0, 200.0, 500.0, 1000.0, 2200.0, 4700.0, 10000.0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=64)
    ap.add_argument("--loads", type=float, nargs="+", default=LOADS)
    ap.add_argument("--band", default="narrow_9_11", choices=list(BANDS))
    ap.add_argument("--mem-gb", type=float, default=8.0)
    ap.add_argument("--timeout-s", type=float, default=7200.0)
    ap.add_argument("--points", type=int, default=5,
                    help="number of points across the selected band")
    args = ap.parse_args()
    lo, hi, _ = BANDS[args.band]
    rows = []
    for z in args.loads:
        suffix = f"_z{z:g}"
        print(f"[n={args.n}] load {z:g} ohm", flush=True)
        r = run_band(args.n, args.band, (lo, hi, args.points),
                     args.mem_gb, args.timeout_s, z_load=z,
                     stem_suffix=suffix)
        rows.append({
            "mesh_n": args.n,
            "z_load_ohm": z,
            "il_mean_db": r["il_mean"],
            "v2_mean_v": r["v2_mean"],
            "p_load_mean_w": r["p_load_mean"],
            "re_zin_min_ohm": r["re_zin_min"],
            "nhex": r["nhex"],
            "nv": r["nv"],
        })
        print(f"  IL {r['il_mean']:.3f} dB, V2 {r['v2_mean']:.4e} V, "
              f"P_load {r['p_load_mean']:.4e} W", flush=True)
    best = max(rows, key=lambda x: x["p_load_mean_w"])
    out = {
        "mesh_n": args.n,
        "band": args.band,
        "band_lo_hz": lo,
        "band_hi_hz": hi,
        "band_points": args.points,
        "loads": rows,
        "best_load_by_mean_p_load": best,
        "note": "Best load is by mean delivered power, not mean pointwise IL; "
                "IL is the insertion-loss metric, not the power-transfer optimum.",
    }
    path = HERE / "results" / f"load_sweep_n{args.n}.json"
    path.write_text(json.dumps(out, indent=2))
    with (HERE / "results" / f"load_sweep_n{args.n}.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(out, indent=2))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
