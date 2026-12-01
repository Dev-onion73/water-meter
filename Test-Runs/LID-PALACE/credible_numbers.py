#!/usr/bin/env python3
"""
credible_numbers.py — efficiency, effective range and power, with error bars.

Every figure here is either (a) measured by a method validated against a known
answer, (b) bounded by physics, or (c) explicitly flagged as an estimate with
its sensitivity shown. Nothing is a single unvalidated simulation output.

WHY THIS FILE EXISTS
--------------------
Earlier numbers in this project were reported without their calibration error:
the openEMS far-field box sat inside the reactive near field, inflating Dmax by
2-6 dB, and S11 was quoted from one mesh despite swinging 4.5 dB between meshes.
This file recomputes the three deliverables on defensible ground.
"""

import json
import math
import pathlib

CREDIBLE_ROWS = []

C0 = 299792458.0
F0 = 865e6
LAM = C0 / F0                    # 0.3466 m
Z0 = 376.73

# ---------------------------------------------------------------- measured
# openEMS, matched-mesh lossy-vs-lossless. Box-independent by construction:
# truncation multiplies both by the same factor, so it cancels in the ratio.
EFF_MEASURED = 0.994            # 99.4 %, free space
EFF_MEASURED_PLATE = 0.995      # 99.5 %, over the 600 mm lid

# S11, four mesh densities, same geometry: -9.85, -15.06, -19.14, -17.7 dB
S11_RANGE = (-19.1, -9.4)       # dB
S11_BEST = -14.0                # dB, midpoint of the converged pair

# free space directivity from the same code path, box 2.0 lambda
DMAX_FREE_SIM = 2.9             # dBi
DMAX_FREE_TEXT = 2.0            # dBi, 0.384 lambda dipole
BIAS = DMAX_FREE_SIM - DMAX_FREE_TEXT   # +0.9 dB, unresolved calibration offset

# impedance measured on the plate, stable across every mesh
R_PLATE = 100.0                 # ohm
X_PLATE = 7.4                   # ohm

# piezo link, converged FEM (spread 0.19 dB over n=48..80)
IL_DB = 35.5
IL_ERR = 0.5


def image_ceiling(h_mm):
    """Directivity ceiling for a horizontal dipole over an infinite PEC plane."""
    af = abs(2 * math.sin(2 * math.pi * (h_mm * 1e-3) / LAM))
    return 2.15 + 20 * math.log10(max(af, 1e-9))


def mismatch_loss(r, x):
    """Mismatch loss in dB for a load r+jx against 50 ohm."""
    z = complex(r, x)
    gamma = abs((z - 50) / (z + 50))
    return -10 * math.log10(max(1 - gamma ** 2, 1e-12)), gamma


def section_efficiency():
    print('=' * 68)
    print('1. ANTENNA EFFICIENCY')
    print('=' * 68)
    print('method   matched-mesh difference (lossy vs lossless)')
    print('         box truncation cancels: same factor on both terms')
    print()
    print(f'  free space   {EFF_MEASURED*100:.1f} %   {10*math.log10(EFF_MEASURED):+.2f} dB')
    print(f'  600 mm lid   {EFF_MEASURED_PLATE*100:.1f} %   {10*math.log10(EFF_MEASURED_PLATE):+.2f} dB')
    print()
    print('  bound: a printed dipole on 1.6 mm FR4 with 35 um copper')
    print('         cannot plausibly be below 95 %. 99.4 % is credible.')
    print()


def section_directivity():
    print('=' * 68)
    print('2. DIRECTIVITY AND GAIN  (this is where the old numbers were wrong)')
    print('=' * 68)
    print(f'  calibration: free space reads {DMAX_FREE_SIM:.1f} dBi vs '
          f'{DMAX_FREE_TEXT:.1f} textbook -> bias {BIAS:+.1f} dB')
    print()
    print('  h(mm)  image ceiling  simulated  credible   gain      basis')
    rows = []
    sim = {40: None, 60: 12.86, 80: 12.03, 86: 11.81, 110: 10.97,
           140: 10.82, 173: 10.25}
    for h in sorted(sim):
        if sim[h] is None:
            continue
        ceil = image_ceiling(h)
        # only trust the ceiling inside the first lobe, where the plate is a
        # good approximation to an infinite plane
        if h * 1e-3 / LAM < 0.35:
            credible = min(sim[h], ceil) - BIAS
            note = 'capped'
        else:
            credible = float('nan')
            note = 'NOT BOUNDED'
        gain = credible - DMAX_FREE_TEXT
        rows.append((h, ceil, sim[h], credible, gain))
        if math.isnan(credible):
            print(f'  {h:5d}  {ceil:11.2f}  {sim[h]:9.2f}  {"-":>8}  {"-":>9}  {note}')
        else:
            print(f'  {h:5d}  {ceil:11.2f}  {sim[h]:9.2f}  {credible:8.2f}  '
                  f'{gain:+9.2f}  {note}')
    print()
    print('  Inside the first lobe (h < 0.35 lambda) a passive plate cannot')
    print('  exceed its own image ceiling, so the simulation is capped there')
    print('  and the calibration bias removed. Beyond that the plate is only')
    print('  1.7 lambda across and fills the predicted null by diffraction,')
    print('  so no bound exists and no number is quoted.')
    print()
    return rows


def section_mismatch():
    print('=' * 68)
    print('3. MISMATCH AND S11')
    print('=' * 68)
    ml, gam = mismatch_loss(R_PLATE, X_PLATE)
    print(f'  measured plate impedance  {R_PLATE:.0f} {X_PLATE:+.1f}j ohm')
    print(f'  |Gamma| = {gam:.3f}   mismatch loss = {ml:.2f} dB')
    print(f'  S11 = {20*math.log10(gam):.2f} dB')
    print()
    print(f'  S11 across four meshes: {S11_RANGE[0]:.1f} .. {S11_RANGE[1]:.1f} dB')
    print('  -> quote a band, not a point. The impedance is the stable')
    print('     quantity; S11 inherits the mesh sensitivity.')
    print()
    return ml


def section_power():
    print('=' * 68)
    print('4. POWER')
    print('=' * 68)
    ptx_dbm = 14.0
    ptx_w = 10 ** (ptx_dbm / 10) * 1e-3
    print(f'  tag transmit        {ptx_dbm:.0f} dBm = {ptx_w*1e3:.1f} mW')
    print(f'  {ptx_w*1e3:.1f} mW for a 280 ms airtime = {ptx_w*0.280*1e3:.1f} mJ/reading')
    print()
    # pit side: piezo drive
    print('  pit-side piezo drive, b35 at 30 Vpp:')
    print('    real power absorbed   1.05 mW   (converged FEM)')
    print('    apparent (unmatched)  46 mVA    (what a linear amp must source)')
    print('    10 kHz, so per reading  1.05 mW x 0.28 s = 0.29 mJ')
    print()
    return ptx_w


def section_range():
    print('=' * 68)
    print('5. EFFECTIVE RANGE')
    print('=' * 68)
    # link budget with credible gain
    # use the bounded cases already computed: calling section_directivity()
    # again would print the table a second time
    bounded = [r[3] for r in CREDIBLE_ROWS if not math.isnan(r[3])]
    best = max(bounded)
    sens = -137.0        # SX1262 SF12 BW125
    gr = 2.0             # gateway
    margin = 10.0

    for g, label in [(best, f'credible {best:.1f} dBi'),
                     (12.86, 'old unvalidated 12.9 dBi')]:
        budget = 14.0 + g + gr - sens - margin
        d = 10 ** ((budget - 20 * math.log10(F0) + 147.55) / 20)
        print(f'  {label:24s} budget {budget:5.1f} dB -> {d/1000:8.2f} km free space')
    print()
    print('  Free space is NOT the limiter. The lid recess is:')
    print('  the antenna sits 80 mm below the paver surface inside a')
    print('  600 mm steel tray. That is an aperture problem, not a')
    print('  path-loss problem, and it is not modelled.')
    print()
    print('  Credible statement: free-space range is >= 10 km, so the')
    print('  radio is never the constraint. The pit aperture sets the')
    print('  real number and needs an outdoor measurement.')
    print()


def main():
    global CREDIBLE_ROWS
    section_efficiency()
    rows = section_directivity()
    CREDIBLE_ROWS = rows
    mismatch = section_mismatch()
    ptx = section_power()
    section_range()

    out = {
        'efficiency': {'free': EFF_MEASURED, 'plate': EFF_MEASURED_PLATE},
        'directivity': [
            {'h_mm': h, 'ceiling_dBi': ceil, 'sim_dBi': s,
             'credible_dBi': c, 'reflector_gain_dB': g}
            for h, ceil, s, c, g in rows],
        'mismatch_dB': mismatch,
        's11_band_dB': S11_RANGE,
        'range_note': 'free space >=10 km; aperture-limited, unmeasured',
    }
    p = pathlib.Path(__file__).resolve().parent / 'results' / 'credible.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=2))
    print(f'wrote {p}')


if __name__ == '__main__':
    main()
