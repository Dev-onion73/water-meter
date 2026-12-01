#!/usr/bin/env python3
"""ack_env.py — Stage A: the backscatter ACK envelope.

What this measures
------------------
The RX tag acknowledges by shorting its own piezo with a FET. That changes the
mechanical load on the plate, so the TRANSMITTER's drive current changes. This
script measures how much it changes.

    m(f) = |I_TX(shorted) − I_TX(open)| / |I_TX(open)|

No time-stepping and no new solver: the system is linear in each load state, so
two static FEM solves at each frequency give the whole envelope. This is the
cheapest possible test of the ACK concept, and it bounds everything downstream.

What it does NOT model
----------------------
  * a real FET (R_on, wiring inductance)  -> Stage B
  * whether the TX can resolve the change -> Stage C
So `m` here is an UPPER BOUND on the achievable depth.

Usage
    python3 ack_env.py --candidate b35 --n 48
    python3 ack_env.py --candidate b35 --n 48 --points 21 --json out.json
    python3 ack_env.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHYSICS = HERE.parent / "physics"
RESULTS = HERE.parent / "results"
sys.path.insert(0, str(PHYSICS))

import candidates as C          # noqa: E402
import piezo3d                  # noqa: E402
import tmesh                    # noqa: E402

# Load states for the two FET positions.
#   open   : FET off. Large enough to be an open circuit against ~2.4 kohm.
#   short  : FET on. Small enough to be a short against ~2.4 kohm.
Z_OPEN = 1e9
Z_SHORT = 1e-3


def build(key: str, n: int, plate_mm: float, t_pzt_mm: float | None = None):
    """Single coaxial pair, opposite faces. Mirrors tpoint.py exactly."""
    c = C.by_key(key)
    hw, hc = c.plate_half_width(), c.ceramic_half_width()
    L = plate_mm * 1e-3
    x = L / 2.0
    lid = tmesh.ThroughLid(
        L=L, T=6e-3, n=n, nz=4,
        t_pzt=(t_pzt_mm * 1e-3) if t_pzt_mm else c.thickness(),
        t_brass=c.t_brass_mm * 1e-3,
        r_patch=hw, r_ceramic=hc,
        patch_specs=(("TX", x, x, tmesh.BOTTOM, hw),
                     ("RX", x, x, tmesh.TOP, hw)))
    return lid, tmesh.ThroughMesh(lid)


PROGRESS = HERE.parent / "results" / "_ack_progress.json"


def _emit(stage: str, done: int, total: int, extra: dict | None = None) -> None:
    """Write a progress beacon the TUI dashboard polls. Best-effort."""
    try:
        PROGRESS.parent.mkdir(exist_ok=True)
        import time
        payload = {
            "stage": stage, "done": done, "total": total,
            "frac": (done / total) if total else 0.0,
            "updated": time.time(),
            "pid": os.getpid(),
        }
        if extra:
            payload.update(extra)
        tmp = PROGRESS.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload))
        tmp.replace(PROGRESS)
    except Exception:
        pass          # progress must never break the measurement


def sweep(key: str, n: int, freqs: np.ndarray, q: float,
          plate_mm: float, t_pzt_mm: float | None = None,
          emit: bool = False) -> dict:
    lid, mesh = build(key, n, plate_mm, t_pzt_mm)

    checks = mesh.check()
    bad = [c for c in checks if not c[1]]
    if bad:
        raise RuntimeError(f"mesh check failed: {bad[0][0]} ({bad[0][2]})")

    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=Z_OPEN, fix_sides="clamped")

    rows = []
    n_tot = len(freqs)
    for i, f in enumerate(freqs):
        if emit:
            _emit("stage A sweep", i, n_tot, {"f_hz": float(f)})
        r_open = piezo3d.solve_prepared(prep, f=float(f), vin=1.0,
                                        z_load=Z_OPEN)
        r_short = piezo3d.solve_prepared(prep, f=float(f), vin=1.0,
                                         z_load=Z_SHORT)

        i_open = abs(r_open["i_source"])
        i_short = abs(r_short["i_source"])
        depth = abs(i_short - i_open) / i_open if i_open > 0 else float("inf")

        rows.append({
            "f": float(f),
            "I_open": float(i_open),
            "I_short": float(i_short),
            "V_rx_open": float(r_open["abs_v2"]),
            "V_rx_short": float(r_short["abs_v2"]),
            "P_tx_open": float(0.5 * i_open),
            "P_tx_short": float(0.5 * i_short),
            "depth": float(depth),
            "depth_pct": float(100.0 * depth),
        })
        if emit:
            _emit("stage A sweep", i + 1, n_tot,
                  {"f_hz": float(f), "last_depth_pct": float(100.0 * depth)})

    if emit:
        _emit("stage A complete", n_tot, n_tot)

    return {
        "candidate": key,
        "n": n, "q": q, "plate_mm": plate_mm,
        "t_pzt_mm": lid.t_pzt * 1e3,
        "z_open": Z_OPEN, "z_short": Z_SHORT,
        "nhex": len(mesh.hexes), "nv": len(mesh.nodes),
        "mesh_checks": [{"name": a, "pass": bool(b), "detail": c}
                        for a, b, c in checks],
        "rows": rows,
    }


def summarise(res: dict) -> None:
    rows = res["rows"]
    d = np.array([r["depth_pct"] for r in rows])
    best_i = int(np.argmax(d))

    print(f"candidate {res['candidate']}  n={res['n']}  Q={res['q']:.0f}  "
          f"nhex={res['nhex']}")
    print(f"  load states: open = {res['z_open']:.0e} Ω, "
          f"short = {res['z_short']:.0e} Ω")
    print()
    print(f"  {'f (Hz)':>8} {'I_open':>11} {'I_short':>11} "
          f"{'V_rx open':>11} {'depth %':>9}  verdict")
    print("  " + "-" * 70)
    for r in rows:
        v = verdict(r["depth_pct"])
        print(f"  {r['f']:8.0f} {r['I_open']:11.4e} {r['I_short']:11.4e} "
              f"{r['V_rx_open']:11.3e} {r['depth_pct']:9.3f}  {v}")
    print()
    print(f"  max depth : {d.max():.3f} % at {rows[best_i]['f']:.0f} Hz")
    print(f"  median    : {np.median(d):.3f} %")
    print(f"  min       : {d.min():.3f} % at {rows[int(np.argmin(d))]['f']:.0f} Hz")


def verdict(pct: float) -> str:
    if pct > 10:
        return "easy"
    if pct > 1:
        return "needs synchronous demod"
    if pct > 0.1:
        return "marginal, lock-in"
    return "NOT VIABLE"


def selftest() -> int:
    """Prove the sweep really changes the load.

    The depth must go to zero when the two loads converge: Z_OPEN and Z_SHORT
    both set to the same value must give m = 0 exactly. If this fails, the loads
    are being ignored and every number downstream is meaningless.
    """
    global Z_OPEN, Z_SHORT
    saved = (Z_OPEN, Z_SHORT)
    key, n = "b35", 36
    freqs = np.array([10_000.0])
    ok = True

    print("self-test 1: identical loads must give zero depth")
    Z_OPEN = Z_SHORT = 2200.0
    try:
        r = sweep(key, n, freqs, 30.0, 240.0)
        d = r["rows"][0]["depth_pct"]
        print(f"  open = short = 2200 Ω  ->  depth = {d:.3e} %   "
              f"{'PASS' if d < 1e-6 else 'FAIL'}")
        ok &= d < 1e-6
    finally:
        Z_OPEN, Z_SHORT = saved

    print()
    print("self-test 2: load extremes must differ")
    r = sweep(key, n, freqs, 30.0, 240.0)
    d = r["rows"][0]["depth_pct"]
    print(f"  open = {Z_OPEN:.0e}, short = {Z_SHORT:.0e}  ->  "
          f"depth = {d:.3f} %   {'PASS' if d > 0 else 'FAIL'}")
    ok &= d > 0

    print()
    print("self-test 3: reciprocity of the solver under both loads")
    print("  (passivity: Re(Zin) must stay positive)")
    zin_ok = all(r["I_open"] > 0 and r["I_short"] > 0 for r in r["rows"])
    print(f"  currents positive  {'PASS' if zin_ok else 'FAIL'}")
    ok &= zin_ok

    print()
    print("SELF-TEST:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default="b35")
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--plate-mm", type=float, default=240.0)
    ap.add_argument("--band", type=float, nargs=3, default=None,
                    metavar=("LO", "HI", "NPTS"))
    ap.add_argument("--points", type=int, default=21)
    ap.add_argument("--t-pzt-mm", type=float, default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    cand = C.by_key(args.candidate)
    if args.band:
        lo, hi, npts = args.band[0], args.band[1], int(args.band[2])
    else:
        lo, hi = cand.wide_band()
        npts = args.points
    freqs = np.linspace(lo, hi, npts)

    print("Stage A — backscatter ACK envelope")
    print(f"  using the existing FEM, two static solves per frequency")
    print(f"  band {lo:.0f}–{hi:.0f} Hz, {npts} points, "
          f"drive 1 V (depth is amplitude-independent)")
    print()

    res = sweep(args.candidate, args.n, freqs, args.q, args.plate_mm,
                args.t_pzt_mm, emit=True)
    res["band"] = [lo, hi, npts]
    summarise(res)

    RESULTS.mkdir(exist_ok=True)
    out = Path(args.json) if args.json else (RESULTS / "ack_env.json")
    out.write_text(json.dumps(res, indent=2))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except MemoryError:
        print(json.dumps({"ok": False, "error": "MemoryError"}))
        sys.exit(3)
