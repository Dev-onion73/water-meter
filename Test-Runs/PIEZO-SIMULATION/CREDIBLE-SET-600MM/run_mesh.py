#!/usr/bin/env python3
"""Run one mesh of the 600 mm b35 credible-set campaign.

The campaign deliberately reuses the existing tpoint.py solver unchanged.  Every
mesh gets the same physics, drive, load, support and frequency bands.  The only
independent variable is the nominal in-plane mesh density n.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import pathlib
import subprocess
import sys
import time

import psutil

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
PHYSICS = ROOT / "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics"
PYTHON = ROOT / ".venv/bin/python"
CAMPAIGN = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM"

BANDS = {
    "narrow_9_11": (9000.0, 11000.0, 41),
    "wide_5_20": (5000.0, 20000.0, 31),
}


def run_band(n: int, band_name: str, band: tuple[float, float, int],
             mem_gb: float, timeout_s: float, z_load: float = 2200.0,
             stem_suffix: str = "", threads: int = 4,
             plate_mm: float = 600.0,
             campaign: pathlib.Path = CAMPAIGN) -> dict:
    lo, hi, npts = band
    stem = f"n{n}_{band_name}{stem_suffix}"
    progress = campaign / "logs" / f"progress_{stem}.jsonl"
    cmd = [
        str(PYTHON), "tpoint.py",
        "--candidate", "b35",
        "--plate-mm", str(plate_mm),
        "--n", str(n),
        "--nz", "4",
        "--q", "30",
        "--z-load", str(z_load),
        "--vin", "15",
        "--support", "clamped",
        "--mem-gb", str(mem_gb),
        "--band", str(lo), str(hi), str(npts),
        "--tag", f"credible600_{band_name}_n{n}",
        "--progress-file", str(progress),
    ]
    env = os.environ.copy()
    for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env[key] = str(threads)
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    t0 = time.monotonic()
    proc = subprocess.Popen(cmd, cwd=PHYSICS, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, env=env)
    peak_rss = 0
    monitor = psutil.Process(proc.pid)
    while proc.poll() is None:
        try:
            rss = monitor.memory_info().rss
            peak_rss = max(peak_rss, rss)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        if time.monotonic() - t0 > timeout_s:
            proc.kill()
            raise TimeoutError(f"{band_name} n={n} exceeded {timeout_s:.0f} s")
        time.sleep(0.5)
    stdout, stderr = proc.communicate()
    wall_s = time.monotonic() - t0

    (campaign / "logs" / f"{stem}.log").write_text(stdout)
    (campaign / "logs" / f"{stem}.stderr").write_text(stderr)

    parsed = None
    error = None
    if "RESULT_JSON" in stdout:
        try:
            parsed = json.loads(stdout.split("RESULT_JSON", 1)[1].strip())
        except Exception as exc:  # keep the raw log for diagnosis
            error = f"JSON parse failed: {exc}"
    else:
        error = "No RESULT_JSON marker in solver output"
    if parsed is not None and not parsed.get("ok", False):
        error = parsed.get("error", "solver returned ok=false")
    if proc.returncode != 0 and error is None:
        error = f"solver exit code {proc.returncode}"

    timing = {
        "mesh_n": n,
        "plate_mm": plate_mm,
        "z_load_ohm": z_load,
        "band": band_name,
        "band_lo_hz": lo,
        "band_hi_hz": hi,
        "band_points": npts,
        "blas_threads": threads,
        "command": cmd,
        "started_utc": started,
        "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "wall_s": wall_s,
        "peak_rss_gb": peak_rss / 1024 ** 3,
        "returncode": proc.returncode,
        "error": error,
    }
    (campaign / "logs" / f"{stem}_timing.json").write_text(
        json.dumps(timing, indent=2))
    if error is not None:
        raise RuntimeError(error)
    (campaign / "results" / f"{stem}.json").write_text(json.dumps({
        "campaign": "credible-set-600mm",
        "meta": timing,
        "result": parsed,
    }, indent=2))
    return parsed


def summarize(n: int, results: dict[str, dict]) -> dict:
    summary = {"mesh_n": n, "bands": {}}
    for name, r in results.items():
        rows = r["rows"]
        ils = [x["il_db"] for x in rows if math.isfinite(x["il_db"])]
        p_in = sum(x["p_in"] for x in rows) / len(rows)
        p_load = sum(x["p_load"] for x in rows) / len(rows)
        summary["bands"][name] = {
            "points": len(rows),
            "il_mean_db": r["il_mean"],
            "il_min_db": r["il_min"],
            "il_max_db": r["il_max"],
            "il_spread_db": r["il_max"] - r["il_min"],
            "il_power_ratio_db": 10 * math.log10(p_in / p_load),
            "v2_mean_v": r["v2_mean"],
            "p_load_mean_w": r["p_load_mean"],
            "p_in_mean_w": p_in,
            "re_zin_min_ohm": r["re_zin_min"],
            "passivity_all_points": all(x["re_zin"] > 0 for x in rows),
            "mesh_ok": r["mesh_ok"],
            "nhex": r["nhex"],
            "nv": r["nv"],
            "dof_u": r["dof_u"],
        }
    return summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--mem-gb", type=float, default=8.0)
    ap.add_argument("--timeout-s", type=float, default=7200.0)
    ap.add_argument("--threads", type=int, default=4,
                    help="BLAS/OMP thread cap per solver")
    ap.add_argument("--bands", nargs="+", default=list(BANDS), choices=list(BANDS))
    args = ap.parse_args()
    results = {}
    for name in args.bands:
        print(f"[n={args.n}] starting {name}", flush=True)
        results[name] = run_band(args.n, name, BANDS[name], args.mem_gb,
                                 args.timeout_s, threads=args.threads)
        print(f"[n={args.n}] finished {name}: "
              f"IL {results[name]['il_mean']:.3f} dB", flush=True)
    summary = summarize(args.n, results)
    (CAMPAIGN / "results" / f"summary_n{args.n}.json").write_text(
        json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
