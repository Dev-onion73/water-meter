# A1-Diy Palace Efficiency Report

**Date:** 2026-11-12
**Antenna:** A1-Diy patch, Tier C probe feed
**Frequency:** 865 MHz
**Model:** R1-S2 pit or air-filled free space; Palace driven solve
**Status:** corrected FarField post-processing; model-based, not measured

---

## 1. What is being calculated

Two efficiencies are reported.

### Radiation efficiency

$$
\eta_{\mathrm{rad}} = \frac{P_{\mathrm{far}}}{P_{\mathrm{acc}}}
$$

- $P_{\mathrm{far}}$ — power radiated to the far field, from the full-sphere FarField integral.
- $P_{\mathrm{acc}}$ — power accepted by the antenna after reflection.

### Total efficiency including mismatch

$$
\eta_{\mathrm{total}} = \frac{P_{\mathrm{far}}}{P_{\mathrm{inc}}}
$$

- $P_{\mathrm{inc}} = 0.500\ \mathrm{W}$ — peak incident power at the $50\ \Omega$ lumped port.
- $P_{\mathrm{acc}} = P_{\mathrm{inc}}\left(1 - \lvert S_{11}\rvert^{2}\right)$.
- $P_{\mathrm{ref}} = P_{\mathrm{inc}}\lvert S_{11}\rvert^{2}$.

The absorbed fraction is $1 - \eta_{\mathrm{rad}}$. For the in-pit case this is
the combination of concrete/soil absorption, near-field loss and any residual
conductor/foam loss. It is not a conductor-only loss.

The FarField power is integrated correctly as

$$
\begin{aligned}
P_{\mathrm{far}}
&= \frac{1}{2Z_0}\int_{4\pi}\lvert r\mathbf{E}\rvert^{2}\,d\Omega \\[4pt]
&= \frac{2\pi}{2Z_0}\int_{-1}^{1}
\overline{\lvert r\mathbf{E}\rvert^{2}}\,d(\cos\theta).
\end{aligned}
$$

The Palace FarField points are a $\theta$–$\varphi$ grid, not equal-area
samples. A simple $4\pi \times \operatorname{mean}(\lvert rE\rvert^{2})$ is
wrong; this was the source of the earlier 66.6 % value.

### Symbols

| Symbol | Meaning |
|---|---|
| $P_{\mathrm{inc}}$ | Incident power at the port |
| $P_{\mathrm{ref}}$ | Reflected power |
| $P_{\mathrm{acc}}$ | Accepted power |
| $P_{\mathrm{far}}$ | Radiated far-field power |
| $\eta_{\mathrm{rad}}$ | Radiation efficiency, $P_{\mathrm{far}}/P_{\mathrm{acc}}$ |
| $\eta_{\mathrm{total}}$ | Total efficiency, $P_{\mathrm{far}}/P_{\mathrm{inc}}$ |
| $S_{11}$ | Input reflection coefficient |
| $Z_0$ | Free-space impedance, $376.73\ \Omega$ |

---

## 2. Corrected efficiency results

All values at 865 MHz. “Copper” means 70 µm copper surface conductivity,
$\sigma = 5.8\times10^{7}\ \mathrm{S/m}$, on the ground, patch and probe. “PEC”
is the ideal-conductor variant.

| Case | $S_{11}$ | $P_{\mathrm{acc}}$ | $P_{\mathrm{far}}$ | $\eta_{\mathrm{rad}}$ | $\eta_{\mathrm{total}}$ |
|---|---:|---:|---:|---:|---:|
| Free space, PEC | −6.815 dB | 0.39590 W | 0.35827 W | **90.49 %** | 71.65 % |
| **Free space, copper** | −6.797 dB | 0.39546 W | 0.35976 W | **90.97 %** | **71.95 %** |
| In-pit R1-S2, PEC | −5.622 dB | 0.36297 W | 0.04177 W | **11.51 %** | 8.35 % |
| **In-pit R1-S2, copper** | −5.871 dB | 0.37061 W | 0.04212 W | **11.36 %** | **8.42 %** |
| MATLAB free-space reference | — | — | — | **96.4 %** | — |

The **copper** rows are the physical-material results. The PEC rows are for
comparison only.

### Use these headline numbers

- **Free-space radiation efficiency: 90.97 %** (real copper).
- **In-pit radiation efficiency: 11.36 %** (real copper).
- **In-pit total efficiency including mismatch: 8.42 %.**
- **Absorbed in the pit: 88.6 % of accepted power.**
- **Pit penalty: 9.04 dB** relative to free-space copper.
- **Free-space Palace vs MATLAB: −0.25 dB**; the remaining difference is
  consistent with the probe feed, finite box, foam and copper.

---

## 3. Loss breakdown

| Case | Mismatch loss $P_{\mathrm{acc}}/P_{\mathrm{inc}}$ | Radiation loss $\eta_{\mathrm{rad}}$ | Total $\eta_{\mathrm{total}}$ |
|---|---:|---:|---:|
| Free space, copper | −1.02 dB | −0.41 dB | **−1.43 dB** |
| In-pit, copper | −1.30 dB | **−9.45 dB** | **−10.75 dB** |
| Free space, PEC | −1.01 dB | −0.43 dB | −1.45 dB |
| In-pit, PEC | −1.39 dB | −9.39 dB | −10.78 dB |

### Pit penalty

| Comparison | Penalty |
|---|---:|
| Free-space copper 90.97 % → in-pit copper 11.36 % | **−9.04 dB** |
| Free-space PEC 90.49 % → in-pit PEC 11.51 % | −8.96 dB |
| MATLAB free-space 96.4 % → in-pit copper 11.36 % | **−9.29 dB** |

### Copper vs PEC

| Case | Copper | PEC | Difference |
|---|---:|---:|---:|
| Free space | 90.97 % | 90.49 % | **+0.05 dB** |
| In-pit | 11.36 % | 11.51 % | **−0.06 dB** |

Copper is negligible compared with the pit penalty.

---

## 4. Validation of the FarField method

Lossless PEC half-wave dipole, 74.9 MHz:

| Quantity | Value |
|---|---:|
| $S_{11}$ | −7.191 dB |
| $P_{\mathrm{acc}}$ | 0.40453 W |
| $P_{\mathrm{far}}$, corrected $\cos\theta$ integral | 0.40588 W |
| $\eta_{\mathrm{rad}}$ | **100.33 %** |
| Old mean $\times 4\pi$ result | 114.9 % |

A PEC dipole in air must radiate 100 % of accepted power. The corrected
integration gives **100.33 %**, a **0.33 % numerical residual**. That validates
the FarField route and the corrected in-pit efficiency.

The residual comes from the finite mesh, order-1 elements, finite absorbing
box, first-order absorbing boundary, near-to-far-field transform, $\theta$-ring
integration and port discretization. It is not material loss.

---

## 5. Obsolete values

The following values are **superseded** and must not be quoted:

| Case | Old value | Corrected value | Cause |
|---|---:|---:|---|
| Free space, copper | 66.96 % | **90.97 %** | wrong mean $\times 4\pi$ FarField integration |
| Free space, PEC | 66.61 % | **90.49 %** | wrong mean $\times 4\pi$ FarField integration |
| In-pit, copper | 9.21 % | **11.36 %** | wrong mean $\times 4\pi$ FarField integration |
| In-pit, PEC | 9.33 % | **11.51 %** | wrong mean $\times 4\pi$ FarField integration |

The earlier dipole control gave 114.9 % with the same wrong integration; the
corrected value is 100.33 %.

---

## 6. What is not being used

`SurfaceFlux` tag 100 is **not** used as efficiency. It gives:

| Case | $\Phi_{100}/P_{\mathrm{acc}}$ |
|---|---:|
| Free-space copper | 169.5 % |
| In-pit copper | 21.39 % |
| Lossless dipole | 230.9 % |

Values above 100 % for a lossless model are impossible as radiated power.
`SurfaceFlux` is a finite-boundary diagnostic, not the radiation efficiency. It
needs its orientation, averaging and normalization reconciled separately.

---

## 7. Confidence and caveats

- **Relative and environment conclusions:** high confidence. The pit dominates;
  copper is negligible; the free-space value is close to MATLAB.
- **Absolute in-pit efficiency:** provisional. The probe feed and $S_{11}$ are
  not yet validated 1:1, and the model omits copper-tape adhesive/oxide, the
  IPEX connector/cable, moisture and rebar.
- **FarField numerical error:** about **0.3 %** from the dipole control; about
  **0.04 percentage points** on the 11.36 % value.
- **$S_{11}$/feed uncertainty** is larger than the FarField integration error.
- These are **model-based** Palace results, **not measurements**.
- Efficiency is not PDR or link range. Range/PDR remain field/path-loss
  estimates and should not be derived by multiplying this efficiency alone.

---

## 8. Source data

Corrected reports:

- `Antenna-Modelling/results/S2-probe-run/reports/FREE-SPACE-ROOT-CAUSE.md`
- `Antenna-Modelling/results/S2-probe-run/reports/FREE-SPACE-EFFICIENCY.md`
- `Antenna-Modelling/results/S2-probe-run/reports/REAL-MATERIAL-EFFICIENCY.md`
- `Antenna-Modelling/results/S2-probe-run/reports/EFFICIENCY-AND-RANGE.md`

Palace outputs:

- `S2-probe-run/run_freespace_copper/postpro_freespace_copper/`
- `S2-probe-run/run_freespace_eff/postpro_freespace_eff/`
- `S2-probe-run/run_copper/postpro_probe_tierC_copper/`
- `S2-probe-run/run_eff/postpro_probe_tierC_eff/`
- `S2-validation/B3-dipole/run_eff/postpro_dipole_eff2/`

Reference bundle copies:

- `Antenna-Modelling/results/A1-diy-references/01-probe-in-pit/notes/`
