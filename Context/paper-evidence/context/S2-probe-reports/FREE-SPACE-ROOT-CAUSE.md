# Free-space root cause and corrected Palace efficiencies

**Date:** 2026-11-12
**Status:** root cause resolved; efficiencies recomputed with validated FarField integration.

---

## 1. Root cause

The earlier 66.96 % came from treating the Palace `FarField` samples as an
equal-area set and computing

\[
P_{\rm rad} = \frac{4\pi}{2Z_0}\langle |rE|^2\rangle .
\]

That is wrong for Palace's θ–φ sample grid. The correct integral is over the
solid angle:

\[
P_{\rm rad} = \frac{1}{2Z_0}\int |rE|^2\,d\Omega
= \frac{2\pi}{2Z_0}\int_{-1}^{1}\overline{|rE|^2}(\cos\theta)\,d(\cos\theta).
\]

In practice: average \(|rE|^2\) over φ for each θ ring, then trapezoid-integrate
over \(\cos\theta\). This is what the corrected script does.

The error was in my post-processing, not in Palace and not in the antenna
material.

---

## 2. Validation with a lossless control

PEC half-wave dipole, 74.9 MHz, no lossy material:

| Quantity | Value |
|---|---:|
| S11 | −7.191 dB |
| \(P_{\rm acc}\) | 0.40453 W |
| \(P_{\rm far}\), correct cosθ integration | **0.40588 W** |
| **Radiation efficiency** | **100.33 %** |
| Old mean×4π value | 0.46494 W — 114.9 % |

A lossless dipole must be 100 %. The corrected integration closes the energy
balance to **0.33 %**. That validates the method.

---

## 3. Corrected A1-Diy efficiencies

All at 865 MHz, Tier C probe, same mesh.

| Case | S11 | \(P_{\rm acc}\) | \(P_{\rm far}\) (cosθ) | **Radiation efficiency** | Total incl. mismatch |
|---|---:|---:|---:|---:|---:|
| Free space, PEC | −6.815 dB | 0.39590 W | 0.35827 W | **90.49 %** | 71.65 % |
| **Free space, 70 µm copper** | −6.797 dB | 0.39546 W | 0.35976 W | **90.97 %** | **71.95 %** |
| In-pit, PEC | −5.622 dB | 0.36297 W | 0.04177 W | **11.51 %** | 8.35 % |
| **In-pit, 70 µm copper** | −5.871 dB | 0.37061 W | 0.04212 W | **11.36 %** | **8.42 %** |

The previous in-pit values were 9.33 % (PEC) and 9.21 % (copper). The corrected
values are **11.51 %** and **11.36 %**.

---

## 4. What this means

- **Free-space copper: 90.97 %**, only **0.25 dB below MATLAB's 96.4 %**. The
  remaining 5.4 percentage points are consistent with the probe feed, finite
  1.5 m box, foam and copper. There is no unexplained 30 % loss.
- **In-pit copper: 11.36 %**. The pit costs
  \(90.97 \to 11.36 = \mathbf{9.04\ dB}\) of radiation efficiency.
- Relative to the MATLAB free-space reference, the pit costs
  \(96.4 \to 11.36 = \mathbf{9.29\ dB}\).
- **Copper vs PEC:** free space 90.97 vs 90.49 % (+0.05 dB); in-pit 11.36 vs
  11.51 % (−0.06 dB). Conductor loss is negligible.
- **Total efficiency including mismatch:** 71.95 % free space, 8.42 % in-pit.

## 5. Boundary flux — separate issue

`SurfaceFlux` tag 100 still gives 0.07927 W (21.39 % of accepted) in-pit and
0.6702 W free-space. It does **not** agree with the validated FarField integral.
The FarField is validated by the dipole; the `SurfaceFlux` value is not used for
efficiency until its orientation/averaging is reconciled. This does not affect
the corrected FarField efficiencies.

## 6. Reproducible rule

For a Palace `farfield-rE.csv`:

1. Parse θ, φ and the complex \(rE_x, rE_y, rE_z\).
2. Compute \(|rE|^2\) for every row.
3. Group rows by θ; average over φ.
4. Integrate the θ-ring profile over \(\cos\theta\) from −1 to 1.
5. \(P_{\rm rad} = 2\pi/(2Z_0)\int \overline{|rE|^2}\,d(\cos\theta)\).
6. \(\eta_{\rm rad}=P_{\rm rad}/P_{\rm acc}\).

Do **not** use `4π × mean(|rE|²)`.
