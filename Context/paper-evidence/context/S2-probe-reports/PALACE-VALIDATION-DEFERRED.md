# Palace validation deferred — current state

**Date:** 2026-11-10
**Decision:** defer Palace result validation for now. The pit S11 and IPEX/coax
S11 stay **provisional**. Validation will be revisited later with a more
realistic pit environment.
**Local only.** Nothing published.

---

## 1. What is solid now

### Field / penetration — usable Tier C result

- R1-S2, A1-diy bare-wire probe, 865 MHz, full loss, Tier C
- Probe 3 (under roof) → probe 4 (above lid): **10.25 dB**
- Probe 2 (above antenna) → probe 3: 0.70 dB
- Probe 3 → probe 5 (+150 mm): 14.90 dB
- Probe 3 → probe 6 (lateral): 11.60 dB
- Consistent with the Phase 1 SurfaceCurrent Tier C result
- Solver: 687 GMRES iterations, 13.0 GB, 14:47

This is a **relative field/penetration** result, not a port or efficiency result.

### MATLAB S1 free-space reference

- 865 / 866 / 867 MHz: **−13.02 / −13.83 / −14.64 dB**
- BW 20.0 MHz; efficiency 96.4 %; gain 8.59 dBi; HPBW 25°
- `patchMicrostrip`, ideal probe, infinite free-space MoM
- 154.02 × 100 mm driver, 300 × 250 mm ground, 10 mm foam, feed 27.72 mm

---

## 2. What is provisional

### Pit S11

- S11 = **−5.62 dB** at 865 MHz
- Zin = **15.73 − j3.69 Ω**; VSWR 3.20
- Bare-wire air-annulus LumpedPort, R=50, `+R`
- Tier C, single frequency, port not independently validated
- **Do not quote as final.**

### Palace free-space feed variants

| Port/base | S11 |
|---|---:|
| Bare-wire air annulus, 2.0 mm hole | −4.03 dB |
| Bare-wire air annulus, 0.8 mm hole | −4.63 dB |
| Coax cable | −3.56 dB |
| IPEX/U.FL | −3.48 dB |
| True delta gap | −3.67 dB |
| MATLAB S1 ideal probe | **−13.02 dB** |

All Palace free-space models sit near **−4 dB**. The port class is not the main
cause. The remaining disagreement is the model:

- MATLAB infinite free-space MoM vs Palace 0.9 m finite absorbing box;
- MATLAB `patchMicrostrip` ideal probe vs Palace coax/IPEX/annulus/delta;
- patch-only Palace foam vs the MATLAB substrate footprint;
- MoM vs FEM mesh.

### Not computed

- Radiation efficiency / total radiated power
- Absolute gain / link budget
- Tier B mesh convergence of the probe S11
- Material sensitivity: rebar, moisture, actual concrete/soil
- Measurement validation

---

## 3. Why validation is deferred

The Palace pit model is not yet a sufficiently realistic representation of the
installed antenna. The S11 is sensitive to:

- the feed/base (IPEX/coax vs ideal probe),
- the finite-domain absorber,
- the foam/substrate footprint,
- the pit materials and rebar/moisture,
- the single-frequency mesh.

Validating the solver against the current free-space/IPEX model would not
resolve those model differences. Validation will be revisited when the pit model
is more realistic.

---

## 4. Resume checklist

1. Build the more realistic pit environment: actual geometry, rebar, moisture
   case, as-built IPEX feed.
2. Repeat the free-space **common probe-fed model** in MATLAB and Palace with
   matched geometry, foam footprint, feed and large box/PML.
3. If the common model agrees, rerun the pit with the same validated solver
   settings.
4. Run Tier B for S11 convergence.
5. Run a known-load port check (G1) and a free-space antenna check (G2).
6. Integrate FarField/closed-surface flux for efficiency.
7. Sweep 865–867 MHz and design a matching network.
8. Only then quote S11 as a final result.

---

## 5. Source files

- Pit result: `S2-probe-run/`
- MATLAB S1: `Antenna-Modelling/results/data/A1-diy_s11.csv`, `A1-diy_metrics.csv`
- Free-space variants:
  - `S2-probe-freespace/`
  - `S2-probe-freespace-coax/`
  - `S2-probe-freespace-wire/`
  - `S2-probe-freespace-wire-smallhole/`
  - `S2-probe-freespace-delta/`
  - `S2-probe-freespace-ipex/`
- Status reports:
  - `S2-probe-freespace/reports/G2-free-space-status.md`
  - `S2-probe-freespace-coax/reports/G2-coax-status.md`
  - `S2-probe-freespace-wire/reports/G2-wire-status.md`
  - `S2-probe-freespace-wire-smallhole/reports/G2-smallhole-status.md`
  - `S2-probe-freespace-delta/reports/G2-delta-status.md`
  - `S2-probe-freespace-ipex/reports/G2-ipex-status.md`
