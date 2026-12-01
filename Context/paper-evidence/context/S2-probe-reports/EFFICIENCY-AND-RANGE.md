# Antenna efficiency, surface range and maximum PDR

**Date:** 2026-11-11
**Antenna:** A1-Diy bare-wire probe, R1-S2 pit, 865 MHz
**Status:** model-based; S11/feed still provisional; range and PDR are screening estimates

---

## 1. Efficiency — corrected real-copper result

Tier C, 865 MHz, 70 µm copper on tags 101/102/107:

- \(P_{\rm inc}=0.500\) W
- \(P_{\rm ref}=0.12939\) W
- \(P_{\rm acc}=0.37061\) W
- S11 = −5.871 dB

| Route | Power | Ratio to \(P_{\rm acc}\) | Ratio to \(P_{\rm inc}\) |
|---|---:|---:|---:|
| Full-sphere FarField, cosθ integration | 0.04212 W | **11.36 %** | 8.42 % |
| Outer-boundary flux tag 100 | 0.07927 W | 21.39 % | 15.85 % |

**Interpretation:**

- **Radiation efficiency (far field): 11.36 %.** This is the standard
  \(P_{\rm rad}/P_{\rm acc}\) from the corrected full-sphere far-field integral.
- The FarField integration is validated by a lossless PEC dipole, which gives
  **100.33 %**. The earlier 9.3 % was caused by using a mean×4π integral on a
  θ–φ grid; the correct integral is over \(\cos\theta\).
- **Absorbed fraction:** \(1-0.1136 = 88.6\%\) of accepted power is lost in
  the pit materials.
- The **boundary flux tag 100 (21.39 %)** still does not agree with the
  FarField. That is a separate `SurfaceFlux` orientation/averaging issue and is
  not used as antenna efficiency.
- The pit costs **9.04 dB** relative to free-space copper (90.97 %), and
  **9.29 dB** relative to the MATLAB free-space reference (96.4 %).

---

## 2. Field at the pit surface

From the raw Tier C field cloud:

| Location | Max \(|\mathbf E|\) |
|---|---:|
| Outer pit surface, \(z=0.65\) m | **45.05 V/m** |
| +5 cm above surface | 21.48 V/m |
| +10 cm | 17.34 V/m |
| +20 cm | 12.57 V/m |
| +25 cm | 10.98 V/m |
| +30 cm (model edge) | 9.97 V/m |

Physical distances: **0.25 m** from antenna to cavity lid, **0.40 m** to outer
surface.

At 0 dBi, 45.05 V/m gives

\[
P_r=\frac{E^2}{2Z_0}\frac{\lambda^2}{4\pi}=14.1\ \text{dBm}
\]

against an SF9/125 kHz sensitivity of −129 dBm. The **model PDR ceiling at the
surface is therefore 100 %** (136 dB above sensitivity). Real PDR will be lower
because of collisions, duty cycle, interference, packet length and hardware
imperfections.

---

## 3. Effective range with reliable PDR

Assumptions:

- SX1262, LoRa IN865, SF9 / 125 kHz, sensitivity −129 dBm
- Field-derived EIRP = 21.73 dBm
- Reference distance 0.30 m above outer surface
- Log-distance path loss, exponent \(n\); log-normal shadowing \(\sigma\)
- Receiver antenna 0 dBi; no cable/body loss; no interference

| \(n\) | \(\sigma\) | PDR 95 % | PDR 99 % |
|---:|---:|---:|---:|
| 3.0 | 6 dB | 3.03 km | 2.22 km |
| 3.0 | 8 dB | 2.36 km | 1.55 km |
| 3.5 | 6 dB | **812 m** | 620 m |
| 3.5 | 8 dB | **654 m** | 457 m |
| 4.0 | 6 dB | **302 m** | 239 m |
| 4.0 | 8 dB | **250 m** | 183 m |

**Recommended screening values:**

- **95 % PDR: ≈ 0.5 km**, conservative band **0.25–0.81 km**
- **99 % PDR: ≈ 0.3 km**, conservative band **0.18–0.62 km**

The \(n=3\) figures (2.2–3.0 km) are optimistic and should not be quoted without
a measured path-loss exponent.

### PDR versus distance, \(n=3.5\), \(\sigma=6\) dB

| Distance | PDR |
|---|---:|
| 0.10 km | 100 % |
| 0.25 km | 100 % |
| 0.50 km | 99.8 % |
| 0.75 km | 96.8 % |
| 1.00 km | 86.8 % |
| 1.50 km | 53.6 % |

For \(n=4\), \(\sigma=6\) dB: 0.25 km = 98.6 %, 0.50 km = 57.5 %, 0.75 km = 16.2 %.
The spread is the path-loss-model uncertainty.

**Maximum possible PDR:** **100 %** at the pit surface / short range, limited
only by implementation and interference, not by link budget.

---

## 4. What is still not resolved

1. **Boundary-flux discrepancy:** the corrected FarField gives 11.36 %
   radiation efficiency; `SurfaceFlux` tag 100 gives 21.39 %. The FarField is
   validated by the lossless dipole; the `SurfaceFlux` value needs its
   orientation/averaging reconciled separately.
2. **Feed/S11:** the probe model is not validated 1:1; S11 is mesh-sensitive
   (−6.65 to −5.62 dB across B/BC/C).
3. **Range model:** the field model ends 30 cm above the pit; km-range is an
   extrapolation with assumed \(n\) and \(\sigma\).
4. **PDR:** modelled, not measured. Interference, duty cycle and packet length
   are not included.
5. **Surface range:** the field is sampled above the outer surface; a lateral
   surface path-loss measurement is still needed.

---

## 5. 3D result annotation

The field viewer now includes:

- cavity lid at \(z=0.50\) m
- pit outer surface at \(z=0.65\) m
- “outside pit” label
- 0–30 cm distance ruler
- S11/field-range summary

`Antenna-Modelling/results/A1-diy-references/01-probe-in-pit/viewer/probe_E_3d.html`

Data:

- `S2-probe-run/data/tierC/probe_E_range_outside.csv`
- `S2-probe-run/reports/link_range_pdr.csv`
- `S2-probe-run/reports/pdr_vs_distance.csv`
- `S2-probe-run/run_eff/postpro_probe_tierC_eff/{surface-F.csv,farfield-rE.csv}`
