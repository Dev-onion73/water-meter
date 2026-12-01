#!/usr/bin/env python3
"""Diagnostic campaign: the same b35 stack on a 240 mm coupon."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

from run_mesh import BANDS, summarize, run_band

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
CAMP = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--mem-gb", type=float, default=8.0)
    ap.add_argument("--timeout-s", type=float, default=7200.0)
    ap.add_argument("--bands", nargs="+", default=list(BANDS), choices=list(BANDS))
    args = ap.parse_args()
    (CAMP / "logs").mkdir(parents=True, exist_ok=True)
    (CAMP / "results").mkdir(parents=True, exist_ok=True)
    results = {}
    for band in args.bands:
        print(f"[240 mm n={args.n}] starting {band}", flush=True)
        results[band] = run_band(
            args.n, band, BANDS[band], args.mem_gb, args.timeout_s,
            threads=args.threads, plate_mm=240.0, campaign=CAMP,
        )
        print(f"[240 mm n={args.n}] finished {band}: "
              f"IL {results[band]['il_mean']:.3f} dB", flush=True)
    summary = summarize(args.n, results)
    summary["plate_mm"] = 240.0
    (CAMP / "results" / f"summary_n{args.n}.json").write_text(
        json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
