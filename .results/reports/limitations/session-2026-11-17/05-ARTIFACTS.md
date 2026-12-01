# Artifacts created and modified

All paths relative to `/run/media/Monke/SN_data/Projects/water-meter/`.

---

## 1. New MATLAB functions

`Pit-Modelling/simulation_preparation/`

| File | Purpose |
|---|---|
| `pit_433_scene.m` | Shared scene construction. Single definition used by both the mesh builder and the cell-count gate, so they cannot drift. |
| `pit_433_resolution.m` | The voxel resolution ladder (40/80 mm for R1/R2/A1; 70/140 mm for I1). Single source of truth. |
| `pit_433_voxel_opts.m` | Shared voxeliser options. Pins the local antenna cap at 5 mm x/y, 2.5 mm z. |
| `full_pit_433_cases.m` | Case enumeration — the 738-case matrix. |
| `full_pit_433_paths.m` | Stem and directory layout helpers. |
| `estimate_full_pit_433_cells.m` | Cell-count / memory gate. Returns cells and projected peak GB before any mesh is written. |
| `build_full_pit_433_meshes_coarse.m` | Coarse rebuild driver. Resumable, logs to `MANIFEST-coarse.csv`, **no shutdown path**. |
| `export_full_pit_433_config.m` | Palace Driven config exporter. Resolves materials from the mesh's own `$PhysicalNames`; unresolved keys are a hard error. Writes a `.probes.json` role sidecar. |

## 2. Modified MATLAB functions

| File | Change |
|---|---|
| `simulation_preparation/build_433_pit_catalog_mesh.m` | Refactored to use the shared helpers; added optional 8th `res` argument; 7-argument behaviour preserved. |
| `simulation_preparation/audit_433_pit_mesh.m` | Added optional `res` argument; records voxel resolution in the audit header. |

## 3. New shell / Python tooling

`Test-Runs/Full-Pit-Run-433/`

| File | Purpose |
|---|---|
| `run-full-solve.sh` | Sequential solve driver. Resumable, audit-gated, retries failures (`MAX_ATTEMPTS=2`), re-scans the mesh tree between passes, **no shutdown path**. |
| `source/analyze_full_pit_433.py` | Per-case metric extraction. Emits `<stem>.metrics.json`. Sets `status = FAIL_NOT_CONVERGED` when GMRES reports no convergence. |
| `source/summarize_full_pit_433.py` | Aggregates all metrics into `metrics-all-cases.csv`, `SUMMARY.md` and figures. **Sole writer** of the CSV. |
| `source/validate_full_pit_433.py` | Physical and structural checks: energy conservation, η ordering, S11 sanity, probe roles, material direction, coverage. |

## 4. Documentation

| File | Purpose |
|---|---|
| `Test-Runs/Full-Pit-Run-433/SOLVE-README.md` | Explains the two-stage process, why the meshes were rebuilt, the `MaxSize` constraint, the metric definitions, and the superseded S8 result. |

## 5. Literature / prior art

`Context/Lit-review/.model/passive-backscatter-lora-pit-2026/`

| File | Status |
|---|---|
| `FEASIBILITY-2026-11-18.md` | **New.** Quantitative feasibility evaluation, break-even arithmetic, prior-art update, negative search findings. |
| `MANIFEST.md` | Modified — §0 update summary added. |
| `_rejected/REJECTED.md` | Modified — Katanbaf NSDI '21 reclassified as peer-reviewed. |

Pre-existing in that directory (not created this session): `README.md`,
`REVIEW.md`, `PRIOR-ART.md`, `NOVELTY.md`, `papers/`, `patents/`.

## 6. Data trees created

| Path | Size | Contents |
|---|---:|---|
| `Test-Runs/Full-Pit-Run-433/coarse/` | **47 GB** | 738 coarse meshes + 738 audits + `MANIFEST-coarse.csv` + build log |
| `Test-Runs/Full-Pit-Run-433/results/` | 107 MB | Per-case run directories mirroring the mesh tree |

### Results tree shape

```
results/
  R1/S1/C-D/runs/<stem>/
  R1/C1/C-D/C-N/runs/<stem>/
  A1/...  R2-01/...  R2-04/...  I1/...
  metrics-all-cases.csv
  SUMMARY.md
  figures/
```

Each run directory contains:

```
<stem>.json           Palace config actually used
<stem>.probes.json    probe roles + resolved material provenance
<stem>.log            Palace stdout/stderr
<stem>.metrics.json   extracted metrics
.attempts             retry counter
postpro_<stem>/       port-S, port-V, port-I, farfield-rE, surface-F,
                      probe-E, probe-B, domain-E, error-indicators
```

`postpro_<stem>/paraview/` is deleted after extraction.

## 7. Plan file

`~/.commandcode/plans/full-pit-433-solve-and-report.md` — the approved plan,
including §11 "Deviations from the plan as executed".

---

## 8. Not modified — deliberately

The **original mesh trees** `R1/`, `R2-01/`, `R2-04/`, `A1/`, `I1/` under
`Test-Runs/Full-Pit-Run-433/` are **untouched**. They are `root`-owned and were
preserved as provenance. The coarse rebuild went to a parallel `coarse/` tree
instead.

The pre-existing `MANIFEST.csv` (720 rows, all PASS) is also untouched.
