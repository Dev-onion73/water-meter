# Probe PDR 4 / 5 / 6 — A1-Diy in R1-S2

**Date:** 2026-11-11
**Model:** Tier C A1-Diy bare-wire probe, R1-S2 pit, 865 MHz
**Radio:** SX1262, LoRa SF9 / 125 kHz, sensitivity −129 dBm
**Assumption:** receiver antenna 0 dBi; model fields scaled from 0.5 W incident to 14 dBm TX; log-normal shadowing σ = 6/8 dB; no interference.

| Probe | Position (m) | Height above outer surface | Tier C \(|E|\) | \(P_r\) at 14 dBm | Link margin | PDR (σ=6) | PDR (σ=8) |
|---|---|---:|---:|---:|---:|---:|---:|
| **4** | 0.300, 0.225, 0.700 | 0.05 m | 21.439 V/m | −5.35 dBm | **123.6 dB** | **100 %** | **100 %** |
| **5** | 0.300, 0.225, 0.850 | 0.20 m | 12.549 V/m | −10.00 dBm | **119.0 dB** | **100 %** | **100 %** |
| **6** | 0.450, 0.225, 0.700 | 0.05 m, lateral 0.15 m | 18.357 V/m | −6.70 dBm | **122.3 dB** | **100 %** | **100 %** |

Tier B / BC fields are essentially the same:

| Probe | Tier B | Tier BC |
|---|---:|---:|
| 4 | 19.923 V/m | 19.565 V/m |
| 5 | 11.317 V/m | 11.094 V/m |
| 6 | 16.489 V/m | 16.176 V/m |

## Interpretation

- All three probes have **>119 dB** link margin to the SF9 sensitivity; PDR is **100 %** in the model even with 8 dB shadowing.
- PDR here is **not** the limiting metric. The probes are only **0.05–0.20 m above the pit outer surface**, and are still in the near field of the antenna.
- The 100 % PDR is a **link-margin result**, not a measured packet-delivery result. Actual PDR will be limited by interference, packet collisions, carrier offset, duty cycle and receiver implementation, not by sensitivity.
- Do not use these probe PDRs as a communication-range result. For range, see `LINK-RANGE-PDR.md`: 95 % PDR screening ≈0.5 km (0.25–0.81 km), 99 % ≈0.3 km (0.18–0.62 km), with path-loss/shadowing assumptions.

CSV: `Antenna-Modelling/results/S2-probe-run/reports/probe_pdr_4_5_6.csv`
