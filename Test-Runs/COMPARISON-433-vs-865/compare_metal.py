#!/usr/bin/env python3
"""Matched 433 vs 865 comparison for the metal-lid campaign.

Same pit, position, mesh ladder and materials as the concrete comparison, but
with the metal-lid geometry: 6 mm mild-steel plate, 2 mm clearance, R2-04
pavers removed to expose the plate. The antenna is scaled per band:
433 uses 307.68 x 199.76 mm on 500 x 350 mm ground with 20 mm foam;
865 uses 154.02 x 100 mm on 300 x 250 mm ground with 10 mm foam.

Writes metal_comparison.csv and METAL-REPORT.md next to the concrete outputs.
"""
from pathlib import Path
import csv
import json
import math
import re
import statistics

ROOT = Path("/run/media/Monke/SN_data/Projects/water-meter/Test-Runs")
TREES = {
    "433": ROOT / "Metal-Lid-433" / "res-subset" / "runs",
    "865": ROOT / "Metal-Lid-865" / "res-subset" / "runs",
}
OUT = ROOT / "COMPARISON-433-vs-865"
OUT.mkdir(parents=True, exist_ok=True)

FIELDS = [
    "rel", "position_m", "pit", "soil", "surround_concrete", "pit_concrete",
    "status_433", "status_865",
    "eta_rad_433", "eta_rad_865", "eta_rad_delta_db",
    "eta_pen_433", "eta_pen_865", "eta_pen_delta_db",
    "eta_total_433", "eta_total_865", "eta_total_delta_db",
    "s11_433", "s11_865", "s11_delta_db",
    "directivity_433", "directivity_865", "directivity_delta_db",
    "gain_433", "gain_865", "gain_delta_db",
    "wall_433", "wall_865", "mem_433", "mem_865",
    "cells_433", "cells_865",
]


def load(tree):
    rows = {}
    for path in tree.rglob("*.metrics.json"):
        rel = path.parent.parent.relative_to(tree).as_posix()
        stem = path.name[: -len(".metrics.json")]
        norm = stem.replace("_a1-433_", "_a1-BAND_").replace("_a1-865_", "_a1-BAND_")
        try:
            rows[(rel, norm)] = json.loads(path.read_text())
        except Exception:
            continue
    return rows


def num(m, key):
    value = m.get(key) if m else None
    return float(value) if isinstance(value, (int, float)) else None


def db_ratio(a, b):
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return 10.0 * math.log10(a / b)


def delta(a, b):
    if a is None or b is None:
        return None
    return a - b


def parse_rel(rel):
    seg = rel.split("/")
    pit, soil = seg[0], seg[1]
    if soil == "C1":
        ext, pit_c = seg[2], seg[3]
    else:
        ext, pit_c = "", seg[2]
    return pit, soil, ext, pit_c


def position(stem):
    m = re.search(r"_z(\d{4})(?:_metal)?_tierC$", stem)
    return int(m.group(1)) / 1000.0 if m else None


def fmt(value, spec="{:.2f}"):
    return spec.format(value) if isinstance(value, (int, float)) else "—"


def main():
    trees = {band: load(tree) for band, tree in TREES.items()}
    keys = sorted(set(trees["433"]) | set(trees["865"]))

    rows = []
    for rel, norm in keys:
        a = trees["433"].get((rel, norm))
        b = trees["865"].get((rel, norm))
        pit, soil, ext, pit_c = parse_rel(rel)
        pos = position(norm.replace("_a1-BAND_", "_a1-433_"))
        row = {
            "rel": rel,
            "position_m": pos,
            "pit": pit,
            "soil": soil,
            "surround_concrete": ext,
            "pit_concrete": pit_c,
            "status_433": (a or {}).get("status", "MISSING"),
            "status_865": (b or {}).get("status", "MISSING"),
            "eta_rad_433": num(a, "eta_rad_pct"),
            "eta_rad_865": num(b, "eta_rad_pct"),
            "eta_rad_delta_db": db_ratio(num(b, "eta_rad_pct"), num(a, "eta_rad_pct")),
            "eta_pen_433": num(a, "eta_pen_pct"),
            "eta_pen_865": num(b, "eta_pen_pct"),
            "eta_pen_delta_db": db_ratio(num(b, "eta_pen_pct"), num(a, "eta_pen_pct")),
            "eta_total_433": num(a, "eta_total_pct"),
            "eta_total_865": num(b, "eta_total_pct"),
            "eta_total_delta_db": db_ratio(num(b, "eta_total_pct"), num(a, "eta_total_pct")),
            "s11_433": num(a, "s11_db"),
            "s11_865": num(b, "s11_db"),
            "s11_delta_db": delta(num(b, "s11_db"), num(a, "s11_db")),
            "directivity_433": num(a, "directivity_dbi"),
            "directivity_865": num(b, "directivity_dbi"),
            "directivity_delta_db": delta(num(b, "directivity_dbi"), num(a, "directivity_dbi")),
            "gain_433": num(a, "gain_dbi"),
            "gain_865": num(b, "gain_dbi"),
            "gain_delta_db": delta(num(b, "gain_dbi"), num(a, "gain_dbi")),
            "wall_433": num(a, "wall_s"),
            "wall_865": num(b, "wall_s"),
            "mem_433": num(a, "peak_mem_gb"),
            "mem_865": num(b, "peak_mem_gb"),
            "cells_433": num(a, "mesh_cells"),
            "cells_865": num(b, "mesh_cells"),
        }
        rows.append(row)

    with open(OUT / "metal_comparison.csv", "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    matched = [r for r in rows if r["status_433"] == "OK" and r["status_865"] == "OK"]
    failed_433 = [r for r in rows if r["status_433"] != "OK"]
    failed_865 = [r for r in rows if r["status_865"] != "OK"]

    def stats(values):
        clean = [v for v in values if isinstance(v, (int, float))]
        if not clean:
            return None, None
        return statistics.mean(clean), statistics.median(clean)

    def summary_line(label, key):
        mean, median = stats([r[key] for r in matched])
        n = len([r for r in matched if isinstance(r[key], (int, float))])
        return f"| {label} | {fmt(mean)} | {fmt(median)} | {n} |"

    lines = [
        "# 433 vs 865 MHz — matched metal-lid comparison",
        "",
        f"Matched cases with both bands converged: **{len(matched)}**.",
        f"433 non-converged: **{len(failed_433)}**; 865 non-converged: **{len(failed_865)}**.",
        "",
        "Geometry: R1/A1/I1 replace the concrete cover with a 6 mm mild-steel lid",
        "and 2 mm clearance. R2-04 already contains a 6 mm steel access plate in",
        "both campaigns; the metal variant removes the 60 mm paver slab, so",
        "R2-04-metal is the exposed-plate case. The paver-covered R2-04 is the",
        "baseline in REPORT.md. Same pit, position and mesh ladder, with the scaled",
        "antenna: 433 uses 307.68 × 199.76 mm on 500 × 350 mm ground, 20 mm foam;",
        "865 uses 154.02 × 100 mm on 300 × 250 mm ground, 10 mm foam.",
        "",
        "Δ values are 10·log10(865/433) for efficiencies and 865 − 433 for dB",
        "quantities. Positive Δη means higher efficiency at 865; negative ΔS11",
        "means a better match at 865. Non-converged runs are excluded from every",
        "matched statistic.",
        "",
        "## Summary (matched converged pairs)",
        "",
        "| Quantity | Mean Δ | Median Δ | n |",
        "|---|---:|---:|---:|",
        summary_line("η_rad, dB", "eta_rad_delta_db"),
        summary_line("η_pen, dB", "eta_pen_delta_db"),
        summary_line("η_total, dB", "eta_total_delta_db"),
        summary_line("S11, dB", "s11_delta_db"),
        summary_line("Directivity, dB", "directivity_delta_db"),
        summary_line("Gain, dB", "gain_delta_db"),
        "",
        "## By pit / path (mean Δ)",
        "",
        "| Path | n | Δη_rad dB | Δη_pen dB | Δη_total dB | ΔS11 dB |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for rel in sorted({r["rel"] for r in matched}):
        group = [r for r in matched if r["rel"] == rel]
        means = []
        for key in ("eta_rad_delta_db", "eta_pen_delta_db", "eta_total_delta_db", "s11_delta_db"):
            mean, _ = stats([r[key] for r in group])
            means.append(fmt(mean))
        lines.append(f"| {rel} | {len(group)} | " + " | ".join(means) + " |")

    lines += [
        "",
        "## Matched cases",
        "",
        "| Path | z m | η_rad 433 | η_rad 865 | Δη_rad dB | η_pen 433 | η_pen 865 | Δη_pen dB | η_tot 433 | η_tot 865 | S11 433 | S11 865 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in sorted(matched, key=lambda x: (x["rel"], x["position_m"] or 0)):
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                r["rel"], fmt(r["position_m"], "{:.2f}"),
                fmt(r["eta_rad_433"]), fmt(r["eta_rad_865"]), fmt(r["eta_rad_delta_db"]),
                fmt(r["eta_pen_433"]), fmt(r["eta_pen_865"]), fmt(r["eta_pen_delta_db"]),
                fmt(r["eta_total_433"]), fmt(r["eta_total_865"]),
                fmt(r["s11_433"]), fmt(r["s11_865"]),
            )
        )

    r2 = sorted([r for r in rows if r["rel"] == "R2-04/C1/C-D/C-D"],
                key=lambda x: x["position_m"] or 0)
    lines += [
        "",
        "## R2-04 sweep (metal lid)",
        "",
        "| z m | η_rad 433 | η_rad 865 | η_pen 433 | η_pen 865 | η_tot 433 | η_tot 865 | S11 433 | S11 865 |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in r2:
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                fmt(r["position_m"], "{:.2f}"),
                fmt(r["eta_rad_433"]), fmt(r["eta_rad_865"]),
                fmt(r["eta_pen_433"]), fmt(r["eta_pen_865"]),
                fmt(r["eta_total_433"]), fmt(r["eta_total_865"]),
                fmt(r["s11_433"]), fmt(r["s11_865"]),
            )
        )

    lines += ["", "## Non-converged (excluded)", ""]
    for r in sorted(failed_433 + failed_865,
                    key=lambda x: (x["rel"], x["position_m"] or 0)):
        lines.append(
            f"- {r['rel']} z{r['position_m']:.2f}: "
            f"433 {r['status_433']}, 865 {r['status_865']}"
        )

    (OUT / "METAL-REPORT.md").write_text("\n".join(lines) + "\n")
    print(f"matched={len(matched)} failed_433={len(failed_433)} failed_865={len(failed_865)}")
    print(OUT / "METAL-REPORT.md")


if __name__ == "__main__":
    main()
