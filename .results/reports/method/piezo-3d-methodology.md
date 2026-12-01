# 3D circular PZT — efficient modelling decision

**Date:** 2026-11-23  
**Question:** what is the most efficient credible way to model the circular piezo elements in 3D?  
**Answer:** do not mesh the circular PZT as a full 3D piezo volume. Use a **2D axisymmetric local component** and couple it to a **3D global tray/paver model** by impedance/submodeling. Use a cylindrical Fourier model only when a true 3D field inside the PZT is required.

---

## 1. Autopilot evidence

### 2D axisymmetric component

- 7 mm PZT radius, 0.4 mm PZT-4, 30 µm epoxy, 6 mm 316L.
- Exact source/receiver electrodes, 50 Ω load.
- 120/60 mesh: ~27k nodes.
- 6 mm PZT-4 peak at 5.10 MHz.
- 80/40 → 120/60 receiver voltage change: 2.3% at 4.70 MHz (3 mm case).
- The circular edge is **exact** in the axisymmetric formulation.

### 3D quarter hexahedral model

| 3D mesh | Sectors | Static `max_u` | 2D match | Status |
|---|---:|---:|---:|---|
| 20/6 | 4 | 1.00e-9 m | 1.72e-9 m | 42% low |
| 20/6 | 8 | 1.19e-9 m | 1.72e-9 m | 31% low |
| 20/6 | 16 | 1.40e-9 m | 1.72e-9 m | 18% low |
| 10/3 | 32 | 1.20e-9 m | 1.85e-9 m | 35% low |
| 20/6 | 32 | — | — | >10 min timeout |
| 40/12 | 8 | — | — | >10 min timeout |

At 4.70 MHz:

- 3D 20/6, 16 sectors: `V2 = 0.116 V`
- 2D 20/6: `V2 = 0.091 V`
- 3D 40/12, 4 sectors: `V2 = 0.220 V`
- 2D 40/12: `V2 = 0.640 V`

The 3D sector mesh does **not** converge to 2D at an affordable cost. The circular boundary is polygonized, and the axis/hex elements add further error.

---

## 2. Efficiency comparison

| Approach | Circular geometry | Cost | Credibility |
|---|---|---|---|
| 2D axisymmetric | exact in θ | low | validated for the coupon |
| 3D quarter hex, 16 sectors | polygonized | high | 18% low static; not credible |
| 3D quarter hex, 32 sectors | less polygonized | >10 min, ~29k nodes | still low; not credible |
| 3D 40/12, 32 sectors | fine | ~110k nodes | beyond current direct solver |
| 3D tetrahedral + GetDP | conforms to circle | high | no piezo template yet |
| 2D axisym + 3D global submodel | exact local circle | medium | recommended |

**Conclusion:** full 3D piezo meshing of the circular disc is the least efficient route. The 2D axisymmetric component already contains the exact circular physics.

---

## 3. Recommended component + domain-decomposition architecture

### Component A — PZT / coupon

- 2D axisymmetric Q4 model.
- Exact electrodes and 50 Ω load.
- Outputs:
  - input impedance `Zin(f)`;
  - receiver voltage;
  - interface pressure/velocity or mechanical impedance `Zmech(f)`;
  - S21 of the local coupon.

### Component B — 3D global lid

- KSP tray/frame, pavers, bedding, concrete strip, pit/soil.
- No PZT volume; only a **circular patch/interface** at the transducer location.
- Hex or tet mesh; the PZT does not force 32-sector angular refinement.

### Coupling

- Apply the PZT’s impedance/pressure-velocity relation at the circular patch.
- Or use submodeling: 2D local solution supplies the displacement/pressure boundary condition for the 3D global model.
- Validate the coupled model on the axisymmetric coupon against the full 2D result.

This is the same strategy as the 2024 semianalytical UPT work: FE/analytical component models coupled through a two-port/impedance interface.

---

## 4. When a true 3D piezo solve is still needed

Use it only for:

- multiple PZTs at arbitrary positions;
- arrays and crosstalk;
- tilted or edge-mounted transducers;
- electrode wrap/dead-zone asymmetry;
- local stress/contact at the bond;
- non-axisymmetric tray modes that feed back into the PZT.

Even then, use:

- a **cylindrical/Fourier** element with `m = 0, 1, 2, ...` harmonics;
- or Gmsh + GetDP/FreeFEM 3D with a proper piezo weak form;
- not a quarter-hex mesh with a polygonized circle.

---

## 5. Acceptance gates

1. 2D coupon credible at the chosen mode (done at 4.70 MHz / 3 mm; 6 mm provisional).
2. 3D global coupon with a **2D PZT interface** reproduces the 2D coupon within 5%.
3. 3D global tray with a centred PZT shows no spurious edge/interface modes.
4. Only then add multiple PZTs/arrays.

---

## 6. Files

- `axisym2d_dd.py` — 2D component.
- `hex3d_dd.py` — 3D sector prototype (not credible).
- `3D-STATUS.md` — failure evidence.
- `COMPONENT-VALIDATION-2D.md` — 2D validation.
- `LID-DEFINITION.md` — full lid geometry.
