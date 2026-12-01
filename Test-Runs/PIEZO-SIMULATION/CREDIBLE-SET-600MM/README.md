# 600 mm b35 credible-set campaign

Purpose: replace mixed-provenance piezo numbers (240 mm vs 600 mm, 2 Vpp vs 30 Vpp,
single meshes vs ladders) with one same-physics, three-mesh result set and an
explicit convergence verdict.

## What is being run

- Geometry: 600 × 600 × 6 mm 316L plate, b35 (35 mm brass / 25 mm ceramic),
  coaxial TX/RX on opposite faces.
- Physics: 30 Vpp (`vin=15 V` amplitude), Q=30, Q_buzzer=500, 2200 Ω receiver
  load, clamped plate sides, **perfect bonded brass/steel contact**.
- Meshes: **n = 64, 80**. n=48/n=96 are kept as external references only.
- Bands:
  - narrow: 9–11 kHz, 41 points, 50 Hz spacing;
  - wide: 5–20 kHz, 31 points, 500 Hz spacing.
- Load sweep: n=64, seven receiver loads, five points across 9–11 kHz.

## Acceptance

- **Valid set:** all three meshes finish both bands, all mesh checks pass, and
  `Re(Zin)>0` at every frequency.
- **Converged band:** n=64 → n=80 changes mean `|V2|` and mean `P_load` by no
  more than 5% (the project's existing convergence-gate criterion).
- If that fails, the result is **bounded / not converged**, not relabelled
  "credible". A coarser mesh is never selected just because it is cheaper.

## Important exclusions

This is **not** a dry-clamp contact model. It has no preload, contact stiffness,
surface roughness, or gap. It is not the tag/boss/paver assembly, not the KSP
frame support, not a measured Q or d31, not an S21 extraction, and not a bench
measurement.

## Reproduce

From this directory:

```bash
../../../.venv/bin/python run_mesh.py --n 64 --threads 4
../../../.venv/bin/python run_mesh.py --n 80 --threads 4
../../../.venv/bin/python run_load_sweep.py --n 64 --points 5
../../../.venv/bin/python analyze.py
```

(The Python path above assumes the project root is three directories up; the
scripts themselves use the absolute project path.)

## Outputs

- `CONFIG.json` — physics, meshes, bands and acceptance rules
- `results/n{n}_{band}.json` — full per-frequency data and run metadata
- `results/summary_n{n}.json` — per-mesh summary
- `results/load_sweep_n64.json` and `.csv` — load sweep
- `summary.csv`, `convergence.csv` — machine-readable tables
- `RESULTS.md` — final convergence verdict and quotable statements
- `logs/` — raw solver output, stderr and timing
