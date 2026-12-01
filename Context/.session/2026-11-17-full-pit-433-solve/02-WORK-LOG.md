# Work log — 2026-11-17/18

Chronological record. Every claim below was verified against the filesystem or
a running process at the time.

---

## Phase 0 — Reconnaissance

Read the existing state:

- `Test-Runs/Full-Pit-Run-433/PLAN.md` — the 738-mesh matrix definition.
- `MANIFEST.csv` — 720 rows, all PASS.
- Existing builder, audit, voxeliser, config-export scripts.
- Established Palace-postprocessing convention from
  `Antenna-Modelling/results/S8-433-pit-sweep/source/analyze_sweep_433.py`.

**Key discovery at this stage:** the S8 config assigned εr 1 / σ 0 to soil and
all three concrete volumes. Confirmed by reading the mesh `$PhysicalNames`
against the config's material table.

---

## Phase 1 — Memory budgeting (the reason for coarsening)

Measured baseline: the S8 R1 case peaked at **12.7 GB for 506,863 cells** at
`-np 4`. Original mesh sizes vs the 26 GB available:

| Pit | Nodes | ≈ cells | Projected peak |
|---|---:|---:|---:|
| R1 | 897,608 | ~870 k | ~22 GB |
| R2-01 | 1,203,600 | ~1.16 M | ~29 GB |
| R2-04 | 1,203,600 | ~1.16 M | ~29 GB |
| A1 | 1,023,606 | ~0.99 M | ~25 GB |
| I1 | 1,493,712 | ~1.45 M | ~36 GB |

Every pit family was over budget. Hence a full rebuild, not a selective one.

---

## Phase 2 — Refactor into shared helpers

Created, so the mesh builder and the cell-count gate cannot drift:

- `pit_433_scene.m` — shared scene construction.
- `pit_433_resolution.m` — the resolution ladder (single source of truth).
- `pit_433_voxel_opts.m` — shared voxeliser options (local antenna cap pinned).
- `full_pit_433_cases.m` — case enumeration.
- `full_pit_433_paths.m` — stem and directory layout.
- `estimate_full_pit_433_cells.m` — the gate.

Modified `build_433_pit_catalog_mesh.m` to take an optional 8th `res` argument,
preserving the 7-argument behaviour.

**Validation:** the gate reported **506,863 cells** for R1 at 40 mm, and the
built mesh had **529,568 nodes — identical to the S8 mesh**. The refactor moved
no geometry.

---

## Phase 3 — Cell-count gate

Ran the gate across all pits and position extremes.

| Pit | Result at ladder value | Verdict |
|---|---:|---|
| R1 | 506,863 cells / 12.7 GB | pass |
| R2-01 | 621,600 / 15.6 GB | pass |
| R2-04 | 637,140 / 16.0 GB | pass |
| A1 | 560,196 / 14.0 GB | pass |
| I1 @ 60 mm | 857,157 / 21.5 GB | **fail** |
| I1 @ 70 mm | 701,052 / 17.6 GB | **pass** |

**I1 escalated from 60 mm to 70 mm.** The gate criterion was also changed from
"≤ 600 k cells" to "≤ 18 GB projected peak", because memory is what actually
fails.

---

## Phase 4 — Coarse rebuild

Ran `build_full_pit_433_meshes_coarse` into a **parallel `coarse/` tree**
rather than in-place, because the original mesh directories are `root`-owned
`755` and sudo requires a password. Originals preserved as provenance.

Result: **720 built, 18 failed (all known I1 z1480), 0 unexpected.**
~18–24 s per mesh, finished 2026-11-18 04:08.

---

## Phase 5 — Config exporter

Wrote `export_full_pit_433_config.m`. Design decisions:

- Materials resolved from the mesh's **own** `$PhysicalNames`, via
  `soil_database` (surround) and `material_database` (pit build).
- An unresolved volume key is a **hard error** — never a vacuum fallback.
- C1 uses `surround_concrete` for the surround and `pit_concrete` for the
  concrete/cover, independently.
- Probe roles written to `<stem>.probes.json` so the analyzer labels by role,
  not by index (indices shift when the below-ground probe is omitted).

**Verified:** `R1/S2/C-N` → S2 εr 15.0/σ 0.035, concrete_M25 εr 6.6/σ 0.056.
**Verified:** `C1 ext-C-D/pit-C-W` vs `ext-C-W/pit-C-D` invert correctly —
tag 1 (C1) and tag 3 (M25) swap values as expected.

---

## Phase 6 — Analyzer

Wrote `analyze_full_pit_433.py`, reusing the validated cos-θ weighted FarField
integral from `analyze_sweep_433.py`.

**Regression test:** run against the existing S8 `z0200` postpro, it reproduced
the published reference to every digit:

| Metric | Reproduced | Reference |
|---|---:|---:|
| η_rad | 82.8548 % | 82.8548 |
| η_total | 74.8743 % | 74.8743 |
| S11 | −10.1629 dB | −10.1629 |
| Directivity | 8.1216 dBi | 8.1216 |

That validates the postprocessing chain. It does not validate the S8 *materials*,
which are wrong (§03-FINDINGS §1).

---

## Phase 7 — Driver and first solves

Wrote `run-full-solve.sh`: sequential, resumable, audit-gated, no shutdown path.

First real solve: `R1/S1/C-D/z0` → **η_rad 38.29 %**, η_pen 6.75 %, 1646 iters,
12.1 GB.

Second: `R1/C1/C-D/C-D/z0` → **19.73 %**, η_pen 3.25 %. Concrete surround
halving efficiency versus dry soil — correct direction, and far from the invalid
80 %.

### Bugs found and fixed during this phase

1. **Probes serialised as a list** instead of a struct — fixed with
   `struct('Probe', {num2cell(p)})`.
2. **Negative flux** — Palace returns a signed net flux; η_pen used the signed
   value and went negative. Fixed to use the magnitude, retaining the signed
   value in `p_flux_up_signed_w`.
3. **Probe index shift** — at shallow positions the below-ground probe is
   omitted, shifting all later indices; index-based labelling would have
   mislabelled `above_lid` as `above_lid_high`. Fixed with role sidecars.
4. **Two writers to one CSV** — the driver appended while the summarizer
   rewrote, producing a 33-column header over 41-column rows. The driver no
   longer writes the CSV; `summarize_full_pit_433.py` is the single writer.

---

## Phase 8 — Convergence regression (the important one)

The validator flagged 4 cases as non-converged with physically absurd results
(η_rad 0.11 %, 0.57 %, 1.89 %).

**Root cause: `MaxSize` had been set to 30 during planning to save memory.**

Investigated by re-running a known-failing case with `MaxSize=50`:

| Setting | Result | Peak memory |
|---|---|---:|
| `MaxSize=30` | stalled, 2000 iters, ~10 % residual | 12.5 GB |
| `MaxSize=50` | **converged, 1460 iters** | **13.0 GB** |

The memory saving was never real. Reverted to 50 and added a comment in the
exporter explaining why it must not be lowered.

### Three fixes applied

1. `MaxSize` back to **50**.
2. Non-convergence now sets `status = FAIL_NOT_CONVERGED` in the metrics, so a
   bad solve cannot silently enter the aggregate tables.
3. The driver retries failures, capped at `MAX_ATTEMPTS = 2`.

Re-analysed all existing cases so the new status logic applied retroactively.

---

## Phase 9 — Analysis and report work (non-solver)

Also produced during this session, recorded for context:

- **Beamwidth analysis** — measured E-plane 29°, H-plane 36° at −3 dB,
  D = 8.28 dBi, from the converged free-space far field.
- **Aperture ceiling** — R1 cavity 0.270 m² → D_max **8.5 dBi**; the design is
  at **97 %** of it. Arrays cannot help inside R1.
- **Substrate analysis** — foam εr 1.05 is ~95 % air; dielectric loss
  **0.0016 dB per pass**; patch size is set by εr, bandwidth by thickness.
- **Copper tape** — 2" tape divides the patch into 4 strips and the ground into
  7, with ~1 mm trim per seam; 4.73 m total.
- **Backscatter feasibility** — passive tag costs 19.7 dB overhead vs a
  0.3–6.3 dB cover; loses by 0.4–16.6 dB for these pits. Detailed in
  `Context/Lit-review/.model/passive-backscatter-lora-pit-2026/FEASIBILITY-2026-11-18.md`.
- **Pipe waveguide** — DN20 in water has fc = 0.99 GHz, so 433 MHz is below
  cutoff: **1439 dB/m**. Not viable.
- **Prior-art update** — LoRa Alliance TS011 relay standard; NSDI '21
  reclassified into the counted corpus; SIGCOMM 2026 SoilCapsule.
- **India scope** — IN865 1 % duty cycle is the binding regulatory constraint;
  433 MHz is not the India band.

---

## Phase 10 — Session close

Solve sweep left running. 27 attempted, 22 valid, 5 non-converged queued for
retry.
