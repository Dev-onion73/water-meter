#!/usr/bin/env python3
"""Analyse the 240 mm diagnostic and write its convergence verdict."""
from __future__ import annotations

import csv
import json
import math
import pathlib

HERE = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM")
MESHES = [64, 80]
BANDS = ["narrow_9_11", "wide_5_20"]


def load(n: int, band: str) -> tuple[dict, dict]:
    d = json.loads((HERE / "results" / f"n{n}_{band}.json").read_text())
    return d["result"], d["meta"]


def metrics(r: dict) -> dict:
    rows = r["rows"]
    ils = [x["il_db"] for x in rows]
    p_in = sum(x["p_in"] for x in rows) / len(rows)
    p_load = sum(x["p_load"] for x in rows) / len(rows)
    return {
        "points": len(rows),
        "il_mean": sum(ils) / len(ils),
        "il_power": 10 * math.log10(p_in / p_load),
        "v2": sum(x["abs_v2"] for x in rows) / len(rows),
        "p_load": p_load,
        "spread": max(ils) - min(ils),
        "re_min": min(x["re_zin"] for x in rows),
        "nhex": r["nhex"],
        "nv": r["nv"],
        "mesh_ok": r["mesh_ok"],
        "passivity": all(x["re_zin"] > 0 for x in rows),
    }


def delta(a: dict, b: dict) -> dict:
    return {
        "il": b["il_mean"] - a["il_mean"],
        "v2": 100 * (b["v2"] - a["v2"]) / a["v2"],
        "p": 100 * (b["p_load"] - a["p_load"]) / a["p_load"],
    }


def main() -> None:
    met = {band: {n: metrics(load(n, band)[0]) for n in MESHES} for band in BANDS}
    tim = {band: {n: load(n, band)[1] for n in MESHES} for band in BANDS}
    lines = ["# 240 mm b35 diagnostic campaign", ""]
    lines.append("Same b35 stack as the 600 mm campaign; only the plate side length and mesh change. "
                 "This is a coupon, not the KSP600 lid.")
    lines.append("")
    lines.append("**Contact:** perfect bonded brass/steel. **Support:** clamped plate sides. "
                 "**Drive:** 30 Vpp. **Q:** 30. **Load:** 2200 Ω. **Air radiation:** not modelled.")
    lines.append("")
    for band in BANDS:
        lines.append(f"## {band}")
        lines.append("")
        lines.append("| n | hex | nodes | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | spread dB | min ReZ Ω |")
        lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for n in MESHES:
            m = met[band][n]
            lines.append(f"| {n} | {m['nhex']} | {m['nv']} | {m['il_mean']:.3f} | "
                         f"{m['il_power']:.3f} | {m['v2']:.4e} | {m['p_load']:.4e} | "
                         f"{m['spread']:.3f} | {m['re_min']:.2f} |")
        d = delta(met[band][64], met[band][80])
        ok = abs(d["v2"]) <= 5 and abs(d["p"]) <= 5
        lines.append("")
        lines.append(f"n=64 → n=80: ΔIL **{d['il']:+.3f} dB**, ΔV2 **{d['v2']:+.2f}%**, "
                     f"ΔP_load **{d['p']:+.2f}%** → **{'PASS' if ok else 'FAIL'}**")
        lines.append("")
    lines.append("## Verdict")
    lines.append("")
    passes = []
    for band in BANDS:
        d = delta(met[band][64], met[band][80])
        passes.append(abs(d["v2"]) <= 5 and abs(d["p"]) <= 5)
    if all(passes):
        lines.append("**240 mm coupon: mesh-converged in both bands under the 5% gate.** "
                     "It does not validate the 600 mm lid, but it shows the element/boundary model can converge.")
    elif any(passes):
        lines.append("**240 mm coupon: partial convergence.** At least one band passes the 5% gate; "
                     "the other does not. Treat the result as a diagnostic, not a product claim.")
    else:
        lines.append("**240 mm coupon: not mesh-converged in either band.** The problem is not only "
                     "the 600 mm plate size; the Q1/clamped/perfect-bond model is also mesh-sensitive.")
    lines.append("")
    lines.append("### What this establishes")
    lines.append("")
    lines.append("- A same-physics 240 mm coupon with the same b35 stack and bands.")
    lines.append("- A direct check of whether the 600 mm failure is plate-size-specific.")
    lines.append("- A bounded/coupon result only; not the KSP lid, not the dry clamp, not a measurement.")
    (HERE / "RESULTS.md").write_text("\n".join(lines) + "\n")
    with (HERE / "convergence.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["band", "delta_il_db", "delta_v2_pct", "delta_p_load_pct", "gate_5pct"])
        for band in BANDS:
            d = delta(met[band][64], met[band][80])
            w.writerow([band, d["il"], d["v2"], d["p"],
                        abs(d["v2"]) <= 5 and abs(d["p"]) <= 5])
    print("wrote", HERE / "RESULTS.md")


if __name__ == "__main__":
    main()
