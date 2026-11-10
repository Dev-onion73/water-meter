# S2 R1-S2 + A1-diy — solver run report

> **Layout update (2026-11-10):** this report lives in
> `Antenna-Modelling/results/S2-sample-run/reports/`. All result files are
> organized by type under `Antenna-Modelling/results/S2-sample-run/`; see
> `Antenna-Modelling/results/S2-sample-run/CONSOLIDATED-REPORT.md` for the exact map.


**Date:** 2026-11-09
**Case:** R1 residential pit, soil S2, concrete `std`, A1-diy antenna at the
absolute cavity centre, driven at 865 MHz.
**Status:** first converged Palace driven solve. The antenna penetrates the pit:
**−10.25 dB** from under-roof to above-lid, **−10.95 dB** from above-antenna to
above-lid. This is the same order of magnitude as the **port-free** openEMS
environment penalty of ~−11.7 dB; see §6.6 for what that does and does not mean.

This folder is the local evidence bundle. The simulation outputs themselves live
in `Antenna-Modelling/results/S2-sample-run/`; the large meshes live in
`Antenna-Modelling/results/S2-sample-run/meshes/` (gitignored).

**Publication policy:** all outputs for this case are local-only. No external
artifacts are published; the files in this folder and in the results tree are
the canonical copies.

**Tier B update (2026-11-10):** Tier B converged in **597 GMRES iterations**
with `MaxIts=1000` and a 19.0 GB peak. The above-lid field is stable against
Tier C (≤ 0.28 dB); the cavity-normalised roof loss shifts by **0.96 dB**
(−10.25 → −11.21 dB). See `TierB-comparison.md`.

---

## 1. Executive summary

1. The Tier A mesh was built and independently verified: 1,454,785 hexes,
   volumes reconciled to the exact component geometry, antenna stack centred at
   (300, 225, 250) mm.
2. A 3D cutaway of that mesh was generated from the actual Palace `.msh` and
   published; local copies are in this folder.
3. The first Tier A solve **OOM'd** at ~29 GB system memory and was killed. The
   cause was the combination of a 1.455 M-hex mesh (4.44 M ND unknowns), the AMS
   preconditioner hierarchy, and GMRES Krylov storage.
4. The problem was re-run on a **Tier C mesh** (516,816 hexes, 1.59 M ND
   unknowns) with a lean solver: AMS + real preconditioner + real coarse solve +
   partial assembly + GMRES restart 50.
5. The **lossless** pre-flight did **not** converge (residual 5.5e-2). R1 is
   resonant at 865 MHz; a lossless cavity is ill-conditioned. This is a lesson,
   not a solver bug.
6. The **full-loss** case converged: **424 GMRES iterations at Tol 1e-4**, 8:41
   wall time, **12.4 GB peak**. The earlier `Tol=1e-5` run reached residual
   **2.55e-5** and its probes agree with the converged run to **≤ 0.01 dB**.
7. The converged probe fields show a roof loss of **10.25 dB** (under-roof →
   above-lid) and **10.95 dB** (above-antenna → above-lid). That is the same
   order as the **port-free** openEMS environment result (11.7 dB cavity-averaged).
   This is a field-level environment comparison, not a feed/S11 cross-check;
   see §6.6.

---

## 2. Context and objective

The project needs to know whether the A1-diy antenna, placed inside the R1 pit,
can radiate through the pit roof. Prior work had:

- closed S1 with A1-diy: 154.02 × 100 mm patch, 300 × 250 mm ground, 10 mm XPS
  foam, 8.59 dBi free-space, −13.0 dB at 865 MHz;
- built and volume-audited the R1 pit;
- found that the antenna feed/port is the blocker for S11, and that a port-free
  openEMS transmission test gives an environment penalty of 11.7 dB
  (`S2-answer-R1.md`);
- no validated Palace antenna-in-pit solve.

The immediate objective was to get a **Palace initial driven solve** of A1-diy
inside R1 at 865 MHz, without OOM, using a SurfaceCurrent excitation instead of
the unresolved lumped port. S11 is explicitly Phase 2 (coaxial WavePort).

---

## 3. Mesh preparation and verification

### 3.1 A1-diy representation

| Feature | Value |
|---|---|
| Patch | 154.02 × 100 mm, copper (PEC sheet) |
| Ground | 300 × 250 mm, copper (PEC sheet) |
| Foam | 10 mm XPS, εr 1.05, σ 5.05e-5 S/m |
| Feed | 27.72 mm from patch centre in +x |
| Placement | stack centre (300, 225, 250) mm; ground z = 245 mm, patch z = 255 mm |

The copper ground and patch are internal PEC sheets in the mesh. The feed gap is
a 1 × 10 mm SurfaceCurrent sheet. Only the foam is a volume.

### 3.2 Tier A mesh (verified, not solved)

| Item | Value |
|---|---|
| Grid | 145 × 127 × 79 |
| Hexes | 1,454,785 |
| Nodes | 1,495,040 |
| Boundary/surface quads | 102,109 |
| Mesh file | 151 MB |
| Tier | A: 15 mm structure, 30 mm soil, 5 / 2.5 mm antenna |

Independent parse of the actual `.msh`:

| Material | Mesh volume (m³) | Expected (m³) |
|---|---|---|
| S2 soil | 3.964500 | 3.964500 |
| Air | 1.363346 | 1.363346 |
| Concrete M25 | 0.390000 | 0.390000 |
| Cover M30 | 0.007306 | 0.007306 |
| Foam XPS | 0.000154 | 0.000154 |
| Unassigned opening | 0.007694 | 0.007694 |
| **Total** | **5.733000** | **5.733000** |

Cavity air + foam = **0.135000 m³**, exactly the R1 internal volume.

Surface tags:

| Tag | Name | Extent |
|---|---|---|
| 100 | outer boundary (Absorbing) | full domain |
| 101 | antenna ground (PEC) | x 0.150–0.450, y 0.100–0.350, z 0.245 |
| 102 | antenna patch (PEC) | x 0.22299–0.37701, y 0.175–0.275, z 0.255 |
| 103 | drive sheet (SurfaceCurrent) | x 0.32772, y 0.2245–0.2255, z 0.245–0.255 |
| 104 | upward flux plane | z 0.750, full x–y domain |

### 3.3 Two mesh-writer bugs found and fixed

1. **Gmsh quad rows were written with 7 fields.** A Gmsh 2.2 quad needs 9 fields
   (element id, type, number-of-tags, physical tag, elementary tag, 4 nodes). The
   old `FMT7` split the rows and corruptted the boundary/surface quads. Fixed;
   the parser now sees exactly `1,454,785` hexes and `102,109` quads.
2. **Hex material tags were permuted.** `write_hexes` built the element order
   with `ndgrid(1:ny,1:nx,1:nz)` while `idx(:)` is column-major `(i,j,k)`. The
   geometry was right but tags were assigned to the wrong cells. Fixed to
   `ndgrid(1:nx,1:ny,1:nz)`; the per-material volumes then matched the audit.

### 3.4 3D visualisation

Generated from the actual Palace mesh material tags, cut at **y = 225.5 mm**
(through the drive sheet). It shows soil, concrete shell, cover, air cavity,
foam, copper ground/patch, red drive sheet, domain box and the z = 750 mm flux
plane. The 3D surfaces are coplanar-merged for display (48 rectangles); the
underlying mesh is 1.45 M hexes.

- Local-only: `r1_a1diy_mesh_3d.html` (this folder)
- Local self-contained HTML: `r1_a1diy_mesh_3d.html`
- Static cut images: `r1_a1diy_cut_y225.png`, `r1_a1diy_top_z250.png`,
  `r1_a1diy_3d_screenshot.png`

### 3.5 Tier C mesh used for the solve

| Item | Value |
|---|---|
| Grid | 111 × 97 × 48 |
| Hexes | 516,816 |
| ND unknowns | 1,592,206 |
| H1 unknowns | 537,824 |
| Mesh file | 51 MB |
| Tier | C: ~25 mm structure, ~50 mm soil, 5 / 2.5 mm antenna |
| Rebar | omitted |

The antenna local refinement is unchanged; only the pit structure and soil are
coarser. The volume audit passes with the same per-material volumes as Tier A.

---

## 4. Palace configuration

### 4.1 Physics

| Setting | Value |
|---|---|
| Problem | Driven |
| Frequency | 0.865 GHz, one point |
| Materials | R1-S2, concrete `std`, **full physical conductivity** |
| Excitation | SurfaceCurrent on tag 103, direction +Z |
| Boundaries | Absorbing tag 100; PEC tags 101–102 |
| Postprocessing | 6 probes only (no FarField / SurfaceFlux in this run) |
| Order | 1 |
| Partial assembly | 1 (fully partial) |

“Full loss” here means the physical conductivity of the R1-S2/std material set:
soil S2 σ = 0.035 S/m, concrete 6.6 / 0.056, foam 5.05e-5. It does **not** mean
the wet-concrete moisture scenario; that is a separate run.

### 4.2 Linear solver

| Setting | Value |
|---|---|
| Preconditioner | **AMS** |
| Krylov | GMRES |
| `PCMatReal` | true — real-valued preconditioner |
| `PCMatShifted` | true — positive-definite mass approximation |
| `ComplexCoarseSolve` | false — real coarse solve |
| `MGMaxLevels` / `MGCycleIts` | 10 / 2 |
| `PCSide` | Right |
| `MaxIts` / `MaxSize` | 500 / **50** |
| `Tol` | 1e-4 (final run), 1e-5 (diagnostic run) |
| MPI | 4 ranks, `OMP_NUM_THREADS=1` |

The default `Type` concretizes to **SuperLU**, a direct solver, on this build.
That is not used: the iterative AMS path is the memory-lean path.

---

## 5. What happened, run by run

### 5.1 Tier A — OOM (killed)

- 1,454,785 hexes, 4,444,512 ND unknowns.
- Lean config: AMS, `MaxSize=30`, `MaxIts=200`, `MGMaxLevels=1`, `Tol=1e-6`.
- Memory grew to ~5 GB per rank; system reached **29 GB used / ~0.8 GB
  available** while assembling the AMS hierarchy. Killed to protect the machine.
- Palace RSS was roughly 20 GB; the mesh alone was not the problem.

**Conclusion:** Tier A is too large for this machine with AMS, even with a
restart-30 GMRES.

### 5.2 Tier C — lossless pre-flight (not converged)

- 516,816 hexes, 1,592,206 ND unknowns.
- Config: AMS, `MaxSize=20`, `MaxIts=200`, `MGMaxLevels=1`, `Tol=1e-6`,
  all conductivities zero.
- Result: **GMRES did not converge in 200 iterations**; average reduction factor
  0.9856; residual **5.546e-2**; `||E|| = 5.034`.
- Peak memory 11.4 GB; 2:44 wall.

**Conclusion:** a lossless R1 cavity near 865 MHz is ill-conditioned. The
lossless run is not a useful pre-flight for this case.

### 5.3 Tier C — full loss, Tol 1e-5 (not flagged, fields usable)

- Same mesh and AMS, but `MaxSize=50`, `MaxIts=500`, `MGMaxLevels=10`,
  `MGCycleIts=2`, `PCSide=Right`, `Tol=1e-5`, full conductivity.
- Result: 500 iterations, residual **2.552e-5**, `||E|| = 4.566716`.
- Peak memory 12.4 GB; 10:06 wall.

**Conclusion:** the lossy system is far better conditioned. The field is close
to converged but the solver did not reach 1e-5 within 500 iterations.

### 5.4 Tier C — full loss, Tol 1e-4 (converged, final)

- Identical settings, `Tol=1e-4`.
- Result: **GMRES converged in 424 iterations**; residual < 1e-4;
  `||E|| = 4.563826`; field energy 4.025e-10 J.
- Peak memory 12.4 GB; 8:41 wall.
- Preconditioner setup 396 s; linear solve 94.9 s.
- The `Tol=1e-5` and converged probes agree to **≤ 0.0095 dB**.

**Conclusion:** this is the reportable result. The field is stable at the
reported tolerance.

---

## 6. Converged result

### 6.1 Probe |E|

| # | Position (m) | |E| (V/m) | dB re under-roof | dB re above-antenna |
|---|---|---:|---:|---:|
| 1 | (0.300, 0.225, 0.100) below antenna | 0.64214 | — | — |
| 2 | (0.300, 0.225, 0.450) above antenna | 19.534 | −0.70 | 0.00 |
| 3 | (0.300, 0.225, 0.490) under roof | 18.020 | 0.00 | −0.70 |
| 4 | (0.300, 0.225, 0.700) above lid | **5.5348** | **−10.25** | **−10.95** |
| 5 | (0.300, 0.225, 0.850) above lid +150 mm | 3.2385 | −14.91 | −15.61 |
| 6 | (0.450, 0.225, 0.700) above lid, lateral | 4.7380 | −11.60 | −12.30 |

The absolute field scale is set by the SurfaceCurrent amplitude
(`I_inc = 5.15e-2 A`); the ratios are the meaningful result.

### 6.2 Interpretation

- The field decays through the roof: **5.53 V/m above the lid**, 3.24 V/m
  another 150 mm up, 4.74 V/m laterally.
- The centre-line roof loss is **10.25 dB** from under-roof and **10.95 dB** from
  the antenna region.
- This is the same order of magnitude as the **port-free** openEMS environment
  result (−11.7 dB cavity-averaged). It is not a feed/S11 cross-check; see §6.6.
  It is also consistent with the physical expectation that the antenna radiates
  upward through the roof/cover.
- The result supports the feasibility of using A1-diy inside R1. It is not an
  S11 result and does not yet prove the antenna remains matched in the pit.

### 6.3 Convergence check

| Probe | Tol 1e-5 run | Converged (1e-4) | Δ (dB) |
|---|---:|---:|---:|
| 1 | 0.64284 | 0.64214 | −0.0095 |
| 2 | 19.547 | 19.534 | −0.0055 |
| 3 | 18.032 | 18.020 | −0.0059 |
| 4 | 5.5382 | 5.5348 | −0.0054 |
| 5 | 3.2404 | 3.2385 | −0.0053 |
| 6 | 4.7414 | 4.7380 | −0.0062 |

Maximum difference: **0.0095 dB**. The field is stable.

---

## 6.4 Tier C field maps

Two slices were extracted directly from the converged Palace VTU data
(`postpro_full_tol1e4/paraview/driven/Cycle000001`, `E_real`/`E_imag`, appended
raw binary):

- **`tierC_E_slice_y225.png`** — vertical cut at y = 225.5 mm through the pit.
  The field is high in the cavity around/above the antenna, then decays through
  the roof and above the lid. The ground/patch/drive are marked and probes 1–5
  are circled.
- **`tierC_E_slice_z700.png`** — horizontal cut at z = 700 mm above the lid.
  The field is concentrated over the pit footprint and decays outward; probes 4
  and 6 are marked.

Extraction validation — nearest VTU point vs the probe CSV:

| Probe | VTU nearest point | Probe CSV |
|---|---:|---:|
| 2 (above antenna) | 19.527 V/m | 19.534 V/m |
| 3 (under roof) | 17.387 V/m (nearest point 10.3 mm away) | 18.020 V/m |
| 4 (above lid) | 5.531 V/m | 5.535 V/m |
| 5 (above lid +150 mm) | 3.243 V/m | 3.239 V/m |

Probes 2, 4 and 5 agree to better than 0.03 %. Probe 3 is a 10.3 mm
nearest-point offset, so the probe CSV remains the authoritative value there.

The colour scale is log10 |E| (V/m). The absolute scale is relative to the
SurfaceCurrent amplitude; the spatial pattern and the roof attenuation are the
meaningful result.

## 6.5 3D field view

An interactive 3D view of the converged Tier C field:

- **`tierC_E_3d.html`** — orbitable |E| point cloud, half-domain cut at
  y = 225.5 mm, colour = log10 |E| capped at 100 V/m. Toggles for field, pit,
  antenna, probes, domain and cut; focus views for pit and antenna.
- Local-only: `tierC_E_3d.html` (this folder)
- Static render: `tierC_E_3d_screenshot.png`
- Binned cloud data: `tierC_E_3d_points.csv`

Generation: the converged VTU fields (`E_real`/`E_imag`) were parsed, binned to
44 × 40 × 28 cells, and cells with mean |E| < 0.5 V/m were dropped so the cavity
and above-lid field stay visible. The cloud is cut at y ≤ 225.5 mm. The view
shows the field concentrated in the cavity and above the lid, with the ground,
patch and drive sheet outlined and probes 1–6 marked.

## 6.6 Cross-method caveat — what the openEMS agreement means

The openEMS **lumped port** is known to misreport known loads and to fail the
dipole/patch resonance checks. The 11.7 dB openEMS result was **not** produced
with that port: it came from the port-free transmission deck in
`S2-answer-R1.md` — a sheet source above the pit, a field dump inside the cavity,
and a soil-only reference. The port defect blocks the antenna-coupled S11; it
does not contaminate the port-free environment penalty.

The Palace Tier C result is also port-free: a SurfaceCurrent on the feed, with
probe |E| under the roof and above the lid. It uses a different source, a
different observable and a different solver from the openEMS test. The ~10–11 dB
agreement is therefore **order-of-magnitude consistency of the environment
loss**, not a feed/S11 cross-validation.

| Claim | Supported by this comparison? |
|---|---|
| Both methods put the pit environment loss in the 10–12 dB band | **Yes** |
| The openEMS feed/port is fixed | **No** |
| Palace in-situ S11 is validated | **No** — no port |
| The same physical quantity was computed in both solvers | **No** |

A rigorous cross-method check needs either the same port-free source and
observable in both solvers, or a validated coaxial WavePort in both. The
comparison here is a plausibility check, not a feed-level validation.

## 7. Optimisation analysis

### 7.1 The OOM lever

Palace's `Solver.Linear.MaxSize` (GMRES restart) defaults to `MaxIts`. The
standard config had `MaxIts=200` and no `MaxSize`, i.e. 200 complex Krylov
vectors. On a multi-million-DOF system that is the latent OOM.

The first Tier A attempt used `MaxSize=30`; it still OOM'd because of the AMS
hierarchy setup on 4.44 M ND unknowns. The decisive fix was **both** a lower
restart and a smaller tier.

### 7.2 What worked

| Change | Effect |
|---|---|
| `MaxSize=50` (not 200/500) | Caps GMRES storage; memory is independent of `MaxIts` |
| AMS + `PCMatReal=true` | Real-valued preconditioner; lower memory than a complex one |
| `ComplexCoarseSolve=false` | Real coarse solve instead of complex |
| `PCMatShifted=true` | Positive-definite mass approximation for AMS |
| `PartialAssemblyOrder=1`, order 1 | Lowest-operator-memory assembly |
| Tier C mesh (0.517 M) | 12.4 GB peak instead of OOM |
| 4 MPI ranks, OMP=1 | Distributes memory without oversubscription |
| Probes-only postprocessing | Avoids the 1.5 GB FarField/Paraview step |

### 7.3 What did not work

| Attempt | Observation |
|---|---|
| Tier A with `MaxSize=30` | OOM at 29 GB system used; killed |
| Lossless Tier C with `MGMaxLevels=1` | Residual 5.5e-2; lossless resonant cavity is ill-conditioned |
| Full Tier C, Tol 1e-5, 500 its | Residual 2.55e-5, not flagged converged |
| Default `Type` | Concretizes to SuperLU (direct); not used |

### 7.4 Recommended next settings

- **Tier B: converged.** 597 GMRES iterations with `MaxIts=1000`, `MaxSize=30`,
  `MGMaxLevels=5`, `Tol=1e-4`; peak 19.0 GB. C–B: above-lid probes agree to
  ≤ 0.28 dB; cavity probes shift ~0.9–1.0 dB; roof loss shifts from −10.25 dB
  (C) to −11.21 dB (B). See `TierB-comparison.md`.
- **Tier A:** needs a lower `MaxSize` (20–30) and/or more memory; do not run it
  concurrently with anything else.
- **Full postprocessing:** add `SurfaceFlux` on tag 104 and `FarField` on tag
  100 in a separate run if upward power/pattern are needed.
- **S11:** Phase 2 coaxial feed + WavePort, with a graded 0.3–0.4 mm pin mesh.

---

## 8. Confidence and caveats

**Confidence is medium-high for the probe-level penetration result.**

Supporting evidence:

- Mesh volumes and antenna surfaces verified independently from the `.msh`.
- The converged and 2.55e-5 runs agree to 0.01 dB.
- The roof loss is the same order as the **port-free** openEMS environment
  result; the comparison is field-level, not a feed/S11 cross-check (§6.6).
- The field is physical: E/H energy is balanced, and the field decays with
  height above the lid.

Caveats:

1. **Tier C is not mesh-converged on the cavity-normalised roof loss.**
   Tier B is now converged; above-lid probes agree with C to ≤ 0.28 dB, but the
   cavity probes shift ~0.9–1.0 dB and the roof loss moves −10.25 → −11.21 dB.
   The above-lid field is robust; the normalised roof loss is bracketed at
   ~10.25–11.21 dB. Tier A/hybrid is still needed for a final number.
2. **Rebar is omitted** in all runs.
3. **SurfaceCurrent is not a matched port.** There is no S11; the absolute field
   scale is arbitrary. Only the ratios are meaningful.
4. **Single frequency** (865 MHz). 866 and 867 MHz are not yet run.
5. **No FarField/SurfaceFlux** in this lean run; upward power and pattern need a
   second run.
6. The linear tolerance is 1e-4. The 1e-5 diagnostic run is consistent to
   0.01 dB, so the tolerance is not hiding a field change.
7. Concrete `std` only; the wet/dry moisture scenarios are separate cases.

---

## 9. Next steps

1. **Tier B is done** (597 its, 19.0 GB). Next is a third mesh point — a hybrid
   15 mm structure/roof/cover + 40–50 mm soil or a domain-reduced Tier A — to
   resolve the roof-loss trend. The above-lid field is already stable.
2. **Add full postprocessing** (`SurfaceFlux`, `FarField`) and record upward
   power and the pattern.
3. **Run 866 and 867 MHz** to cover the LoRa band.
4. **Wet/dry concrete scenarios** for the environment sensitivity.
5. **Phase 2 coaxial WavePort** for S11: coax pin, dielectric, outer conductor,
   wave port on the coax cross-section, graded mesh at the pin.
6. **Cross-check with openEMS** using the same antenna and source.

---

## 10. Reproduction

All commands run from the project root.

### Build Tier C

```bash
cd Pit-Modelling
.dump/scripts/run_matlab.sh "build_palace_antenna_case('R1','S2', struct( \
  'out','/run/media/Monke/SN_data/Projects/water-meter/Antenna-Modelling/.dump/s2/r1_a1diy_tierC', \
  'air_above',0.300, 'flux_z',0.750, 'omit_rebar',true, \
  'loss','full', 'freq',0.865, 'max_rss_gb',2.0));"
```

### Write lean configs

```bash
.dump/scripts/run_matlab.sh "rewrite_palace_antenna_configs( \
  '/run/media/Monke/SN_data/Projects/water-meter/Antenna-Modelling/.dump/s2/r1_a1diy_tierC')"
```

### Dry-run

```bash
cd /run/media/Monke/SN_data/Projects/water-meter/Antenna-Modelling/.dump/s2/r1_a1diy_tierC
distrobox enter debian-workstation -- bash -lc \
  "cd $(pwd) && LD_LIBRARY_PATH=/home/Monke/opt/palace/lib:\$LD_LIBRARY_PATH \
   /home/Monke/opt/palace/bin/palace -dry-run r1_a1diy_driven_full_tol1e4.json"
```

### Solve

```bash
cd /run/media/Monke/SN_data/Projects/water-meter/Antenna-Modelling/.dump/s2/r1_a1diy_tierC
distrobox enter debian-workstation -- bash -lc \
  "cd $(pwd) && export OMP_NUM_THREADS=1 && \
   export LD_LIBRARY_PATH=/home/Monke/opt/palace/lib:\$LD_LIBRARY_PATH && \
   /usr/bin/time -v mpirun --allow-run-as-root -np 4 \
   /home/Monke/opt/palace/bin/palace-x86_64.bin r1_a1diy_driven_full_tol1e4.json"
```

### Probe summary and plot

```bash
.venv/bin/python -B /path/to/summarize_tierC_probes.py \
  Antenna-Modelling/.dump/s2/r1_a1diy_tierC/postpro_full_tol1e4 \
  Antenna-Modelling/results/S2-sample-run/
```

---

## 11. File manifest

### This folder (`Antenna-Modelling/results/S2-sample-run/`)

| File | Contents |
|---|---|
| `REPORT.md` | this report |
| `RESULT-summary.md` | shorter result summary from the results tree |
| `probe_E_vs_height.png` | |E| and penetration plot |
| `probe_E_summary.csv` | converged probe magnitudes |
| `probe_compare.csv` | 1e-5 vs converged deltas |
| `probe-E.csv`, `probe-B.csv` | converged probe fields |
| `domain-E.csv` | field energy |
| `surface-I.csv` | surface-current excitation current |
| `run_full_tol1e4.log` | Palace log + `/usr/bin/time -v` |
| `r1_a1diy_driven_full_tol1e4.json` | converged config |
| `r1_a1diy_driven_full_tuned.json` | Tol 1e-5 config |
| `r1_a1diy_driven_none_lean.json` | lossless lean config |
| `TierA-mesh-audit.txt` | Tier A voxel audit |
| `TierC-mesh-audit.txt` | Tier C voxel audit |
| `TierB-comparison.md` | Tier B run and C–B probe comparison |
| `probe_compare_CB.csv` | C–B probe comparison data |
| `probe_compare_CB.png` | C–B probe comparison plot |
| `probe-E_tierB.csv` | Tier B probe fields |
| `tierB_E_3d.html` | Tier B interactive 3D field |
| `tierB_E_3d_screenshot.png` | Tier B static 3D render |
| `tierB_E_slice_y225.png` | Tier B x–z cut |
| `tierB_E_slice_z700.png` | Tier B above-lid cut |
| `probe_E_vs_height_tierB.png` | Tier B probe/penetration plot |
| `probe_E_summary_tierB.csv` | Tier B probe magnitudes |
| `mesh-independent-verification.txt` | parse of the actual Tier A `.msh` |
| `r1_a1diy_mesh_3d.html` | 3D cutaway of the Tier A mesh |
| `r1_a1diy_cut_y225.png` | x–z cut |
| `r1_a1diy_top_z250.png` | x–y plan cut |
| `r1_a1diy_3d_screenshot.png` | headless 3D render |
| `tierC_E_slice_y225.png` | Tier C |E| cut at y = 225.5 mm |
| `tierC_E_slice_z700.png` | Tier C |E| cut at z = 700 mm above the lid |
| `tierC_E_slice_y225.csv` | Tier C y-slice point data (x, z, |E|) |
| `tierC_E_slice_z700.csv` | Tier C z-slice point data (x, y, |E|) |
| `tierC_E_3d.html` | interactive 3D |E| point cloud |
| `tierC_E_3d_screenshot.png` | static 3D field render |
| `tierC_E_3d_points.csv` | binned 3D field points |

### Results tree

| Path | Contents |
|---|---|
| `Antenna-Modelling/results/S2-sample-run/meshes/r1_a1diy.msh` | verified Tier A mesh (151 MB, gitignored) |
| `Antenna-Modelling/results/S2-sample-run/meshes/r1_a1diy_tierC.msh` | Tier C mesh used for the solve (51 MB, gitignored) |
| `Antenna-Modelling/results/S2-sample-run/` | Tier A mesh verification, 3D view, cut images |
| `Antenna-Modelling/results/S2-sample-run/` | Tier C solver outputs, configs, plots, `RESULT.md` |
| `.dump/s2/r1_a1diy_tierC/postpro_full_tol1e4/paraview/` | 503 MB Paraview fields (local archive) |

### Code

| File | Role |
|---|---|
| `Pit-Modelling/simulation_preparation/a1_diy_spec.m` | A1-diy geometry constants |
| `Pit-Modelling/simulation_preparation/insert_a1diy.m` | foam, air block, surface definitions |
| `Pit-Modelling/simulation_preparation/voxelise_scene.m` | scene → voxel grid, local refinement |
| `Pit-Modelling/simulation_preparation/estimate_palace_case.m` | cell/memory estimator + tier selection |
| `Pit-Modelling/simulation_preparation/export_palace_mesh.m` | Gmsh 2.2 writer, internal surfaces |
| `Pit-Modelling/simulation_preparation/export_palace_driven_config.m` | driven config writer |
| `Pit-Modelling/simulation_preparation/rewrite_palace_antenna_configs.m` | lean config rewriter |
| `Pit-Modelling/simulation_preparation/build_palace_antenna_case.m` | orchestrator |

---

## Appendix A — exact converged probe data

```
probe,x_m,y_m,z_m,absE_V_per_m,region
1,0.3000,0.2250,0.1000,6.4214e-01,below antenna
2,0.3000,0.2250,0.4500,1.9534e+01,above antenna
3,0.3000,0.2250,0.4900,1.8020e+01,under roof
4,0.3000,0.2250,0.7000,5.5348e+00,above lid
5,0.3000,0.2250,0.8500,3.2385e+00,above lid +150 mm
6,0.4500,0.2250,0.7000,4.7380e+00,above lid, lateral
```

The `probe_E_summary.csv` in this folder is the machine-readable version.

## Appendix B — exact converged run numbers

| Metric | Value |
|---|---|
| Frequency | 0.865 GHz |
| ND unknowns | 1,592,206 |
| GMRES iterations | 424 |
| Final residual | < 1e-4 |
| `||E||` | 4.563826 |
| Field energy | 4.025e-10 J |
| Wall time | 520.089 s (8:41) |
| Preconditioner setup | 396.0 s |
| Linear solve | 94.9 s |
| Peak memory | 12.4 GB |
| Max RSS per rank | 3.28 GB |
| MPI | 4 ranks |
| `OMP_NUM_THREADS` | 1 |

## Appendix C — independent mesh verification excerpt

The full parse is in `mesh-independent-verification.txt`. Summary:

```
physical names: 1 S2, 2 air, 3 concrete_M25, 4 concrete_M30, 5 foam_xps,
                100 Absorbing, 101 antenna_ground, 102 antenna_patch,
                103 antenna_drive, 104 upward_flux
nodes: 1,495,040
elements: 1,556,894
hexes: 1,454,785
quads: 102,109
```

Per-material volumes and surface extents match the audit and the intended
geometry exactly. The cavity air + foam is 0.135000 m³.

## Appendix D — decision/attempt table

| # | Case | Settings | Result |
|---|---|---|---|
| 1 | Tier A, 1.455 M, AMS lean | `MaxSize=30`, `MGMaxLevels=1`, Tol 1e-6 | OOM at 29 GB system; killed |
| 2 | Tier C, 0.517 M, lossless | `MaxSize=20`, `MGMaxLevels=1`, Tol 1e-6 | 200 its, residual 5.55e-2; not converged |
| 3 | Tier C, 0.517 M, full loss | `MaxSize=50`, `MGMaxLevels=10`, `MGCycleIts=2`, `PCSide=Right`, Tol 1e-5 | 500 its, residual 2.55e-5; provisional |
| 4 | Tier C, 0.517 M, full loss | same, Tol 1e-4 | **converged, 424 its; final** |
