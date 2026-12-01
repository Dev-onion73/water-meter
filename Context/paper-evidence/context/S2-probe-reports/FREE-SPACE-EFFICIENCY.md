# Free-space A1-Diy efficiency — corrected

**Date:** 2026-11-12
**Model:** A1-Diy Tier C probe, 865 MHz, 1.5 m air box, absorbing boundary
**Status:** corrected after fixing the FarField integration. The earlier 66.6 % value was a post-processing error.

---

## 1. Corrected results

| Case | S11 | \(P_{\rm acc}\) | \(P_{\rm far}\) | **Radiation efficiency** | Total incl. mismatch |
|---|---:|---:|---:|---:|---:|
| MATLAB `patchMicrostrip` reference | — | — | — | **96.4 %** | — |
| Palace free space, PEC | −6.815 dB | 0.39590 W | 0.35827 W | **90.49 %** | 71.65 % |
| **Palace free space, 70 µm copper** | −6.797 dB | 0.39546 W | 0.35976 W | **90.97 %** | **71.95 %** |
| Palace in-pit, PEC | −5.622 dB | 0.36297 W | 0.04177 W | **11.51 %** | 8.35 % |
| **Palace in-pit, 70 µm copper** | −5.871 dB | 0.37061 W | 0.04212 W | **11.36 %** | **8.42 %** |

**Key result:** Palace free-space copper is **90.97 %**, within **0.25 dB** of the
MATLAB 96.4 % reference. There is no 30 % free-space loss.

## 2. Why the old number was wrong

The old calculation used

\[
P_{\rm rad} = \frac{4\pi}{2Z_0}\langle |rE|^2\rangle,
\]

which assumes the Palace FarField rows are equal-area samples. They are a θ–φ
grid. The correct integral averages over φ at each θ and integrates over
\(\cos\theta\):

\[
P_{\rm rad} = \frac{2\pi}{2Z_0}\int_{-1}^{1}\overline{|rE|^2}\,d(\cos\theta).
\]

Control: a **lossless PEC dipole** gives **100.33 %** with the corrected
integration, versus 114.9 % with the old one. The corrected result conserves
energy; the old one does not.

## 3. Copper vs PEC

- Free space: 90.97 % copper vs 90.49 % PEC, **+0.05 dB**.
- In-pit: 11.36 % copper vs 11.51 % PEC, **−0.06 dB**.

Copper is not the cause of the pit loss.

## 4. Pit penalty

- Free-space copper 90.97 % → in-pit copper 11.36 %: **9.04 dB**.
- MATLAB 96.4 % → in-pit copper 11.36 %: **9.29 dB**.

The pit, not the antenna material, dominates.

## 5. Remaining caveat

`SurfaceFlux` tag 100 still does not agree with the validated FarField
(0.07927 W vs 0.04212 W in-pit). That is a separate `SurfaceFlux`
orientation/averaging issue and is not used for the efficiency numbers above.
The FarField result is validated by the dipole control.

Artifacts:
`run_freespace_copper/postpro_freespace_copper/farfield-rE.csv`
`run_freespace_eff/postpro_freespace_eff/farfield-rE.csv`
`run_copper/postpro_probe_tierC_copper/farfield-rE.csv`
`run_eff/postpro_probe_tierC_eff/farfield-rE.csv`
