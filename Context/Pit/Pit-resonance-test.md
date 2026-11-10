# Pit resonance test — R1

Created 2026-11-07. Runs the cavity resonance of the R1 pit and checks it against
theory. Companion to `V13-palace-validation.md`.

Case: `Antenna-Modelling/s2/pit_cavity/`
Runner: `Antenna-Modelling/s2/run_palace.sh s2/pit_cavity`

---

## 1. What was run

R1 internal cavity, 600 × 450 × 500 mm, PEC walls, air-filled. gmsh 4.13.1 mesh
(23 418 tets), Palace eigenmode, order 2, six modes.

This tests the **pit geometry** in the solver: dimensions, unit scaling, boundary
assignment. It does not yet include the concrete shell (see §4).

## 2. Results

| Mode | Palace | Analytic | Error |
|---|---|---|---|
| (101) | 0.390243 GHz | 0.390242 | **0.8 ppm** |
| (110) | 0.416379 | 0.416378 | 1.2 ppm |
| (011) | 0.448145 | 0.448144 | 1.5 ppm |
| (111) | 0.513077 | 0.513076 | 2.2 ppm |
| (201) | 0.582694 | 0.582692 | 4.2 ppm |
| (210) | 0.600512 | 0.600509 | 4.9 ppm |

**Six modes within 5 ppm.** Q reads ~10¹³–10¹⁴, i.e. lossless, as it should be
for PEC walls.

## 3. Correction to an earlier claim

An earlier note said the lowest R1 modes were 250 / 300 / 333 MHz and that R1 had
25 modes below 865 MHz. **Both were wrong.** A rectangular cavity has no mode
with two zero indices — (100), (010) and (001) do not exist.

Correct values:

| Pit | Valid modes below 865 MHz | Lowest modes |
|---|---|---|
| R1 (600 × 450 × 500) | **18** | 390 (101), 416 (110), 448 (011) |
| R2 (1200 × 550 × 550) | **49** | 300 (101), 300 (110), 370 (201) |

The Palace run is what exposed the error — the solver returned 390 MHz as the
first mode, which is the tell that the 250 MHz "mode" was not physical.

## 4. Scenario effect — what was closed and what was not

The concrete shell (dry / std / wet) changes both εr and σ of the walls, which
would shift and damp these resonances. Two attempts were made to solve it.

### Attempt 1 — Palace eigenmode on a two-region mesh

A boolean-fragmented shell mesh was built successfully: physical volumes 1 (air),
2 (concrete), 10 (outer PEC), 13 390–31 492 tets depending on quality settings.
Palace assembled it, then the SLEPc eigensolver failed to converge:

- default LU/GMRES: 17 inner solves, no eigenpair after 10 min;
- `BoomerAMG`: 2 of 3 modes converged, still not finished at 5 min;
- `MUMPS`/`SuperLU` direct solvers: **not compiled into this build**;
- diagnostic with **uniform εr = 1 in both regions**: still no convergence.

The last point is decisive: the failure is **mesh conditioning from the boolean
fragmentation**, not the dielectric. Palace solved a uniform box of comparable
size in 94 s (V13), so the solver is fine; this mesh is not.

### Attempt 2 — openEMS FDTD (no meshing required)

Box-in-box geometry needs no boolean, so FDTD was the natural fallback: concrete
box, higher-priority air cavity, lumped port as source and sensor, PEC walls.

The simulation ran (10 000 timesteps, excitation waveform correct at |e| ≈ 1.0)
but the **port recorded exactly zero voltage and current** for all 10 001 samples.
A floating lumped element in a closed PEC cavity did not couple. A mesh-snapping
bug was found and fixed (port spanned less than one cell), but the signal
remained zero.

**Status: open.** Two solvers, two distinct blockers. This is a tooling problem,
not a physics one.

## 5. What the scenario effect does give us

The quantity that matters for the link is **transmission**, and that is fully
quantified (`Concrete-moisture-scenarios.md` §4):

| Path through 150 mm | One way | Two way |
|---|---|---|
| Dry concrete | −1.3 dB | −2.6 dB |
| Common: roof | −1.7 dB | **−3.3 dB** |
| Common: wall, lower | −9.5 dB | −19.1 dB |
| Common: floor | −12.4 dB | −24.8 dB |
| Wet concrete | −16.0 dB | −32.0 dB |

The scenario spread is **13 dB** dry-to-wet one way. That is the scenario effect
in the quantity that decides whether the link works, and it does not require a
modal solve to establish.

## 6. Verdict

- **Scenario effect on path loss: closed.** Numbers above, derived analytically
  and consistent with the material records.
- **Scenario effect on cavity resonance: open, and not blocking.** It is a
  validation curiosity; the link budget depends on transmission, not on where the
  cavity modes sit.
- The fix for the modal test is the same exporter that everything else needs:
  emit a **structured or swept hex-dominant mesh** with known region tags, which
  both solvers can handle, instead of a boolean-fragmented tetrahedral shell.

## 7. What it establishes

- The pit dimensions and units are correct in the solver.
- The eigenmode pipeline works on pit-scale geometry, not just a toy cavity.
- Mesh size is modest (23k tets) and the solve is fast.
- The **material-loaded** resonance remains open, and is the next thing the
  exporter must enable.

## 6. Follow-up

1. Build the exporter so a pit can be emitted with air + concrete + steel regions
   and stable physical tags.
2. Re-run this test with the three concrete scenarios; expect:
   - resonance shift downward as εr rises (410 → ~350 MHz at εr 5.3),
   - Q collapse from ~10¹⁴ (PEC) to single digits for wet concrete.
3. Then R2, then the antenna case.
