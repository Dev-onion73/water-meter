"""tstudy_single.py — single-element candidate study, through-thickness.

Runs each datasheet candidate as ONE coaxial pair (bottom TX, top RX) and
reports band-averaged insertion loss, receiver voltage and impedance.

Why band averages only
----------------------
The 240 mm plate has flexural modes from ~483 Hz, so any band above that is
modal IN-PLANE even though the through-thickness path itself is quasi-static.
Pointwise |V2|(f) therefore swings ~20 dB between neighbouring frequencies.
The well-posed observable is the band average, same rule as the lateral model
but for a different reason.

Known model limitation, stated on every result
----------------------------------------------
The real 35 mm buzzer has a ~25 mm ceramic on a 35 mm brass plate. This mesh
takes ONE patch size for both layers, so the ceramic is modelled at the full
brass footprint. That overestimates the active area (and therefore the
coupling) by (35/25)^2 = 1.96 in area. Treat absolute IL as optimistic; the
RANKING between candidate sizes is unaffected because the bias is the same
shape for all of them.

Usage
    python3 tstudy_single.py --list
    python3 tstudy_single.py --candidates b15 b20 b35 --n 48
    python3 tstudy_single.py --candidates b35 --n 48 --band 5000 20000 9
    python3 tstudy_single.py --zload-sweep b35 --n 48
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"


def run_point(**kw) -> dict:
    """Invoke tpoint.py in an isolated subprocess and parse its JSON."""
    cmd = [sys.executable, str(HERE / "tpoint.py")]
    for k, v in kw.items():
        if v is None:
            continue
        flag = "--" + k.replace("_", "-")
        if isinstance(v, bool):
            if v:
                cmd.append(flag)
        elif isinstance(v, (list, tuple)):
            cmd.append(flag)
            cmd.extend(str(x) for x in v)
        else:
            cmd.extend([flag, str(v)])
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    if "RESULT_JSON" not in p.stdout:
        # the child failed before printing; surface its stderr
        tail = (p.stderr or p.stdout or "")[-800:]
        return {"ok": False, "error": f"no RESULT_JSON: {tail}"}
    blob = p.stdout.split("RESULT_JSON", 1)[1].strip().splitlines()[0]
    try:
        return json.loads(blob)
    except Exception as exc:
        return {"ok": False, "error": f"parse: {exc}"}


def fmt(r: dict) -> str:
    if not r.get("ok"):
        return f"FAILED  {str(r.get('error'))[:90]}"
    return (f"IL {r['il_mean']:6.1f} dB   V2 {r['v2_mean']:.3e}   "
            f"|Z| {r['abs_zin_mean']:8.1f} Ω   "
            f"phase {r['phase_deg_mean']:6.1f}°")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", nargs="+", default=["b15", "b20", "b35"])
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--nz", type=int, default=4)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--z-load", type=float, default=2200.0,
                    help="measured optimum for b35; 50 ohm costs 13.1 dB")
    ap.add_argument("--band", type=float, nargs=3, default=None,
                    help="override the band; default is each candidate's WIDE "
                         "band, which is 4.6x tighter across meshes than a "
                         "narrow one")
    ap.add_argument("--npts", type=int, default=21)
    ap.add_argument("--plate-mm", type=float, default=240.0)
    ap.add_argument("--mem-gb", type=float, default=9.0)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    RESULTS.mkdir(exist_ok=True)
    print("single-element through-thickness study")
    print(f"  coaxial pair · plate {args.plate_mm:.0f} mm · "
          f"n={args.n} nz={args.nz} Q={args.q:.0f} Z_load={args.z_load:.0f} Ω")
    print("  band: each candidate's WIDE window (measured 4.6x tighter than "
          "a 1 kHz window)")
    print("  each candidate is swept over ITS OWN rated band")
    print("  ceramic element modelled at its datasheet diameter on the brass "
          "plate\n")

    import candidates as C

    print(f"  {'cand':>5} {'plate':>6} {'elem':>5} {'f_res':>7} {'nhex':>7}  "
          f"{'result':<44}")
    print("  " + "-" * 84)
    out = []
    for key in args.candidates:
        cand = C.by_key(key)
        if args.band:
            lo, hi = args.band[0], args.band[1]
            npts = int(args.band[2])
        else:
            lo, hi = cand.wide_band()
            npts = args.npts
        band = [str(int(round(lo))), str(int(round(hi))), str(npts)]
        r = run_point(candidate=key, n=args.n, nz=args.nz, q=args.q,
                      z_load=args.z_load, plate_mm=args.plate_mm,
                      band=band, mem_gb=args.mem_gb, tag=f"single-{key}")
        out.append(r)
        print(f"  {key:>5} {cand.plate_dia_mm:6.0f} {cand.element_dia_mm:5.0f} "
              f"{cand.f_res_hz/1e3:6.1f}k {r.get('nhex','?'):>7}  {fmt(r)}")

    ok = [r for r in out if r.get("ok")]
    if len(ok) >= 2:
        best = min(ok, key=lambda r: r["il_mean"])
        worst = max(ok, key=lambda r: r["il_mean"])
        print()
        print(f"  best  : {best['candidate']}  IL {best['il_mean']:.1f} dB "
              f"({best['patch_mm']:.0f} mm)")
        print(f"  worst : {worst['candidate']}  IL {worst['il_mean']:.1f} dB "
              f"({worst['patch_mm']:.0f} mm)")
        print(f"  spread: {worst['il_mean'] - best['il_mean']:.1f} dB")

    path = args.json or (RESULTS / "tstudy_single.json")
    Path(path).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {path}")

    # a compact summary table for the web view
    summary = [{k: r.get(k) for k in
                ("candidate", "patch_mm", "t_pzt_mm", "il_mean", "v2_mean",
                 "p_load_mean", "abs_zin_mean", "phase_deg_mean", "nhex", "ok")}
               for r in out]
    (RESULTS / "tstudy_single_summary.json").write_text(
        json.dumps(summary, indent=2))


def zload_sweep() -> None:
    """Find the load that maximises delivered power for one candidate."""
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate", nargs="?", default="b35")
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--q", type=float, default=30.0)
    ap.add_argument("--band", type=float, nargs=3,
                    default=[5000.0, 20000.0, 5.0])
    ap.add_argument("--loads", type=float, nargs="+",
                    default=[50, 200, 500, 1000, 2200, 4700, 10000])
    args = ap.parse_args()
    band = [str(int(args.band[0])), str(int(args.band[1])),
            str(int(args.band[2]))]
    print(f"z_load sweep · candidate {args.candidate} · n={args.n}")
    print(f"  {'Z_load':>9} {'IL dB':>7} {'V2':>11} {'P_load W':>12}")
    rows = []
    for zl in args.loads:
        r = run_point(candidate=args.candidate, n=args.n, q=args.q,
                      z_load=zl, band=band, tag=f"zl{zl:.0f}")
        if not r.get("ok"):
            print(f"  {zl:9.0f}  FAILED {str(r.get('error'))[:60]}")
            continue
        rows.append({"z_load": zl, "il_mean": r["il_mean"],
                     "v2_mean": r["v2_mean"],
                     "p_load_mean": r["p_load_mean"]})
        print(f"  {zl:9.0f} {r['il_mean']:7.1f} {r['v2_mean']:11.3e} "
              f"{r['p_load_mean']:12.3e}")
    if rows:
        best = max(rows, key=lambda r: r["p_load_mean"])
        print(f"\n  best load: {best['z_load']:.0f} Ω  "
              f"P {best['p_load_mean']:.3e} W")
        (RESULTS / "tstudy_zload.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--zload-sweep":
        sys.argv.pop(1)
        zload_sweep()
    else:
        main()
