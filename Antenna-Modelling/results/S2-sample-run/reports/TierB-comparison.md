# Tier B run — converged comparison with Tier C

> **Layout update (2026-11-10):** this report lives in
> `Antenna-Modelling/results/S2-sample-run/reports/`. All result files are
> organized by type under `Antenna-Modelling/results/S2-sample-run/`; see
> `Antenna-Modelling/results/S2-sample-run/CONSOLIDATED-REPORT.md` for the exact map.


**Date:** 2026-11-10
**Case:** R1-S2 + A1-diy, 865 MHz, full physical loss.
**Status:** Tier B **converged** in **597 GMRES iterations** with a 1000-iteration
limit. The earlier 500-iteration Tier B run was only iteration-limited: its
probes agree with the converged run to **≤ 0.011 dB**. The C–B difference is
therefore **mesh**, not solver error.

This note is local-only. No artifacts are published.

---

## 1. Tier B setup

| Item | Value |
|---|---|
| Global caps | 20 mm structure / 40 mm soil |
| Antenna local mesh | 5 mm x/y, 2.5 mm z (same as C) |
| Grid | 125 × 109 × 62 |
| Hexes | 844,750 |
| ND unknowns | 2,590,812 |
| H1 / RT | 873,180 / 2,562,383 |
| Mesh file | 123.6 MB |
| Domain / source | same as Tier C |
| Rebar | omitted |

## 2. Solver

| Setting | Value |
|---|---|
| Preconditioner | AMS |
| Krylov | GMRES |
| `PCMatReal` / `PCMatShifted` | true / true |
| `ComplexCoarseSolve` | false |
| `MGMaxLevels` / `MGCycleIts` | 5 / 2 |
| `PCSide` | Right |
| `MaxIts` | **1000** (converged run) |
| `MaxSize` | 30 |
| `Tol` | 1e-4 |
| Order / partial assembly | 1 / 1 |
| MPI / threads | 4 ranks, OMP=1 |

## 3. Results

| | Tier B, 500 its | Tier B, 1000 limit | Tier C |
|---|---:|---:|---:|
| Converged? | **no** | **yes** | yes |
| GMRES iterations | 500 (limit) | **597** | 424 |
| Residual | 4.601×10⁻⁴ | **< 1×10⁻⁴** | < 1×10⁻⁴ |
| `||E||` | 4.879537 | **4.882390** | 4.563826 |
| Wall time | 16:51 | **19:52** | 8:41 |
| Peak memory | 19.0 GB | **19.0 GB** | 12.4 GB |

The 500-iteration run was roughly 100 iterations short of the target, exactly as
the reported average reduction factor (0.9847) predicted. Increasing `MaxIts`
alone was sufficient; no extra memory was needed.

## 4. Probe comparison

| Probe | Tier C | Tier B 500 | **Tier B 1000** | C − B1000 | B500 − B1000 |
|---|---:|---:|---:|---:|---:|
| 1 below antenna | 0.64214 | 0.65022 | **0.64973** | **+0.102 dB** | −0.007 dB |
| 2 above antenna | 19.534 | 21.651 | **21.656** | **+0.896 dB** | +0.002 dB |
| 3 under roof | 18.020 | 20.144 | **20.145** | **+0.969 dB** | 0.000 dB |
| 4 above lid | 5.5348 | 5.5458 | **5.5415** | **+0.011 dB** | −0.007 dB |
| 5 above lid +150 mm | 3.2385 | 3.1502 | **3.1460** | **−0.252 dB** | −0.011 dB |
| 6 above lid, lateral | 4.7380 | 4.5882 | **4.5856** | **−0.284 dB** | −0.005 dB |

Derived levels:

| Quantity | Tier C | Tier B 500 | Tier B 1000 | C − B1000 |
|---|---:|---:|---:|---:|
| Roof loss (4/3) | −10.25 dB | −11.20 dB | **−11.21 dB** | **−0.96 dB** |
| Above-antenna → above-lid (4/2) | −10.95 dB | −11.83 dB | **−11.84 dB** | **−0.88 dB** |

## 5. What this means

1. **The 500-iteration Tier B field was already stable for the probes.** B500
   and B1000 agree on every probe to **≤ 0.011 dB**. The residual warning did
   not materially change the local observables.
2. **The C–B difference is mesh, not solver.** Because B is converged and its
   probes match B500, the ~0.9–1.0 dB cavity shift between C and B is a mesh
   effect.
3. **The above-lid field is mesh-robust.** Probes 4, 5 and 6 agree between C and
   B to **≤ 0.28 dB**. The penetration field is stable under refinement.
4. **The cavity-normalised roof loss is not mesh-converged at 0.5 dB.** It moves
   from −10.25 dB (C) to −11.21 dB (B), a **0.96 dB** shift, driven by the
   ~0.9–1.0 dB cavity probes 2 and 3.
5. Provisional roof-loss range: **≈ 10.25–11.21 dB**. The above-lid absolute
   field is stable; the normalisation is the uncertain part.

## 5a. Tier B visualizations

All local-only:

- `tierB_E_3d.html` — interactive 3D |E| point cloud from the converged Tier B
  run (597 its, 19.0 GB peak), same controls as Tier C.
- `tierB_E_3d_screenshot.png` — static 3D render.
- `tierB_E_slice_y225.png` — x–z cut at y = 225.5 mm.
- `tierB_E_slice_z700.png` — above-lid x–y cut at the nearest Tier B plane,
  z = 716.7 mm (probe 4 is at 700 mm).
- `probe_E_vs_height.png` — Tier B probe levels and penetration.
- `probe_E_summary.csv` — Tier B probe magnitudes.

## 6. Decision / next steps

- The qualitative result is robust: **A1-diy penetrates the pit**, and the
  above-lid field is stable between C and B.
- A single mesh-converged roof-loss number is **not** yet available. The C–B
  pair brackets it at ~10.25–11.21 dB.
- To resolve the trend, the next step is a **third mesh point**, not another
  solver tweak: a **hybrid 15 mm structure/roof/cover + 40–50 mm soil** mesh or
  a **domain-reduced Tier A**. Pure Tier A is still too dense for this machine
  (OOM at ~29 GB system use).
- Tier B itself is now a valid converged result; no further Tier B solver work
  is needed.

## 7. Local files

| File | Contents |
|---|---|
| `Antenna-Modelling/results/S2-sample-run/meshes/r1_a1diy_tierB.msh` | Tier B mesh (124 MB, gitignored) |
| `Antenna-Modelling/results/S2-sample-run/probe-E.csv` | converged Tier B probes |
| `Antenna-Modelling/results/S2-sample-run/probe-E_500.csv` | 500-iteration probes |
| `Antenna-Modelling/results/S2-sample-run/probe_compare_CB.csv` | C / B1000 / B500 comparison |
| `Antenna-Modelling/results/S2-sample-run/probe_compare_CB.png` | comparison plot |
| `Antenna-Modelling/results/S2-sample-run/run_full_tierB_1000.log` | converged run log |
| `Antenna-Modelling/results/S2-sample-run/r1_a1diy_driven_full_tierB_1000.json` | converged config |
| `tierB_E_3d.html` | Tier B interactive 3D field |
| `tierB_E_3d_screenshot.png` | Tier B static 3D render |
| `tierB_E_slice_y225.png` | Tier B x–z cut |
| `tierB_E_slice_z700.png` | Tier B above-lid cut |
| `probe_E_vs_height.png` | Tier B probe/penetration plot |
| `probe_E_summary.csv` | Tier B probe magnitudes |

Everything stays inside the project directory. No external publishing.
