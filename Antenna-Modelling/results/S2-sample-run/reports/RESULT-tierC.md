# R1-S2 + A1-diy — first Palace driven result

> **Layout update (2026-11-10):** this report lives in
> `Antenna-Modelling/results/S2-sample-run/reports/`. All result files are
> organized by type under `Antenna-Modelling/results/S2-sample-run/`; see
> `Antenna-Modelling/results/S2-sample-run/CONSOLIDATED-REPORT.md` for the exact map.


**Status: converged driven solve at 865 MHz, Tier C, full physical loss.**

The A1-diy antenna, centred at (300, 225, 250) mm inside R1, penetrates the pit.
The field above the lid is **~10.3 dB below the under-roof field** and
**~11.0 dB below the field above the antenna**, the same order of magnitude
as the **port-free** openEMS environment penalty of ~11.7 dB. This is a
field-level comparison, not a feed/S11 cross-check.

This is a probe-field result, not an S11 result: the feed is a SurfaceCurrent,
so the absolute field scale is set by the source amplitude. The ratios are the
meaningful quantity.

**Tier B update:** Tier B converged (597 its, 19.0 GB peak). Above-lid probes
agree with Tier C to ≤0.28 dB; the cavity-normalised roof loss shifts 0.96 dB
(−10.25 → −11.21 dB). See
`Antenna-Modelling/results/S2-sample-run/reports/TierB-comparison.md`.

---

## Case

| Item | Value |
|---|---|
| Pit / soil | R1, S2 |
| Concrete | std (effective 6.6 / 0.056) |
| Antenna | A1-diy 154.02 × 100 mm patch, 300 × 250 mm ground, 10 mm XPS |
| Placement | stack centre (300, 225, 250) mm; ground z=245, patch z=255 |
| Excitation | SurfaceCurrent on the 1 × 10 mm drive sheet, +Z |
| Frequency | 0.865 GHz, one point |
| Loss | full physical conductivity |
| Postprocessing | 6 field probes (no far field / flux in this run) |

## Mesh

| Item | Value |
|---|---|
| Tier | C: ~25 mm structure, ~50 mm soil, 5 / 2.5 mm antenna |
| Grid | 111 × 97 × 48 |
| Hexes | 516,816 |
| ND unknowns | 1,592,206 |
| Mesh file | `../models/r1_a1diy_tierC.msh` (51 MB) |
| Rebar | omitted |

The Tier A mesh (1,454,785 hexes) was verified and kept at
`../models/r1_a1diy.msh`, but it OOMs with the iterative solver on this machine.

## Converged solver settings

| Setting | Value |
|---|---|
| Solver | AMS preconditioner + GMRES |
| `PCMatReal` | true (real-valued preconditioner) |
| `PCMatShifted` | true |
| `ComplexCoarseSolve` | false (real coarse solve) |
| `MGMaxLevels` / `MGCycleIts` | 10 / 2 |
| `PCSide` | Right |
| `MaxIts` / `MaxSize` | 500 / **50** |
| `Tol` | 1e-4 |
| Order / partial assembly | 1 / 1 |
| MPI | 4 ranks, `OMP_NUM_THREADS=1` |

**Converged in 424 GMRES iterations.** Residual < 1×10⁻⁴, `||E|| = 4.563826`,
field energy 4.025×10⁻¹⁰ J.

| Performance | Value |
|---|---|
| Wall time | 8:41 (520 s) |
| Preconditioner setup | 396 s |
| Linear solve | 94.9 s |
| Peak memory | **12.4 GB** total (3.28 GB max RSS per rank) |

The previous `Tol=1e-5` run stopped at 500 iterations with residual
**2.552×10⁻⁵** (not flagged converged). Its probes agree with the converged run
to **≤ 0.0095 dB** on every probe, so the field is stable at the reported
tolerance.

## Probe result

Probe |E| magnitudes (converged run):

| # | Position (m) | |E| (V/m) | dB re under-roof | dB re above-antenna |
|---|---|---:|---:|---:|
| 1 | (0.300, 0.225, 0.100) below antenna | 0.64214 | — | — |
| 2 | (0.300, 0.225, 0.450) above antenna | 19.534 | −0.70 | 0.00 |
| 3 | (0.300, 0.225, 0.490) under roof | 18.020 | 0.00 | −0.70 |
| 4 | (0.300, 0.225, 0.700) above lid | **5.5348** | **−10.25** | **−10.95** |
| 5 | (0.300, 0.225, 0.850) above lid +150 mm | 3.2385 | −14.91 | −15.61 |
| 6 | (0.450, 0.225, 0.700) above lid, lateral | 4.7380 | −11.60 | −12.30 |

Interpretation:

- The field decays upward through the roof: **5.53 V/m above the lid**, 3.24 V/m
  another 150 mm up, 4.74 V/m at the lateral position.
- The centre-line roof loss is **10.25 dB** from under-roof and **10.95 dB** from
  the antenna region. This is the same order as the **port-free** openEMS result
  (11.7 dB cavity-averaged); it is a field-level comparison, not a feed/S11
  cross-check.
- The antenna is not trapped in the pit: a usable field reaches above the lid.

Plots and raw data:

- `probe_E_vs_height.png`
- `probe_E_summary.csv`
- `probe_compare.csv` (Tol 1e-5 vs converged)
- `probe-E.csv`, `probe-B.csv`, `domain-E.csv`, `surface-I.csv`
- `run_full_tol1e4.log`

## Tier C field maps

Extracted from the converged Palace VTU data and validated against the probes:

- `tierC_E_slice_y225.png` — |E| on the y = 225.5 mm vertical cut.
- `tierC_E_slice_z700.png` — |E| on the z = 700 mm plane above the lid.
- `tierC_E_slice_y225.csv`, `tierC_E_slice_z700.csv` — the underlying slice points.

The maps show the cavity field decaying through the roof and concentrating over
the pit footprint above the lid. Nearest VTU points reproduce the probe values
(probes 2, 4, 5 within 0.03 %; probe 3 is a 10.3 mm nearest-point offset).

## 3D field view

`tierC_E_3d.html` is an interactive 3D |E| point cloud from the converged VTU
data: half-domain cut at y = 225.5 mm, colour = log10 |E| capped at 100 V/m,
layer toggles and pit/antenna focus views. Static render:
`tierC_E_3d_screenshot.png`. Binned cloud: `tierC_E_3d_points.csv`.
Local-only: `tierC_E_3d.html`.

## Cross-method caveat

The openEMS 11.7 dB result came from a **port-free** transmission deck, not from
the defective lumped port. The Palace result is also port-free (SurfaceCurrent).
The ~10–11 dB agreement is order-of-magnitude consistency of the environment
loss, not a feed/S11 cross-validation. Neither solver has a validated matched
feed for A1-diy yet.

## What was optimised, and what failed

| Attempt | Result |
|---|---|
| Tier A, 1.455 M hexes, `MaxSize` unset | **OOM** at ~29 GB system used; killed |
| Tier C, 0.517 M hexes, `MaxSize` 20/50 | fits: 12.4 GB peak |
| Lossless, AMS, `MGMaxLevels=1` | **not converged**: 200 its, residual 5.5e-2 — lossless resonant cavity is ill-conditioned |
| Full loss, AMS, `MGMaxLevels=10`, `MaxSize=50`, Tol 1e-5 | 500 its, residual 2.55e-5, not flagged converged; fields usable |
| Full loss, same, Tol 1e-4 | **converged**, 424 its; fields match the 1e-5 run to 0.01 dB |

Key findings:

1. **`MaxSize` is the OOM lever.** Palace defaults `MaxSize` to `MaxIts`; 200
   complex Krylov vectors on a multi-million-DOF system is the memory blow-up.
   Restart GMRES at 20–50 instead.
2. **AMS + `PCMatReal` + `ComplexCoarseSolve=false`** gives a real-valued
   preconditioner and real coarse solve. This is both the memory-lean and the
   workable path; the default `Type` resolves to SuperLU, a direct solver.
3. **Partial assembly (`PartialAssemblyOrder=1`) and order 1** keep the operator
   memory low.
4. **Lossless is the wrong pre-flight for a resonant cavity.** The R1 cavity is
   resonant near 865 MHz; without loss the driven system is ill-conditioned.
   The physical lossy case converges.
5. **Tier C is the safe first tier.** Tier A OOMs; Tier B (0.84 M) later
   converged in 597 its with `MaxIts=1000` and a 19.0 GB peak. C–B: above-lid
   stable to ≤0.28 dB; cavity-normalised roof loss shifts 0.96 dB.
6. Probes-only postprocessing saves the 1.5 GB Paraview/field-export step; add
   far-field/flux later if needed.

## Caveats

- Tier C is coarser than the verified Tier A mesh. The antenna local refinement
  is unchanged; the pit structure is coarser. Tier B is now converged: above-lid
  probes agree to ≤0.28 dB, but the cavity probes shift ~0.9–1.0 dB and the
  roof loss moves −10.25 → −11.21 dB. The above-lid field is robust; the
  normalised roof loss is not yet mesh-converged.
- Rebar is omitted.
- One frequency (865 MHz); 866 and 867 MHz are not yet run.
- SurfaceCurrent is not a matched feed: **no S11**. Phase 2 (coaxial WavePort)
  is still the route to S11.
- Absolute |E| values are relative to the SurfaceCurrent amplitude.
- The linear-solve tolerance is 1e-4; the 1e-5 run's field agrees to 0.01 dB.

## Next steps

1. Tier B is done (597 its, 19.0 GB). Next is a third mesh point — hybrid 15 mm
   structure/roof + 40–50 mm soil, or a domain-reduced Tier A — to resolve the
   roof-loss trend.
2. Add `SurfaceFlux` and `FarField` postprocessing (or a full-post rerun) to
   quantify upward power and the pattern.
3. Run 866 and 867 MHz.
4. Compare against free-space A1-diy (8.59 dBi) and the openEMS environment
   result; then proceed to the coaxial WavePort for S11.

## Files

| File | Contents |
|---|---|
| `../models/r1_a1diy_tierC.msh` | Tier C Palace mesh (51 MB, gitignored) |
| `r1_a1diy_grid.mat` | voxel grid / surfaces |
| `r1_a1diy_driven_full_tol1e4.json` | converged config |
| `r1_a1diy_driven_full_tuned.json` | Tol 1e-5 config |
| `r1_a1diy_driven_*_lean.json` | loss-ramp lean configs |
| `probe-E.csv`, `probe-B.csv` | converged probe fields |
| `probe-E_unconverged.csv` | Tol 1e-5 probe fields |
| `probe_compare.csv` | converged vs unconverged delta |
| `probe_E_vs_height.png` | |E| and penetration plot |
| `tierC_E_slice_y225.png` | Tier C |E| vertical cut |
| `tierC_E_slice_z700.png` | Tier C |E| above-lid cut |
| `tierC_E_slice_y225.csv`, `tierC_E_slice_z700.csv` | slice data |
| `tierC_E_3d.html` | interactive 3D field cloud |
| `tierC_E_3d_screenshot.png` | static 3D field render |
| `tierC_E_3d_points.csv` | binned 3D field points |
| `run_full_tol1e4.log` | Palace log + `/usr/bin/time -v` |
| `palace_converged.json` | resolved Palace config |
