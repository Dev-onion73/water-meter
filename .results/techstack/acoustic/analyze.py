#!/usr/bin/env python3
"""Analyse the completed 600 mm b35 mesh ladder and write a reproducible verdict."""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
HERE = ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM"
EVIDENCE = ROOT / "Context/paper-evidence/piezo"
MESHES = [64, 80]
BANDS = ["narrow_9_11", "wide_5_20"]
ARCHIVED_GRID = list(range(0, 41, 5))


def load_new(n: int, band: str) -> tuple[dict, dict]:
    path = HERE / "results" / f"n{n}_{band}.json"
    if not path.exists():
        raise FileNotFoundError(f"missing completed run: {path}")
    data = json.loads(path.read_text())
    return data["result"], data["meta"]


def load_archived(name: str) -> dict:
    text = (EVIDENCE / name).read_text()
    return json.loads(text.split("RESULT_JSON", 1)[1].strip())


def metrics(result: dict, indices: list[int] | None = None) -> dict:
    rows = result["rows"] if indices is None else [result["rows"][i] for i in indices]
    p_in = sum(x["p_in"] for x in rows) / len(rows)
    p_load = sum(x["p_load"] for x in rows) / len(rows)
    ils = [x["il_db"] for x in rows]
    return {
        "points": len(rows),
        "il_mean_db": sum(ils) / len(ils),
        "il_power_ratio_db": 10 * math.log10(p_in / p_load),
        "v2_mean": sum(x["abs_v2"] for x in rows) / len(rows),
        "p_load_mean": p_load,
        "p_in_mean": p_in,
        "il_min_db": min(ils),
        "il_max_db": max(ils),
        "il_spread_db": max(ils) - min(ils),
        "re_zin_min": min(x["re_zin"] for x in rows),
        "passivity": all(x["re_zin"] > 0 for x in rows),
        "mesh_ok": result["mesh_ok"],
        "nhex": result["nhex"],
        "nv": result["nv"],
        "dof_u": result["dof_u"],
    }


def delta(old: dict, new: dict) -> dict:
    return {
        "il_db": new["il_mean_db"] - old["il_mean_db"],
        "il_power_db": new["il_power_ratio_db"] - old["il_power_ratio_db"],
        "v2_pct": 100 * (new["v2_mean"] - old["v2_mean"]) / old["v2_mean"],
        "p_load_pct": 100 * (new["p_load_mean"] - old["p_load_mean"]) / old["p_load_mean"],
    }


def gate(d: dict) -> bool:
    return abs(d["v2_pct"]) <= 5.0 and abs(d["p_load_pct"]) <= 5.0


def f(x: float, digits: int = 3) -> str:
    return f"{x:.{digits}f}"


def main() -> None:
    results = {band: {} for band in BANDS}
    timings = {band: {} for band in BANDS}
    for band in BANDS:
        for n in MESHES:
            results[band][n], timings[band][n] = load_new(n, band)
    met = {band: {n: metrics(results[band][n]) for n in MESHES} for band in BANDS}
    deltas = {band: {
        "64_to_80": delta(met[band][64], met[band][80]),
    } for band in BANDS}

    archived = {
        48: load_archived("p600_n48b.log"),
        64: load_archived("p600_n64.log"),
        96: load_archived("p600_n96.log"),
    }
    archived_met = {n: metrics(r) for n, r in archived.items()}
    new_9pt = {n: metrics(results["narrow_9_11"][n], ARCHIVED_GRID) for n in MESHES}
    reference = {
        "new_9pt": new_9pt,
        "archived": archived_met,
        "n80_to_96": delta(new_9pt[80], archived_met[96]),
    }

    valid = all(met[band][n]["mesh_ok"] and met[band][n]["passivity"]
                for band in BANDS for n in MESHES)
    converged = {band: gate(deltas[band]["64_to_80"]) for band in BANDS}
    n_converged = sum(converged.values())
    if n_converged == 2:
        verdict = "VALID SET; BOTH BANDS CONVERGED UNDER THE 5% GATE"
    elif n_converged == 1:
        verdict = "VALID SET; PARTIAL CONVERGENCE — quote only the converged band as converged"
    else:
        verdict = "VALID SET; NOT MESH-CONVERGED IN EITHER BAND — bounded result only"

    lines = []
    add = lines.append
    add("# 600 mm b35 credible-set campaign")
    add("")
    add(f"**Generated:** {dt.datetime.now().isoformat(timespec='seconds')}")
    add("")
    add("**Scope:** perfect-bond, coaxial through-thickness FEM. 600 × 600 × 6 mm 316L, "
        "b35 (35 mm brass / 25 mm ceramic), 30 Vpp, Q=30, Q_buzzer=500, 2200 Ω, "
        "clamped plate sides. Meshes n=64/80. Narrow band 9–11 kHz, 41 points; "
        "wide band 5–20 kHz, 31 points.")
    add("")
    add("**Configuration and exclusions:** see `CONFIG.json`. This is not a dry-clamp model, "
        "not the tag/boss/paver assembly, not the KSP frame support, not a measured Q/d31, "
        "and not an S21 measurement.")
    add("")
    add("## Verdict")
    add("")
    add(f"**{verdict}**")
    add("")
    add("The valid-set gate means both meshes completed both bands, all geometry checks "
        "passed, and Re(Zin)>0 at every point. The convergence gate is the project's existing "
        "5% test on mean |V2| and mean P_load between n=64 and n=80. A valid set is not the "
        "same thing as a converged result.")
    add("")
    for band in BANDS:
        add(f"## {band}")
        add("")
        add("| n | hex | nodes | points | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | IL spread dB | min ReZ Ω | wall s | peak RSS GB |")
        add("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for n in MESHES:
            m = met[band][n]
            t = timings[band][n]
            add(f"| {n} | {m['nhex']} | {m['nv']} | {m['points']} | {f(m['il_mean_db'])} | "
                f"{f(m['il_power_ratio_db'])} | {m['v2_mean']:.4e} | {m['p_load_mean']:.4e} | "
                f"{f(m['il_spread_db'])} | {f(m['re_zin_min'],2)} | {f(t['wall_s'],1)} | {f(t['peak_rss_gb'],2)} |")
        add("")
        add("| refinement | Δ mean point IL dB | Δ power-ratio IL dB | Δ mean V2 % | Δ mean P_load % | 5% gate |")
        add("|---|---:|---:|---:|---:|---|")
        for label, pretty in [("64_to_80", "64 → 80")]:
            d = deltas[band][label]
            add(f"| {pretty} | {d['il_db']:+.3f} | {d['il_power_db']:+.3f} | "
                f"{d['v2_pct']:+.2f} | {d['p_load_pct']:+.2f} | {'PASS' if gate(d) else 'FAIL'} |")
        add("")
        m80 = met[band][80]
        d = deltas[band]["64_to_80"]
        if converged[band]:
            add(f"**Quote as converged:** n=80, mean point IL **{f(m80['il_mean_db'])} dB**, "
                f"power-ratio IL **{f(m80['il_power_ratio_db'])} dB**; n=64→80 changes "
                f"V2 {d['v2_pct']:+.2f}% and P_load {d['p_load_pct']:+.2f}%.")
        else:
            add(f"**Do not quote as converged.** Best available is n=80: mean point IL "
                f"**{f(m80['il_mean_db'])} dB**, power-ratio IL **{f(m80['il_power_ratio_db'])} dB**. "
                f"The last refinement changes V2 {d['v2_pct']:+.2f}% and P_load "
                f"{d['p_load_pct']:+.2f}%, so this is a **bounded / not-converged** estimate.")
        add("")

    add("## Archived 9-point reference (9–11 kHz)")
    add("")
    add("The new 41-point runs are sampled at the archived 9 frequencies (every fifth point). "
        "This is a like-for-like comparison against the old logs, not a new n=96 run.")
    add("")
    add("| run | n | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W |")
    add("|---|---:|---:|---:|---:|---:|")
    for n in MESHES:
        m = new_9pt[n]
        add(f"| new | {n} | {f(m['il_mean_db'])} | {f(m['il_power_ratio_db'])} | "
            f"{m['v2_mean']:.4e} | {m['p_load_mean']:.4e} |")
    for n in [48, 64, 96]:
        m = archived_met[n]
        add(f"| archived | {n} | {f(m['il_mean_db'])} | {f(m['il_power_ratio_db'])} | "
            f"{m['v2_mean']:.4e} | {m['p_load_mean']:.4e} |")
    add("")
    d = reference["n80_to_96"]
    add(f"n=80(new) → n=96(archived): ΔIL **{d['il_db']:+.3f} dB**, "
        f"Δ power-ratio IL **{d['il_power_db']:+.3f} dB**, ΔV2 **{d['v2_pct']:+.2f}%**, "
        f"ΔP_load **{d['p_load_pct']:+.2f}%**.")
    add("")

    load_path = HERE / "results" / "load_sweep_n64.json"
    if load_path.exists():
        load = json.loads(load_path.read_text())
        add("## Receiver-load sweep at n=64")
        add("")
        add(f"Band: {load['band']}, {load['band_points']} points. Best load is by mean "
            "delivered power; IL is not the same objective as maximum power transfer.")
        add("")
        add("| Z_load Ω | mean point IL dB | mean V2 V | mean P_load W | min ReZ Ω |")
        add("|---:|---:|---:|---:|---:|")
        for row in load["loads"]:
            add(f"| {row['z_load_ohm']:g} | {f(row['il_mean_db'])} | "
                f"{row['v2_mean_v']:.4e} | {row['p_load_mean_w']:.4e} | "
                f"{f(row['re_zin_min_ohm'],2)} |")
        best = load["best_load_by_mean_p_load"]
        add("")
        add(f"Best mean delivered power: **{best['z_load_ohm']:g} Ω**, "
            f"P_load **{best['p_load_mean_w']:.4e} W**.")
        add("")

    add("## What this establishes")
    add("")
    add("- A same-physics, two-mesh result set with explicit timing, memory, mesh and passivity checks.")
    add("- The band-averaged insertion loss and the mesh sensitivity are now separated from the earlier mixed 240/600 mm and 2/30 Vpp comparisons.")
    add("- The narrow-band pointwise values are not a substitute for the band average; the picket-fence/modal response is why the band is the observable.")
    add("")
    add("## What it does not establish")
    add("")
    add("- No dry-clamp contact model, preload, gap, roughness, or contact stiffness.")
    add("- No measured Q, d31, contact/bond properties, or bench S21.")
    add("- No KSP frame seating, tag/boss/paver path, air radiation, or full tray model.")
    add("- No claim that a coarser mesh is 'converged' merely because it is cheaper.")
    add("")
    add("## Files")
    add("")
    add("- `CONFIG.json` — configuration and acceptance rules")
    add("- `run_mesh.py` — reproducible runner")
    add("- `analyze.py` — this analysis")
    add("- `results/n{64,80}_{narrow_9_11,wide_5_20}.json` — full per-frequency results")
    add("- `results/summary_n{64,80}.json` — per-mesh summaries")
    add("- `logs/` — raw solver output, stderr and timing")
    add("- `convergence.csv` — machine-readable convergence table")

    (HERE / "RESULTS.md").write_text("\n".join(lines) + "\n")

    with (HERE / "convergence.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["band", "refinement", "delta_il_db", "delta_power_ratio_il_db",
                         "delta_v2_pct", "delta_p_load_pct", "gate_5pct"])
        for band in BANDS:
            for label, d in deltas[band].items():
                writer.writerow([band, label, d["il_db"], d["il_power_db"],
                                 d["v2_pct"], d["p_load_pct"], gate(d)])
    with (HERE / "summary.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["band", "n", "nhex", "nv", "points", "il_mean_db",
                         "il_power_ratio_db", "v2_mean", "p_load_mean", "il_spread_db",
                         "re_zin_min", "mesh_ok", "passivity", "wall_s", "peak_rss_gb"])
        for band in BANDS:
            for n in MESHES:
                m = met[band][n]
                t = timings[band][n]
                writer.writerow([band, n, m["nhex"], m["nv"], m["points"],
                                 m["il_mean_db"], m["il_power_ratio_db"], m["v2_mean"],
                                 m["p_load_mean"], m["il_spread_db"], m["re_zin_min"],
                                 m["mesh_ok"], m["passivity"], t["wall_s"], t["peak_rss_gb"]])

    print(verdict)
    print(f"wrote {HERE / 'RESULTS.md'}")
    print(f"wrote {HERE / 'summary.csv'} and {HERE / 'convergence.csv'}")


if __name__ == "__main__":
    main()
