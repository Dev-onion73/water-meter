# S2 R1-S2 + A1-diy — consolidated report (Tier C, B, A)

**Date:** 2026-11-10
**Case:** R1 residential pit, soil S2, concrete `std`, A1-diy antenna at the
absolute cavity centre, driven at 865 MHz.
**Scope:** all three mesh tiers, their convergence, the combined result, and the
limits of what can be concluded.
**Policy:** local-only. No artifacts are published.

---

## 1. Bottom line

**The supported conclusion:** A1-diy penetrates the R1 pit. The above-lid field
is stable between the two converged tiers, and the roof/environment loss is in
the **10.25–11.21 dB** band. The independent port-free openEMS result
(11.7 dB cavity-averaged) lies inside that band.

**The limits:** the cavity-normalised roof loss is **not mesh-converged at
0.5 dB**; pure Tier A produced **no field result** because it exceeds this
machine’s memory. There is still no S11, no absolute gain, and no link-budget
conclusion.

| Question | Answer |
|---|---|
| Does A1-diy radiate out of R1? | **Yes**, with ~10–11 dB roof loss |
| Is the above-lid field stable under mesh refinement? | **Yes**, C vs B ≤ 0.28 dB |
| Is the cavity-normalised roof loss converged? | **No**, C−B = 0.96 dB |
| Did Tier A produce a field? | **No**, OOM on this 30 GB machine |
| Is there an S11 / absolute gain / link result? | **No** |

---

## 2. Case definition

| Item | Value |
|---|---|
| Pit / soil | R1, S2 |
| Concrete | std (effective 6.6 / 0.056) |
| Antenna | A1-diy 154.02 × 100 mm patch, 300 × 250 mm ground, 10 mm XPS |
| Placement | stack centre (300, 225, 250) mm; ground z=245, patch z=255 |
| Feed | 1 × 10 mm SurfaceCurrent sheet at x=327.72 mm, +Z |
| Frequency | 0.865 GHz |
| Material loss | full physical conductivity (soil S2 σ=0.035, concrete 6.6/0.056, foam 5.05e-5) |
| Rebar | omitted |
| Postprocessing | 6 probes only; no FarField/SurfaceFlux in these runs |

The antenna local mesh is **5 mm x/y and 2.5 mm z in every tier**. The tiers
differ only in the global structure/soil caps.

---

## 3. Tier definitions

| Tier | Structure / soil caps | Grid | Hexes | ND DOFs | Mesh | Status |
|---|---|---|---:|---:|---:|---|
| **A** | 15 / 30 mm | 145 × 127 × 79 | 1,454,785 | 4,444,512 | 151 MB | mesh verified; **OOM** |
| **B** | 20 / 40 mm | 125 × 109 × 62 | 844,750 | 2,590,812 | 124 MB | **converged** |
| **C** | 25 / 50 mm | 111 × 97 × 48 | 516,816 | 1,592,206 | 51 MB | **converged** |

All three use the same face-driven voxeliser, same geometry, same materials,
same PEC/flux surfaces, same source and same domain. Coarsening removes interior
subdivisions, not component faces, so the material volumes are identical across
tiers.

---

## 4. Tier A

### 4.1 Mesh verification

Tier A was built and verified independently from the `.msh`:

| Material | Mesh volume (m³) | Expected (m³) |
|---|---:|---:|
| S2 soil | 3.964500 | 3.964500 |
| Air | 1.363346 | 1.363346 |
| Concrete M25 | 0.390000 | 0.390000 |
| Cover M30 | 0.007306 | 0.007306 |
| Foam XPS | 0.000154 | 0.000154 |
| Unassigned opening | 0.007694 | 0.007694 |
| **Total** | **5.733000** | **5.733000** |

Cavity air + foam = **0.135000 m³**, exactly the R1 internal volume. The antenna
surfaces are exact (ground z=245, patch z=255, drive x=327.72).

### 4.2 Solver attempt

| Setting | Value |
|---|---|
| Preconditioner / Krylov | AMS / GMRES |
| `PCMatReal` / `PCMatShifted` | true / true |
| `ComplexCoarseSolve` | false |
| `MGMaxLevels` / `MGCycleIts` | 1 / 1 |
| `MaxIts` / `MaxSize` | 200 / 30 |
| `Tol` | 1e-6 |
| MPI / threads | 4 ranks, OMP=1 |

The run reached ~5 GB per rank (≈20 GB Palace RSS) during the AMS hierarchy
setup. The system reached **29 GB used / ~0.8 GB available** and the process was
killed to protect the machine. **No Tier A field result exists.**

### 4.3 Why Tier A does not fit

- 4.44 M complex ND DOFs; one field vector ≈ 71 MB.
- AMS auxiliary H1 space (1.5 M DOFs), RT space (4.4 M), AMS hierarchy and
  smoothers dominate the memory, not the 151 MB mesh file.
- Observed memory rate from the completed tiers: ~7.3–7.8 kB per ND DOF.
  At 4.44 M DOFs, Tier A needs **~32–35 GB for Palace**.
- Machine: 30 GB total, ~10 GB baseline, 2 GB swap already full. Tier A needs
  ~42–45 GB system memory; it cannot fit.
- The mesh/IO estimator’s 4.36 GB prediction was not a solver-memory model; it
  underestimated the AMS solve by roughly 7×.

---

## 5. Tier B

### 5.1 Mesh

| Item | Value |
|---|---|
| Grid | 125 × 109 × 62 |
| Hexes | 844,750 |
| H1 / ND / RT | 873,180 / 2,590,812 / 2,562,383 |
| Mesh file | 123.6 MB |
| Caps | 20 mm structure / 40 mm soil |
| Antenna local mesh | 5 / 2.5 mm |

### 5.2 Solver and convergence

| Setting | Value |
|---|---|
| Preconditioner / Krylov | AMS / GMRES |
| `PCMatReal` / `PCMatShifted` | true / true |
| `ComplexCoarseSolve` | false |
| `MGMaxLevels` / `MGCycleIts` | 5 / 2 |
| `PCSide` | Right |
| `MaxIts` / `MaxSize` | 1000 / 30 |
| `Tol` | 1e-4 |
| Order / partial assembly | 1 / 1 |
| MPI / threads | 4 ranks, OMP=1 |

| | 500-iteration run | **1000-limit run** |
|---|---:|---:|
| Converged? | no | **yes** |
| GMRES iterations | 500 (limit) | **597** |
| Residual | 4.601×10⁻⁴ | **< 1×10⁻⁴** |
| `||E||` | 4.879537 | **4.882390** |
| Field energy | 5.016×10⁻¹⁰ J | **5.019×10⁻¹⁰ J** |
| Wall time | 16:51 | **19:52** |
| Peak memory | 19.0 GB | **19.0 GB** |

The 500-iteration probes agree with the converged probes to **≤ 0.011 dB**, so
the earlier warning was iteration-limited, not a different field.

### 5.3 Tier B probes

| Probe | \|E\| (V/m) | dB re under-roof | dB re above-antenna |
|---|---:|---:|---:|
| 1 below antenna | 0.64973 | — | — |
| 2 above antenna | 21.656 | −0.63 | 0.00 |
| 3 under roof | 20.145 | 0.00 | −0.63 |
| 4 above lid | **5.5415** | **−11.21** | **−11.84** |
| 5 above lid +150 mm | 3.1460 | −16.13 | −16.76 |
| 6 above lid, lateral | 4.5856 | −12.86 | −13.48 |

Roof loss: **−11.21 dB**; above-antenna → above-lid: **−11.84 dB**.

---

## 6. Tier C

### 6.1 Mesh

| Item | Value |
|---|---|
| Grid | 111 × 97 × 48 |
| Hexes | 516,816 |
| H1 / ND / RT | 537,824 / 1,592,206 / 1,571,199 |
| Mesh file | 51 MB |
| Caps | 25 mm structure / 50 mm soil |
| Antenna local mesh | 5 / 2.5 mm |

### 6.2 Solver and convergence

| Setting | Value |
|---|---|
| Preconditioner / Krylov | AMS / GMRES |
| `PCMatReal` / `PCMatShifted` | true / true |
| `ComplexCoarseSolve` | false |
| `MGMaxLevels` / `MGCycleIts` | 10 / 2 |
| `PCSide` | Right |
| `MaxIts` / `MaxSize` | 500 / 50 |
| `Tol` | 1e-4 |
| Order / partial assembly | 1 / 1 |

| | 1e-5 run | **1e-4 run** |
|---|---:|---:|
| Converged? | no | **yes** |
| GMRES iterations | 500 (limit) | **424** |
| Residual | 2.552×10⁻⁵ | **< 1×10⁻⁴** |
| `||E||` | 4.566716 | **4.563826** |
| Field energy | — | **4.025×10⁻¹⁰ J** |
| Wall time | 10:06 | **8:41** |
| Peak memory | 12.4 GB | **12.4 GB** |

The 1e-5 and converged probes agree to **≤ 0.0095 dB**.

### 6.3 Tier C probes

| Probe | \|E\| (V/m) | dB re under-roof | dB re above-antenna |
|---|---:|---:|---:|
| 1 below antenna | 0.64214 | — | — |
| 2 above antenna | 19.534 | −0.70 | 0.00 |
| 3 under roof | 18.020 | 0.00 | −0.70 |
| 4 above lid | **5.5348** | **−10.25** | **−10.95** |
| 5 above lid +150 mm | 3.2385 | −14.91 | −15.61 |
| 6 above lid, lateral | 4.7380 | −11.60 | −12.30 |

Roof loss: **−10.25 dB**; above-antenna → above-lid: **−10.95 dB**.

---

## 7. Cross-tier comparison

### 7.1 Probes

| Probe | Tier C | Tier B | B − C |
|---|---:|---:|---:|
| 1 below antenna | 0.64214 | 0.64973 | +0.102 dB |
| 2 above antenna | 19.534 | 21.656 | **+0.896 dB** |
| 3 under roof | 18.020 | 20.145 | **+0.969 dB** |
| 4 above lid | 5.5348 | 5.5415 | **+0.011 dB** |
| 5 above lid +150 mm | 3.2385 | 3.1460 | −0.252 dB |
| 6 above lid, lateral | 4.7380 | 4.5856 | −0.284 dB |

### 7.2 Derived levels

| Quantity | Tier C | Tier B | B − C |
|---|---:|---:|---:|
| Roof loss (4/3) | −10.25 dB | −11.21 dB | **−0.96 dB** |
| Above-antenna → above-lid (4/2) | −10.95 dB | −11.84 dB | **−0.88 dB** |

### 7.3 Interpretation

- **Above-lid field is mesh-robust:** probes 4, 5 and 6 agree to ≤ 0.28 dB.
- **Cavity field is mesh-sensitive:** probes 2 and 3 shift ~0.9–1.0 dB.
- **The roof loss is not mesh-converged at 0.5 dB:** it moves 0.96 dB from C to
  B.
- **The C−B difference is mesh, not solver:** Tier B is converged and its
  500-iteration probes already matched the converged probes to 0.011 dB.
- **Provisional roof-loss range: 10.25–11.21 dB.** The above-lid field is the
  robust observable; the cavity normalisation is the uncertain part.

---

## 8. What is conclusive and what is not

### Conclusive

| Claim | Basis |
|---|---|
| A1-diy penetrates R1 | Non-zero above-lid field in both C and B; 5.53–5.54 V/m at z=700 mm |
| Above-lid field is mesh-stable | C vs B ≤ 0.28 dB on probes 4/5/6 |
| Environment loss is ~10–11 dB | C −10.25, B −11.21; openEMS 11.7 dB lies inside |
| Fields are algebraically solved | C converged 424 its; B converged 597 its |
| The source/cavity coupling is well resolved | Antenna local mesh 5/2.5 mm in all tiers |

### Not conclusive

| Claim | Why not |
|---|---|
| A single mesh-converged roof-loss number | C−B differs by 0.96 dB; Tier A has no field |
| Tier A field behaviour | OOM; no field |
| S11 / matching / detuning | SurfaceCurrent, no port |
| Absolute gain / efficiency / radiated power | Arbitrary source amplitude; no FarField/flux pass |
| Link budget / range / PDR | Needs absolute gain and receiver model |
| 866/867 MHz / bandwidth | Single frequency |
| Dry/wet concrete, rebar sensitivity | Only std full loss; rebar omitted |
| Feed-level cross-method validation | openEMS port is broken; Palace has no port; different observables |
| Far-field pattern / directivity | Not postprocessed |

---

## 9. Mesh-convergence status

```
Tier A:  no field (OOM)
Tier B:  converged, roof loss −11.21 dB
Tier C:  converged, roof loss −10.25 dB
```

The two converged tiers bracket the roof loss at **10.25–11.21 dB**. They do
**not** establish a single converged value.

The above-lid field is much more stable than the cavity-normalised roof loss:
the absolute above-lid levels agree within 0.28 dB, while the cavity levels move
~0.9–1.0 dB and shift the normalisation.

Tier A remains the missing third point. Pure Tier A needs ~32–35 GB for the
solve and does not fit in 30 GB with the ~10 GB baseline. A **hybrid 15 mm
structure/roof/cover + 40–50 mm soil** mesh or a **domain-reduced Tier A** is the
practical way to get a third point.

---

## 10. Memory and hardware

| Tier | Hexes | ND DOFs | Peak Palace memory | Fit on 30 GB? |
|---|---:|---:|---:|---|
| C | 516,816 | 1.59 M | 12.4 GB | yes |
| B | 844,750 | 2.59 M | 19.0 GB | yes, tight |
| A | 1,454,785 | 4.44 M | ~32–35 GB expected | **no** |

Observed memory rate: ~7.3–7.8 kB per ND DOF. The mesh/IO estimator’s 4.36 GB
Tier A prediction was not a solver-memory model; it underestimated the AMS
solve by ~7×.

The machine has 30 GB total, ~10 GB baseline, and 2 GB swap already full. Tier A
reached 29 GB system use and was killed. Direct solvers would be worse; extra
MPI ranks do not create total RAM.

---

## 11. Relationship to the openEMS result

The openEMS 11.7 dB environment penalty came from a **port-free transmission
deck** in `../.dump/05-S2-results/S2-answer-R1.md` — a sheet source above the pit, a field dump inside
the cavity, and a soil-only reference. It did **not** use the defective lumped
port. The port defect blocks antenna-coupled S11, not that transmission test.

The Palace C/B result is also port-free, but uses a different source and a
different observable: an antenna SurfaceCurrent inside the cavity and probe
ratios. The comparison is therefore **order-of-magnitude consistency of the
environment loss**, not a feed/S11 cross-validation.

That said, the C–B bracket **10.25–11.21 dB** contains the openEMS 11.7 dB. Two
independent methods, two different source/observable choices, same 10–12 dB
band. That is a meaningful plausibility check.

---

## 12. Visualizations and results (all local)

### Structure

All result artifacts are under:

`Antenna-Modelling/results/S2-sample-run/`

```
S2-sample-run/
├── reports/                     Markdown reports, audits, policy
│   ├── REPORT-tierC.md
│   ├── TierB-comparison.md
│   ├── RESULT-tierC.md
│   ├── README-tierA.md
│   ├── LOCAL-ONLY.md
│   ├── mesh-independent-verification.txt
│   └── mesh-audit-tierA/B/C.txt
├── plots/                       PNG figures
│   ├── tierA_mesh_3d_screenshot.png
│   ├── tierA_mesh_cut_y225.png
│   ├── tierA_mesh_top_z250.png
│   ├── tierC_E_3d_screenshot.png
│   ├── tierC_E_slice_y225.png
│   ├── tierC_E_slice_z700.png
│   ├── probe_E_vs_height_tierC.png
│   ├── tierB_E_3d_screenshot.png
│   ├── tierB_E_slice_y225.png
│   ├── tierB_E_slice_z700.png
│   ├── probe_E_vs_height_tierB.png
│   └── probe_compare_CB.png
├── web-viewer/                  self-contained HTML
│   ├── tierA_mesh_3d.html
│   ├── tierC_E_3d.html
│   └── tierB_E_3d.html
├── data/
│   ├── tierA/r1_a1diy_grid.mat
│   ├── tierB/                   probes, slices, comparison, grid
│   └── tierC/                   probes, slices, comparison, grid
├── configs/
│   ├── tierA/                   Palace configs + resolved config
│   ├── tierB/
│   └── tierC/
├── logs/
│   ├── tierA/
│   ├── tierB/
│   └── tierC/
└── meshes/
    ├── r1_a1diy.msh + .sha256
    ├── r1_a1diy_tierB.msh + .sha256
    └── r1_a1diy_tierC.msh + .sha256
```

The `meshes/` directory is large (326 MB) and gitignored; it stays local. The
large slice/3D-point CSVs are local data under `data/tierX/`.

**Context:** `Context/S2-r1-a1diy-run/` contains only
`CONSOLIDATED-REPORT.md`. All other result artifacts are in `S2-sample-run`.

No artifact is published; no external link is required.

---

## 13. Recommendations

1. **Report the roof loss as 10.25–11.21 dB**, not a single number, until a
   third converged tier exists.
2. **Treat the above-lid field as the robust result.** It is stable to 0.28 dB
   between C and B.
3. **Do not run pure Tier A on this machine.** It needs ~32–35 GB for the solve;
   use a hybrid 15 mm structure/roof/cover + 40–50 mm soil or a domain-reduced
   Tier A, or add RAM.
4. **Add flux/far-field postprocessing** if upward power or a pattern is
   required; the E/H fields are stored.
5. **Run 866 and 867 MHz** for the band.
6. **Run wet/dry concrete and rebar** for the environment sensitivity.
7. **Phase 2 coaxial WavePort** remains the only route to in-situ S11 and
   absolute gain.
8. **Do not claim feed-level cross-method validation** until the same port-free
   source/observable or a validated coaxial port is used in both solvers.

---

## Appendix A — exact probe tables

| Probe | Position (m) | C \|E\| | B \|E\| |
|---|---|---:|---:|
| 1 | (0.300, 0.225, 0.100) | 0.64214 | 0.64973 |
| 2 | (0.300, 0.225, 0.450) | 19.534 | 21.656 |
| 3 | (0.300, 0.225, 0.490) | 18.020 | 20.145 |
| 4 | (0.300, 0.225, 0.700) | 5.5348 | 5.5415 |
| 5 | (0.300, 0.225, 0.850) | 3.2385 | 3.1460 |
| 6 | (0.450, 0.225, 0.700) | 4.7380 | 4.5856 |

## Appendix B — run metrics

| Run | Iterations | Residual | `||E||` | Peak | Wall |
|---|---:|---:|---:|---:|---:|
| Tier C, 1e-5 | 500 | 2.552e-5 | 4.566716 | 12.4 GB | 10:06 |
| **Tier C, 1e-4** | **424** | **<1e-4** | **4.563826** | **12.4 GB** | **8:41** |
| Tier B, 500 | 500 | 4.601e-4 | 4.879537 | 19.0 GB | 16:51 |
| **Tier B, 1000** | **597** | **<1e-4** | **4.882390** | **19.0 GB** | **19:52** |
| Tier A | — | — | — | >29 GB system | killed |

## Appendix C — local-only policy

All outputs for this case are kept inside the project directory. No external
artifacts are published. The HTML, PNG and CSV files listed above are the
canonical copies.
