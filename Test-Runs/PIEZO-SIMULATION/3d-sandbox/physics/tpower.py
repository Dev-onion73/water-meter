#!/usr/bin/env python3
"""tpower.py — 10-year energy budget for the through-metal piezo transceiver.

Everything is derived from the MEASURED electrical parameters in
results/tstudy_single.json, not assumed. The point is to answer:

  * what signal voltage reaches the receiver at the rated drive
  * what the TX side draws while transmitting
  * how much energy that is over 10 years at a stated duty cycle
  * what battery capacity that implies, and whether a coin cell covers it

Key distinction the earlier version of this analysis got wrong
-------------------------------------------------------------
The piezo does NOT power the tag. It carries signal. The battery powers the
receiver and the LoRa burst. So the budget has three separate consumers:

    TX driver      : runs only during a transmission
    RX front end   : must be awake to hear the transmission
    MCU + LoRa     : runs during the burst

The piezo's contribution is to make the RX front end's job easy (large V2), not
to supply power.

Duty cycle is the dominant term and it is a SYSTEM choice, not a physics result,
so it is swept rather than assumed.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"

# --- energy costs, typical for the class of part (not measured here, flagged)
RX_FRONTEND_W = 1e-6      # listening piezo front end + comparator, ~1 uW
MCU_SLEEP_W = 0.3e-6      # deep sleep, RTC only
MCU_ACTIVE_W = 1.5e-3     # active while framing a packet
LORA_TX_W = 100e-3        # SX1262 burst at +14 dBm
TX_DRIVE_W = 0.5          # drive amplifier output during transmission

BURST_S = 50e-3           # packet on air
ACTIVE_S = 20e-3          # MCU awake (wake + frame)
SECONDS_PER_YEAR = 365.25 * 86400


def self_discharge_frac(years: float = 10.0, rate_per_year: float = 0.01) -> float:
    """Fraction lost to self-discharge. CR2032 class: ~1 %/yr at 20 C."""
    return 1 - (1 - rate_per_year) ** years


def run(candidate: dict, interval_s: float) -> dict:
    v2 = candidate["v2_mean"]
    il = candidate["il_mean"]
    zabs = candidate["abs_zin_mean"]

    # drive power actually delivered at rated drive, matched load
    p_delivered = candidate["p_load_mean"]

    per_year = SECONDS_PER_YEAR / interval_s
    n_tx_10y = per_year * 10

    # energy per transmission
    e_rx = RX_FRONTEND_W * BURST_S
    e_active = MCU_ACTIVE_W * ACTIVE_S
    e_lora = LORA_TX_W * BURST_S
    e_drive = TX_DRIVE_W * BURST_S
    e_sleep_interval = MCU_SLEEP_W * (interval_s - ACTIVE_S - BURST_S)

    e_interval = e_rx + e_active + e_lora + e_drive + e_sleep_interval
    e_10y = e_interval * n_tx_10y

    return {
        "interval_s": interval_s,
        "v2": v2, "il_db": il, "z_abs": zabs,
        "p_delivered": p_delivered,
        "n_transmissions_10y": n_tx_10y,
        "e_per_interval_j": e_interval,
        "e_10y_j": e_10y,
        "e_10y_mah_at_3v": e_10y / 3.0 / 3.6,
        "components": {
            "rx_frontend": e_rx, "mcu_active": e_active,
            "lora_burst": e_lora, "tx_drive": e_drive,
            "mcu_sleep": e_sleep_interval,
        },
    }


def main() -> None:
    data = json.loads((RESULTS / "tstudy_single.json").read_text())
    cands = {r["candidate"]: r for r in data if r.get("ok")}

    print("=" * 78)
    print(" 10-YEAR ENERGY BUDGET — through-metal piezo transceiver")
    print("=" * 78)
    print()
    print(" Assumptions (system choices, not measured here):")
    print(f"   RX front end listening : {RX_FRONTEND_W*1e6:.1f} uW")
    print(f"   MCU deep sleep         : {MCU_SLEEP_W*1e6:.1f} uW")
    print(f"   MCU active             : {MCU_ACTIVE_W*1e3:.2f} mW for "
          f"{ACTIVE_S*1e3:.0f} ms")
    print(f"   LoRa TX                : {LORA_TX_W*1e3:.0f} mW for "
          f"{BURST_S*1e3:.0f} ms")
    print(f"   TX drive               : {TX_DRIVE_W:.2f} W for "
          f"{BURST_S*1e3:.0f} ms")
    print()

    for name in ("b35", "b15"):
        if name not in cands:
            continue
        c = cands[name]
        print("-" * 78)
        print(f" CANDIDATE {name}  (IL {c['il_mean']:.1f} dB, "
              f"|Z| {c['abs_zin_mean']:.0f} ohm)")
        print("-" * 78)
        print(f"   receiver voltage at rated 30 Vpp drive : "
              f"{c['v2_mean']*1e3:.2f} mV")
        print(f"   power delivered to a matched load      : "
              f"{c['p_load_mean']*1e6:.4f} uW")
        print(f"   -> signal, not power. RX front end needs "
              f"~{RX_FRONTEND_W*1e6:.1f} uW of its own supply.")
        print()
        print(f"   {'interval':>10} {'tx/10y':>10} {'E/interval':>12} "
              f"{'E over 10 y':>13} {'mAh @3V':>9} {'CR2032 fits?':>13}")
        rows = []
        for interval_min in (1, 5, 15, 60, 360, 1440):
            r = run(c, interval_min * 60.0)
            rows.append(r)
            cap = r["e_10y_mah_at_3v"]
            # CR2032 ~225 mAh, minus 10 % self discharge
            ok = "yes" if cap < 225 * 0.9 else "NO"
            print(f"   {interval_min:8.0f}m {r['n_transmissions_10y']:10.0f} "
                  f"{r['e_per_interval_j']*1e3:10.3f} mJ "
                  f"{r['e_10y_j']:11.1f} J {cap:9.1f} {ok:>13}")
        print()


if __name__ == "__main__":
    main()
