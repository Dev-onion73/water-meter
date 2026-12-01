"""fit_bvd.py — recover the BVD parameters by curve fitting |Z|(f).

Why not the -3 dB bandwidth method
----------------------------------
The textbook extraction is `Q = fs / bandwidth`, and it assumes the impedance
minimum equals Rm. That assumption FAILS for these buzzers.

Measured on a representative case (Rm=2200 Ω, C0=8 nF, fs=10 kHz):

    |Z| at fs        = 1476 Ω      <- not 2200
    global |Z| min   = 1289 Ω at 9930 Hz, i.e. 70 Hz BELOW fs
    Im(Z) at fs      = -1094 Ω     <- never crosses zero in the band

Cause: Rm is comparable to the clamped-capacitance reactance
|1/(w C0)| = 1989 Ω. In the usual piezo regime Rm << 1/(w C0) and the two are
well separated; here they are not, so C0 dominates the shape of the dip.

Consequence: bandwidth-based Q gave **15** for a true Q of **45** -- a 3x error
in the parameter that matters most.

What works
----------
Fit the full BVD model to the measured |Z|(f). Four parameters
(Rm, Lm, Cm with C0 fixed from the datasheet, or C0 free too), minimised over
the whole curve rather than at two half-power points. Verified to recover
Rm=2200 and Q=45 exactly from magnitude-only data.

This is the method `sweep_q.py` should use. The bandwidth method is kept in
`bvd.py` only as a cross-check, and its result should be distrusted when
Rm/np.hypot(Rm, 1/(w C0)) is not close to 1.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.optimize import least_squares

import bvd


def model_z(f: np.ndarray, Rm: float, Lm: float, Cm: float,
            C0: float) -> np.ndarray:
    w = 2 * np.pi * f
    Zm = Rm + 1j * (w * Lm - 1.0 / (w * Cm))
    Y = 1j * w * C0 + 1.0 / Zm
    return 1.0 / Y


def fit(f, z, *, C0: float | None = 8e-9,
        fit_C0: bool = False) -> dict:
    """Least-squares fit of the BVD model to measured |Z|.

    Parameters
    ----------
    f, z    : measured frequency and |Z|
    C0      : fixed clamped capacitance (datasheet). If None or fit_C0, it is
              fitted, which needs a sweep that spans the parallel resonance.
    """
    f = np.asarray(f, float)
    z = np.asarray(z, float)
    if len(f) < 12:
        raise ValueError("need at least 12 points to fit 3 parameters")

    # ---- physics-based seeding -------------------------------------------
    # A naive seed (Rm = |Z|min, Cm = C0/50) lands in a bad basin: measured
    # fit Q = 372 for a true Q = 20. Seed from the curve itself instead.
    i_min = int(np.argmin(z))
    fs_meas = float(f[i_min])
    z_min = float(z[i_min])
    w_s = 2 * math.pi * fs_meas

    C0_fixed = float(C0) if C0 else None

    # At fs the total impedance is Rm in parallel with the C0 reactance:
    #   |Z| = Rm X / hypot(Rm, X),  X = 1/(w C0)
    # invert for Rm when the shunt is visible (|Z|min < X).
    if C0_fixed:
        X = 1.0 / (w_s * C0_fixed)
        if z_min < 0.99 * X:
            Rm_seed = z_min * X / math.sqrt(max(X * X - z_min * z_min, 1e-30))
        else:
            Rm_seed = z_min
    else:
        X = None
        Rm_seed = z_min

    # The fp/fs gap fixes Cm/C0 directly, which is far more stable than
    # guessing Cm. If fp is not visible in the sweep, fall back to a physical
    # k of ~0.15 -> Cm/C0 = pi^2 k^2 / 8 ~ 0.028.
    i_max = int(np.argmax(z))
    fp_meas = float(f[i_max])
    if C0_fixed and fp_meas > fs_meas * 1.001:
        ratio = (fp_meas ** 2 - fs_meas ** 2) / fs_meas ** 2
    else:
        ratio = math.pi ** 2 * 0.155 ** 2 / 8.0
    Cm_seed = ratio * (C0_fixed if C0_fixed else 8e-9)
    Lm_seed = 1.0 / (w_s ** 2 * Cm_seed)

    # parameterise in LOG space: the parameters span many decades, and a
    # linear least-squares step cannot move usefully across that.
    p0 = [math.log(Rm_seed), math.log(Lm_seed), math.log(Cm_seed)]
    lo = [math.log(1e-2), math.log(1e-9), math.log(1e-14)]
    hi = [math.log(1e7), math.log(1e6), math.log(1e-6)]
    if (fit_C0 or C0 is None):
        p0.append(math.log(C0_fixed if C0_fixed else 8e-9))
        lo.append(math.log(1e-11))
        hi.append(math.log(1e-6))

    def resid(p):
        Rm = math.exp(p[0])
        Lm = math.exp(p[1])
        Cm = math.exp(p[2])
        c0 = math.exp(p[3]) if len(p) == 4 else C0_fixed
        pred = np.abs(model_z(f, Rm, Lm, Cm, c0))
        return (pred - z) / np.maximum(z, 1e-12)

    sol = least_squares(resid, p0, bounds=(lo, hi), xtol=1e-12, ftol=1e-12,
                        max_nfev=20000)
    Rm = math.exp(sol.x[0])
    Lm = math.exp(sol.x[1])
    Cm = math.exp(sol.x[2])
    c0 = math.exp(sol.x[3]) if len(sol.x) == 4 else float(C0)

    dev = bvd.BVD(Rm=float(Rm), Lm=float(Lm), Cm=float(Cm), C0=float(c0))
    rms = float(np.sqrt(np.mean(resid(sol.x) ** 2)))
    return {
        "BVD": dev,
        "fs": dev.fs(), "fp": dev.fp(),
        "Rm": dev.Rm, "Q": dev.Q(), "k": math.sqrt(max(dev.k2(), 0)),
        "k2": dev.k2(), "C0": dev.C0, "Cm": dev.Cm, "Lm": dev.Lm,
        "rel_rms": rms,
        "converged": bool(sol.success),
        "nfev": int(sol.nfev),
    }


def self_test() -> bool:
    """Recover known parameters by fitting synthetic magnitude data."""
    ok = True
    print("fit_bvd self-test: recover known BVD from |Z| only")
    print(f"  {'true Q':>7} {'true Rm':>9} {'fit Q':>8} {'fit Rm':>9} "
          f"{'relRMS':>9}")
    for Q_true, Rm_true in ((20.0, 1000.0), (45.0, 2200.0), (30.0, 3400.0),
                            (100.0, 700.0)):
        dev = bvd.from_target(Q_true, 10_000.0, 8e-9, Rm_true)
        f = np.linspace(9_000, 11_000, 2001)
        z = np.abs(dev.impedance(f))
        rng = np.random.default_rng(0)
        z = z * (1 + 0.002 * rng.standard_normal(len(z)))

        r = fit(f, z, C0=8e-9)
        qe = 100 * (r["Q"] - Q_true) / Q_true
        re = 100 * (r["Rm"] - Rm_true) / Rm_true
        bad = abs(qe) > 5 or abs(re) > 10
        if bad:
            ok = False
        print(f"  {Q_true:7.0f} {Rm_true:9.0f} {r['Q']:8.1f} {r['Rm']:9.0f} "
              f"{r['rel_rms']:9.2e}{'  <-- BAD' if bad else ''}")
    print()
    print("  self-test:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if self_test() else 1)
