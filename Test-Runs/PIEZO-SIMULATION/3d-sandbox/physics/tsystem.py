#!/usr/bin/env python3
"""tsystem.py — full system power budget for both candidates.

Topology this models
--------------------
The lid is a Faraday cage, so the radio must live OUTSIDE it. That puts the two
sides in different power regimes:

    INSIDE (pit)                      OUTSIDE (on top of lid)
      meter + sensor                    piezo RX front end
      MCU                               MCU
      piezo TX driver  ──6 mm──>        LoRa radio
      [power source A]                  [power source B]

The acoustic link carries SIGNAL only. Measured: 0.15 uW (b35) reaches the RX,
against ~1 uW for the front end alone, so the piezo cannot power the receiver.
Each side therefore needs its own supply, and they are sized separately.

Two listening strategies are reported, because they differ by ~3 orders of
magnitude in RX energy:

  continuous  the RX front end listens all the time (simple, wasteful)
  scheduled   both sides know the transmission window; RX sleeps outside it
              (needs timekeeping on both sides)

Every consumer is tagged:
  MEASURED  from this sandbox
  TYPICAL   datasheet-class value for the part, not measured here
  CHOICE    a system decision, swept
"""

from __future__ import annotations

import json
import math
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "../results"

# ---------------------------------------------------------------- consumers
# (name, value, unit, source)
RX_FRONTEND_LISTEN_W = 1.0e-6     # TYPICAL: comparator + piezo buffer, always-on
RX_FRONTEND_WAKE_W = 20e-6        # TYPICAL: amp + ADC while actually sampling
MCU_SLEEP_W = 5e-6                # TYPICAL: 1.5 uA @ 3.3 V
MCU_ACTIVE_W = 1.0e-3             # TYPICAL: 300 uA @ 3.3 V
LORA_TX_W = 150e-3                # TYPICAL: SX1262 +14 dBm, 45 mA @ 3.3 V
LORA_RX_W = 18e-3                 # TYPICAL: 5.5 mA @ 3.3 V
TX_DRIVE_VA = 0.046               # MEASURED: 30 Vpp into 2429 ohm, apparent
TX_DRIVE_REAL_W = 1.05e-3         # MEASURED: same, real component at pf 0.023
TX_DRIVE_MATCHED_VA = 1.5e-3      # MODELLED: series-L match, pf -> 1

BURST_S = 50e-3                   # CHOICE: LoRa air time for a small packet
ACTIVE_S = 20e-3                  # CHOICE: MCU awake to frame it
SAMPLE_S = 5e-3                   # CHOICE: RX sampling window
SPY = 365.25 * 86400


def side_energy(interval_s: float, listen: str, matched: bool) -> dict:
    """Per-interval energy for the OUTSIDE (receiver) unit."""
    idle = max(0.0, interval_s - ACTIVE_S - BURST_S - SAMPLE_S)

    if listen == "continuous":
        e_listen = RX_FRONTEND_LISTEN_W * interval_s
    else:                                    # scheduled
        e_listen = RX_FRONTEND_LISTEN_W * (SAMPLE_S + BURST_S)
    e_sample = RX_FRONTEND_WAKE_W * SAMPLE_S
    e_mcu_act = MCU_ACTIVE_W * ACTIVE_S
    e_lora = LORA_TX_W * BURST_S
    e_sleep = MCU_SLEEP_W * idle

    return {
        "listen": e_listen, "sample": e_sample, "mcu_active": e_mcu_act,
        "lora_tx": e_lora, "mcu_sleep": e_sleep,
        "total": e_listen + e_sample + e_mcu_act + e_lora + e_sleep,
    }


def tx_energy(interval_s: float, matched: bool) -> dict:
    """Per-interval energy for the INSIDE (transmitter) unit."""
    va = TX_DRIVE_MATCHED_VA if matched else TX_DRIVE_VA
    # a linear amplifier dissipates roughly the apparent power it sources.
    # a resonant/energy-recovering driver dissipates roughly the real power.
    e_drive = (TX_DRIVE_REAL_W if matched else va) * BURST_S
    e_mcu = MCU_SLEEP_W * max(0.0, interval_s - BURST_S)
    e_mcu_act = MCU_ACTIVE_W * ACTIVE_S
    return {"drive": e_drive, "mcu_sleep": e_mcu,
            "mcu_active": e_mcu_act,
            "total": e_drive + e_mcu + e_mcu_act}


def battery(e_j: float, v: float = 3.0) -> float:
    """mAh at the given rail."""
    return e_j / v / 3.6


def main() -> None:
    data = json.loads((RESULTS / "tstudy_single.json").read_text())
    cand = {r["candidate"]: r for r in data if r.get("ok")}

    print("=" * 80)
    print(" FULL SYSTEM POWER BUDGET — two sides of the lid")
    print("=" * 80)
    print()
    print(" INSIDE (pit):   meter + MCU + piezo TX driver      [supply A]")
    print(" OUTSIDE (lid):  piezo RX + MCU + LoRa              [supply B]")
    print()
    print(" Consumer assumptions (TYPICAL = datasheet class, not measured here):")
    print(f"   RX front end, listening always : {RX_FRONTEND_LISTEN_W*1e6:6.1f} uW")
    print(f"   RX front end, sampling         : {RX_FRONTEND_WAKE_W*1e6:6.1f} uW")
    print(f"   MCU deep sleep                 : {MCU_SLEEP_W*1e6:6.1f} uW")
    print(f"   MCU active                     : {MCU_ACTIVE_W*1e3:6.2f} mW")
    print(f"   LoRa TX +14 dBm                : {LORA_TX_W*1e3:6.0f} mW")
    print(f"   TX drive at 30 Vpp (apparent)  : {TX_DRIVE_VA*1e3:6.2f} mVA")
    print(f"   TX drive at 30 Vpp (real)      : {TX_DRIVE_REAL_W*1e3:6.3f} mW")
    print(f"   TX drive, series-L matched     : {TX_DRIVE_MATCHED_VA*1e3:6.3f} mVA")
    print()

    for name in ("b35", "b15"):
        c = cand.get(name)
        if not c:
            continue
        print("=" * 80)
        print(f" CANDIDATE {name}   IL {c['il_mean']:.1f} dB   "
              f"RX signal {c['v2_mean']*1e3:.2f} mV at 30 Vpp")
        print("=" * 80)

        for listen in ("continuous", "scheduled"):
            for matched in (False, True):
                tag = ("sched" if listen == "scheduled" else "cont ")
                tag += " +L" if matched else " raw"
                print(f"  --- listen={listen}, TX drive "
                      f"{'matched' if matched else 'unmatched'} ---")
                print(f"  {'interval':>9} {'RX E/10y':>11} {'mAh':>8} "
                      f"{'TX E/10y':>11} {'mAh':>8} {'total mAh':>10}")
                for mins in (5, 15, 60, 360):
                    iv = mins * 60.0
                    n = (10 * SPY) / iv
                    rx = side_energy(iv, listen, matched)["total"] * n
                    tx = tx_energy(iv, matched)["total"] * n
                    print(f"  {mins:7.0f}m {rx:10.1f} J {battery(rx):8.1f} "
                          f"{tx:10.1f} J {battery(tx):8.1f} "
                          f"{battery(rx)+battery(tx):10.1f}")
                print()

    # ---- what dominates, at the 15 minute mark
    print("=" * 80)
    print(" BREAKDOWN at a 15-minute interval (b35, scheduled, matched)")
    print("=" * 80)
    iv = 15 * 60.0
    n = (10 * SPY) / iv
    rx = side_energy(iv, "scheduled", True)
    tx = tx_energy(iv, True)
    print(f"  {'consumer':<26} {'per interval':>14} {'10-year mAh':>12} {'share':>7}")
    rows = [("LoRa TX burst", rx["lora_tx"]), ("RX sampling", rx["sample"]),
            ("RX listening", rx["listen"]), ("MCU active", rx["mcu_active"]),
            ("MCU sleep (RX)", rx["mcu_sleep"]),
            ("TX drive", tx["drive"]), ("MCU sleep (TX)", tx["mcu_sleep"])]
    tot = sum(v for _, v in rows)
    for k, v in sorted(rows, key=lambda x: -x[1]):
        print(f"  {k:<26} {v*1e3:11.4f} mJ {battery(v*n):12.1f} "
              f"{100*v/tot:6.1f}%")


if __name__ == "__main__":
    main()
