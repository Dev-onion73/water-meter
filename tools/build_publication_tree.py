#!/usr/bin/env python3
"""Build the public .results evidence tree for the conference paper.

The tree contains real files, not symlinks, so GitHub renders every link.
Only paper-relevant evidence is copied. The old symlink view is preserved in
.dump/results-pre-paper.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import shutil

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
R = ROOT / ".results"


def cp(src: str | pathlib.Path, dst: str | pathlib.Path) -> None:
    s = ROOT / src if isinstance(src, str) else src
    d = R / dst if isinstance(dst, str) else dst
    if not s.exists():
        print(f"MISSING {s}")
        return
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(s, d)
    print(f"copied {s.relative_to(ROOT)} -> {d.relative_to(ROOT)}")


def main() -> None:
    # ---------------------------------------------------------------- antenna
    antenna = [
        "antenna_plate600_quick_L133_h80.json",
        "antenna_plate600_quick_L133_er3_h80.json",
        "antenna_plate600_quick_L133_h86.json",
        "antenna_free_quick_L133_h86.json",
        "antenna_plate600_quick_L133_h60.json",
        "antenna_plate600_quick_L133_h110.json",
    ]
    for name in antenna:
        cp(f"Context/paper-evidence/antenna/{name}", f"numbers/antenna/{name}")
    cp("Test-Runs/PIEZO-SIMULATION/3d-sandbox/results/antenna_free_L133_h80.json",
       "numbers/antenna/antenna_free_lossy_L133_h80.json")

    # --------------------------------------------------------------- acoustic
    for n in (64, 80):
        for band in ("narrow_9_11", "wide_5_20"):
            cp(f"Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/results/n{n}_{band}.json",
               f"numbers/acoustic/240_n{n}_{band}.json")
            cp(f"Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/results/n{n}_{band}.json",
               f"numbers/acoustic/600_n{n}_{band}.json")
    for n in (64, 80):
        cp(f"Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/results/summary_n{n}.json",
           f"numbers/acoustic/240_summary_n{n}.json")
        cp(f"Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/results/summary_n{n}.json",
           f"numbers/acoustic/600_summary_n{n}.json")
    cp("Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/results/load_sweep_n64.csv",
       "numbers/acoustic/load_sweep_600_n64.csv")
    cp("Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/contact/contact_matrix.csv",
       "numbers/acoustic/contact-240.csv")
    cp("Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/contact600/contact600.csv",
       "numbers/acoustic/contact-600.csv")

    # convergence table with dataset column
    rows = []
    for dataset, path in (
        ("240", ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/convergence.csv"),
        ("600", ROOT / "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/convergence.csv"),
    ):
        if not path.exists():
            print(f"MISSING {path}")
            continue
        with path.open() as fh:
            for row in csv.DictReader(fh):
                rows.append({"dataset": dataset, **row})
    with (R / "numbers/acoustic/convergence.csv").open("w", newline="") as fh:
        fields = ["dataset", "band"]
        for row in rows:
            for key in row:
                if key not in fields:
                    fields.append(key)
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("wrote numbers/acoustic/convergence.csv")

    # n=96 archived reference
    n96 = (ROOT / "Context/paper-evidence/piezo/p600_n96.log").read_text()
    n96d = json.loads(n96.split("RESULT_JSON", 1)[1].strip())
    (R / "numbers/acoustic/600_n96_reference.json").write_text(json.dumps({
        "note": "archived 9-point 600 mm reference; not rerun in the new campaign",
        "source": "Context/paper-evidence/piezo/p600_n96.log",
        "result": n96d,
    }, indent=2))

    # ------------------------------------------------------------- mesh/metal
    cp("Context/paper-evidence/mesh/mesh_audit.json", "numbers/mesh/mesh_audit.json")
    cp("Context/paper-evidence/mesh/audit.txt", "numbers/mesh/audit.txt")
    cp("Context/paper-evidence/context/metal_comparison.csv",
       "numbers/metal/metal-comparison.csv")

    # ---------------------------------------------------------------- physics
    f = 865e6
    mu0 = 4 * math.pi * 1e-7
    sigma = 1.35e6
    t = 0.006
    delta = math.sqrt(2 / (2 * math.pi * f * mu0 * sigma))
    (R / "numbers/physics/rf-skin-depth.json").write_text(json.dumps({
        "frequency_hz": f,
        "material": "316L stainless steel",
        "conductivity_s_per_m": sigma,
        "relative_permeability": 1.0,
        "thickness_m": t,
        "skin_depth_m": delta,
        "skin_depths": t / delta,
        "attenuation_db": 8.686 * t / delta,
        "status": "closed-form bulk calculation; not a seam or lid measurement",
    }, indent=2))
    (R / "numbers/physics/acoustic-steel.json").write_text(json.dumps({
        "frequency_hz": 10000.0,
        "thickness_m": t,
        "steel_absorption_db_upper": 0.2,
        "old_0_004_db_status": "rounding residual of the energy-chain decomposition; not a mass-law transmission",
        "mass_law_air_db_for_context": 71.2,
        "mass_law_note": "A 6 mm steel plate in air has a mass-law TL near 71 dB at 10 kHz; the bonded path is not air-loaded.",
        "status": "steel absorption is negligible; the link loss is transducer conversion, mismatch and contact",
    }, indent=2))

    # ----------------------------------------------------------------- energy
    lifetime = json.loads((ROOT / "Context/hybrid-tag-system/results/lifetime.json").read_text())
    readings = lifetime["readings"]
    e_tx = lifetime["e_tx_j"]
    e_total = lifetime["e_total_j"]
    e_drive = 1.05e-3 * 0.28 * readings
    (R / "numbers/energy/tag-budget.json").write_text(json.dumps({
        "readings_10yr": readings,
        "energy_per_reading_uj": lifetime["e_per_reading_uJ"],
        "tag_energy_j": e_total,
        "tag_capacity_mah": lifetime["mah_total"],
        "battery_options": [
            {"cell": "CR2032", "capacity_mah": 225, "verdict": "fails at about 8 years"},
            {"cell": "CR2477", "capacity_mah": 1000, "verdict": "covers 10 years with margin"},
            {"cell": "AA Li-SOCl2", "capacity_mah": 2600, "verdict": "covers 10 years"},
        ],
        "assumptions": "14 dBm, 280 ms airtime, hourly reading, stated MCU and listen currents",
        "status": "arithmetic budget, not a measured current profile",
    }, indent=2))
    (R / "numbers/energy/pit-budget.json").write_text(json.dumps({
        "readings_10yr": readings,
        "drive_power_real_w": 1.05e-3,
        "burst_s": 0.28,
        "real_drive_energy_j": e_drive,
        "real_drive_energy_wh": e_drive / 3600,
        "system_upper_wh": 0.3,
        "wrong_legacy_mah_pit": lifetime["mah_pit"],
        "wrong_legacy_note": "The legacy value divided tag TX energy by piezo IL. It is not the pit drive energy.",
        "status": "real piezo drive is about 0.007 Wh/10 yr; the 0.3 Wh system upper bound includes a badly matched amplifier",
    }, indent=2))

    # ---------------------------------------------------------------- reports
    report_map = {
        "Context/paper-evidence/context/METAL-REPORT.md": "reports/findings/metal-report.md",
        "Context/paper-evidence/context/S2-answer-R1.md": "reports/findings/s2-answer-r1.md",
        "Context/Antenna/S1-closure.md": "reports/findings/s1-closure.md",
        "Context/hybrid-tag-system/LOSS.md": "reports/findings/loss.md",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/CONVERGENCE.md": "reports/limitations/piezo-convergence.md",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/P4-P5-STATUS.md": "reports/limitations/piezo-p4p5-status.md",
        "Test-Runs/PIEZO-SIMULATION/LID-DEFINITION.md": "reports/method/lid-definition.md",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/DATASHEET-35MM.md": "reports/method/piezo-datasheet-35mm.md",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/DESIGN-AND-PROGRESS.md": "reports/method/piezo-design-progress.md",
        "Test-Runs/PIEZO-SIMULATION/3D-STATUS.md": "reports/method/piezo-3d-status.md",
        "Test-Runs/PIEZO-SIMULATION/.dump/status-docs/3D-METHODOLOGY.md": "reports/method/piezo-3d-methodology.md",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/contact/CONTACT-SWEEP.md": "reports/findings/contact-240.md",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/contact600/CONTACT-600.md": "reports/findings/contact-600.md",
    }
    for src, dst in report_map.items():
        cp(src, dst)
    # session handover
    session_src = ROOT / "Context/paper-evidence/session"
    session_dst = R / "reports/limitations/session-2026-11-17"
    session_dst.mkdir(parents=True, exist_ok=True)
    for p in sorted(session_src.glob("*")):
        if p.is_file():
            shutil.copy2(p, session_dst / p.name)
    print("copied session handover")

    # --------------------------------------------------------------- techstack
    tech = {
        "Context/hybrid-tag-system/scripts/antenna_dipole_over_plate.m": "techstack/antenna/antenna-deck.m",
        "Context/hybrid-tag-system/scripts/range_model.py": "techstack/antenna/range-model.py",
        "Context/hybrid-tag-system/scripts/lifetime.py": "techstack/energy/lifetime.py",
        "Context/hybrid-tag-system/scripts/lid_mesh.py": "techstack/lid/lid-mesh.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/tmesh.py": "techstack/acoustic/tmesh.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/piezo3d.py": "techstack/acoustic/piezo3d.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/tpoint.py": "techstack/acoustic/tpoint.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/hexmesh.py": "techstack/acoustic/hexmesh.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/grid1d.py": "techstack/acoustic/grid1d.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/candidates.py": "techstack/acoustic/candidates.py",
        "Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/tsystem.py": "techstack/energy/tsystem.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/run_mesh.py": "techstack/acoustic/run_mesh.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/analyze.py": "techstack/acoustic/analyze.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-600MM/run_contact_600.py": "techstack/acoustic/run_contact_600.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/run_240.py": "techstack/acoustic/run_240.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/analyze_240.py": "techstack/acoustic/analyze_240.py",
        "Test-Runs/PIEZO-SIMULATION/CREDIBLE-SET-240MM/run_contact_sweep.py": "techstack/acoustic/run_contact_sweep.py",
    }
    for src, dst in tech.items():
        cp(src, dst)

    # ----------------------------------------------------------------- survey
    cp("Context/Lit-review/Literature-Review.xlsx", "Survey/lit-survey/Literature-Review.xlsx")
    for name in [
        "Study on Radio Wave Transparency Improvement of Concrete Focusing on Internal Water Content.pdf",
        "Wideband-Magnetic-Induction-Wireless-Communications-in-Challenging-Underground-Environments.pdf",
        "mining-05-00014-v2.pdf",
        "2304_compressed.pdf",
    ]:
        cp(f"Context/Lit-review/{name}", f"Survey/lit-survey/{name}")
    for name in ["MANIFEST.md", "NOVELTY.md", "PRIOR-ART.md", "README.md", "REVIEW.md", "search-log.md"]:
        cp(f"Context/paper-evidence/prior-art/{name}", f"Survey/prior-art/{name}")
    for src, dst in [
        ("Context/Lit-review/.model/piezo-through-metal-lid-2026/patents/US5982297A.pdf", "patent-US5982297A-welle.pdf"),
        ("Context/Lit-review/.model/piezo-through-metal-lid-2026/patents/US10749241B2.pdf", "patent-US10749241B2-water-meter-lid.pdf"),
        ("Context/Lit-review/.model/piezo-through-metal-lid-2026/patents/US10594409B2.pdf", "patent-US10594409B2.pdf"),
        ("Context/Lit-review/.model/piezo-through-metal-lid-2026/patents/US9455791B2.pdf", "patent-US9455791B2.pdf"),
        ("Context/Lit-review/.model/passive-backscatter-lora-pit-2026/patents/US11271324B2-pit-cover-passive-repeater.pdf", "patent-US11271324B2-pit-cover.pdf"),
        ("Context/Lit-review/.model/passive-backscatter-lora-pit-2026/patents/US6617976B2-pit-lid-mounted-antenna.pdf", "patent-US6617976B2-pit-lid-antenna.pdf"),
    ]:
        cp(src, f"Survey/prior-art/{dst}")

    print("publication tree built")


if __name__ == "__main__":
    main()
