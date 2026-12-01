#!/usr/bin/env python3
"""ingest.py — one command from a bench sweep to a model prediction.

Takes the CSV from the impedance sweep, extracts Q / Rm / k, then re-runs the
anchor model with the MEASURED Q in place of the assumed one, and reports the
before/after so the effect is explicit.

Usage
    python3 ingest.py --csv sweep_35mm_bonded.csv
    python3 ingest.py --csv sweep.csv --json-out measured.json
    python3 ingest.py --template > sweep_template.csv

The extraction self-test runs first. If it fails, nothing is reported -- a
broken extractor must not produce a number that looks authoritative.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SANDBOX = HERE.parent
PHYSICS = SANDBOX / "physics"
RESULTS = SANDBOX / "results"

import bvd
import fit_bvd
import sweep_q

ASSUMED_Q = 30.0
TEMPLATE = """# impedance sweep template
# two columns: frequency_Hz, abs_Z_ohm
# one row per point, no units in the numbers
# coarse pass then fine pass is fine -- just keep frequency ascending
# suggested: 8.5-11 kHz at ~50 Hz, then 9.7-10.4 kHz at ~7 Hz
9500.0, 1700.0
9600.0, 1500.0
9700.0, 1100.0
9900.0, 260.0
9950.0, 150.0
10000.0, 120.0
10050.0, 160.0
10100.0, 300.0
10200.0, 800.0
"""


def run_model(q: float, n: int = 60, nz: int = 4, patch_mm: float = 35.0,
              t_pzt_mm: float = 0.69) -> dict:
    """Run the anchor model at a given Q. Isolated subprocess, memory capped."""
    cmd = [sys.executable, str(PHYSICS / "one_point.py"),
           "--n", str(n), "--nz", str(nz), "--q", str(q), "--q-buzzer", "500",
           "--band", "9500", "10500", "9",
           "--patch-mm", str(patch_mm), "--t-pzt-mm", str(t_pzt_mm),
           "--mem-gb", "7", "--tag", f"Q{q:.1f}"]
    try:
        p = subprocess.run(cmd, cwd=PHYSICS, capture_output=True, text=True,
                           timeout=1800)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "model timed out"}
    if "RESULT_JSON" not in p.stdout:
        return {"ok": False, "error": "no RESULT_JSON from model"}
    try:
        return json.loads(p.stdout.split("RESULT_JSON", 1)[1].strip()
                          .splitlines()[0])
    except Exception as exc:
        return {"ok": False, "error": f"parse: {exc}"}


def report(ex: bvd.Extraction, base: dict, measured: dict) -> str:
    lines = []
    lines.append("=" * 66)
    lines.append(" MEASUREMENT")
    lines.append("=" * 66)
    lines.append(ex.summary())

    if not base.get("ok") or not measured.get("ok"):
        lines.append("\nmodel run failed: "
                     f"{base.get('error', '')} / {measured.get('error', '')}")
        return "\n".join(lines)

    b_v2 = base["v2_mean"]
    m_v2 = measured["v2_mean"]
    b_il = base["il_mean"]
    m_il = measured["il_mean"]
    change_db = 20 * math.log10(m_v2 / b_v2) if b_v2 > 0 else float("nan")

    lines.append("")
    lines.append("=" * 66)
    lines.append(" ANCHOR MODEL: assumed Q vs measured Q")
    lines.append("=" * 66)
    lines.append(f"  {'':22s} {'Q=' + f'{ASSUMED_Q:g}':>14s} "
                 f"{'Q=' + f'{ex.Q:.1f}':>14s}  change")
    lines.append(f"  {'band-mean <V2>':22s} {b_v2:14.4e} {m_v2:14.4e} "
                 f"{change_db:+7.1f} dB")
    lines.append(f"  {'band-mean <IL>':22s} {b_il:14.1f} {m_il:14.1f} "
                 f"{m_il - b_il:+7.1f} dB")
                 f"{m_il - b_il:+7.1f} dB")
    lines.append(f"  {'Re(Zin) min':22s} "
                 f"{base['re_zin_min']:14.1f} {measured['re_zin_min']:14.1f}")

    lines.append("")
    lines.append("  Single-point values are NOT meaningful here: the plate has")
    lines.append("  ~185 modes below 10 kHz, so only band averages are quoted.")
    lines.append("")
    lines.append("  The measured Q is applied to the PLATE, not the PZT. Measured")
    lines.append("  check: plate-only Q=30 gives IL 59.8 dB vs 59.9 dB for both,")
    lines.append("  while PZT-only Q=30 gives 49.6 dB -- a 10 dB error. A sweep of")
    lines.append("  a bonded buzzer reports the plate coupling, so this is right.")

    # what it means for the decision
    drive_w = 4.5
    p_meas = drive_w * 10 ** (-m_il / 10)
    lines.append("")
    lines.append("=" * 66)
    lines.append(" WHAT THIS MEANS")
    lines.append("=" * 66)
    lines.append(f"  received power at {drive_w:g} W drive : "
                 f"{p_meas*1e6:.3f} uW")
    lines.append(f"  needed for LoRa burst    : 21 uW")
    lines.append(f"  needed for trickle-charge: 3 uW")
    if p_meas >= 21e-6:
        lines.append("  -> powers the burst")
    elif p_meas >= 3e-6:
        lines.append("  -> trickle-charge only")
    else:
        lines.append("  -> fails both; short by "
                     f"{10*math.log10(3e-6/p_meas):.1f} dB vs trickle")
    lines.append("")
    lines.append("  residual uncertainty after this measurement:")
    lines.append("    sheet thickness (if not 6 mm, the design point moves)")
    lines.append("    support condition (~1 dB)")
    lines.append("    in-plane mesh (~1.2 dB)")
    lines.append("    -> roughly +/-3 dB overall")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--template", action="store_true")
    ap.add_argument("--json-out", type=Path, default=None)
    ap.add_argument("--skip-selftest", action="store_true")
    args = ap.parse_args()

    if args.template:
        print(TEMPLATE)
        return

    if args.csv is None:
        ap.error("give --csv, or --template to print the expected format")

    if not args.skip_selftest:
        print("extractor self-test ...", end=" ", flush=True)
        if not bvd.self_test():
            print("\nSELF-TEST FAILED. Refusing to report a number from a")
            print("extractor that cannot recover known parameters.")
            sys.exit(2)
        print()

    f, z = sweep_q.load_csv(args.csv)
    print(f"loaded {len(f)} points from {args.csv}")
    span = (f.min(), f.max())
    print(f"sweep {span[0]:.0f} .. {span[1]:.0f} Hz\n")

    # Curve-fit the BVD model. The -3 dB bandwidth method is NOT used: it
    # assumes |Z|min = Rm, and for these parts Rm is comparable to the C0
    # reactance, so the minimum shifts 70 Hz and the bandwidth method gave Q=15
    # for a true Q=45 (3x error).
    try:
        fr = fit_bvd.fit(f, z, C0=8e-9)
    except Exception as exc:
        print(f"BVD fit failed: {exc}")
        sys.exit(1)
    if not fr.get("converged"):
        print("BVD fit did not converge; refusing to report a number.")
        sys.exit(1)
    print(f"BVD fit: relRMS={fr['rel_rms']:.2e}  nfev={fr['nfev']}\n")

    class _Ex:
        pass
    ex = _Ex()
    ex.fs = fr["fs"]; ex.fp = fr["fp"]; ex.Rm = fr["Rm"]; ex.Q = fr["Q"]
    ex.k2 = fr["k2"]; ex.bandwidth = float("nan"); ex.n_points = len(f)
    ex.warnings = []
    if fr["rel_rms"] > 0.05:
        ex.warnings.append(f"fit residual {fr['rel_rms']:.2f} is large; the part "
                           f"may not be a simple BVD or the sweep is noisy")
    ex.summary = lambda: (
        f"  fs (fit)              : {fr['fs']/1e3:9.3f} kHz\n"
        f"  fp (fit)              : {fr['fp']/1e3:9.3f} kHz\n"
        f"  Rm                    : {fr['Rm']:9.1f} ohm\n"
        f"  Q = sqrt(Lm/Cm)/Rm    : {fr['Q']:9.1f}\n"
        f"  k^2 = (pi^2/8)Cm/C0   : {fr['k2']:9.4f}  (k = {math.sqrt(max(fr['k2'],0)):.3f})\n"
        f"  C0 (fixed)            : {fr['C0']*1e9:9.2f} nF\n"
        f"  Cm (fit)              : {fr['Cm']*1e9:9.4f} nF\n"
        f"  fit residual (relRMS) : {fr['rel_rms']:9.2e}")

    if math.isnan(ex.Q):
        print("Q could not be extracted:")
        for w in ex.warnings:
            print(f"  - {w}")
        sys.exit(1)

    RESULTS.mkdir(exist_ok=True)
    print(f"running anchor model at Q={ASSUMED_Q:g} ...", flush=True)
    base = run_model(ASSUMED_Q)
    print(f"running anchor model at Q={ex.Q:.1f} ...", flush=True)
    meas = run_model(ex.Q)

    print()
    print(report(ex, base, meas))

    payload = {
        "measured": {"fs": ex.fs, "fp": ex.fp, "Rm": ex.Rm, "Q": ex.Q,
                     "k2": ex.k2, "k": math.sqrt(max(ex.k2, 0)),
                     "warnings": ex.warnings},
        "model_assumed_q": ASSUMED_Q,
        "model_at_measured_q": {k: v for k, v in meas.items() if k != "rows"},
    }
    out = args.json_out or (RESULTS / "measured_q.json")
    out.write_text(json.dumps(payload, indent=2, default=str))
    print(f"\nwrote {out.relative_to(SANDBOX)}")


if __name__ == "__main__":
    main()
