#!/usr/bin/env python3
"""Candidate screening in the 1D FEM.

Only thickness-mode candidates can be screened in 1D. The 35/50 mm benders are
bending-mode and are deliberately not run here; they need 2D/3D.

The atomizer discs are modelled with PZT-4/APC 840 properties as a proxy,
because their actual ceramic grade is not specified. Thickness is chosen to
put the PZT thickness resonance at the catalogue frequency. This is a
screening model, not a validated atomizer model.
"""

import csv
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
import piezo1d_fem as p

CANDIDATES = [
    dict(name="PZT-4_14mm_5.28", r=0.007, f0=5.28e6, t=0.4e-3),
    dict(name="atomizer_20mm_2.40", r=0.010, f0=2.40e6, t=None),
    dict(name="atomizer_25mm_1.77", r=0.0125, f0=1.77e6, t=None),
]

# PZT-4/APC 840 proxy
C33D = p.CE_PZT + p.E_PZT**2 / p.EPS_S
V_PZT = np.sqrt(C33D / p.RHO_PZT)


def set_candidate(c):
    t = c["t"] if c["t"] is not None else V_PZT / (2.0 * c["f0"])
    p.R_PZT = c["r"]
    p.AREA = np.pi * c["r"] ** 2
    p.T_PZT = t
    return t


def run(metal):
    rows = []
    for c in CANDIDATES:
        t = set_candidate(c)
        fmin = 0.6 * c["f0"]
        fmax = 1.4 * c["f0"]
        f, s, z = p.sweep(metal, fmin=fmin, fmax=fmax, n=801,
                          mesh={"pzt1": 4, "pzt2": 4, "epoxy": 2, metal["name"]: 40})
        db = 20.0 * np.log10(np.maximum(np.abs(s), 1e-300))
        m = p.metrics(f, db)
        print(f"{metal['name']:10s} {c['name']:20s} t={t*1e3:.3f} mm "
              f"peak={m['peak_f']/1e6:.4f} MHz BW={m['bw']/1e3:.1f} kHz "
              f"S21={m['peak_db']:.2f} dB minReZ={z.real.min():.3f}")
        rows.append([metal["name"], c["name"], c["r"], t, c["f0"],
                     m["peak_f"], m["bw"], m["peak_db"], z.real.min()])
    return rows


def main():
    outdir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(outdir, exist_ok=True)
    all_rows = []
    for metal in (p.ALUMINIUM, p.STEEL):
        all_rows += run(metal)
    with open(os.path.join(outdir, "candidate1d_summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["metal", "candidate", "radius_m", "thickness_m", "catalogue_f0_hz",
                    "peak_hz", "bw_hz", "peak_s21_db", "min_re_zin"])
        w.writerows(all_rows)
    print("saved", os.path.join(outdir, "candidate1d_summary.csv"))
    print("35/50 mm benders: not run in 1D; bending mode requires 2D/3D.")


if __name__ == "__main__":
    main()
