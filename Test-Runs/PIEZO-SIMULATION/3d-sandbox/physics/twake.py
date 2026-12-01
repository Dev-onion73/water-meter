"""twake.py — can a COLD receiver tag be woken by the piezo signal alone?

The proposed protocol:

  1. TX sends a wake header through the piezo
  2. RX tag powers up, and replies with a minimal ACK back through its piezo
  3. TX sends the LoRa packet
  4. RX tag powers off completely

The question this answers is whether step 1 can happen at all when the tag is
truly cold (zero supply, zero standby current).

Two numbers decide it:

  a) does the received signal reach a rectifier's forward drop? Below it, no
     charge ever accumulates and the tag can never wake.
  b) if it does, is the energy in the wake header enough to power up an MCU
     and drive a reply?

Both are computed here. (a) is swept over resonant tuning, because a series
inductance that cancels the receiver's own 8 nF can magnify the terminal
voltage well above the open-circuit value -- that is the one mechanism that
could rescue a 21 mV signal.
"""

from __future__ import annotations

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

# ---------------------------------------------------------------- thresholds
V_NEGLIGIBLE = 0.0
V_ZEROVTH = 0.15          # zero-Vth / SMPS-style rectifier
V_SCHOTTKY = 0.30
V_SILICON = 0.65
V_BJT = 0.60              # bare bipolar base-emitter

# energy to do the handshake (TYPICAL for the part class, not measured)
E_MCU_WAKE_J = 20e-6      # cold start: RC + bias settling + MCU boot
E_ACK_DRIVE_J = 200e-6    # charge pump up + one piezo burst reply
E_HANDSHAKE_J = E_MCU_WAKE_J + E_ACK_DRIVE_J


def build(key: str, n: int = 48, plate_mm: float = 240.0):
    c = C.by_key(key)
    hw, hc = c.plate_half_width(), c.ceramic_half_width()
    L = plate_mm * 1e-3
    x = L / 2.0
    lid = tmesh.ThroughLid(
        L=L, T=6e-3, n=n, nz=4, t_pzt=c.thickness(),
        t_brass=c.t_brass_mm * 1e-3, r_patch=hw, r_ceramic=hc,
        patch_specs=(("TX", x, x, tmesh.BOTTOM, hw),
                     ("RX", x, x, tmesh.TOP, hw)))
    return lid, tmesh.ThroughMesh(lid)


def sweep_tuning(key: str, f: float = 10_000.0, n: int = 48,
                  q: float = 30.0, drive: float = 15.0) -> dict:
    """Sweep the receiver's series inductance and report the terminal voltage.

    A series L at the receiver cancels part of the 8 nF clamping reactance,
    turning the load from 'capacitor' into 'resonator' and raising the voltage
    across it. This is the only passive mechanism that can lift 21 mV toward a
    rectifier threshold, so it is the decisive sweep.
    """
    lid, mesh = build(key, n)
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=50.0, fix_sides="clamped")
    c = C.by_key(key)
    C0 = c.cap_nf * 1e-9

    rows = []
    # express tuning as a fraction of full cancellation: L_full gives
    # jwL = 1/(jwC0) exactly.
    w = 2 * math.pi * f
    L_full = 1.0 / (w * w * C0)

    for frac in (0.0, 0.5, 0.8, 0.9, 0.95, 0.98, 0.99, 1.0, 1.02):
        L = frac * L_full
        # series R-L load: Z = R + jwL. R chosen as the measured Re(Zin)
        R = 200.0
        Z = complex(R, w * L)
        r = piezo3d.solve_prepared(prep, f=f, vin=drive, z_load=Z)
        rows.append({
            "frac": frac, "L_mH": L * 1e3, "Z": [Z.real, Z.imag],
            "v2": r["abs_v2"], "p_load": float(r["p_load_total"]),
        })
    return {"key": key, "f": f, "C0_nF": C0 * 1e9, "L_full_mH": L_full * 1e3,
            "rows": rows}


def main() -> None:
    print("=" * 78)
    print(" COLD WAKE FEASIBILITY")
    print("=" * 78)
    print()
    print(" Thresholds a cold tag must cross to start conducting:")
    print(f"   zero-Vth / SMPS rectifier : {V_ZEROVTH*1e3:.0f} mV")
    print(f"   Schottky                   : {V_SCHOTTKY*1e3:.0f} mV")
    print(f"   silicon                    : {V_SILICON*1e3:.0f} mV")
    print(f"   bare BJT Vbe               : {V_BJT*1e3:.0f} mV")
    print()

    data = json.loads((RESULTS / "tstudy_single.json").read_text())
    cand = {r["candidate"]: r for r in data if r.get("ok")}

    for key in ("b35", "b15"):
        if key not in cand:
            continue
        c = cand[key]
        print("-" * 78)
        print(f" {key}: measured RX signal at 30 Vpp drive = "
              f"{c['v2_mean']*1e3:.2f} mV, delivered {c['p_load_mean']*1e6:.4f} uW")
        print(f"   ratio to zero-Vth threshold: "
              f"{c['v2_mean']/V_ZEROVTH:.2f}x")
        print()

        # sweep resonant tuning; at each point report whether a rectifier starts
        res = sweep_tuning(key, drive=15.0)
        print(f"   receiver series-L sweep at {res['f']:.0f} Hz "
              f"(C0 = {res['C0_nF']:.1f} nF, full L = "
              f"{res['L_full_mH']:.1f} mH):")
        print(f"   {'cancel':>7} {'L mH':>8} {'V2 mV':>9} {'P uW':>10}  "
              f"{'zeroVth':>8} {'Schottky':>9}")
        for r in res["rows"]:
            mv = r["v2"] * 1e3
            print(f"   {r['frac']*100:6.0f}% {r['L_mH']:8.2f} {mv:9.2f} "
                  f"{r['p_load']*1e6:10.4f}  "
                  f"{'PASS' if mv > V_ZEROVTH*1e3 else 'fail':>8} "
                  f"{'PASS' if mv > V_SCHOTTKY*1e3 else 'fail':>9}")
        best = max(res["rows"], key=lambda r: r["v2"])
        print()
        print(f"   best voltage: {best['v2']*1e3:.2f} mV at "
              f"{best['frac']*100:.0f}% cancellation "
              f"(L = {best['L_mH']:.1f} mH)")
        gain = best["v2"] / c["v2_mean"]
        print(f"   resonant gain over resistive case: {gain:.2f}x")
        print()

        # energy: can a wake header supply the handshake?
        p_best = best["p_load"]
        print(f"   handshake energy needed (TYPICAL): {E_HANDSHAKE_J*1e6:.0f} uJ")
        print(f"   {'header':>8} {'energy avail':>14} {'covers?':>10}")
        for ms in (10, 50, 100, 500, 1000):
            e = p_best * ms * 1e-3
            print(f"   {ms:6.0f}ms {e*1e6:11.2f} uJ "
                  f"{'YES' if e > E_HANDSHAKE_J else 'no':>10}")
        print()

    (RESULTS / "twake.json").write_text(json.dumps({"note": "see stdout"}, indent=2))


if __name__ == "__main__":
    main()
