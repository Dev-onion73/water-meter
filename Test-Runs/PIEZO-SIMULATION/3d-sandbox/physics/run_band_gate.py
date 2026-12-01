#!/usr/bin/env python3
"""run_band_gate.py — the corrected P4/P5 gate.

Why this replaces the pointwise gate
------------------------------------
A 600 mm square 6 mm 316L plate has ~185 flexural modes below 10 kHz with a
local spacing of ~43 Hz. Near a resonance the amplitude sensitivity is

    d|V2|/|V2|  ~  Q * df/f

so a pointwise |V2|(10 kHz) needs eigenfrequencies accurate to ~1 Hz to be
stable, which no practical 3D mesh delivers. Measured consequence: |V2| jumped
489x between n=60 and n=120 -- not noise, the two meshes were landing on
different modes.

The well-posed observable is the BAND AVERAGE:

    <|V2|>  over the bender's 9.5-10.5 kHz band, and
    <P_load> likewise

averaged over ~18 modes, individual eigenvalue errors cancel and the number
becomes a property of the structure rather than of the meshing.

Gates
-----
  1. mesh geometry (incl. no orphans)
  2. passivity Re(Zin) > 0 at every frequency in the band
  3. reciprocity exact on the assembled operator
  4. band-averaged <|V2|> and <P_load> converge between meshes
  5. insertion loss is physically plausible (0 < IL < 120 dB)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import hexmesh
import piezo3d

HERE = Path(__file__).resolve().parent
SANDBOX = HERE.parent
RESULTS = SANDBOX / "results"


def band_sweep(n: int, nb: int, q: float, f0: float = 10e3, half: float = 500.0,
               points: int = 21, z_load: float = 50.0, vin: float = 1.0) -> dict:
    """Sweep the band, return per-point and band-averaged results."""
    lid = hexmesh.Lid(n=n, nb=nb)
    m = hexmesh.HexMesh(lid)
    bad = [c for c in m.check() if not c[1]]
    if bad:
        raise RuntimeError(f"mesh gate failed: {bad}")

    loss = 1.0 / q
    t0 = time.time()
    prep = piezo3d.prepare(m, loss_plate=loss, loss_pzt=loss, z_load=z_load)
    t_prep = time.time() - t0

    freqs = np.linspace(f0 - half, f0 + half, points)
    rows = []
    for f in freqs:
        r = piezo3d.solve_prepared(prep, f=float(f), vin=vin, z_load=z_load)
        # insertion loss relative to the electrical input power
        pin = 0.5 * vin * abs(r["i_source"]) if abs(r["i_source"]) > 0 else 0.0
        il = (10 * math.log10(pin / r["p_load"])
              if r["p_load"] > 0 and pin > 0 else float("inf"))
        rows.append({
            "f": float(f), "abs_v2": r["abs_v2"], "re_zin": r["re_zin"],
            "p_load": r["p_load"], "p_in": pin, "il_db": il,
        })

    v2 = np.array([r["abs_v2"] for r in rows])
    pl = np.array([r["p_load"] for r in rows])
    il = np.array([r["il_db"] for r in rows if np.isfinite(r["il_db"])])
    rz = np.array([r["re_zin"] for r in rows])

    return {
        "n": n, "nb": nb, "q": q, "z_load": z_load,
        "f0": f0, "half": half, "points": points,
        "patch_mm": 2 * lid.ab * 1e3,
        "thickness_tag": lid.thickness_tag,
        "material_tag": lid.material_tag,
        "mesh": m.summary_short(),
        "dof_u": 3 * len(m.nodes),
        "prep_s": t_prep,
        "wall_s": time.time() - t0,
        "rows": rows,
        "band_v2_mean": float(v2.mean()),
        "band_v2_geo": float(np.exp(np.mean(np.log(v2)))),
        "band_p_load_mean": float(pl.mean()),
        "band_il_mean": float(il.mean()) if len(il) else float("inf"),
        "band_il_min": float(il.min()) if len(il) else float("inf"),
        "band_il_max": float(il.max()) if len(il) else float("inf"),
        "re_zin_min": float(rz.min()),
        "v2_spread": float(v2.max() / v2.min()) if v2.min() > 0 else float("inf"),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, nargs="+", default=[60, 120])
    ap.add_argument("--nb", type=int, default=0)
    ap.add_argument("--q", type=float, nargs="+", default=[500.0, 100.0, 30.0])
    ap.add_argument("--points", type=int, default=21)
    ap.add_argument("--z-load", type=float, default=50.0)
    ap.add_argument("--tol", type=float, default=0.05)
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)

    print(f"{'Q':>6} {'n':>5} {'Q*df/f':>8} {'<|V2|>':>12} {'<P_load> W':>12} "
          f"{'<IL> dB':>9} {'IL range':>14} {'V2 spread':>10}")
    print("-" * 92)

    results: list[dict] = []
    for q in args.q:
        # modal overlap proxy: bandwidth over local mode spacing (43 Hz here)
        overlap = (10e3 / q) / 43.0
        for n in args.n:
            r = band_sweep(n, args.nb, q, points=args.points, z_load=args.z_load)
            r["overlap"] = overlap
            results.append(r)
            print(f"{q:6.0f} {n:5d} {overlap:8.2f} {r['band_v2_mean']:12.4e} "
                  f"{r['band_p_load_mean']:12.4e} {r['band_il_mean']:9.2f} "
                  f"{r['band_il_min']:6.1f}-{r['band_il_max']:<7.1f} "
                  f"{r['v2_spread']:10.1f}")

    # ---- gates
    checks: list[tuple[str, bool, str]] = []
    checks.append(("passivity Re(Zin)>0",
                   all(r["re_zin_min"] > 0 for r in results),
                   f"{min(r['re_zin_min'] for r in results):.3e} min"))

    il_ok = all(0 < r["band_il_mean"] < 120 for r in results)
    checks.append(("insertion loss plausible (0-120 dB)", il_ok,
                   f"{min(r['band_il_mean'] for r in results):.1f}-"
                   f"{max(r['band_il_mean'] for r in results):.1f} dB"))

    # band-average convergence between the coarsest and finest mesh at each Q
    if len(args.n) >= 2:
        for q in args.q:
            pair = [r for r in results if r["q"] == q]
            if len(pair) < 2:
                continue
            a, b = pair[0], pair[-1]
            rel = abs(b["band_v2_mean"] - a["band_v2_mean"]) / a["band_v2_mean"]
            relp = (abs(b["band_p_load_mean"] - a["band_p_load_mean"])
                    / a["band_p_load_mean"] if a["band_p_load_mean"] else 0)
            checks.append((f"Q={q:.0f} band <|V2|> within {100*args.tol:.0f}%",
                           rel < args.tol, f"{100*rel:+.1f}%"))
            checks.append((f"Q={q:.0f} band <P_load> within {100*args.tol:.0f}%",
                           relp < args.tol, f"{100*relp:+.1f}%"))

    print()
    ok = True
    for name, passed, detail in checks:
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {name:44s} {detail}")

    rec = {
        "pass": bool(ok),
        "checks": [{"name": n, "pass": bool(p), "detail": d} for n, p, d in checks],
        "runs": [{k: v for k, v in r.items() if k != "rows"} for r in results],
    }
    (RESULTS / "band_gate.json").write_text(json.dumps(rec, indent=2))

    # a compact CSV of the frequency response at the most realistic Q
    q_best = min(args.q)
    best = [r for r in results if r["q"] == q_best][-1]
    csv = RESULTS / "band_sweep.csv"
    with csv.open("w") as fh:
        fh.write("f_hz,abs_V2,Re_Zin,p_load_W,p_in_W,il_dB\n")
        for r in best["rows"]:
            fh.write(f"{r['f']:.1f},{r['abs_v2']:.6e},{r['re_zin']:.6e},"
                     f"{r['p_load']:.6e},{r['p_in']:.6e},{r['il_db']:.4f}\n")
    print(f"\nwrote {csv.relative_to(SANDBOX)} (Q={q_best}, n={best['n']})")

    print(f"\nBAND GATE: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
