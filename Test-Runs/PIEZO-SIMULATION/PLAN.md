# Piezo acoustic through-lid simulation plan

**Date:** 2026-11-20
**Scope:** PZT/bender discs, metal/concrete/FRP lids, bonded/coupled/array configurations, 6-inch steel case.
**Status:** test-case and tool plan; no production simulation yet.

## 1. What is installed here

| Tool | Status | Use |
|---|---|---|
| Python 3 (NumPy/SciPy/Matplotlib) | available | TMM/BVD, link budget, optimisation |
| Octave | available | same, if MATLAB is inconvenient |
| MATLAB R2026b | installed at `/home/Monke/opt/MATLAB/R2026b/bin/matlab` | PDE Toolbox structural/modal; project scripts |
| Palace | container | **EM only** — loop/antenna, not piezo/acoustic |
| openEMS | container | **EM only** — loop/antenna |
| COMSOL | **not installed** | best piezo/acoustic multiphysics if licensed |
| Elmer FEM | **not installed** | free piezo/elastic/acoustic alternative |
| Gmsh | **not installed** | free meshing |
| Ansys / Abaqus | **not installed** | commercial FE alternative |
| OnScale | **not installed** | cloud explicit transient alternative |

**Recommendation:** do not use Palace/openEMS for the acoustic side. They solve
Maxwell, not the elastodynamic/piezoelectric problem. Use them only for the loop
antenna/RF link.

## 2. Simulation tiers

### Tier 0 — 1D/electrical (do first, no new install)

- **Butterworth–Van Dyke (BVD)** equivalent circuit for each disc: fit Rm, Lm,
  Cm, C0 from impedance.
- **Mason model / transfer-matrix method (TMM)** for thickness-mode PZT stacks:
  PZT / electrode / epoxy / steel / epoxy / PZT.
- **Link budget** and **communication model**: S21 → received voltage → SNR →
  BER for OOK/FSK.
- **Matching sweep**: direct, series inductor, transformer; source impedance.
- **Limits:** assumes 1D thickness modes; good for the paper’s 5.28 MHz PZT-4,
  **not** for the 6–10 kHz brass benders, whose bending/plate modes are 2D/3D.

### Tier 1 — 2D axisymmetric FE (main workhorse)

- **Tool:** Elmer FEM (free) + Gmsh, or COMSOL if licensed.
- **Why:** circular discs and circular lid coupons are axisymmetric; this
  captures bending, plate modes, bond layers and radiation, at a fraction of 3D
  cost.
- **Models:** single bender, brass/PZT/epoxy/steel stack, free/clamped plate,
  air/water backing.
- **Outputs:** input impedance, S21, surface displacement, stress in bond,
  mode shapes, bandwidth.

### Tier 2 — 3D FE (only where needed)

- **Array** (2×2 or ring), phase steering/focusing, crosstalk, fill factor.
- **Concrete** with rebar/aggregate heterogeneity, moisture.
- **FRP** anisotropic laminate/sandwich.
- **Tool:** Elmer/COMSOL; OnScale if cloud access; Ansys/Abaqus if licensed.
- **Limit:** do not attempt a 5.28 MHz 3D model of a 152 mm plate; the mesh is
  prohibitive. Use 2D axisym or a lower-frequency design.

### Tier 3 — system/communication

- Python/MATLAB: channel impulse response from FE/TMM, OOK/FSK, BER vs SNR,
  data rate vs distance, power budget.

## 3. Test-case matrix

Priority order: **A → B → C → D → E → F → G → H → I**.

| ID | Model | Question | Tool | Priority |
|---|---|---|---|---|
| **A** | 35/50 mm bender on 3 mm steel | Does a cheap bender couple at all? What is S21/resonance? | 2D axisym FE + bench | 1 |
| **B** | Paper benchmark: 14 mm × 0.4 mm PZT-4, 30 µm epoxy, 3 mm barrier, 5.28 MHz | Can the model reproduce the paper’s 77.75 dB / 117 kHz trend? | TMM + 2D axisym | 1 |
| **C** | 6-inch steel (152 mm), single 35/50 mm bender, 6.3/10 kHz | Is there enough signal through 152 mm steel? | 2D axisym/3D | 1 |
| **D** | Two benders brass-to-brass, in-phase vs opposite-phase | Does coupling add bending or cancel it? | 2D/3D + bench | 2 |
| **E** | 2×2 array on 152 mm steel, 40/60/80 mm spacing | Array gain/focusing vs crosstalk/grating lobes | 3D | 2 |
| **F** | Bond sensitivity: 30/100 µm epoxy, void, dry couplant | How much does the bond dominate? | 2D axisym | 2 |
| **G** | 152 mm concrete: dry/wet, no rebar/rebar | Acoustic vs RF; is acoustic viable? | 2D/3D + EM | 3 |
| **H** | 152 mm FRP: laminate/sandwich, anisotropy | Acoustic vs RF; likely RF wins | 2D/3D + EM | 3 |
| **I** | Direct vs series-L vs transformer matching; OOK/FSK | Electrical/bandwidth/BER trade | BVD/SPICE + Python | 1 |
| **J** | 20 mm 113 kHz atomizer disc + 5 V atomizer board | Fixed-frequency tone through 3/152 mm steel; coupling/attenuation only | bench + 2D axisym | 3 |
| **K** | 25 mm 1.77 MHz atomizer disc + 1.7 MHz driver | Thickness-mode tone/receive through 3/152 mm steel; driver/matching study | bench + 2D axisym | 2 |

### Case details

**A — bender coupon**
- 35 mm: 0.42 mm brass, ~25 mm ceramic, 10 kHz.
- 50 mm: 0.42 mm brass, ~14 mm ceramic, 6.3 kHz.
- 3 mm steel plate; epoxy/clamp; air-backed.
- Sweep 1–30 kHz; measure Zin/S21/displacement; fit BVD.

**B — paper benchmark**
- 14 mm diameter × 0.4 mm PZT-4, 30 µm epoxy, 3 mm metal barrier, 5.28 MHz.
- 1D TMM first; 2D axisym for edge/mode effects.
- Compare insertion loss/bandwidth trends, not absolute dB (paper includes
  loop/matching).

**C — 6-inch steel**
- 152 mm steel; 35/50 mm benders; 6.3/10 kHz; free/clamped edge; air/water load.
- Single TX/RX; measure S21, received voltage, ring-down, bond stress.
- **Do not** run 5.28 MHz on 152 mm in 3D.

**D — coupled pair**
- Two identical benders, brass-to-brass, thin stiff epoxy; ceramic faces free.
- Drive same polarity and opposite polarity; measure resonance/impedance/S21.
- Compare against two separate discs on the lid.

**E — array**
- 2×2 35 mm discs; spacing 40/60/80 mm; in-phase and phase-delayed.
- Metrics: S21 at fixed RX, crosstalk, beam/focus, fill factor, grating lobes.

**F — bond**
- Epoxy 30/100 µm, void, dry couplant, clamped vs bonded.
- Metric: S21 and bond stress; identify the dominant loss.

**G — concrete**
- 152 mm concrete, dry/wet, with/without rebar mesh.
- Acoustic: low-frequency contact PZT; attenuation/scattering.
- EM: Palace/openEMS at 865 MHz for comparison; RF may win if dry/unreinforced.

**H — FRP**
- 152 mm laminate/sandwich; orthotropic elastic/damping.
- Acoustic vs RF; RF likely the correct route.

**I — matching/communication**
- BVD/SPICE: direct, series inductor, transformer; source 50 Ω vs voltage drive.
- OOK/FSK; BER vs SNR; data rate. Do not assume 100 kbps from the paper carries
  over to a 6–10 kHz bender.

**J — fixed 113 kHz atomizer board**
- 5 V, 2.5 W, 113 ± 3 kHz, 20 mm atomizer disc, ~3000 pF.
- This is a **self-oscillating atomizer driver**, tuned to the supplied disc and
  water loading; it is not a linear amplifier and not a general PZT driver.
- Use it only for a fixed-frequency tone/coupling test: 20 mm disc on 3/152 mm
  steel, second 20 mm disc/contact sensor on the far side, measure received
  amplitude vs couplant.
- Do not expect it to drive the 35/50 mm 6.3/10 kHz benders or the 5.28 MHz PZT;
  it has no easy modulation input and its matching is fixed.

**K — 25 mm 1.77 MHz atomizer disc**
- 25 mm piezo atomizer disc, 1.77 MHz, <2 Ω at resonance, ~3000 pF, coupling
  >52%, 3.7–12 V **driver supply** (not direct DC drive).
- Needs a **1.7 MHz driver** with matching to the disc; the 113 kHz 5 V board is
  the wrong frequency and must not be used.
- Closer to the paper’s 5.28 MHz thickness-mode case than the 6–10 kHz buzzers,
  but still not the same transducer/material. It is a water atomizer, not a
  contact transducer.
- Test as TX/RX on 3 mm and 152 mm steel with gel/epoxy coupling; expect a ringy,
  multimode 152 mm channel (steel λ ≈ 3.2 mm; 152 mm ≈ 47λ).

## 4. Frequency and mesh guidance

| Case | Frequency | Wavelength in steel | Mesh | Model |
|---|---:|---:|---:|---|
| Paper PZT-4 | 5.28 MHz | ~1.1 mm | 0.1–0.2 mm | 2D axisym / local 3D |
| 6-inch bender | 6.3–10 kHz | ~0.9–0.6 m | 5–10 mm | 2D/3D |
| 100 kHz design | 100 kHz | ~59 mm | 2–5 mm | 2D/3D |
| 5.28 MHz, 152 mm | 5.28 MHz | ~1.1 mm | prohibitive in 3D | do not |

For concrete/FRP, mesh the heterogeneity/anisotropy; use effective medium only
for screening, not for final attenuation.

## 5. Metrics to extract

- Input impedance vs frequency; resonance/Q.
- S21/insertion loss; received voltage.
- Surface displacement/velocity; mode shape.
- 3 dB bandwidth; ring-down/time sidelobes.
- Bond stress and peak strain (failure risk).
- Crosstalk (array); fill factor.
- BER vs SNR; achievable data rate.
- Power efficiency (electrical in → acoustic out → electrical out).
- Sensitivity to epoxy thickness, void, alignment, water load, temperature.

## 6. Boundary conditions to specify

- PZT: air-backed or backing mass; electrode BC; poling direction.
- Bond: thin epoxy layer; no slip; void variant.
- Lid: free edge vs clamped/paver; air vs water on the pit side.
- Concrete: dry/wet; rebar bonded/perfect contact; aggregate scatterers.
- FRP: orthotropic layup; damping; sandwich core.
- Excitation: sine burst / tone; 1–30 Vpp; source impedance.

## 7. Tool recommendation

1. **Start now:** Python/Octave TMM + BVD + link budget. No install; validates the
   1D paper case and the electrical matching.
2. **Install free:** Elmer FEM + Gmsh + ParaView. Use 2D axisymmetric for A–D,
   then 3D for E–H.
3. **If licensed:** COMSOL is the fastest path; use Piezoelectricity +
   Acoustic–Structure Boundary. Ansys/Abaqus/OnScale are alternatives.
4. **Keep EM separate:** Palace/openEMS for the loop/antenna; not for acoustics.
5. **Validate before extrapolating:** measure the 35/50 mm benders and one steel
   coupon; a simulation that does not match the coupon is not a prediction.

## 8. First deliverable

A 1D TMM/BVD script for:
- the paper’s 14 mm × 0.4 mm PZT-4 stack;
- the 35/50 mm bender electrical equivalent;
- direct vs series-L vs transformer matching;
- S21 and received-voltage estimate.

Then a 2D axisymmetric Elmer/COMSOL model for the 3 mm and 152 mm steel coupons.
