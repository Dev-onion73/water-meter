# Effective link range with reliable PDR — screening calculation

**Date:** 2026-11-11
**Antenna:** A1-Diy bare-wire probe, R1-S2 pit, 865 MHz
**Radio:** SX1262, LoRa IN865, SF9 / 125 kHz, sensitivity −129 dBm
**Status:** **screening estimate, not a validated link range**

---

## 1. What is actually known

From the Tier C field cloud above the pit outer surface (\(z=0.65\) m):

| Distance above outer surface | Max \(|\mathbf E|\) |
|---|---:|
| 0 cm | 45.1 V/m |
| 5 cm | 21.5 V/m |
| 10 cm | 17.3 V/m |
| 15 cm | 14.6 V/m |
| 20 cm | 12.6 V/m |
| 25 cm | 11.0 V/m |
| 30 cm | 10.0 V/m |

The model stops at 30 cm. The field is still ~10 V/m there, so the model does
**not** measure a range cutoff. Everything beyond 30 cm is an extrapolation.

For the link calculation, use the 30 cm point:

\[
P_r(0.3) = \frac{E^2}{2Z_0}\frac{\lambda^2}{4\pi}
= +1.00\ \text{dBm at 0 dBi}
\]

\[
\text{FSPL}(0.3) = 20\log_{10}\frac{4\pi(0.3)}{\lambda}=20.73\ \text{dB}
\]

\[
\text{EIRP} = P_r(0.3)+\text{FSPL}(0.3)=21.73\ \text{dBm}
\]

This is consistent with 14 dBm TX plus roughly 8 dBi antenna gain (22.6 dBm)
within 0.9 dB. The 0.3 m point is still near-field, so the EIRP is a
**calibration estimate**, not a measured EIRP.

---

## 2. Assumptions

| Item | Value |
|---|---|
| Radio | SX1262, LoRa SF9 / 125 kHz |
| Receiver sensitivity | −129 dBm |
| Receiver antenna | 0 dBi |
| EIRP | 21.7 dBm (field-derived; see above) |
| Reference distance | 0.30 m above outer surface |
| Path-loss model | \(PL(d)=PL(0.3)+10n\log_{10}(d/0.3)\) |
| Path-loss exponent \(n\) | 2.5, 3.0, 3.5, 4.0 |
| Shadowing \(\sigma\) | 6, 8 dB |
| PDR target | 95 %, 99 % |
| PDR model | log-normal: median \(P_r=P_{\rm th}+z_p\sigma\) |
| Interference / duty cycle | not included |
| Cable/body/vegetation loss | not included |

For target PDR \(p\), \(z_{0.95}=1.645\), \(z_{0.99}=2.326\):

\[
d = 0.3\ \text{m}\cdot
10^{\frac{\text{EIRP}-P_{\rm th}-z_p\sigma-PL(0.3)}{10n}}
\]

---

## 3. Screening range table

Path-loss exponent \(n\) / shadowing \(\sigma\):

| \(n\) | \(\sigma\) | PDR 95 % | PDR 99 % |
|---:|---:|---:|---:|
| 2.5 | 6 dB | 19.2 km | 13.2 km |
| 2.5 | 8 dB | 14.2 km | 8.6 km |
| 3.0 | 6 dB | **3.03 km** | 2.22 km |
| 3.0 | 8 dB | **2.36 km** | 1.55 km |
| 3.5 | 6 dB | **812 m** | 620 m |
| 3.5 | 8 dB | **654 m** | 457 m |
| 4.0 | 6 dB | **302 m** | 239 m |
| 4.0 | 8 dB | **250 m** | 183 m |

CSV: `Antenna-Modelling/results/S2-probe-run/reports/link_range_pdr.csv`

---

## 4. What range should be quoted

For a **reliable PDR of 95 %**:

- **Conservative (n = 3.5–4, σ = 6–8 dB): 0.25–0.81 km.**
- **Central screening value: ~0.5 km.**
- **Optimistic (n = 3.0): 2.4–3.0 km.**

For **99 % PDR**:

- **Conservative: 0.18–0.62 km.**
- **Optimistic (n = 3.0): 1.5–2.2 km.**

I would quote **~0.5 km at 95 % PDR** as the screening range, with the explicit
band **0.25–0.8 km**, and **~0.3 km at 99 % PDR** (band 0.18–0.62 km). Do not
quote the 2–3 km optimistic n=3 figures without a measured path-loss exponent.

SF12 instead of SF9, or a higher-gain receiver, extends these by roughly
1.5–1.7× and 1.1× respectively; cable/body losses reduce them.

---

## 5. Why this is still provisional

1. **The field model stops at 30 cm.** The km-scale range is an extrapolation
   with an assumed path-loss exponent and shadowing.
2. **The 30 cm field is near-field.** EIRP extracted there is a calibration, not
   a far-field measurement.
3. **No PDR measurement.** PDR is modelled as a log-normal threshold; real LoRa
   PDR depends on SF/BW, packet length, interference, and duty cycle.
4. **No environment model beyond the pit.** Soil moisture, vegetation, buildings,
   body/installation loss and ground reflection are not in the Palace model.
5. **The S11/feed model is still provisional.** The A1-Diy feed has not been
   validated 1:1 against MATLAB or measurement; the field levels used here are
   model estimates.

A field trial at 1, 3 and 8 m (the protocol positions) plus a measured
path-loss exponent is required before this becomes a deployment range.

---

## 6. 3D boundary annotation

The 3D field result now has:

- **cavity lid** at \(z=0.50\) m;
- **pit outer surface** at \(z=0.65\) m;
- **“outside pit”** label;
- a **0–30 cm distance ruler** above the outer surface;
- S11/field-range summary in the panel.

Viewer:
`Antenna-Modelling/results/A1-diy-references/01-probe-in-pit/viewer/probe_E_3d.html`

Field-range data:
`Antenna-Modelling/results/S2-probe-run/data/tierC/probe_E_range_outside.csv`
