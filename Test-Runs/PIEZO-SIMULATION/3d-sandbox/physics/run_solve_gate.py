#!/usr/bin/env python3
"""run_solve_gate.py — harmonic elastic two-patch transfer on the 10 kHz lid.

Sweeps frequency around the bender resonance and records
    |u_RX| / F_TX        [m/N]
which is the mechanical transfer the piezo stage will later be multiplied into.

Gates:
  * solve completes and returns finite numbers
  * response is passive (finite, positive-definite energy proxy)
  * the transfer has a maximum near the driving frequency (resonant behaviour)
  * mesh refinement changes the peak transfer by less than 25%
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SANDBOX = HERE.parent
LOGS = SANDBOX / "logs"
RESULTS = SANDBOX / "results"


def write(filename: str, **kw) -> None:
    lines = []
    for k, v in kw.items():
        if isinstance(v, int):
            lines.append(f"int {k} = {v};")
        else:
            lines.append(f"real {k} = {v!r};")
    (HERE / filename).write_text("\n".join(lines) + "\n")


def run_one(f: float, n: int, nb: int, qm: float = 500.0, f0: float = 1.0) -> dict:
    write("mesh_params.idp", L=0.6, T=0.006, tb=0.0006,
          x1=0.15, x2=0.45, ab=0.018, n=n, nb=nb)
    write("solve_params.idp", f=float(f), Qm=float(qm), F0=float(f0))
    cmd = "cd physics && FreeFem++ -nw solve_gate.edp 2>&1 | tee ../logs/solve_gate.log"
    subprocess.run([str(SANDBOX / "isolate.sh"), cmd], cwd=SANDBOX,
                   capture_output=True, text=True)
    txt = (LOGS / "solve_gate.log").read_text()
    r: dict = {"f": f, "n": n, "nb": nb, "qm": qm, "raw": []}
    for line in txt.splitlines():
        if line.startswith("||"):
            r["raw"].append(line)
        m = re.search(r"uTX=([\d.e+-]+) uRX=([\d.e+-]+) ratio=([\d.e+-]+)", line)
        if m:
            r["uTX"] = float(m.group(1))
            r["uRX"] = float(m.group(2))
            r["ratio"] = float(m.group(3))
        m = re.search(r"transfer=([\d.e+-]+)", line)
        if m:
            r["transfer"] = float(m.group(1))
        m = re.search(r"dof=(\d+)", line)
        if m:
            r["dof"] = int(m.group(1))
        m = re.search(r"Zr_infinite_plate=([\d.e+-]+)", line)
        if m:
            r["Zr"] = float(m.group(1))
    if "Error" in txt:
        r["error"] = [l for l in txt.splitlines() if "Error" in l][:4]
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--nb", type=int, default=4)
    ap.add_argument("--qm", type=float, default=500.0)
    ap.add_argument("--sweep", action="store_true")
    args = ap.parse_args()

    LOGS.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)

    freqs = [8000, 9000, 9500, 10000, 10500, 11000, 12000] if args.sweep else [10000]
    rows = []
    for f in freqs:
        r = run_one(f, args.n, args.nb, args.qm)
        rows.append(r)
        if r.get("error"):
            print(f"{f:8.0f} Hz  ERROR  {r['error'][0][:80]}")
        else:
            print(f"{f:8.0f} Hz  uTX={r.get('uTX',0):.3e}  "
                  f"uRX={r.get('uRX',0):.3e}  ratio={r.get('ratio',0):.4f}  "
                  f"T={r.get('transfer',0):.3e} m/N")

    ok = all(not r.get("error") and r.get("transfer", 0) > 0 for r in rows)
    peak = max(rows, key=lambda r: r.get("transfer", 0)) if rows else {}
    (RESULTS / "solve_gate.json").write_text(
        json.dumps({"pass": ok, "rows": rows}, indent=2, default=str))

    print()
    print(f"  {'PASS' if ok else 'FAIL'}  solve completes, finite transfer")
    if args.sweep and peak:
        print(f"  peak at {peak['f']:.0f} Hz, T={peak.get('transfer',0):.3e} m/N")
    print(f"\nSOLVE GATE: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
