#!/usr/bin/env python3
"""status.py — structured progress reporting for the 3D sandbox dashboard.

Writes status.json atomically. The dashboard polls it. ETA is derived only from
completed step durations, so it is honest: with no completed steps there is no
ETA and the dashboard says so.

Usage:
  python3 status.py --phase "P1 mesh" --step 2 --total-steps 9 --progress 18 \
      --message "quarter disc 40/64" --log "nv=27311" \
      --gate "clamped 2D/3D <=5%" --gate-status pass --gate-value 0.056%

  python3 status.py --step-start 3      # mark step 3 started
  python3 status.py --step-done 3       # mark step 3 finished (feeds the ETA)
  python3 status.py --artifact mesh/disc3d.msh
  python3 status.py --reset
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUS = HERE / "status.json"
MAX_LOGS = 400

STEP_NAMES = [
    "P0 isolation + reference pinning",
    "P1 3D quarter-disc mesh generator",
    "P2 static elastic gate vs 2D axisym",
    "P3 harmonic elastic gate + PML edge",
    "P4 piezo electrodes on real mesh entities",
    "P5 receiver load + power metric",
    "P6 convergence ladder",
    "P7 candidate parameterisation",
    "P8 array / arrangement harness",
]


def fresh() -> dict:
    return {
        "sandbox": "3d-sandbox",
        "version": 1,
        "status": "idle",
        "phase": "boot",
        "step": 0,
        "total_steps": len(STEP_NAMES),
        "step_names": STEP_NAMES,
        "progress": 0.0,
        "started": time.time(),
        "updated": time.time(),
        "message": "waiting",
        "steps": {},
        "gates": [],
        "logs": [],
        "artifacts": [],
        "solver": {"pid": None, "name": None, "started": None},
    }


def load() -> dict:
    if STATUS.exists():
        try:
            return json.loads(STATUS.read_text())
        except json.JSONDecodeError:
            pass
    return fresh()


def save(d: dict) -> None:
    d["updated"] = time.time()
    tmp = STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=2))
    os.replace(tmp, STATUS)


def set_gate(d: dict, name: str, status: str, value: str | None) -> None:
    for g in d["gates"]:
        if g["name"] == name:
            g["status"] = status
            g["updated"] = time.time()
            if value is not None:
                g["value"] = value
            return
    d["gates"].append({
        "name": name, "status": status,
        "value": value, "updated": time.time(),
    })


def eta_seconds(d: dict) -> float | None:
    """ETA from measured step durations. None until at least one step finished."""
    done = [s for s in d["steps"].values()
            if s.get("started") and s.get("finished")]
    if not done:
        return None
    per = sum(s["finished"] - s["started"] for s in done) / len(done)
    remaining = max(0, d["total_steps"] - len([s for s in d["steps"].values()
                                               if s.get("finished")]))
    return per * remaining


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", default=None, choices=["idle", "running", "blocked", "done", "failed"])
    ap.add_argument("--phase", default=None)
    ap.add_argument("--step", type=int, default=None)
    ap.add_argument("--total-steps", type=int, default=None)
    ap.add_argument("--progress", type=float, default=None)
    ap.add_argument("--message", default=None)
    ap.add_argument("--log", default=None)
    ap.add_argument("--gate", default=None)
    ap.add_argument("--gate-status", default="pending",
                    choices=["pending", "pass", "fail", "running"])
    ap.add_argument("--gate-value", default=None)
    ap.add_argument("--artifact", action="append", default=[])
    ap.add_argument("--solver-pid", type=int, default=None)
    ap.add_argument("--solver-name", default=None)
    ap.add_argument("--step-start", type=int, default=None)
    ap.add_argument("--step-done", type=int, default=None)
    ap.add_argument("--reset", action="store_true")
    args = ap.parse_args()

    d = fresh() if args.reset else load()
    if args.reset:
        save(d)
        print(f"reset {STATUS}")
        return

    for key in ("status", "phase", "step", "total_steps", "progress", "message"):
        val = getattr(args, key)
        if val is not None:
            d[key] = val

    if args.step_start is not None:
        d["steps"].setdefault(str(args.step_start), {})["started"] = time.time()
    if args.step_done is not None:
        s = d["steps"].setdefault(str(args.step_done), {})
        s.setdefault("started", time.time())
        s["finished"] = time.time()

    if args.gate:
        set_gate(d, args.gate, args.gate_status, args.gate_value)

    if args.solver_pid is not None:
        d["solver"] = {"pid": args.solver_pid, "name": args.solver_name,
                       "started": time.time()}

    for a in args.artifact:
        p = Path(a)
        if not p.is_absolute():
            p = HERE / p
        rec = {"path": str(p.relative_to(HERE)) if str(p).startswith(str(HERE)) else str(p),
               "exists": p.exists(),
               "size": p.stat().st_size if p.exists() else 0,
               "mtime": p.stat().st_mtime if p.exists() else None}
        d["artifacts"] = [x for x in d["artifacts"] if x["path"] != rec["path"]]
        d["artifacts"].append(rec)

    if args.log:
        d["logs"].append({"t": time.time(), "text": args.log})

    d["logs"] = d["logs"][-MAX_LOGS:]
    d["eta_s"] = eta_seconds(d)
    save(d)
    print(f"status: step {d['step']}/{d['total_steps']} {d['progress']:.0f}% — {d['message']}")


if __name__ == "__main__":
    main()
