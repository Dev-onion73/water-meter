# Artefact inventory — what exists, where, and how much

**Compiled:** 2026-11-30 from `du`, `find`, and `git ls-files`.

---

## 1. Sizes

| directory | size | tracked files | what it holds |
|---|---:|---:|---|
| `Antenna-Modelling/` | **29 GB** | 190 | S1 design, S2 sample runs, S3–S8 Palace campaigns, probe scripts |
| `Test-Runs/` | **12 GB** | **0** | Full-pit 433/865, metal-lid runs, piezo simulation, lid Palace |
| `Context/` | 370 MB | 12 | documentation, literature corpora, session handovers |
| `Pit-Modelling/` | 100 MB | 209 | pit geometry, voxeliser, exporters, validation |
| **repository total** | **41 GB** | ~411 | |

**The single most significant fact in this table:** `Test-Runs/` holds 12 GB and
**zero tracked files**. The most recent commit (`7884a1c`, 2026-11-10) predates
every pivot in `PIVOTS.md`.

---

## 2. File counts

| type | count |
|---|---:|
| `.msh` meshes | 207 |
| `.json` result files | 1,215 |
| `.md` documents | 239 |
| `.py` scripts | 120 |
| `.m` + `.edp` sources | 247 |
| git commits | 3 |

**1,215 result files, 0 bench measurements.**

---

## 3. Where the numbers live

| question | artefact |
|---|---|
| S1 antenna candidates | `Context/Antenna/S1-closure.md` |
| Pit geometry / moisture | `Context/Pit/` (5 docs) |
| S2 pit penalty (−11.7 dB) | `Context/.dump/05-S2-results/S2-answer-R1.md` |
| In-pit efficiency (11.36 %) | `Context/efficiency-report/EFFICIENCY-REPORT.md` |
| 720-mesh campaign | `Test-Runs/Full-Pit-Run-433/` |
| 433 vs 865 comparison | `Test-Runs/COMPARISON-433-vs-865/REPORT.md` |
| Piezo 2D reference | `Test-Runs/PIEZO-SIMULATION/FULLSTACK-STATUS.md` |
| Piezo 3D machinery + gates | `Test-Runs/PIEZO-SIMULATION/3d-sandbox/` |
| Piezo convergence diagnosis | `Test-Runs/PIEZO-SIMULATION/3d-sandbox/CONVERGENCE.md` |
| Tag architecture + numbers | `Context/hybrid-tag-system/CONTEXT.md`, `RESULTS.md` |
| Lid mesh (audited) | `Context/hybrid-tag-system/mesh/mesh_audit.json` |
| Palace lid case | `Test-Runs/LID-PALACE/` |
| Antenna results (current) | `Context/hybrid-tag-system/results/antenna_*.json` |
| Piezo energy chain | `.../3d-sandbox/results/tenergychain.json` |
| Q measurement kit | `.../3d-sandbox/measurement/` |

---

## 4. Literature corpora

Five, all under `Context/Lit-review/.model/`:

| corpus | opened | files | verdict |
|---|---|---:|---|
| `passive-backscatter-lora-pit-2026` | 2026-11-11 | patents + papers | **architecture rejected** on prior art |
| `piezo-through-metal-lid-2026` | 2026-11-20 | 17 patents, 1 paper, 3 grey | generic link **not novel** |
| `antenna-materials-2023-2026` | — | 8 papers + datasheets | substrate evidence base |
| `palace-solver-validation-2026` | — | benchmarks | solver validation |
| `pit-concrete-surveys-2023-2026` | — | mostly empty | **no survey exists** (a finding) |
| `hybrid-tag-rx-2026` | 2026-11-30 | 1 counted, 9 context | architecture **already published** (Schaechtle 2026) |

Each uses the same 7-file skeleton: `README`, `MANIFEST`, `REVIEW`, `NOVELTY`
(where applicable), `search-log`, `access-log`, `_rejected/`.

---

## 5. Simulation campaigns

| campaign | meshes / runs | cells | outcome |
|---|---:|---:|---|
| Palace tier A/B/C (R1) | 34 configs | — | convergence tiers established |
| Full-Pit-Run-433 | 720 meshes | 530k–728k each | 720 PASS / 18 FAIL; 22+ converged |
| Full-Pit-Run-865 | 43 solves | — | comparison track |
| Metal-Lid-433/865 | 24 runs | — | metal vs concrete cover |
| LID-PALACE | 1 mesh | 1,454,750 | built; **solve blocked** |
| Antenna openEMS | 12 + 4 runs | 0.24–1.29 M | efficiency + pattern measured |
| Piezo tpoint sweeps | ~40 runs | 9k–37k hex | band averages, not converged |

---

## 6. Documents by stage

| stage | documents |
|---|---|
| literature / question | 3 corpora, ~30 PDFs |
| tooling | 4 (`Context/model-context/`) |
| S1 | 5 (`Context/Antenna/`) |
| S2 | 5 (`Context/Pit/`) + 9 (`.dump/`) |
| solver campaigns | 1 session handover, 6 files |
| piezo | 20+ in `Test-Runs/PIEZO-SIMULATION/` |
| tag | 3 (`Context/hybrid-tag-system/`) |
| prior art | 6 corpora |
| forensic | this directory |

---

## 7. Gaps in the artefact record

Three things that are **referenced but do not exist on disk**:

1. **Any bench measurement.** No `.csv`, no `.s2p`, no impedance sweep from a real part.
   `results/measured_q.json` is a *synthetic self-test* case (Q = 45, Rm = 2200) named
   misleadingly.
2. **The lossy-vs-lossless antenna pair as originally run.** The 99.4 % figure appeared
   only in prose in `LOSS.md`; the artifacts were re-measured on 2026-11-30 and only
   then archived.
3. **A converged piezo band average.** The machinery exists, the sample count (9 points
   on a 185-mode band) never did.

---

## 8. Reproducibility

| item | reproducible? |
|---|---|
| S1 antenna design | yes — `run_candidate.m` |
| pit geometry + audit | yes — `voxelise_scene.m` |
| antenna openEMS decks | yes — `antenna_dipole_over_plate.m` |
| lid mesh | yes — `lid_mesh.py` (source of truth) |
| Palace lid case | **no** — solve blocked on missing steel surface tags |
| piezo band averages | yes — `tpoint.py` (but not converged) |
| energy budgets | yes — `lifetime.py` (note: contains the documented pit-side error) |
