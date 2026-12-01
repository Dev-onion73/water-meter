#!/usr/bin/env python3
"""study.py — the front door. Run candidate and array studies.

Everything runs as isolated subprocesses with an address-space cap, so a
too-large configuration reports a failure instead of killing the machine.

Examples
--------
    # what candidates are defined, and what n each needs
    python3 study.py list

    # screen every buzzer candidate, single pair, band-averaged
    python3 study.py candidates --layout pair --q 30

    # compare array layouts at the same element size
    python3 study.py arrays --candidate b20 --q 30

    # convergence of the chosen configuration
    python3 study.py converge --candidate b20 --layout pair --q 30

Mesh sizing
-----------
The plate grid spacing h = 600/n must divide both the patch half-width and
every patch centre exactly. With 20 mm patches at x=150/450 that gives
n = 60, 120, 180, 240 ... (h = 10, 5, 3.33, 2.5 mm). Other n values are refused
by the mesh with an explicit message rather than silently changing geometry.

Measured practical ceiling on this machine (30 GB, 12 cores):

    n=60  nz=4   dof 56k    ~2.0 GB    ~20 s     <- use this
    n=120 nz=4   dof 224k   >8 GB      >8 min     <- not usable here
    n=60  nz=6   dof 78k    ~3.6 GB    ~40 s     <- use to check nz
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

VALID_N = (60, 120, 180, 240)


def _point(cfg: dict, mem_gb: float, timeout: int) -> dict:
    cmd = [sys.executable, str(HERE / "one_point.py"),
           "--mem-gb", str(mem_gb),
           "--n", str(cfg["n"]), "--nz", str(cfg["nz"]),
           "--q", str(cfg["q"]), "--z-load", str(cfg.get("z_load", 50.0)),
           "--tag", cfg.get("tag", ""),
           "--layout", str(cfg.get("layout", "pair"))]
    if cfg.get("candidate"):
        cmd += ["--candidate", str(cfg["candidate"])]
    if cfg.get("band"):
        lo, hi, p = cfg["band"]
        cmd += ["--band", str(lo), str(hi), str(p)]
    else:
        cmd += ["--f", str(cfg.get("f", 10e3))]
    try:
        r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"tag": cfg.get("tag", ""), "ok": False,
                "error": f"timeout after {timeout}s"}
    if "RESULT_JSON" not in r.stdout:
        return {"tag": cfg.get("tag", ""), "ok": False,
                "error": (r.stderr or r.stdout or "")[-300:]}
    try:
        return json.loads(r.stdout.split("RESULT_JSON", 1)[1].strip()
                          .splitlines()[0])
    except Exception:
        return {"tag": cfg.get("tag", ""), "ok": False, "error": "parse"}


def _fmt(rows: list[dict]) -> None:
    print()
    hdr = (f"{'tag':<26} {'n':>4} {'nz':>3} {'dof':>7} {'V2':>12} "
           f"{'IL dB':>7} {'P_load W':>11} {'RSS GB':>7}")
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        if not r.get("ok"):
            print(f"{r.get('tag',''):<26} {'':>4} {'':>3} {'':>7} {'':>12} "
                  f"{'':>7} {'':>11} {'':>7}  FAILED: {str(r.get('error'))[:36]}")
            continue
        v2 = r.get("v2_mean") or r["rows"][0]["abs_v2"]
        il = r.get("il_mean")
        if il is None:
            il = r["rows"][0]["il_db"]
        pl = r.get("p_load_mean")
        if pl is None:
            pl = r["rows"][0]["p_load"]
        print(f"{r.get('tag',''):<26} {r['n']:>4} {r['nz']:>3} {r['dof_u']:>7} "
              f"{v2:>12.4e} {il:>7.1f} {pl:>11.3e} {r['peak_rss_gb']:>7.2f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["list", "candidates", "arrays",
                                     "converge", "single"])
    ap.add_argument("--candidate", default="b20")
    ap.add_argument("--layout", default="pair")
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--nz", type=int, default=4)
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--band", type=float, nargs=3,
                    default=(9500.0, 10500.0, 9))
    ap.add_argument("--mem-gb", type=float, default=7.0)
    ap.add_argument("--timeout", type=int, default=1200)
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)

    import candidates as C

    if args.mode == "list":
        print("candidates:")
        for k, c in C.ALL.items():
            print(f"  {k:<12} {c.label:<24} side={c.patch_side_mm:>4.0f}mm "
                  f"t={c.t_pzt_mm:.2f}mm")
            print(f"      {c.provenance}")
        print("\nlayouts:")
        for k in C.LAYOUTS:
            lay = C.layout(k)
            req = C.grid_requirements(lay, 20.0)
            print(f"  {k:<14} {lay.label:<40} {len(lay.entries)} patches, "
                  f"min n={req['n']}")
        print(f"\nvalid n on this geometry: {VALID_N}")
        return

    rows: list[dict] = []
    band = tuple(args.band)
    if band[2] < 1:
        band = None

    if args.mode == "single":
        cfg = {"tag": "single", "n": args.n, "nz": args.nz, "q": args.q,
               "f": 10e3, "layout": args.layout, "candidate": args.candidate}
        rows.append(_point(cfg, args.mem_gb, args.timeout))

    elif args.mode == "candidates":
        for key in C.BUZZERS:
            cand = C.by_key(key)
            side_mm = cand.patch_side_mm
            # keep the run affordable: only 20 mm patches are valid at n=60
            n = 60 if abs(side_mm - 20) < 1e-9 else 120
            if n not in VALID_N:
                rows.append({"tag": key, "ok": False,
                             "error": f"side {side_mm} mm needs an unsupported n"})
                continue
            cfg = {"tag": f"{key}_{side_mm:.0f}mm", "n": n, "nz": args.nz,
                   "q": args.q, "band": band, "layout": args.layout,
                   "candidate": key}
            print(f"running {key} ({side_mm:.0f} mm, n={n}) ...", flush=True)
            rows.append(_point(cfg, args.mem_gb, args.timeout))

    elif args.mode == "arrays":
        for key in C.LAYOUTS:
            lay = C.layout(key)
            cfg = {"tag": key, "n": args.n, "nz": args.nz, "q": args.q,
                   "band": band, "layout": key, "candidate": args.candidate}
            print(f"running layout {key} ...", flush=True)
            rows.append(_point(cfg, args.mem_gb, args.timeout))

    elif args.mode == "converge":
        for nz in (2, 4, 6):
            cfg = {"tag": f"nz{nz}", "n": args.n, "nz": nz, "q": args.q,
                   "f": 10e3}
            print(f"running nz={nz} ...", flush=True)
            rows.append(_point(cfg, args.mem_gb, args.timeout))

    _fmt(rows)
    out = RESULTS / f"study_{args.mode}.json"
    out.write_text(json.dumps(rows, indent=2, default=str))
    print(f"\nwrote {out.relative_to(SANDBOX)}")


if __name__ == "__main__":
    main()
