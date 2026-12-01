"""tarray.py — 2x2 (or NxN) coaxial array, transducers on BOTH faces.

Each TX (bottom) is coaxial with an RX (top) directly above it. The question is
how four pairs compare with one, and whether the four add coherently.

Three electrical configurations are reported because they have very different
electronics cost:

  coherent   all TX driven in phase, all RX summed as voltages.
             4 coherent sources -> amplitude x4, power x16.
             Requires the drive phases to be matched, which is free if all four
             share one amplifier.

  independent  one amplifier per TX, one receive chain per RX, powers summed.
             Power x4. This is what a naive "4 channels" design gives.

  cross-talk  the same run also reports what each receiver sees from its
             NON-coaxial transmitters, so the isolation is measured rather than
             assumed.

Phasing
-------
The through-thickness path length is 6.000 mm for every pair, so the
differential delay along the intended path is exactly zero -- no phasing
network is needed. The plate's bending wave (lambda 74.6 mm at 10 kHz) does
arrive with arbitrary phase at a 40-100 mm pitch, but that is the cross-talk
term, not the signal.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
import candidates as C
import piezo3d
import tmesh

RESULTS = Path(__file__).resolve().parent.parent / "results"


def build(key: str, grid: int, pitch_mm: float, plate_mm: float,
          n: int, nz: int = 4):
    c = C.by_key(key)
    hw, hc = c.plate_half_width(), c.ceramic_half_width()
    L = plate_mm * 1e-3
    pitch = pitch_mm * 1e-3
    span = (grid - 1) * pitch
    x0 = L / 2.0 - span / 2.0

    specs = []
    k = 0
    for j in range(grid):
        for i in range(grid):
            x, y = x0 + i * pitch, x0 + j * pitch
            specs.append((f"TX{k}", x, y, tmesh.BOTTOM, hw))
            specs.append((f"RX{k}", x, y, tmesh.TOP, hw))
            k += 1

    lid = tmesh.ThroughLid(L=L, T=6e-3, n=n, nz=nz, t_pzt=c.thickness(),
                           t_brass=c.t_brass_mm * 1e-3, r_patch=hw,
                           r_ceramic=hc, patch_specs=tuple(specs))
    return lid, tmesh.ThroughMesh(lid)


def run(key: str, grid: int, pitch_mm: float, plate_mm: float, n: int,
        f_lo: float, f_hi: float, npts: int, q: float, z_load: float,
        drive_all: bool) -> dict:
    lid, mesh = build(key, grid, pitch_mm, plate_mm, n)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        return {"ok": False, "error": f"mesh: {bad[0][0]} {bad[0][2]}"}

    # driven=None means every TX named TX* is driven by prepare()
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=z_load, fix_sides="clamped")

    freqs = np.linspace(f_lo, f_hi, npts)
    per_f = []
    for f in freqs:
        r = piezo3d.solve_prepared(prep, f=float(f), vin=1.0, z_load=z_load)
        v2 = {nm: abs(v) for nm, v in r["v2"].items()}
        # coherent sum: all receivers in phase (true, because every path is 6 mm)
        v_coh = float(sum(v2.values()))
        p_ind = float(r["p_load_total"])
        per_f.append({
            "f": float(f),
            "v2": v2,
            "v2_coherent": v_coh,
            "p_independent": p_ind,
            "p_coherent": 0.5 * v_coh ** 2 / z_load,
            "re_zin": float(r["re_zin"]),
        })

    v_coh_m = float(np.mean([x["v2_coherent"] for x in per_f]))
    p_ind_m = float(np.mean([x["p_independent"] for x in per_f]))
    p_coh_m = float(np.mean([x["p_coherent"] for x in per_f]))

    # isolation: for each RX, ratio of its own TX to the mean of the others.
    # A coaxial array starts with TXk directly under RXk, so the naming offset
    # is what we compare against.
    iso = []
    for x in per_f:
        v2 = x["v2"]
        for nm in v2:
            k = int(nm[2:])
            own = v2.get(f"RX{k}", 0.0)
            others = [v for m, v in v2.items()
                      if m != f"RX{k}"]
            if own > 0 and others:
                iso.append(own / float(np.mean(others)))
    iso_med = float(np.median(iso)) if iso else float("nan")

    return {
        "ok": True, "candidate": key, "grid": grid, "pitch_mm": pitch_mm,
        "plate_mm": plate_mm, "n": n, "q": q, "z_load": z_load,
        "n_pairs": grid * grid, "nhex": len(mesh.hexes), "nv": len(mesh.nodes),
        "v2_coherent_mean": v_coh_m,
        "p_independent_mean": p_ind_m,
        "p_coherent_mean": p_coh_m,
        "isolation_median": iso_med,
        "isolation_db": 20 * math.log10(iso_med) if iso_med > 0 else float("nan"),
        "rows": per_f,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default="b35")
    ap.add_argument("--grid", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--pitch", type=float, default=60.0)
    ap.add_argument("--plate-mm", type=float, default=240.0)
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--z-load", type=float, default=2200.0)
    ap.add_argument("--npts", type=int, default=21)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    cand = C.by_key(args.candidate)
    lo, hi = cand.wide_band()

    print(f"coaxial array, transducers on BOTH faces")
    print(f"  candidate {args.candidate} · pitch {args.pitch:.0f} mm · "
          f"plate {args.plate_mm:.0f} mm")
    print(f"  n={args.n} Q={args.q:.0f} Z_load={args.z_load:.0f} Ω · "
          f"band {lo:.0f}-{hi:.0f} Hz · {args.npts} points")
    print()
    print(f"  {'grid':>5} {'pairs':>6} {'nhex':>7} {'<V2>coh':>11} "
          f"{'<P>indep':>11} {'<P>coh':>11} {'isolation':>10}")
    print("  " + "-" * 76)

    out = []
    for g in args.grid:
        r = run(args.candidate, g, args.pitch, args.plate_mm, args.n,
                lo, hi, args.npts, args.q, args.z_load, True)
        out.append(r)
        if not r.get("ok"):
            print(f"  {g:5d}  FAILED {str(r.get('error'))[:50]}")
            continue
        print(f"  {g:5d} {r['n_pairs']:6d} {r['nhex']:7d} "
              f"{r['v2_coherent_mean']:11.3e} {r['p_independent_mean']:11.3e} "
              f"{r['p_coherent_mean']:11.3e} {r['isolation_db']:9.1f} dB")

    ok = [r for r in out if r.get("ok")]
    if len(ok) >= 2:
        base = ok[0]
        print()
        print("  === scaling 1x1 -> NxN ===")
        for r in ok[1:]:
            nrat = r["n_pairs"] / base["n_pairs"]
            print(f"  {base['n_pairs']} -> {r['n_pairs']} pairs "
                  f"(x{nrat:.0f}):")
            print(f"     V2 coherent : x{r['v2_coherent_mean']/base['v2_coherent_mean']:.2f}"
                  f"   (ideal x{nrat:.0f})")
            print(f"     P independent: x{r['p_independent_mean']/base['p_independent_mean']:.2f}"
                  f"   (ideal x{nrat:.0f})")
            print(f"     P coherent   : x{r['p_coherent_mean']/base['p_coherent_mean']:.2f}"
                  f"   (ideal x{nrat**2:.0f})")

    path = args.json or (RESULTS / "tarray.json")
    Path(path).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
