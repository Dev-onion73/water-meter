#!/usr/bin/env python3
"""sweep_q.py — extract Q, Rm, k from a measured impedance sweep.

The analysis is validated by a self-test that recovers known parameters from
synthetic data (`python3 bvd.py`). Run that first if you change anything here.

Input: a CSV or whitespace file with two columns, frequency (Hz) and
       |Z| (ohm). A header row is auto-detected and skipped.

Usage
    python3 sweep_q.py --csv sweep_35mm_bonded.csv
    python3 sweep_q.py --csv sweep.csv --plot sweep.png
    python3 sweep_q.py --demo            # synthetic data, for a dry run

What it reports
    fs, fp      resonances
    Rm          |Z| at series resonance  (compare with the "100 ohm" spec)
    Q           fs / bandwidth(-3 dB)    <- the number the simulator needs
    k^2, k      from fp and fs

What to do with Q
    The sandbox takes it as `--q`. Q=30 was the standing assumption; the whole
    point of this measurement is to replace it.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

import bvd


def load_csv(path) -> tuple[np.ndarray, np.ndarray]:
    path = Path(path)
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.replace(",", " ").split()
        if len(parts) < 2:
            continue
        try:
            f = float(parts[0])
            z = float(parts[1])
        except ValueError:
            continue                      # header or a units row
        rows.append((f, z))
    if len(rows) < 9:
        raise ValueError(f"{path}: found only {len(rows)} numeric rows; "
                         f"need at least 9")
    arr = np.asarray(rows, float)
    order = np.argsort(arr[:, 0])
    return arr[order, 0], arr[order, 1]


def demo_data(Q: float = 30.0) -> tuple[np.ndarray, np.ndarray]:
    dev = bvd.from_target(Q=Q, fs=10_000.0, C0=8e-9, Rm=100.0)
    f = np.unique(np.concatenate([
        np.linspace(8_500, 9_700, 100),
        np.linspace(9_700, 10_300, 1500),
        np.linspace(10_300, 14_000, 400),
    ]))
    z = np.abs(dev.impedance(f))
    rng = np.random.default_rng(0)
    z = z * (1 + 0.002 * rng.standard_normal(len(z)))   # 0.2 % measurement noise
    return f, z


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--plot", type=Path, default=None)
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    if args.demo:
        f, z = demo_data()
        print("demo mode: synthetic sweep with a known Q = 30\n")
    elif args.csv:
        f, z = load_csv(args.csv)
        print(f"loaded {len(f)} points from {args.csv}\n")
    else:
        ap.error("give --csv or --demo")

    span = (f.min(), f.max())
    print(f"sweep {span[0]:.0f} .. {span[1]:.0f} Hz, "
          f"{len(f)} points, median step {np.median(np.diff(f)):.2f} Hz\n")

    ex = bvd.extract(f, z)
    print("extraction")
    print(ex.summary())

    # framing of the result in the simulator's terms
    print()
    print("what this means for the sandbox")
    if math.isnan(ex.Q):
        print("  Q could not be extracted -- fix the sweep before using this.")
    else:
        print(f"  replace the assumed Q=30 with Q={ex.Q:.0f} :")
        print(f"      python3 one_point.py --n 60 --nz 4 --q {ex.Q:.0f} "
              f"--patch-mm 35 --t-pzt-mm 0.69")
        if ex.Q < 15:
            print("  Q is low: the part is heavily damped by its mounting.")
        elif ex.Q > 200:
            print("  Q is high: expect a narrow band and a strong sensitivity "
                  "to carrier drift.")

    if args.plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(9, 5))
            ax.semilogy(f / 1e3, z, lw=0.8)
            ax.axvline(ex.fs / 1e3, color="C1", ls="--",
                       label=f"fs = {ex.fs/1e3:.3f} kHz")
            if ex.fp and ex.fp > ex.fs:
                ax.axvline(ex.fp / 1e3, color="C2", ls=":",
                           label=f"fp = {ex.fp/1e3:.3f} kHz")
            if not math.isnan(ex.Q):
                ax.set_title(f"|Z| sweep — Q = {ex.Q:.1f}, "
                             f"Rm = {ex.Rm:.0f} ohm")
            ax.set_xlabel("frequency (kHz)")
            ax.set_ylabel("|Z| (ohm)")
            ax.legend()
            ax.grid(alpha=0.3)
            fig.tight_layout()
            fig.savefig(args.plot, dpi=130)
            print(f"\nwrote {args.plot}")
        except ImportError:
            print("\nmatplotlib not available; skipping plot")

    if args.json_out:
        args.json_out.write_text(json.dumps({
            "fs": ex.fs, "fp": ex.fp, "Rm": ex.Rm, "Q": ex.Q,
            "k2": ex.k2, "k": math.sqrt(max(ex.k2, 0)),
            "bandwidth": ex.bandwidth, "n_points": ex.n_points,
            "warnings": ex.warnings,
        }, indent=2))
        print(f"wrote {args.json_out}")

    sys.exit(0 if not math.isnan(ex.Q) else 1)


if __name__ == "__main__":
    main()
