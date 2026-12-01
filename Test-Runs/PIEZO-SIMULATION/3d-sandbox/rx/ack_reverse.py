#!/usr/bin/env python3
"""ack_reverse.py — can the TRANSMITTER hear an active reply from the tag?

This is the check that decides whether an active-feedback ACK is usable.

Backscatter failed because the information sat in Re(Z), which is 2.3 % of the
drive current (power factor 0.0227). An ACTIVE reply is different in kind: the
tag drives its own piezo, so the transmitter receives a VOLTAGE, not a current
change. The 97.7 % reactive current that masked backscatter is not present,
because the transmitter is no longer driving when it listens.

Reciprocity was verified exactly (forward/reverse ratio = 1.000000), so the
acoustic path is not in question. The questions this script answers are:

  1. What voltage appears at the TX piezo for a given tag drive voltage?
  2. Is that above what a listening front end can resolve?
  3. Does TX-side tuning (the same 31.7 mH series L) change it?

The tag is assumed BATTERY-powered here (the reviewer's decision), so the tag's
own energy cost is not the constraint — only detectability at the TX is.

Usage
    python3 ack_reverse.py --candidate b35 --n 48
    python3 ack_reverse.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHYSICS = HERE.parent / "physics"
RESULTS = HERE.parent / "results"
sys.path.insert(0, str(PHYSICS))

import candidates as C          # noqa: E402
import piezo3d                  # noqa: E402
import tmesh                    # noqa: E402

PROGRESS = RESULTS / "_ack_progress.json"

# Tag drive levels to test. The tag is battery powered (~3 V), so 10 Vpp needs
# a boost or a push-pull into an inductor; 5 Vpp is comfortably achievable.
DRIVE_VPP = [1.0, 2.0, 5.0, 10.0, 20.0]

# Listening-front-end noise floors, referred to the piezo terminals.
# These are TYPICAL for the part class, not measured.
NOISE_FLOORS_UV = {
    "quiet JFET / low-noise opamp": 0.30,      # ~10 nV/rtHz over 1 kHz
    "typical CMOS opamp": 1.0,
    "cheap / high-impedance buffer": 10.0,
}

REQUIRED_SNR_DB = 10.0     # for reliable detection with modest averaging


def _emit(stage: str, done: int, total: int, extra: dict | None = None) -> None:
    try:
        RESULTS.mkdir(exist_ok=True)
        payload = {"stage": stage, "done": done, "total": total,
                   "frac": (done / total) if total else 0.0,
                   "updated": time.time(), "pid": os.getpid()}
        if extra:
            payload.update(extra)
        tmp = PROGRESS.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload))
        tmp.replace(PROGRESS)
    except Exception:
        pass


def build(key: str, n: int, plate_mm: float, t_pzt_mm: float | None = None):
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


def reverse_sweep(key: str, n: int, freqs: np.ndarray, q: float,
                  plate_mm: float, z_listen: float,
                  drive_vpp: float,
                  t_pzt_mm: float | None = None,
                  emit: bool = False) -> dict:
    """Drive the RX piezo, read the voltage at the TX piezo.

    z_listen is the load the TX presents while listening. Large = open-circuit
    front end (a voltage amplifier); 2200 ohm = matched to the source.
    """
    lid, mesh = build(key, n, plate_mm, t_pzt_mm)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        raise RuntimeError(f"mesh check failed: {bad[0][0]} ({bad[0][2]})")

    vin = drive_vpp / 2.0          # amplitude, not peak-to-peak

    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=z_listen, fix_sides="clamped",
                           driven={"RX": 1.0})

    rows = []
    n_tot = len(freqs)
    for i, f in enumerate(freqs):
        if emit:
            _emit("reverse sweep", i, n_tot,
                  {"f_hz": float(f), "drive_vpp": drive_vpp})
        r = piezo3d.solve_prepared(prep, f=float(f), vin=vin, z_load=z_listen)

        # the TX is the receiver in this configuration
        v_tx = float(r["v2_all"].get("TX", 0.0))
        rows.append({
            "f": float(f),
            "V_tx": v_tx,
            "V_tx_mV": v_tx * 1e3,
            "V_tx_rms": v_tx / math.sqrt(2.0),
            "P_tx_load": float(r["p_load_all"].get("TX", 0.0)),
            "I_drive": float(abs(r["i_source"])),
        })
        if emit:
            _emit("reverse sweep", i + 1, n_tot,
                  {"f_hz": float(f), "drive_vpp": drive_vpp,
                   "last_vtx_mV": v_tx * 1e3})

    return {
        "candidate": key, "n": n, "q": q, "plate_mm": plate_mm,
        "t_pzt_mm": lid.t_pzt * 1e3,
        "z_listen": z_listen, "drive_vpp": drive_vpp,
        "nhex": len(mesh.hexes),
        "rows": rows,
    }


def add_snr(res: dict) -> None:
    """Attach SNR against each modelled noise floor, per frequency."""
    for r in res["rows"]:
        v = r["V_tx_rms"]
        r["snr"] = {}
        for name, uv in NOISE_FLOORS_UV.items():
            n = uv * 1e-6
            r["snr"][name] = (20 * math.log10(v / n)) if v > 0 else float("-inf")


def summarise(res: dict, label: str) -> None:
    rows = res["rows"]
    v = np.array([r["V_tx_mV"] for r in rows])
    print(f"  {label}")
    print(f"    drive {res['drive_vpp']:.0f} Vpp at the tag, "
          f"TX listening at {res['z_listen']:.0f} Ω")
    print(f"    V_tx: max {v.max():.2f} mV, median {np.median(v):.2f} mV, "
          f"min {v.min():.2f} mV")

    if v.max() <= 0:
        print("    -> NO SIGNAL ARRIVES")
        return

    # SNR at the median point, worst-case noise floor
    med = np.median(v) * 1e-3 / math.sqrt(2.0)     # rms
    for name, uv in NOISE_FLOORS_UV.items():
        snr = 20 * math.log10(med / (uv * 1e-6)) if med > 0 else -999
        mark = "PASS" if snr > REQUIRED_SNR_DB else "fail"
        print(f"    SNR vs {name:<28} {snr:6.1f} dB  {mark}")
    print()


def selftest() -> int:
    """Two checks, both of which must hold or the numbers mean nothing."""
    ok = True
    key, n = "b35", 36
    freq = np.array([10_000.0])

    print("self-test 1: reciprocity (forward vs reverse must be identical)")
    lid, mesh = build(key, n, 240.0)
    p_fwd = piezo3d.prepare(mesh, loss_plate=1 / 30, loss_pzt=1 / 500,
                            z_load=200.0, fix_sides="clamped")
    r_fwd = piezo3d.solve_prepared(p_fwd, f=10_000.0, vin=1.0, z_load=200.0)
    p_rev = piezo3d.prepare(mesh, loss_plate=1 / 30, loss_pzt=1 / 500,
                            z_load=200.0, fix_sides="clamped",
                            driven={"RX": 1.0})
    r_rev = piezo3d.solve_prepared(p_rev, f=10_000.0, vin=1.0, z_load=200.0)
    ratio = r_rev["abs_v2"] / r_fwd["abs_v2"]
    rec_ok = abs(ratio - 1.0) < 1e-6
    print(f"  forward {r_fwd['abs_v2']:.6e}  reverse {r_rev['abs_v2']:.6e}  "
          f"ratio {ratio:.9f}  {'PASS' if rec_ok else 'FAIL'}")
    ok &= rec_ok

    print()
    print("self-test 2: V_tx must scale linearly with the tag drive")
    r1 = reverse_sweep(key, n, freq, 30.0, 240.0, 1e9, 5.0)
    r2 = reverse_sweep(key, n, freq, 30.0, 240.0, 1e9, 10.0)
    v1 = r1["rows"][0]["V_tx"]
    v2 = r2["rows"][0]["V_tx"]
    lin = abs(v2 / v1 - 2.0) < 1e-6 if v1 > 0 else False
    print(f"  5 Vpp -> {v1:.4e}   10 Vpp -> {v2:.4e}   "
          f"ratio {v2/v1:.9f}  {'PASS' if lin else 'FAIL'}")
    ok &= lin

    print()
    print("SELF-TEST:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default="b35")
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--plate-mm", type=float, default=240.0)
    ap.add_argument("--points", type=int, default=11)
    ap.add_argument("--band", type=float, nargs=3, default=None)
    ap.add_argument("--z-listen", type=float, default=1e9,
                    help="TX listening load. 1e9 = open-circuit voltage amp")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", default=None)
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

    print("Active-feedback ACK — reverse path")
    print(f"  candidate {args.candidate}  n={args.n}  Q={args.q:.0f}")
    print(f"  the TAG drives, the TX listens at {args.z_listen:.0e} Ω")
    print(f"  band {lo:.0f}–{hi:.0f} Hz, {npts} points")
    print()

    out = []
    partial = Path(args.json) if args.json else (RESULTS / "ack_reverse.json")
    RESULTS.mkdir(exist_ok=True)
    for dv in DRIVE_VPP:
        res = reverse_sweep(args.candidate, args.n, freqs, args.q,
                            args.plate_mm, args.z_listen, dv, emit=True)
        add_snr(res)
        out.append(res)
        summarise(res, f"tag drive {dv:.0f} Vpp")
        # partial write: the dashboard polls this file, so it shows each drive
        # level as it completes rather than only at the end
        try:
            tmp = partial.with_suffix(".tmp")
            tmp.write_text(json.dumps(out, indent=2))
            tmp.replace(partial)
        except Exception:
            pass

    # detail table at the most realistic drive (5 Vpp from a 3 V cell + boost)
    ref = next((r for r in out if r["drive_vpp"] == 5.0), out[-1])
    print(f"  per-frequency detail at {ref['drive_vpp']:.0f} Vpp tag drive:")
    print(f"  {'f (Hz)':>9} {'V_tx (mV)':>11} {'SNR quiet':>11} "
          f"{'SNR typical':>12}  verdict")
    print("  " + "-" * 62)
    for r in ref["rows"]:
        snr = r["snr"]["quiet JFET / low-noise opamp"]
        v = "PASS" if snr > REQUIRED_SNR_DB else "fail"
        print(f"  {r['f']:9.0f} {r['V_tx_mV']:11.3f} {snr:11.1f} "
              f"{r['snr']['typical CMOS opamp']:12.1f}  {v}")

    print(f"\nwrote {partial}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except MemoryError:
        print(json.dumps({"ok": False, "error": "MemoryError"}))
        sys.exit(3)
