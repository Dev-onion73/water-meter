# Tier C bare-wire probe run — results

**Date:** 2026-11-10
**Status:** converged Tier C driven solve, local only. No artifacts published.
**Model:** R1-S2 pit + A1-diy patch, bare-wire probe feed at x=327.72 mm, y=225.00 mm.
**Frequency:** 865 MHz (single point), full material loss.

---

## 1. Summary

The probe-fed A1-diy radiates through the R1 pit with the same **~10.25 dB
roof/penetration loss** seen in the Phase 1 SurfaceCurrent Tier C run. The
new result is the **input match**: the antenna is badly detuned in the pit.

| Quantity | Value |
|---|---|
| S11 at 865 MHz | **−5.62 dB** |
| \|S11\| | 0.5235 |
| S11 phase | −170.65° |
| Input impedance | **15.73 − j3.69 Ω** |
| VSWR | **3.20** |
| Incident power | 0.500 W |
| Reflected power | 0.137 W |
| Accepted power | 0.363 W |
| Upward flux (z=750 mm) | −0.037 W |

The field escapes the pit, but **27 % of the incident power is reflected** at
the probe port. A matching network is required before this feed is usable for a
link budget.

---

## 2. Run

| Item | Value |
|---|---|
| Mesh | `r1_a1diy_probe_tierC.msh` |
| Grid | 114 × 99 × 48 |
| Cells | 541,728 (0.542 M) |
| Unknowns | H1 563,500; ND 1,668,465; RT 1,646,694 |
| Solver | AMS / GMRES, Tol 1e-4, MaxSize 50, MGMaxLevels 10 |
| Convergence | **687 iterations**, residual below 1e-4 |
| Peak memory | **13.0 GB** total, 4 ranks |
| Wall time | **14:47** |
| Config | `configs/tierC/r1_a1diy_probe_driven_tierC_1000.json` |
| Log | `logs/tierC/run_probe_tierC_1000.log` |

A 500-iteration diagnostic run is preserved under
`data/tierC/unconverged_500/`. It reached 2.1e-3 residual and S11 = −5.664 dB;
the converged 1000-iteration run changed S11 by only **0.042 dB**, confirming
the 500-iteration field was close but not fully converged.

---

## 3. S11 and input impedance

Extracted from `postpro_probe_tierC_1000/port-S.csv` and `port-V.csv`:

- S11 = **0.5165 − 0.0851i** = 0.5235 ∠ −170.65°
- Zin = 50 (1 + S11)/(1 − S11) = **15.73 − j3.69 Ω**
- VSWR = 3.20
- Return loss = 5.62 dB
- Pinc = 0.500 W, Pref = 0.137 W, Pacc = 0.363 W

The port V/I file gives exactly 50 Ω because it reports the LumpedPort circuit
relation, not the antenna input impedance. The S11-derived Zin is the correct
antenna result.

**Interpretation:** the probe feed presents a low resistance and small
capacitive reactance. This is a detuned antenna, not a failed field path. The
field result below still shows strong penetration.

---

## 4. Probe fields

| Probe | Position (m) | \|E\| (V/m) | Region |
|---|---|---:|---|
| 1 | 0.300, 0.225, 0.100 | 2.478 | below antenna |
| 2 | 0.300, 0.225, 0.450 | 75.628 | above antenna |
| 3 | 0.300, 0.225, 0.490 | 69.782 | under roof |
| 4 | 0.300, 0.225, 0.700 | 21.439 | above lid |
| 5 | 0.300, 0.225, 0.850 | 12.549 | above lid +150 mm |
| 6 | 0.450, 0.225, 0.700 | 18.357 | above lid, lateral |

Relative levels:

| Path | Loss |
|---|---:|
| probe 3 → 4 (roof/penetration) | **10.25 dB** |
| probe 3 → 5 (+150 mm above lid) | 14.90 dB |
| probe 3 → 6 (lateral above lid) | 11.60 dB |
| probe 2 → 3 (antenna to under-roof) | 0.70 dB |
| probe 2 → 4 (antenna to above lid) | 10.95 dB |

The **10.25 dB** roof/penetration loss is identical to the Phase 1
SurfaceCurrent Tier C result. The probe feed does not change the environment
loss; it changes the input match.

The field values are for 0.5 W incident / 0.363 W accepted at the port. The
absolute level scales with the excitation; the relative losses are the robust
result.

---

## 5. Visualisation

All files are local under `Antenna-Modelling/results/S2-probe-run/`.

| File | Contents |
|---|---|
| `web-viewer/probe_E_3d.html` | interactive 3D \|E\| field cloud, converged Tier C |
| `web-viewer/probe_mesh_3d.html` | 3D mesh/probe geometry with deep zoom (10 µm floor) |
| `plots/s11_probe_tierC.png` | S11 polar + Zin/VSWR/power summary |
| `plots/probe_E_vs_height_tierC.png` | probe \|E\| vs height and roof penetration |
| `plots/probe_E_slice_y225.png` | \|E\| on the y = 225.5 mm cut |
| `plots/probe_E_slice_z700.png` | \|E\| above the lid at z = 700 mm |
| `data/tierC/probe_E_3d_points.csv` | rendered field cloud |
| `data/tierC/probe_E_slice_y225.csv` | y-slice field data |
| `data/tierC/probe_E_slice_z700.csv` | z-slice field data |
| `data/tierC/port_summary.csv` | S11, Zin, VSWR, powers |
| `data/tierC/probe_E_summary.csv` | probe magnitudes and regions |

The heavy Paraview VTU files remain in the local run directory:

`Antenna-Modelling/.dump/s2/r1_a1diy_probe_tierC/postpro_probe_tierC_1000/paraview/`

---

## 6. What this means

1. **The field path works.** The roof/penetration loss is 10.25 dB, matching
   Phase 1. The antenna is not blocked by the pit.
2. **The feed match does not.** S11 = −5.62 dB and VSWR = 3.20. The pit detunes
   the probe-fed patch; the input resistance collapses to ~16 Ω.
3. **The two results are consistent.** The Phase 1 field result was port-free;
   the probe run adds the port and confirms the same environment loss while
   revealing the mismatch.
4. **A matching network is the next antenna fix.** A simple L/π network at the
   ground plane should recover the 50 Ω match; the field penetration should not
   change much.

---

## 7. Caveats

- **Single frequency.** Only 865 MHz was solved. The in-pit resonance and the
  S11 bandwidth are not yet known.
- **Port validation pending.** G1 (known-load port check) and G2 (free-space
  probe-fed A1-diy vs MoM) have not been run. The S11/Zin is the in-pit result;
  it should be treated as provisional until those gates pass.
- **Efficiency not computed.** The `surface-F` value is the upward flux through
  the z=750 mm plane, not total radiated power. Accepted power is 0.363 W; the
  radiation efficiency requires FarField integration.
- **Tier C only.** No Tier B mesh convergence check yet. The field result is
  consistent with Phase 1 Tier C, but the S11 should be checked on Tier B.
- **LumpedPort model.** The port is a 50 Ω air-annulus LumpedPort at the ground
  plane; there is no PTFE or coax barrel. This matches the bare-wire probe.
- **Absolute field scale.** Probe levels are for 0.5 W incident; scale with the
  actual drive power.

---

## 8. Next steps

1. **S11 sweep** 860–870 MHz (or 865–867 MHz) to locate the in-pit resonance.
2. **Matching network** at the ground plane to bring Zin toward 50 Ω.
3. **Port validation** G1/G2 before quoting S11 as final.
4. **Tier B probe run** for mesh convergence of S11 and probe fields.
5. Optional: probe position / ground-hole sensitivity, since the input
   resistance is sensitive to the feed geometry.
