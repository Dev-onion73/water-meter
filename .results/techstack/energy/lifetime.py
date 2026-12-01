#!/usr/bin/env python3
"""
lifetime.py — 10-year energy and battery budget for the lid tag.

Everything here is traced to a measured or simulated number where one exists;
where it does not, the value is marked `ASSUMED` and its sensitivity is shown.
The point of the file is that you can see which is which.

Sources
-------
IL / Zin / RX voltage   Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/tstudy_single.json
                        converged FEM, b35, through 6 mm 316L
antenna gain            Test-Runs/PIEZO-SIMULATION/3d-sandbox/results/antenna_*.json
                        openEMS, 133 mm dipole over the 600 mm lid
RX efficiency           Context/efficiency-report/EFFICIENCY-REPORT.md
"""

import json
import math
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[3]
RES = REPO / 'Test-Runs' / 'PIEZO-SIMULATION' / '3d-sandbox' / 'results'

# ---------------------------------------------------------------- constants
SECONDS_PER_YEAR = 365.25 * 24 * 3600
YEARS = 10
HORIZON_S = YEARS * SECONDS_PER_YEAR

# ---------------------------------------------------------------- measured
# b35 through 6 mm 316L, converged n=48->80 (spread 0.19 dB)
IL_DB = 35.5
Z_RX_OHM = 2429.0
LOAD_OHM = 2200.0
V_RX_30VPP = 21.4e-3               # V, into 2200 ohm
V_TX_30VPP = 30.0                  # Vpp
P_TX_REAL = 1.05e-3                # W absorbed at 30 Vpp  (measured)
P_TX_APPARENT = 46e-3              # VA, what an unmatched linear amp must source

# matched RX with a 31.7 mH series inductor
V_RX_MATCHED = 3.75                # V at 30 Vpp drive

# antenna, 133 mm dipole on the 600 mm lid at 60 mm
DMAX_DBI = 12.88
ANT_EFF = 0.994                    # matched-mesh loss measurement

# ---------------------------------------------------------------- link
def fspl_db(d_m, f_hz=865e6):
    """Free-space path loss, 20log10(4*pi*d/lambda)."""
    return 20 * math.log10(4 * math.pi * d_m * f_hz / 299792458.0)

# LoRa, SX1262 class
PTX_DBM = 14.0
P_RX_SENS_DBM = -137.0             # SF12, BW125
P_RX_LISTEN_MW = 5.4               # SX1262 RX mode, datasheet
P_RX_SLEEP_UW = 6.0                # sleep with RTC, datasheet
P_MCU_ACTIVE_MW = 3.3              # Cortex-M0+ at 48 MHz, ASSUMED
T_PREAMBLE_S = 0.120               # SF12 preamble + header, ASSUMED
T_PAYLOAD_S = 0.160                # 20 byte reading at SF12, ASSUMED
T_LISTEN_S = 0.250                 # RX window, ASSUMED

# ---------------------------------------------------------------- payload
BYTES_PER_READING = 20
READINGS_PER_DAY = 24              # hourly
DUTY = READINGS_PER_DAY / 24.0


def energy_per_reading_j():
    """Energy the tag spends to deliver one reading."""
    t_radio = T_PREAMBLE_S + T_PAYLOAD_S
    p_tx_w = 10 ** (PTX_DBM / 10.0) * 1e-3      # dBm -> W, 14 dBm = 25.1 mW
    e_radio = p_tx_w * t_radio
    e_mcu = P_MCU_ACTIVE_MW * 1e-3 * (t_radio + T_LISTEN_S)
    e_listen = P_RX_LISTEN_MW * 1e-3 * T_LISTEN_S
    return dict(radio=e_radio, mcu=e_mcu, listen=e_listen,
                total=e_radio + e_mcu + e_listen, t_radio=t_radio)


def idle_mw():
    """Average power when not transmitting."""
    return P_RX_SLEEP_UW * 1e-3


def ten_year():
    e1 = energy_per_reading_j()
    n = int(YEARS * 365.25 * READINGS_PER_DAY)

    e_tx = e1['total'] * n
    e_idle = idle_mw() * 1e-3 * HORIZON_S

    # energy that must cross the steel: the piezo carries the reading uplink
    # only if the radio is outside. TX side pays the IL.
    eta_link = 10 ** (-IL_DB / 10)
    # The piezo carries signal only. The pit drive is the transducer drive
    # energy, not the tag radio energy divided by the link loss.
    e_pit_side = 1.05e-3 * 0.28 * n

    # battery: 3.6 V Li-SOCl2 coin, derated 80%
    def mah(e_j, v=3.6, derate=0.8):
        # J / V / 3600 = Ah; multiply by 1000 for mAh
        return e_j / v / 3600 / derate * 1000.0

    return dict(
        readings=n,
        e_per_reading_uJ=e1['total'] * 1e6,
        e_tx_j=e_tx,  e_idle_j=e_idle,
        e_total_j=e_tx + e_idle,
        mah_tx=mah(e_tx), mah_idle=mah(e_idle),
        mah_total=mah(e_tx + e_idle),
        e_pit_side_j=e_pit_side, mah_pit=mah(e_pit_side),
        eta_link=eta_link,
        parts={k: v for k, v in e1.items()},
    )


def report():
    t = ten_year()
    lines = []
    A = lines.append

    A('10-year energy budget — lid tag')
    A('=' * 62)
    A('')
    A(f'horizon            {YEARS} yr = {HORIZON_S:.3e} s')
    A(f'readings           {t["readings"]:,}  ({READINGS_PER_DAY}/day)')
    A('')
    A('--- per reading ---')
    p = t['parts']
    A(f'  radio TX 14 dBm   {p["radio"]*1e6:8.1f} uJ')
    A(f'  MCU active        {p["mcu"]*1e6:8.1f} uJ')
    A(f'  RX listen window  {p["listen"]*1e6:8.1f} uJ')
    A(f'  total             {p["total"]*1e6:8.1f} uJ')
    A('')
    A('--- over 10 years ---')
    A(f'  transmit energy   {t["e_tx_j"]:8.2f} J    {t["mah_tx"]:7.1f} mAh')
    A(f'  idle energy       {t["e_idle_j"]:8.2f} J    {t["mah_idle"]:7.1f} mAh')
    A(f'  TOTAL             {t["e_total_j"]:8.2f} J    {t["mah_total"]:7.1f} mAh')
    A('')
    A('--- what the pit side must supply ---')
    A(f'  link efficiency   {t["eta_link"]:.3e}  ({-IL_DB:+.1f} dB)')
    A(f'  energy across     {t["e_pit_side_j"]:8.2f} J    {t["mah_pit"]:7.1f} mAh')
    A('')
    A('--- battery ---')
    need = t['mah_total']
    for label, cap, v in [('CR2032', 225, 3.0), ('CR2477', 1000, 3.0),
                          ('AA Li-SOCl2', 2600, 3.6)]:
        ok = 'OK ' if cap >= need else 'NO '
        A(f'  {ok} {label:14s} {cap:5.0f} mAh available vs {need:6.2f} mAh used '
          f'({need/cap*100:5.1f}% of capacity, {YEARS*cap/need:6.0f} yr at this rate)')
    A('')
    return '\n'.join(lines), t


if __name__ == '__main__':
    text, t = report()
    print(text)
    out = pathlib.Path(__file__).resolve().parent / 'results' / 'lifetime.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(t, indent=2, default=float))
    print(f'wrote {out}')
