# Project restructuring log — 2026-11-30

**Purpose:** the working tree is confined to what the ICTIAIR 2027 paper needs.
Everything else is displaced into the nearest `.dump`, per the project convention:

> A whole directory that is stale moves to its **parent's** `.dump/`.
> A file or subdirectory that is stale moves to **its own** directory's `.dump/`.
> `.dump` never contains its own `.dump`.

**This log is the only record of where things went.** `.dump` is gitignored, so these
moves are not reversible from a clone.

---

## Before / after

| | before | after | change |
|---|---:|---:|---:|
| working tree (excl. `.dump`, `.git`, `.venv`) | **34 GB** | **702 MB** | −33.3 GB |
| `Antenna-Modelling/` | 29 GB | 29 GB* | contents moved into its own `.dump` |
| `Test-Runs/` | 12 GB | 12 GB* | contents moved into its own `.dump` |
| `Context/` | 370 MB | 372 MB | +1.9 MB (paper-evidence added) |
| `Pit-Modelling/` | 100 MB | 100 MB | phased folders archived |
| total archived across all `.dump` | 15 GB | **47 GB** | +32 GB |

\* the directory sizes are unchanged because `.dump` now lives *inside* them; the live
content is 702 MB total.

---

## Step 2 — evidence consolidation (done first, deliberately)

Created `Context/paper-evidence/` — **50 files, 992 KB** — containing every file the
paper's numbers depend on. Copies, not moves. This was done *before* the bulk archive
so the paper survives the pruning.

| subdir | contents |
|---|---|
| `antenna/` | 13 result JSON (elevation patterns, height/length sweeps) |
| `mesh/` | `mesh_audit.json`, `audit.txt` |
| `piezo/` | 9 JSON + 5 solver logs (including this session's `/tmp` runs) |
| `context/` | S2 answer, METAL-REPORT, EFFICIENCY-REPORT, S1-closure, 8 probe reports, 2 CSVs |
| `prior-art/` | 6 corpus documents |
| `session/` | 6 handover files from 2026-11-17 |
| `figures/` | 5 PNG |

Rescued from `/tmp` during this step (would have been lost on reboot):
`p600_n48b.log`, `p600_n64.log`, `p600_n96.log`, `final_er1.log`, `final_er3.log`.

---

## Step 3a — whole directories → parent's `.dump`

### `Antenna-Modelling/results/` → `Antenna-Modelling/.dump/results/`

| moved | size | reason |
|---|---:|---|
| `S7-433-rescaled` | 7.8 G | 433 MHz, superseded band |
| `S5-position-sweep` | 4.1 G | 865 pit sweep, non-converged |
| `S8-433-pit-sweep` | 3.6 G | 433, superseded |
| `S2-probe-run` | 2.2 G | probe feed superseded — **reports/ rescued to paper-evidence first** |
| `S2-probe-tierBC` | 791 M | feed-model variants |
| `S2-probe-tierB` | 765 M | same |
| `S3-lid-contact` | 601 M | superseded |
| `S4-bottom` | 601 M | superseded |
| `S6-433` | 542 M | 433, superseded |
| `S2-validation` | 410 M | validation complete |
| `S2-sample-run` | 323 M | already committed in git |
| `S2-probe-freespace` + 6 variants | 112 M | one experiment, seven feed models |
| `A1-diy-references` | 211 M | reference bundle |

### `Test-Runs/` → `Test-Runs/.dump/`

| moved | size | reason |
|---|---:|---|
| `archive` | 4.8 G | name says it |
| `Full-Pit-Run-433` | 3.3 G | not in paper |
| `Full-Pit-Run-865` | 1.5 G | not in paper |
| `Metal-Lid-433` | 775 M | 433 half |
| `Metal-Lid-865` | 443 M | runs only — **METAL-REPORT.md kept live** |
| `Metal-Lid-Test`, `-Test-865` | 181 M | trials |
| `FREESPACE-865-cloud` | 180 M | superseded |
| `METAL-VIEWERS` | 6.6 M | viewer |
| `PIEZO-ANTENNA-VIEWER` | 36 K | viewer |

---

## Step 3b — within-directory → that directory's `.dump`

| moved | to | reason |
|---|---|---|
| `Antenna-Modelling/{analysis,design,docs,reporting,visualization}` | `.dump/s1-folders/` | S1-phase folders, not paper |
| `Pit-Modelling/{analysis,assembly,docs,validation,visualization}` | `.dump/phased-folders/` | not needed for paper |
| `PIEZO-SIMULATION/*.md` (17 of 21) | `.dump/status-docs/` | kept `PLAN`, `LID-DEFINITION`, `3D-STATUS`, `CONVERGENCE` |
| `PIEZO-SIMULATION/{fullstack,freefem-gate,freefem2d,freefem3d,elmer2d,agent-dashboard}` | `.dump/parent-route/` | the aborted 2D-modal route |
| `Context/{model-context,S2-r1-a1diy-run}` | `Context/.dump/` | superseded (session copied to paper-evidence) |
| `Context/hybrid-tag-system/webviews` | `Context/.dump/` | HTML viewers |
| `Context/hybrid-tag-system/scripts/results` | `Context/.dump/root/stray-scripts-results` | duplicate `credible.json` |
| `run.log` | `Context/.dump/root/` | stale |
| `octave-workspace` | deleted | 11 bytes, empty |

---

## What was deliberately NOT moved

| item | why it stayed |
|---|---|
| `Test-Runs/COMPARISON-433-vs-865/METAL-REPORT.md` | only independent evidence the steel lid *reflects* rather than absorbs (η_rad Δ −0.04 dB) |
| `Antenna-Modelling/.dump/s2/a1diy_freespace_coax/` | source of the 90.97 % figure — **already in `.dump`**, left untouched; do not repurpose that archive |
| `Context/.dump/05-S2-results/S2-answer-R1.md` | the −11.7 dB figure — **already gitignored**; now also copied to `paper-evidence` |
| `Pit-Modelling/simulation_preparation/` | 13 tracked files; `rewrite_palace_antenna_configs.m` imports from `Antenna-Modelling/.dump/s2/r1_a1diy` |
| `Antenna-Modelling/.dump/scripts/` | `Context/README.md` documents `run_matlab.sh` as living there. Moving it up would clutter the tree and break the docs |
| `Test-Runs/PIEZO-SIMULATION/3d-sandbox/` | most defensible methodology in the project; kept live |

---

## Known issues created or left open

1. **`04-height-sweep.png` is stale.** Generated 12:24 from `credible.json`, which uses
   the free-space λ ceiling formula. It predates the measured FDTD pattern
   (+5.94 dBi horizon). Regenerate before use or Figure 4 contradicts Table 2.

2. **`Context/README.md` now has broken path references.** It documents
   `Antenna-Modelling/analysis/`, `Pit-Modelling/validation/` and others that are now
   in `.dump`. The document needs a pass to mark archived paths.

3. **`rewrite_palace_antenna_configs.m` still imports from `.dump`.** Not fixed here
   because the S2 archive was deliberately left intact.

4. **`*.msh`, `*.log`, `*.audit.txt` remain gitignored.** `Test-Runs/LID-PALACE/lid600.msh`
   and every solver log in `3d-sandbox/` still cannot be committed.

5. **`Antenna-Modelling/.dump` is now 29 GB** and contains both the S2 archive that
   must not be touched and the newly archived results. A `MANIFEST.md` is needed to
   separate them.

---

## Next steps (not done here)

1. **Commit.** Everything in `Context/paper-evidence/`, the live tree, and the new
   paper-evidence README.
2. Regenerate `04-height-sweep.png` from FDTD data.
3. Update `Context/README.md` for the new paths.
4. Add `MANIFEST.md` to each `.dump`.
5. Consider un-ignoring `*.log` under `Test-Runs/PIEZO-SIMULATION/3d-sandbox/`.
