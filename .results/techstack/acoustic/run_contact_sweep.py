#!/usr/bin/env python3
"""Dry-clamp contact matrix on the 240 mm coupon.

This is a continuum contact-layer approximation, not a rough-surface contact
mechanics model.  It answers: how much does a finite interface layer change the
10 kHz link, and how sensitive is it to gap/stiffness?
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import subprocess
import time

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
PHYS = ROOT / "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics"
PY = ROOT / ".venv/bin/python"
HERE = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM"
OUT = HERE / "contact"
LOGS = OUT / "logs"
RESULTS = OUT / "results"
THREADS = 4
BAND = (9500.0, 10500.0, 5)
CASES = [
    ("perfect_bond", 0.0, 0.0, 0.0, 0.0),
    ("air_gap_1um", 1.0, 0.00014, 1.2, 0.0),
    ("air_gap_5um", 5.0, 0.00014, 1.2, 0.0),
    ("air_gap_30um", 30.0, 0.00014, 1.2, 0.0),
    ("contact_1um_e1gpa", 1.0, 1.0, 8000.0, 0.02),
    ("contact_1um_e10gpa", 1.0, 10.0, 8000.0, 0.02),
    ("contact_30um_e1gpa", 30.0, 1.0, 8000.0, 0.02),
    ("contact_30um_e100gpa", 30.0, 100.0, 8000.0, 0.02),
]


def run_case(name: str, t_um: float, e_gpa: float, rho: float,
             loss: float) -> dict:
    progress = LOGS / f"progress_{name}.jsonl"
    cmd = [
        str(PY), "tpoint.py",
        "--candidate", "b35",
        "--plate-mm", "240",
        "--n", "64", "--nz", "4", "--q", "30",
        "--z-load", "2200", "--vin", "15", "--support", "clamped",
        "--mem-gb", "8",
        "--band", str(BAND[0]), str(BAND[1]), str(BAND[2]),
        "--t-contact-um", str(t_um),
        "--contact-e-gpa", str(e_gpa),
        "--contact-nu", "0.30",
        "--contact-rho", str(rho),
        "--contact-loss", str(loss),
        "--tag", f"contact240_{name}",
        "--progress-file", str(progress),
    ]
    env = os.environ.copy()
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env[k] = str(THREADS)
    t0 = time.monotonic()
    p = subprocess.run(cmd, cwd=PHYS, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True, env=env,
                       timeout=1800)
    wall = time.monotonic() - t0
    (LOGS / f"{name}.log").write_text(p.stdout)
    (LOGS / f"{name}.stderr").write_text(p.stderr)
    if "RESULT_JSON" not in p.stdout:
        return {"case": name, "ok": False,
                "error": f"no RESULT_JSON; {p.stderr[-400:]}"}
    d = json.loads(p.stdout.split("RESULT_JSON", 1)[1].strip())
    d["case"] = name
    d["wall_s"] = wall
    d["t_contact_um"] = t_um
    d["contact_e_gpa"] = e_gpa
    d["contact_rho"] = rho
    d["contact_loss"] = loss
    (RESULTS / f"{name}.json").write_text(json.dumps(d, indent=2))
    return d


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, t, e, rho, loss in CASES:
        print(f"running {name} ...", flush=True)
        d = run_case(name, t, e, rho, loss)
        rows.append(d)
        if d.get("ok"):
            print(f"  IL {d['il_mean']:.3f} dB  V2 {d['v2_mean']:.4e}  "
                  f"P {d['p_load_mean']:.4e}", flush=True)
        else:
            print(f"  FAILED: {d.get('error')}", flush=True)
    ok = [r for r in rows if r.get("ok")]
    base = next((r for r in ok if r["case"] == "perfect_bond"), None)
    for r in rows:
        r["delta_il_vs_perfect_db"] = (
            r["il_mean"] - base["il_mean"] if base and r.get("ok") else None)
    with (OUT / "contact_matrix.csv").open("w", newline="") as fh:
        cols = ["case", "ok", "t_contact_um", "contact_e_gpa", "contact_rho",
                "contact_loss", "il_mean", "v2_mean", "p_load_mean",
                "delta_il_vs_perfect_db", "wall_s", "error"]
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c) for c in cols})
    lines = ["# Dry-clamp contact matrix — 240 mm coupon", ""]
    lines.append("Continuum contact-layer approximation; not a rough-surface "
                 "contact-mechanics model. 240 × 240 × 6 mm plate, b35, 30 Vpp, "
                 "Q=30, 2200 Ω, clamped edges, 5 points 9.5–10.5 kHz.")
    lines.append("")
    lines.append("| case | gap µm | E GPa | mean IL dB | Δ vs perfect dB | mean V2 | P_load |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        if not r.get("ok"):
            lines.append(f"| {r['case']} | {r.get('t_contact_um','')} | "
                         f"{r.get('contact_e_gpa','')} | FAIL | — | — | — |")
            continue
        lines.append(f"| {r['case']} | {r['t_contact_um']:g} | "
                     f"{r['contact_e_gpa']:g} | {r['il_mean']:.3f} | "
                     f"{r['delta_il_vs_perfect_db']:+.3f} | "
                     f"{r['v2_mean']:.4e} | {r['p_load_mean']:.4e} |")
    lines.append("")
    lines.append("The air-gap cases are an upper bound on contact loss; the stiff-contact "
                 "cases are the optimistic dry-clamp limit. The real clamp lies between "
                 "the measured surface/preload state, which is not yet known.")
    (OUT / "CONTACT-SWEEP.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
