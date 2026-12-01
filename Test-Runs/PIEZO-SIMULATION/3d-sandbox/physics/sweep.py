#!/usr/bin/env python3
"""sweep.py — drive one_point.py as isolated subprocesses and tabulate.

Each configuration runs in its own process with an address-space cap, so one
out-of-memory configuration reports a failure instead of killing the sweep or
the session.

The convergence study needs exactly this: several increasingly expensive meshes,
run one after another, each freeing everything on exit.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SANDBOX = HERE.parent
RESULTS = SANDBOX / "results"


def run(cfg: dict, mem_gb: float, timeout: int = 1800) -> dict:
    cmd = [sys.executable, str(HERE / "one_point.py"),
           "--mem-gb", str(mem_gb),
           "--n", str(cfg["n"]), "--nz", str(cfg.get("nz", 2)),
           "--nzb", str(cfg.get("nzb", 1)), "--nb", str(cfg.get("nb", 0)),
           "--q", str(cfg["q"]), "--z-load", str(cfg.get("z_load", 50.0)),
           "--tag", cfg.get("tag", "")]
    if "band" in cfg:
        lo, hi, npts = cfg["band"]
        cmd += ["--band", str(lo), str(hi), str(npts)]
    else:
        cmd += ["--f", str(cfg.get("f", 10e3))]

    try:
        p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"tag": cfg.get("tag", ""), **cfg, "ok": False,
                "error": f"timeout after {timeout}s"}

    if "RESULT_JSON" not in p.stdout:
        return {"tag": cfg.get("tag", ""), **cfg, "ok": False,
                "error": (p.stderr or p.stdout or "")[-400:]}
    payload = p.stdout.split("RESULT_JSON", 1)[1].strip().splitlines()
    try:
        return json.loads(payload[0])
    except Exception:
        return {"tag": cfg.get("tag", ""), **cfg, "ok": False,
                "error": "could not parse RESULT_JSON"}


def table(rows: list[dict]) -> str:
    out = [f"{'tag':<22} {'n':>4} {'nz':>3} {'dof_u':>7} {'h/T':>5} "
           f"{'V2':>12} {'IL dB':>7} {'RSS GB':>7}  note"]
    out.append("-" * 96)
    for r in rows:
        if not r.get("ok"):
            out.append(f"{r.get('tag',''):<22} {r.get('n',0):>4} "
                       f"{r.get('nz',0):>3} {'':>7} {'':>5} {'':>12} {'':>7} "
                       f"{'':>7}  FAILED: {str(r.get('error'))[:38]}")
            continue
        v2 = r["v2_mean"] if "v2_mean" in r else r["rows"][0]["abs_v2"]
        il = r.get("il_mean")
        if il is None and r.get("rows"):
            il = r["rows"][0]["il_db"]
        out.append(f"{r.get('tag',''):<22} {r['n']:>4} {r['nz']:>3} "
                   f"{r['dof_u']:>7} {r['h_over_T']:>5.2f} {v2:>12.5e} "
                   f"{il:>7.1f} {r['peak_rss_gb']:>7.2f}")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", required=True,
                    choices=["thickness", "inplane", "q", "array", "custom"])
    ap.add_argument("--mem-gb", type=float, default=9.0)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--points", type=int, default=11)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)
    configs: list[dict] = []

    if args.study == "thickness":
        for nz in (2, 4, 6):
            configs.append({"tag": f"n60_nz{nz}", "n": 60, "nz": nz,
                            "q": args.q, "f": 10e3})
    elif args.study == "inplane":
        for n in (30, 60, 90, 120):
            configs.append({"tag": f"n{n}_nz4", "n": n, "nz": 4,
                            "q": args.q, "f": 10e3})
    elif args.study == "q":
        for q in (500, 200, 100, 50, 30, 20):
            configs.append({"tag": f"Q{q}", "n": 60, "nz": 2, "q": float(q),
                            "band": (9500.0, 10500.0, args.points)})
    else:
        sys.exit("array/custom not configured yet")

    rows = []
    for cfg in configs:
        print(f"running {cfg['tag']} ...", flush=True)
        r = run(cfg, args.mem_gb)
        rows.append(r)
        status = "ok" if r.get("ok") else f"FAILED {r.get('error','')[:40]}"
        print(f"  {status}", flush=True)

    print()
    print(table(rows))

    outfile = RESULTS / (args.json_out or f"{args.study}_study.json")
    outfile.write_text(json.dumps(rows, indent=2, default=str))
    print(f"\nwrote {outfile.relative_to(SANDBOX)}")


if __name__ == "__main__":
    main()
