# 3D status — quarter-symmetry hex model

**Date:** 2026-11-23  
**Model:** `Test-Runs/PIEZO-SIMULATION/hex3d_dd.py`  
**Purpose:** reproduce the 2D axisymmetric 4.70 MHz coupled mode with a 3D quarter-symmetry model.

---

## 1. What was built

- Quarter sector, `theta = 0 … 90°`.
- Hexahedral mesh in `(r, theta, z)`.
- PZT-1 / epoxy / 316L / epoxy / PZT-2.
- PZT and epoxy radius 7 mm; 316L plate radius 25 mm; air outside the PZT.
- Exact source electrode voltages on PZT-1.
- Equipotential receiver on PZT-2 with a 50 Ω load.
- Symmetry constraints:
  - `uy = 0` on the `theta = 0` plane;
  - `ux = 0` on the `theta = 90°` plane;
  - `ux = uy = 0` on the axis;
  - one axial support.

The model solves without a singular matrix and gives positive input resistance.

---

## 2. 3D vs 2D at 4.70 MHz

2D reference (axisymmetric Q4):

| 2D radial fine/coarse | Receiver V2 |
|---|---:|
| 20 / 6 | 0.091 V |
| 40 / 12 | 0.640 V |

3D quarter model:

| 3D radial fine/coarse | Sectors | Receiver V2 | Re(Zin) |
|---|---:|---:|---:|
| 10 / 3 | 4 | 0.0336 V | 0.75 Ω |
| 20 / 6 | 4 | 0.1051 V | 1.42 Ω |
| 20 / 6 | 8 | 0.1192 V | 1.42 Ω |
| 20 / 6 | 16 | 0.1201 V | 1.46 Ω |
| 40 / 12 | 4 | 0.2199 V | 3.73 Ω |

### 2.1 Static check

At `f = 0`, the 3D and 2D models should agree because there is no modal sensitivity.

| Model | `max_u` |
|---|---:|
| 2D, 40/12 | 1.66e-9 m |
| 3D, 20/6, 2 sectors | 0.68e-9 m |
| 3D, 20/6, 4 sectors | 1.00e-9 m |
| 3D, 20/6, 8 sectors | 1.19e-9 m |

The 3D static result is **still rising with angular refinement** and has not reached the 2D value. This is not a receiver-load or modal issue.

Additional refinement:

| 3D mesh | Sectors | Static `max_u` | 2D matching `max_u` |
|---|---:|---:|---:|
| 20/6 | 16 | 1.402e-9 m | 1.717e-9 m |
| 10/3 | 32 | 1.203e-9 m | 1.848e-9 m |

The 16-sector 20/6 result is still **18% below 2D**. The 32-sector 20/6 run exceeded the 10-minute direct-solve limit; the 32-sector 10/3 run is still **35% below** its 2D match. Angular refinement helps, but it is not the only error.

### 2.2 Inner-radius check

Replacing the degenerate axis with a small hole did **not** explain the gap:

| `r_min` | 3D `max_u` (20/6, 4 sectors) |
|---:|---:|
| 0.001 mm | 1.013e-9 m |
| 0.05 mm | 1.000e-9 m |
| 0.20 mm | 0.966e-9 m |

The inner radius is not the dominant error. The **angular polygonization of the circular boundary** is.

**Result:** 3D does **not** converge to the 2D 0.640 V at 40/12. It is about **3× lower**. The 8-sector fine run did not finish within the timeout, but the static trend (2→4→8 sectors) shows angular resolution is still controlling the answer.

---

## 3. Likely causes

1. **Angular polygonization.** The quarter sector is a 90° polygon approximation of a circular disc. With 2–8 sectors, the effective boundary and area are wrong; the static result is still rising. A 32+ sector mesh, or a true cylindrical/wedge discretization, is required before comparing amplitudes.
2. **No 3D single-PZT validation.** The 3D element has not yet been checked against the 2D/FreeFEM single-PZT case. A full-stack comparison is too weak to diagnose element errors.
3. **No PML/radiation.** The 25 mm plate edge is free, so the 3D modal response is reflection-dominated.
4. **Mesh cost.** A 40/12, 8-sector mesh is large enough that the direct solve did not finish in the test window.
5. **No independent 3D solver.** GetDP is installed but has no ready piezo demo; a custom GetDP weak form has not been written.

---

## 4. Verdict

**3D is not credible yet.** Do not use the 3D numbers for S21, candidate ranking, tray/paver work, or claims about the full lid.

The 2D axisymmetric result at 4.70 MHz remains the credible reference. The 3D quarter model is a working prototype, not a validated model. For a circular coupon, 2D axisymmetric is exact; 3D is only necessary when the tray/paver/frame breaks symmetry.

---

## 5. Next steps

1. Build a **3D single-PZT** case and compare its thickness-mode family with 2D/FreeFEM.
2. Use a **true cylindrical 3D mesh** with 32+ angular sectors, or wedge/prism elements at the axis; verify static convergence to 2D before any harmonic run.
3. Or use **Gmsh + GetDP** for a proper 3D piezo weak form with internal surfaces.
4. Run a **3D coarse frequency sweep** to find the 3D peak before comparing amplitudes at 4.70 MHz.
5. Add a **PML or impedance boundary** at the plate edge.
6. Only after 3D matches 2D within a stated tolerance (target <5% in peak frequency and receiver voltage) use it for the KSP tray/paver geometry.
