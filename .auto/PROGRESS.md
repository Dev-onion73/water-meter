# Autopilot progress — 2D piezo credibility

**Project root:** `/run/media/Monke/SN_data/Projects/water-meter`
**Started:** 2026-11-20
**Goal:** credible 2D full-stack piezo model, single mesh / exact electrodes.

## Iteration log

### 1. FreeFEM, single PZT, P1

- 14 mm × 0.4 mm disc, axisymmetric.
- P1 elements.
- Result: displacement changed by factors of 4–20 between meshes.
- Verdict: **rejected**.

### 2. FreeFEM, single PZT, P2

- Same model, P2 elements.
- 60×8, 120×16, 240×32.
- 120×16 vs 240×32: displacement 0.3%, potential 0.04%.
- Verdict: **credible single-PZT model**.

### 3. FreeFEM full stack, volume penalty

- PZT / epoxy / 3 mm metal / epoxy / PZT.
- Internal electrodes enforced by a 100 µm Gaussian penalty band.
- Source `phi1`: 1.0002 → 1.1155 → 1.1777 V with mesh.
- Receiver `phi2`: 0.218 → 0.454 → 0.981 nV.
- Verdict: **not credible**. The electrode is a volume penalty, not a surface.

### 4. Damping and lower Q

- Complex loss, Qp 500/50.
- Still mesh-dependent; receiver pV–nV.
- Verdict: **not credible**.

### 5. Static full stack

- f = 0.
- `phi1`: 1.0002 → 1.1155.
- `phi2`: 6.5e-12 → 3.5e-11.
- Verdict: **not credible**. The problem is the electrode, not only resonance.

### 6. FreeFEM + Gmsh internal boundary

- Tried `gmshload`, `load "gmsh"`.
- FreeFEM reports `gmshload` does not exist and no gmsh plugin.
- Verdict: **route unavailable**.

### 7. Elmer internal boundary

- Elmer 26.2 runs internal boundaries.
- Piezo coupling is direct-only (`Displacement → Potential`).
- Voltage-driven transmitter gives zero displacement.
- Verdict: **receive-only; not enough**.

### 8. FreeFEM separate meshes

- Three meshes: PZT-1, passive stack, PZT-2.
- Exact external electrodes; source `phi1 = 1.0000 V`.
- Spring coupling across meshes:
  - cross-mesh `urS(x,y)` evaluates to zero;
  - `urS1 = urS` interpolation across distinct meshes also zero;
  - increasing spring from 1e15 to 1e19 made stack displacement smaller, not continuous.
- Verdict: **exact electrode works; mechanical coupling fails**.

### 9. Custom monolithic Q4 2D FEM

- Single structured mesh, separate `phi1`/`phi2` nodal DOFs.
- Exact nodal electrodes:
  - PZT-1 bottom 0, top 1;
  - PZT-2 bottom 0, top open.
- Static source is exact: `phi1 = 1.0`.
- Receiver is not stable:
  - static `phi2` 145 V (30×), 15,043 V (60×), singular (120×);
  - harmonic `phi2` 1,706 V (30×), 68 V (60×).
- Fine mesh is singular despite axial support.
- Verdict: **source electrode exact, but the full system is not conditioned/validated**.

### 10. Code_Aster / MOOSE / Elmer check

- `code_aster`, `aster`, `as_run`, `salome`, `salome-meca`: not installed.
- Debian apt has no `code-aster`, `code-aster-run`, `code-aster-gui`, or `salome-meca` candidate.
- `moose`, `moose-opt`, `conda`, `mamba`, `micromamba`: not installed.
- PyPI `moose 0.9.8` is unrelated to MOOSE multiphysics.
- Elmer 26.2 is installed, but its piezo coupling is direct-only; the complex/harmonic piezo path is disabled.
- Verdict: Code_Aster/MOOSE cannot be tried without a major external toolchain install. Elmer is not sufficient for the transmitter.

### 11. Code_Aster / MOOSE images installed and tested

- Pulled `codeastersolver/codeaster-seq:latest` (1.46 GB) and `idaholab/moose:latest` (1.92 GB) on the host Docker daemon.
- Distrobox cannot access the host Docker socket because the host GID maps to `nobody` in the container; images are run from the host daemon.
- Code_Aster image runs `as_run 2018.1`.
  - No `PIEZO`, `PIEZO_ELEC`, or `PIEZOELECTRIC` command in `--showop`.
  - No piezo testcase in `as_run --list --all`.
  - Code_Aster forum discusses a thermal analogy for piezo, not a native two-way piezo element.
- MOOSE image runs `moose-opt` (2020 snapshot).
  - No piezo object in `--dump-search piezo` or `--registry`.
  - FERRET is a MOOSE-based piezo app, but it is not installed and requires a MOOSE source + libMesh build.
- Elmer remains direct-only.
- Verdict: no turnkey two-way piezo solver among the three installed options.

### 12. Simulation literature review

- Wrote `Context/Lit-review/.model/piezo-through-metal-lid-2026/SIMULATION-REVIEW.md`.
- Closest simulation precedent: Wilt et al. ASME IMECE 2009 and Wilt RPI PhD thesis 2012 — 2D axisymmetric COMSOL coupled piezo-elastic, 1 MHz, 57.2 mm 316 stainless, 25.4 mm APC850, 12 elements/λ, PML, floating-potential receiver with 50 Ω, validated against impedance/VTF/efficiency.
- The 2025 Piezo-Antenna benchmark is a 1-D ABCD/transfer-matrix model, not an FEM; its 77.75 dB/117.4 kHz cannot validate our 2D/3D field model.
- No open study found for the exact 5.28 MHz PZT-4 / 3 mm / 30 µm epoxy case or the 6 mm KSP tray/paver.
- Implication: our full-stack blocker is the exact electrode/receiver-load boundary formulation, not new physics. Copy Wilt's boundary set and validation hierarchy.

### 13. R02 lid definition fixed

- Wrote `Test-Runs/PIEZO-SIMULATION/LID-DEFINITION.md`.
- Canonical lid: **Kent Solo Paver KSP600/600/80**, 316L, 600 × 600 clear opening, 700 × 700 visible frame, 800 × 800 overall flange, 98 mm frame depth, 80 mm tray, 6 mm visible frame/tray edge, 50–60 mm pavers with bedding, unsealed.
- 6 mm is the visible frame/tray edge; tray bottom thickness is not stated by the datasheet and is an assumption.
- Old R2 definition (1020 × 550 mm, 6 mm mild steel, 60 mm pavers) is superseded as a lid definition.
- Unresolved: KSP 600 mm clear opening versus R2 550 mm internal width; tray-bottom thickness; PZT/receiver location.
- First simulation remains the **6 mm 316L coupon**, not the full tray.

### 14. Component validation + 2D domain decomposition

- New Q4 model: `Test-Runs/PIEZO-SIMULATION/axisym2d_dd.py`.
- Fixed: receiver top electrode equipotential; 50 Ω load with `1/(jωZ)`; 25 mm 316L plate radius; air outside PZT; no singular mode.
- Single-PZT check: Q4 and FreeFEM share the 4.6–5.0 MHz thickness-mode family; exact peak amplitudes remain mesh/Q-sensitive.
- Plate check: 3 mm 316L 5th thickness harmonic = 4.6275 MHz; full-stack peak = 4.70 MHz (+1.6%).
- Mesh at 4.70 MHz: 40/12 → 80/40 → 120/60 gives receiver V2 0.640 → 0.707 → 0.690 V; 80→120 change 2.3%.
- Re(Zin) 6.81 → 7.39 Ω (8.5% change); positive.
- Reciprocity forward/reverse ratio 1.0022 (0.22%).
- Verdict: credible 2D space for the 4.70 MHz coupled mode; not yet credible for absolute S21, 5.28 MHz, PML, paver, or 3D.
- Report: `Test-Runs/PIEZO-SIMULATION/COMPONENT-VALIDATION-2D.md`; table `results/dd_validation.csv`.

### 15. 6 mm 316L plate case

- 6 mm is the KSP visible frame/tray edge; tray-bottom thickness is still an assumption.
- 316L 6 mm harmonics: 10th 4.6275 MHz, 11th 5.0903 MHz, 12th 5.5530 MHz; PZT thickness 4.8624 MHz.
- Simulated strongest coupled peak at **5.10 MHz**, consistent with the 11th harmonic.
- 5.28 MHz is 3.5% above the 11th harmonic and is off-peak.
- Amplitude is not mesh-converged: 5.10 MHz V2 = 0.516 (80/40), 1.250 (120/60), 1.619 (160/80).
- Verdict: 6 mm **mode assignment** credible; amplitude/S21 not credible yet.
- Table: `results/dd_6mm.csv`.

### 16. 3D quarter-symmetry prototype

- Implemented `Test-Runs/PIEZO-SIMULATION/hex3d_dd.py`.
- Quarter sector, hexahedral mesh, exact source/receiver, 50 Ω load.
- 3D vs 2D at 4.70 MHz:
  - 20/6, 4 sectors: 0.105 V vs 2D 0.091 V
  - 20/6, 8 sectors: 0.119 V
  - 20/6, 16 sectors: 0.120 V
  - 40/12, 4 sectors: 0.220 V vs 2D 0.640 V
- 40/12, 8 sectors timed out.
- Static check: 3D max_u = 0.68e-9 (2 sectors), 1.00e-9 (4), 1.19e-9 (8), 1.40e-9 (16); 2D = 1.66–1.72e-9. Still low.
- 32-sector 20/6 static timed out; 32-sector 10/3 static = 1.203e-9 vs 2D 1.848e-9 (35% low).
- Inner-radius check (0.001/0.05/0.2 mm) changed max_u only ~5%; not the cause.
- Root cause: angular polygonization plus a remaining 3D element/formulation gap; 32+ sectors or a true cylindrical/wedge mesh needed. No 3D single-PZT validation; no PML; mesh cost.
- Verdict: **3D not credible yet**; do not use 3D numbers for S21/ranking.
- Report: `Test-Runs/PIEZO-SIMULATION/3D-STATUS.md`.

### 17. 6 mm provisional ranking

- 6 mm PZT-4 strongest peak at 5.10 MHz (11th plate harmonic 5.0903); 5.28 off-peak.
- 160/80 ranking:
  - PZT-4 reference: 1.619 V, 26.2 mW, ReZ 1.93 Ω
  - 20 mm atomizer proxy: 1.232 V, 15.2 mW, ReZ 9.43 Ω
  - 25 mm atomizer proxy: 1.147 V, 13.2 mW, ReZ 18.14 Ω
- Candidate-only ranking: 20 mm proxy > 25 mm proxy.
- PZT-4 5.10 amplitude still rising (1.250 at 120/60 → 1.619 at 160/80); candidate ranking more stable but proxy-only.
- Benders 35/50 mm excluded (bending mode).
- Report: `Test-Runs/PIEZO-SIMULATION/6MM-RANKING.md`; table `results/6mm_ranking.csv`.
- S21 with 50 Ω source/load:
  - PZT-4 5.10: −17.38 dB, 1.83%
  - 20 mm proxy 2.60: −7.72 dB, 16.9%
  - 25 mm proxy 2.00: −3.66 dB, 43.0%
- S21 ranking: 25 mm proxy > 20 mm proxy > PZT-4 reference. Different from ideal-source voltage ranking because of source mismatch.
- Table: `results/6mm_s21.csv`.

### 18. 3D circular PZT method decision

- Autopilot tested 3D quarter hex with 4/8/16/32 sectors and 10/3–40/12 meshes.
- Static 3D is still 18–35% low vs 2D; 32-sector 20/6 and 8-sector 40/12 exceed the 10-minute direct-solve limit.
- Full 3D piezo meshing of the circular disc is the least efficient route.
- Recommended architecture: **2D axisymmetric local PZT component + 3D global tray/paver model**, coupled by impedance/submodeling. The PZT does not force 32-sector angular refinement in the 3D global mesh.
- True 3D piezo only for arrays/offset PZTs; use cylindrical/Fourier or GetDP/FreeFEM 3D, not quarter hex.
- Report: `Test-Runs/PIEZO-SIMULATION/3D-METHODOLOGY.md`.

### 19. 3D global environment + 2D interface

- Built `plate3d_env.py`: 3D quarter-cylinder 316L, no PZT volume, 7 mm pressure patch.
- Fixed pressure-patch Gauss selection; patch force now within 3.3% of expected quarter force.
- 3D centre deflection still 21% high vs 2D axisym:
  - 2D P2 80×40: 2.959e-11 m
  - 3D 32 sectors 20×20: 3.648e-11 m
  - 3D 32 sectors 30×30: 3.582e-11 m
- Not credible yet; likely Q1 hex bending/shear issue and mesh; 2D coupling not tested.
- Report: `Test-Runs/PIEZO-SIMULATION/3D-TRAY-COUPLING.md`; model `plate3d_env.py`; 2D reference `freefem2d/plate_axisym_elastic.edp`.

### 20. P2 3D environment — credible

- Replaced Q1 hex with FreeFEM P2 tetra/prism 3D environment (`freefem3d/plate3d_p2.edp`).
- 3D P2 centre deflection 2.96092e-11 m vs 2D axisym 2.95942e-11 m = **0.05%**.
- 187k DOF; direct UMFPACK OOM; CG (`solver=CG, eps=1e-8`) converged in ~34s.
- This is the first credible 3D component: environment-only, no PZT, no radiation.
- Next: attach 2D PZT interface (blocked force/impedance) and build rectangular KSP tray.
- Q1 hex was element-limited; Q2/P2 fixes the bending error.
- Report: `3D-TRAY-COUPLING.md`.

### 21. 2D PZT + 3D P2 integration status

- 3D P2 environment credible at 0.05% vs 2D, but it is **clamped-bottom**.
- 2D full stack is **free-free** with one axial support. Not the same BVP, so the 0.05% result does not validate the full-stack coupling.
- Interface stress extraction, free-free 3D P2 coupon, and blocked-force/impedance coupling are not implemented.
- No credible coupled 3D full stack yet.
- Next: add 2D interface stress/force, build free-free 3D P2, validate, then iterate interface.
- Report: `Test-Runs/PIEZO-SIMULATION/INTEGRATION-STATUS.md`.

### 22. Active Robin test — lumped interface dead end

- Extracted 2D interface at metal bottom: blocked F 6.895−0.705j N; Zmech −1.114e12+1.836e10j N·s/m; area 1.539e-4 m².
- 3D P2 plate with lumped Robin: centre 3.488e-12 m vs 2D stack 6.451e-10 m; **~185× too stiff**.
- Cause: lumped uniform interface loses radial velocity/bending distribution and radial impedance; sign/area convention not yet verified.
- Dead end for lumped Robin; need distributed p(r)/Z(r) and a static sign/area verification.
- Report: `INTEGRATION-STATUS.md`.

### 23. Free-free P2 check — still not matched

- Built `freefem3d/plate3d_p2_free.edp` and `freefem2d/plate_axisym_free.edp`.
- 2D free-free P2 centre: bottom 8.011e-10 m, top 2.635e-9 m.
- 3D free-free P2 centre: bottom 2.00e-10 m, top 1.262e-9 m.
- 3D is 2–4× low; soft-support area/units and BC matching are not consistent.
- Clamped-bottom 0.05% result does not carry to free-free.
- Full coupled 3D still not credible; distributed interface not implemented.
- Report: `INTEGRATION-STATUS.md`.

### 24. Rigid central support test — still mismatched

- Set central spring `ks=1e20` in both 2D and 3D free-free models.
- 2D centre: bottom 6.821e-11 m, top 1.551e-9 m.
- 3D centre: bottom 1.893e-10 m, top 8.733e-10 m.
- Still 2–3× different; bottom/top trends inconsistent.
- Not a spring weighting issue; free-boundary/pressure implementation differs.
- Next: total force check, fully clamped comparison, buildlayers label/axis check.
- Report: `INTEGRATION-STATUS.md`.

### 25. Independent re-derivation of the P2 gates — free-free root cause found

- Rebuilt both gates from scratch in `freefem-gate/` (`axisym_gate.edp`,
  `plate3d_gate.edp`) with a shared parameter/BC block and a driver
  (`run_gate.py`), so 2D and 3D run the *same* four support modes.
- Reproduced bit-identically: 2D clamped 2.95942e-11 m, 3D clamped 2.96092e-11 m
  (**0.056 %**); 3D free-free 20/32/20 cb −1.89282e-10, ct 8.73266e-10;
  2D free-free 80x40 cb −6.82127e-11, ct 1.55053e-9.
- Checked `buildlayers` labels: top 4.90677e-4 (πR²/4 = 4.90874e-4, 0.04 %),
  bottom same, symmetry labels 1 and 3 **exactly** 1.5e-4 = R·T, side 0.01 %.
  Pressure only on label 10, only r ≤ rp. **Labels/top/symmetry are correct.**
- Total patch force: 2D 0.152258 N, 3D(full) 0.153169 N, analytic 0.153938 N →
  0.6 % apart. **Not the cause.**
- Root cause: the "one axial support" is a penalty spring masked by `r ≤ 0.2 mm`,
  i.e. *smaller than one element in both meshes*. The stiffness actually
  assembled is `ks × captured area`, and the captured area is a pure quadrature
  artefact: 2D 80x40 1.24× exact, 3D 20/32/20 **3.13×** exact → k_eff differs by
  2.5×. Non-monotone under refinement (3D 3.13 → 1.39 → 0.78), so ct goes
  −40 % → −6.9 % → +25 % about the 2D value. The 2D reference itself drifts 3 %
  per refinement at 320x160. **The point-spring BVP is not well defined
  discretely; refinement cannot fix it.**
- Verdict: the earlier "free-free 2–4× mismatch" was two under-resolved and
  ill-posed discretisations, not a 3D formulation error.
- Report: `Test-Runs/PIEZO-SIMULATION/P2-ENVIRONMENT-GATE.md`; table
  `results/gate_p2_2d3d.csv`.

### 26. Well-posed free-free gates — PASS at first mesh

Two mesh-independent replacements, both run in 2D and 3D with identical BCs, and
both **improve under refinement**:

| Definition | mesh 2D / 3D | Δ cb | Δ ct |
|---|---|---:|---:|
| Self-equilibrated load, no support (true free-free, kA = 1e4 Pa/m to pin the mean) | 80x40 / 20-32-20 | **+0.45 %** | **+0.43 %** |
| Self-equilibrated load, no support | 160x80 / 30-48-30 | **+0.39 %** | **+0.38 %** |
| Outer edge free, uz = 0 on r = R (rim support) | 80x40 / 20-32-20 | **+0.49 %** | **+0.48 %** |
| Outer edge free, uz = 0 on r = R (rim support) | 160x80 / 30-48-30 | **+0.34 %** | **+0.34 %** |

- Absolute: self-equilibrated 2D cb 4.49173e-10 / ct 4.65085e-10, 3D cb
  4.51189e-10 / ct 4.67104e-10; refined 2D 4.51542e-10 / 4.67459e-10, 3D
  4.53309e-10 / 4.69228e-10. Rim 2D cb 1.25037e-9 / ct 1.26507e-9, 3D cb
  1.25646e-9 / ct 1.27116e-9; refined 2D 1.25894e-9 / 1.27364e-9, 3D
  1.26325e-9 / 1.27795e-9.
- **Gate P2 passed.** The 3D P2 element, mesh and label scheme are validated for
  clamped and free-free (well-posed) environments at ≤0.5 %.
- Note: the 2D full stack should not be used as a 3D reference in its current
  "free-free + one axial support" form.

### 27. Distributed active interface — implemented, not validated

- Replaced the lumped Robin by a **modal distributed interface** on an
  area-orthonormal Legendre basis in s = (r/rp)²:
  `w = Σ v_i ψ_i`, `t_n = Σ f_i ψ_i`, `f = fb − S v`, with S an N×N complex
  dynamic stiffness matrix.
- New component model = PZT + epoxy only (metal belongs to the 3D environment);
  source uses the short-circuit operator + blocked force, receiver uses the
  50 Ω-loaded operator + its voltage sensitivity.
- Extracted at 4.70 MHz, N = 4: S symmetric to 3.2e-8, diagonal
  1.1418e10 / 1.5995e10 / 2.2150e10 / 2.5632e10 + j·(1.598e9 / 2.825e9 / 3.196e9 /
  3.275e9); blocked modal force fb = 7.052 − 0.482j, −0.041 − 0.303j,
  0.014 − 0.132j, 0.061 − 0.035j N; total blocked force 9.973 − 0.682j N.
- Coupling `(I + CS) v = C fb` implemented and tested with the 2D axisym plate as
  an exactness test against the monolithic 2D full stack (V2 = 0.77604 V).
- **Basis bug found and fixed**: the orthonormalisation constant was
  `sqrt((2i-1)/2)` instead of `sqrt(2i-1)`, so `∫ψ_iψ_j dA = (πrp²/2)δ_ij` and the
  identity `w = Σ v_i ψ_i` (which the coupling depends on) was off by √2. The
  regression check `|f_direct + S v|/|f|` went from **0.50 → 3.2e-5**.
- After the fix the exactness test gives `|V2|` = 0.579–0.759 V vs 0.776 V
  (**−26 % … −2 %**, before the fix −86 %): N = 2/3/4/6/8/12 →
  0.6422/0.5989/0.7589/0.6236/0.6127/0.5792 V. The imaginary part of the modal
  interface displacement is within 6–15 % of the reference.
- **Not converged in N**: `|V2|` oscillates as N grows because at 4.7 MHz the
  plate wavelength is 1.18 mm, far below the 7 mm patch, so the interface field
  has an edge boundary layer that a smooth polynomial basis cannot resolve. A
  wave-resolving basis (Δr ≤ λ/6 ⇒ N ≈ 35) or Craig-Bampton is needed.
- Checks now in `iface_check.py`: S symmetry 3.2e-8, all eig Im(S) > 0
  (dissipative), self-consistency 3.2e-5, DC uniform-mode stiffness 0 (correct
  for a layer free on its far face — a static spring cross-check is *not*
  applicable).
- Also reproduced the 2D full stack reference at 80/40, 3 mm, 4.70 MHz:
  V2 = 0.77604 V, Zin = 6.523 − 5.410j Ω, Pload = 6.022 mW (the documented
  0.7069 V is 9.8 % lower; damping values were not recorded for that run).
- The 3D-plate path of the coupling is written but **not run**: the exactness
  test must pass ≤5 % first.
- Report: `Test-Runs/PIEZO-SIMULATION/INTERFACE-MODES.md`; artifacts
  `results/iface_modes.json`, `results/iface_modal_S.csv`,
  `results/iface_blocked_p.csv`.

## Current status

| Item | Status |
|---|---|
| 2D single PZT | **credible** |
| 2D full stack (3 mm coupon, 4.70 MHz) | **credible for V2 / passivity / reciprocity**; S21 not credible |
| Exact internal source electrode | achieved (custom Q4 + FreeFEM) |
| Exact receiver electrode + 50 Ω load | yes, well posed (re-verified: V2 = 0.77604 V) |
| 2D S21 | not extracted |
| **3D P2 environment, clamped** | **credible — 0.056 % vs 2D** |
| **3D P2 environment, free-free (well posed)** | **credible — +0.43 % / +0.48 % vs 2D** |
| 3D P2 environment, old point-spring "free-free" | **rejected — ill-posed, non-convergent support** |
| Distributed modal active interface | implemented + extracted; **2D-vs-2D exactness 0.58–0.76 V vs 0.776 V, not converged in N — do not quote** |
| Coupled 3D full stack | **not credible** |
| Rectangular KSP tray / paver | not started |

## Hard blockers

1. FreeFEM `on(...)` cannot target internal interfaces (worked around by modal
   interface reduction on an external face).
2. FreeFEM Gmsh import plugin is unavailable.
3. Elmer piezo is direct-only.
4. Separate-mesh fields do not interpolate in interface integrals.
5. **Coupled-interface validation: the modal substructuring reproduces the 2D
   full-stack V2 to −26…−2 % but oscillates with N because the smooth polynomial
   interface basis cannot resolve the 1.18 mm plate wavelength on the 7 mm patch.
   Needs a wave-resolving basis (Δr ≤ λ/6, N ≈ 35) or Craig-Bampton. Also still
   missing tangential interface coupling and the component's far-field "air".**
6. The 2D full stack reference itself is only converged to ~2–3 % in V2 and 8.5 %
   in Re(Zin) between 80/40 and 120/60.

## Next possible routes

1. **Fix the modal interface** (highest value): add tangential (radial) interface
   coupling; verify `C` against the plate loaded by `results/interface_bottom.csv`;
   then re-run the exactness test against the monolithic 2D full stack before
   touching 3D.
2. Then attach the same modal interface to the 3D P2 environment (quarter
   cylinder → rectangular KSP tray) and validate V2 / S21 / energy balance.
3. Then the 6 mm KSP tray / paver geometry.

Do not quote a coupled 3D full stack until (1) passes the 2D-vs-3D gate at ≤5 %.
