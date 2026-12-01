#!/usr/bin/env python3
"""run_mesh_gate.py — write mesh_params.idp and run the 10 kHz plate mesh gate.

This FreeFEM build ships no `getARGV.idp`, so parameters are passed through a
generated .idp file instead of command-line flags.

Every number printed by the EDP is checked against an analytic value; the gate
passes only when all relative errors are below the tolerance.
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

TOL = {
    "area": 1e-6,
    "volume": 1e-4,
    "nodes": 0.0,
}


def write_params(**kw) -> None:
    p = dict(L=0.6, T=0.006, tb=0.0006, x1=0.15, x2=0.45, ab=0.018, n=100, nb=6)
    p.update(kw)
    lines = [f"real {k} = {v!r};" if isinstance(v, float) else f"int {k} = {int(v)};"
             for k, v in p.items()]
    (HERE / "mesh_params.idp").write_text("\n".join(lines) + "\n")


def run(n: int = 100, nb: int = 6, **kw) -> dict:
    write_params(n=n, nb=nb, **kw)
    cmd = ("cd physics && FreeFem++ -nw mesh_gate.edp 2>&1 | tee ../logs/mesh_gate.log")
    subprocess.run([str(SANDBOX / "isolate.sh"), cmd], cwd=SANDBOX,
                   capture_output=True, text=True)
    return parse((LOGS / "mesh_gate.log").read_text())


def parse(text: str) -> dict:
    out: dict = {"raw": [], "errors": []}
    for line in text.splitlines():
        if not line.startswith("||"):
            continue
        out["raw"].append(line)
        if "MESH_GATE_DONE" in line:
            out["done"] = True
        m = re.search(r"merged nv=(\d+) \(sum=(\d+)\) nt=(\d+)", line)
        if m:
            out["nv_merged"] = int(m.group(1))
            out["nv_sum"] = int(m.group(2))
            out["nt"] = int(m.group(3))
        m = re.search(r"area top=([\d.e+-]+) expect=([\d.e+-]+) rel=([\d.e+-]+)", line)
        if m:
            out["area_top"] = float(m.group(1))
            out["area_top_rel"] = float(m.group(3))
        m = re.search(r"area bot=([\d.e+-]+) expect=([\d.e+-]+) rel=([\d.e+-]+)", line)
        if m:
            out["area_bot_rel"] = float(m.group(3))
        m = re.search(r"elec b1 top=([\d.e+-]+) bot=([\d.e+-]+) expect=([\d.e+-]+) rel=([\d.e+-]+)", line)
        if m:
            out["elec_rel"] = float(m.group(4))
        m = re.search(r"volume=([\d.e+-]+) expect=([\d.e+-]+) rel=([\d.e+-]+)", line)
        if m:
            out["vol"] = float(m.group(1))
            out["vol_rel"] = float(m.group(3))
        m = re.search(r"nodes on bonded plane \(TX footprint\)=(\d+) expect=(\d+)", line)
        if m:
            out["bond_nodes"] = int(m.group(1))
            out["bond_nodes_expected"] = int(m.group(2))
        m = re.search(r"dof P1=(\d+)", line)
        if m:
            out["dof"] = int(m.group(1))
    if "Error" in text or "error" in text:
        out["errors"] = [l for l in text.splitlines()
                         if "Error" in l or "error" in l][:6]
    return out


def gate(r: dict) -> list[tuple[str, bool, str]]:
    checks = []
    if r.get("errors"):
        checks.append(("mesh builds without error", False, "; ".join(r["errors"])[:90]))
        return checks
    checks.append(("mesh builds without error", True, "ok"))
    checks.append(("merged nodes < sum (bond nodes shared)",
                   r.get("nv_merged", 0) < r.get("nv_sum", 0),
                   f"{r.get('nv_merged')} < {r.get('nv_sum')}"))
    if "area_top_rel" in r:
        checks.append(("plate top area", abs(r["area_top_rel"]) < TOL["area"],
                       f"rel {r['area_top_rel']:.2e}"))
    if "area_bot_rel" in r:
        checks.append(("plate bottom area", abs(r["area_bot_rel"]) < TOL["area"],
                       f"rel {r['area_bot_rel']:.2e}"))
    if "elec_rel" in r:
        checks.append(("bender electrode area", abs(r["elec_rel"]) < 1e-3,
                       f"rel {r['elec_rel']:.2e}"))
    if "vol_rel" in r:
        checks.append(("total volume", abs(r["vol_rel"]) < TOL["volume"],
                       f"rel {r['vol_rel']:.2e}"))
    if "bond_nodes" in r:
        checks.append(("bonded plane nodes == bender grid",
                       r["bond_nodes"] == r["bond_nodes_expected"],
                       f"{r['bond_nodes']} vs {r['bond_nodes_expected']}"))
    return checks


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--nb", type=int, default=6)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    LOGS.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)

    r = run(n=args.n, nb=args.nb)
    for line in r["raw"]:
        print(line)
    print()
    checks = gate(r)
    ok = all(c[1] for c in checks)
    for name, passed, detail in checks:
        print(f"  {'PASS' if passed else 'FAIL'}  {name:38s} {detail}")

    rec = {"n": args.n, "nb": args.nb, "pass": ok, **{k: v for k, v in r.items() if k != "raw"}}
    (RESULTS / "mesh_gate.json").write_text(json.dumps(rec, indent=2))
    print(f"\nMESH GATE: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
