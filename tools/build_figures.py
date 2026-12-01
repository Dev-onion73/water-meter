#!/usr/bin/env python3
"""Regenerate the publication figures from the public evidence tree."""
from __future__ import annotations

import csv
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
R = ROOT / ".results"
F = R / "figures"


def copy_existing(name: str) -> None:
    src = ROOT / "Context/paper-evidence/figures" / name
    if src.exists():
        (F / name).write_bytes(src.read_bytes())
        print("copied", name)


def load(path: pathlib.Path):
    return json.loads(path.read_text())


def height_sweep() -> None:
    files = {
        60: "numbers/antenna/antenna_plate600_quick_L133_h60.json",
        80: "numbers/antenna/antenna_plate600_quick_L133_h80.json",
        86: "numbers/antenna/antenna_plate600_quick_L133_h86.json",
        110: "numbers/antenna/antenna_plate600_quick_L133_h110.json",
    }
    data = {h: load(ROOT / ".results" / p) for h, p in files.items()}
    pattern = data[80]
    elev = np.asarray(pattern["elevation_deg"], float)
    gain = np.asarray(pattern["gain_elevation_dBi"], float)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    ax[0].plot(elev, gain, lw=2, color="#0b6e99")
    ax[0].axvline(0, color="#888", lw=0.8, ls="--")
    ax[0].axhline(gain[np.argmin(np.abs(elev))], color="#c44", lw=0.8, ls=":")
    ax[0].set_xlabel("Elevation (deg)")
    ax[0].set_ylabel("Gain (dBi)")
    ax[0].set_title("FDTD elevation cut, 133 mm dipole over 600 mm plate, h=80 mm")
    ax[0].grid(alpha=0.25)
    ax[0].text(0.02, 0.04, "Simulated; not measured", transform=ax[0].transAxes,
               fontsize=8, color="#c44")

    hs = sorted(data)
    dmax = [data[h]["Dmax_dBi"] for h in hs]
    ax[1].plot(hs, dmax, "o-", label="raw FDTD peak directivity", lw=2)
    ax[1].set_xlabel("Antenna height above tray floor (mm)")
    ax[1].set_ylabel("dBi")
    ax[1].set_title("Height sweep, raw FDTD")
    ax[1].grid(alpha=0.25)
    ax[1].legend(fontsize=8)
    ax[1].text(0.02, 0.04, "Raw FDTD; do not mix with the capped credible.json",
               transform=ax[1].transAxes, fontsize=8, color="#c44")
    fig.tight_layout()
    fig.savefig(F / "04-height-sweep.png", dpi=180)
    plt.close(fig)
    print("wrote 04-height-sweep.png")


def convergence() -> None:
    rows = list(csv.DictReader((R / "numbers/acoustic/convergence.csv").open()))
    labels = {"240": "240 mm coupon", "600": "600 mm lid plate"}
    bands = [("narrow 9–11 kHz", "narrow_9_11"), ("wide 5–20 kHz", "wide_5_20")]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    width = 0.18
    x = np.arange(2)
    colors = {"240": ("#177245", "#79b791"), "600": ("#8b1e3f", "#d98aa4")}
    for i, (ds, lab) in enumerate(labels.items()):
        vals = []
        for _, key in bands:
            row = next((r for r in rows if r["dataset"] == ds and r["band"] == key), None)
            vals.append(float(row["delta_v2_pct"]) if row else np.nan)
        ax.bar(x + (i - 0.5) * width * 2, vals, width=width * 2,
               label=f"{lab} ΔV2", color=colors[ds][0])
    ax.axhline(5, color="#555", ls="--", lw=1, label="5% gate")
    ax.set_xticks(x)
    ax.set_xticklabels([b[0] for b in bands])
    ax.set_ylabel("Relative change n64 → n80 (%)")
    ax.set_title("Mesh convergence gate: 240 mm coupon vs 600 mm lid plate")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8)
    ax.text(0.02, 0.95, "240 narrow PASS; 240 wide FAIL on P_load; 600 both FAIL",
            transform=ax.transAxes, fontsize=8, va="top", color="#8b1e3f")
    fig.tight_layout()
    fig.savefig(F / "06-convergence.png", dpi=180)
    plt.close(fig)
    print("wrote 06-convergence.png")


def contact() -> None:
    files = {"240": R / "numbers/acoustic/contact-240.csv",
             "600": R / "numbers/acoustic/contact-600.csv"}
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    for ds, path in files.items():
        rows = list(csv.DictReader(path.open()))
        base = next((r for r in rows if r["case"] == "perfect_bond"), None)
        if not base:
            continue
        use = [r for r in rows if r["case"].startswith("contact_")]
        x = np.arange(len(use))
        y = [float(r["il_mean"]) - float(base["il_mean"]) for r in use]
        ax.plot(x, y, "o-", label=f"{ds} mm coupon/lid", lw=2)
        ax.set_xticks(x)
        ax.set_xticklabels([r["case"].replace("contact_", "").replace("_", "\n") for r in use],
                           fontsize=7)
    ax.axhline(0, color="#555", lw=0.8)
    ax.set_ylabel("ΔIL vs perfect bond (dB)")
    ax.set_title("Dry-contact sensitivity at 9.5–10.5 kHz")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8)
    ax.text(0.02, 0.95, "Continuum contact-layer approximation; relative only",
            transform=ax.transAxes, fontsize=8, va="top", color="#8b1e3f")
    fig.tight_layout()
    fig.savefig(F / "07-contact-sensitivity.png", dpi=180)
    plt.close(fig)
    print("wrote 07-contact-sensitivity.png")


def main() -> None:
    F.mkdir(parents=True, exist_ok=True)
    for name in ("01-lid-clamp-section.png", "02-lid-iso.png",
                 "03-antenna-flush.png", "05-loss.png"):
        copy_existing(name)
    height_sweep()
    convergence()
    contact()


if __name__ == "__main__":
    main()
