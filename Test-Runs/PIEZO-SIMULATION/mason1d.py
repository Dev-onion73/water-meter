#!/usr/bin/env python3
"""1D Mason / three-port benchmark for the PZT-4 3 mm metal stack.

This is a simulation only. It does not include the 200 mm loop antenna,
matching network, cable, or receiver. The absolute S21 is therefore not the
paper's 77.75 dB system insertion loss; the centre frequency and bandwidth are
the useful first checks.
"""

import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Constants and PZT-4 / APC 840 properties
# ---------------------------------------------------------------------------
EPS0 = 8.8541878128e-12
RHO_PZT = 7600.0
C33E = 6.8e10
KT = 1275.0
K33 = 0.72
D33 = 290e-12
T_PZT = 0.4e-3
R_PZT = 0.014 / 2.0
AREA = np.pi * R_PZT**2

EPS_T = KT * EPS0
EPS_S = EPS_T * (1.0 - K33**2)
E33 = D33 * C33E
C33D = C33E + E33**2 / EPS_S
V_PZT = np.sqrt(C33D / RHO_PZT)
H33 = E33 / EPS_S
C0 = EPS_S * AREA / T_PZT
Z_PZT = RHO_PZT * V_PZT * AREA
QM = 500.0

# ---------------------------------------------------------------------------
# Layer properties
# ---------------------------------------------------------------------------
EPOXY = dict(name="epoxy", rho=1100.0, c=2500.0, t=30e-6, alpha=0.0)
STEEL = dict(name="steel", rho=7850.0, c=5900.0, t=3e-3, alpha=0.0)
ALUMINIUM = dict(name="aluminium", rho=2700.0, c=6300.0, t=3e-3, alpha=0.0)


def layer_abcd(layer, f):
    """ABCD matrix mapping [F_left, v_left] to [F_right, v_right]."""
    omega = 2.0 * np.pi * f
    k = omega / layer["c"] - 1j * layer["alpha"]
    z = layer["rho"] * layer["c"] * AREA
    kd = k * layer["t"]
    c = np.cos(kd)
    s = np.sin(kd)
    return np.array([[c, 1j * z * s],
                     [1j * s / z, c]], dtype=complex)


def stack_matrix(layers, f):
    m = np.eye(2, dtype=complex)
    for layer in layers:
        m = m @ layer_abcd(layer, f)
    return m


def solve_case(f, metal):
    """Solve the two-PZT / epoxy / metal / epoxy / PZT system."""
    omega = 2.0 * np.pi * f
    # PZT acoustic port coefficients
    kp = omega / V_PZT * (1.0 - 1j / (2.0 * QM))
    zc = Z_PZT / np.tan(kp * T_PZT)
    zs = Z_PZT / np.sin(kp * T_PZT)
    hw_f = H33 / omega
    hw_v = -H33 / omega
    zc0 = 1.0 / (1j * omega * C0)

    # Sign convention chosen by a passivity check on a single air-backed PZT
    # and on the two-PZT network. These signs are a numerical convention, not
    # an additional physical claim.
    sF1, sV1 = -1.0, -1.0
    sF2, sV2 = -1.0, -1.0
    inv1, inv2 = -1.0, -1.0
    sS, sL = 1.0, -1.0

    # Elastic stack between the two PZT inner faces.
    m = stack_matrix([EPOXY, metal, EPOXY], f)
    m11, m12 = m[0, 0], m[0, 1]
    m21, m22 = m[1, 0], m[1, 1]

    # Unknowns: v1, va, Fa, I1, V1, vb, v2, Fb, I2, V2
    A = np.zeros((10, 10), dtype=complex)
    b = np.zeros(10, dtype=complex)

    # PZT 1: air-backed port 1 (F1=0), stack port 2 (Fa, va)
    A[0, 0] = zc
    A[0, 1] = zs
    A[0, 2] = -1.0
    A[0, 3] = sF1 * hw_f

    A[1, 0] = -zs
    A[1, 1] = -zc
    A[1, 2] = 1.0
    A[1, 3] = -sF1 * hw_f

    A[2, 0] = sV1 * hw_v
    A[2, 1] = sV1 * hw_v
    A[2, 3] = -zc0
    A[2, 4] = 1.0

    # PZT 2: stack port 1 (Fb, vb), air-backed port 2 (F2=0)
    A[3, 5] = -zc
    A[3, 6] = -zs
    A[3, 7] = 1.0
    A[3, 8] = -sF2 * hw_f

    A[4, 5] = zs
    A[4, 6] = zc
    A[4, 8] = sF2 * hw_f

    A[5, 5] = sV2 * hw_v
    A[5, 6] = sV2 * hw_v
    A[5, 8] = -zc0
    A[5, 9] = 1.0

    # Stack: PZT 1 port 2 is defined into the plate, opposite to the
    # stack's positive-to-the-right convention.
    A[6, 2] = inv1
    A[6, 5] = -m12 * inv2
    A[6, 7] = -m11 * inv2

    A[7, 1] = inv1
    A[7, 5] = -m22 * inv2
    A[7, 7] = -m21 * inv2

    # Source and load
    rs = 50.0
    rl = 50.0
    A[8, 3] = sS * rs
    A[8, 4] = 1.0
    b[8] = 1.0  # 1 V source

    A[9, 8] = sL * rl
    A[9, 9] = 1.0

    x = np.linalg.solve(A, b)
    v2 = x[9]
    v1 = x[4]
    i1 = x[3]
    s21 = 20.0 * np.log10(max(abs(2.0 * v2), 1e-300))
    zin = v1 / i1 if abs(i1) > 0 else np.nan
    return s21, zin, x


def sweep(metal, fmin=4.5e6, fmax=6.0e6, n=2001):
    freqs = np.linspace(fmin, fmax, n)
    s21 = np.empty_like(freqs)
    zin = np.empty_like(freqs, dtype=complex)
    for i, f in enumerate(freqs):
        s21[i], zin[i], _ = solve_case(f, metal)
    return freqs, s21, zin


def metrics(freqs, s21):
    idx = int(np.argmax(s21))
    peak_f = freqs[idx]
    peak_db = s21[idx]
    target = peak_db - 3.0
    # find contiguous -3 dB region around the peak
    left = idx
    while left > 0 and s21[left] > target:
        left -= 1
    right = idx
    while right < len(s21) - 1 and s21[right] > target:
        right += 1
    f_lo = np.interp(target, [s21[left], s21[left + 1]], [freqs[left], freqs[left + 1]]) if s21[left] < target else freqs[left]
    f_hi = np.interp(target, [s21[right], s21[right - 1]], [freqs[right], freqs[right - 1]]) if s21[right] < target else freqs[right]
    return dict(peak_f=peak_f, peak_db=peak_db, f_lo=f_lo, f_hi=f_hi,
                bw=f_hi - f_lo, q=peak_f / max(f_hi - f_lo, 1e-9))


def main():
    outdir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(outdir, exist_ok=True)
    all_rows = []
    for metal in (STEEL, ALUMINIUM):
        freqs, s21, zin = sweep(metal)
        m = metrics(freqs, s21)
        print(f"{metal['name']}: peak={m['peak_f']/1e6:.4f} MHz, "
              f"peak S21={m['peak_db']:.2f} dB, BW={m['bw']/1e3:.1f} kHz, "
              f"Q={m['q']:.1f}")
        path = os.path.join(outdir, f"benchmark_{metal['name']}.csv")
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["freq_hz", "s21_db", "zin_real", "zin_imag"])
            for f, s, z in zip(freqs, s21, zin):
                w.writerow([f"{f:.6e}", f"{s:.8f}", f"{z.real:.8f}", f"{z.imag:.8f}"])
        all_rows.append((metal["name"], m))
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.plot(freqs / 1e6, s21, lw=1.6)
        ax.axvline(5.28, color="0.5", ls="--", lw=1, label="paper 5.28 MHz")
        ax.set_xlabel("frequency (MHz)")
        ax.set_ylabel("|S21| (dB)")
        ax.set_title(f"1D PZT-4 / 3 mm {metal['name']} / PZT-4")
        ax.grid(True, alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"benchmark_{metal['name']}.png"), dpi=160)
        plt.close(fig)

    with open(os.path.join(outdir, "benchmark_summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["metal", "peak_f_hz", "peak_s21_db", "f_lo_hz", "f_hi_hz", "bw_hz", "q"])
        for name, m in all_rows:
            w.writerow([name, f"{m['peak_f']:.6e}", f"{m['peak_db']:.6f}",
                        f"{m['f_lo']:.6e}", f"{m['f_hi']:.6e}", f"{m['bw']:.6e}", f"{m['q']:.6f}"])


if __name__ == "__main__":
    main()
