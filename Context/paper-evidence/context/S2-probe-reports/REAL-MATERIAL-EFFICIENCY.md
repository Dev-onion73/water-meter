# Real-material A1-Diy in R1-S2 — corrected copper vs PEC

**Date:** 2026-11-12
**Model:** Tier C A1-Diy bare-wire probe in R1-S2, 865 MHz
**Change:** PEC removed; ground, patch and probe pin use a **70 µm copper surface-conductivity boundary**, \(\sigma=5.8\times10^7\) S/m. Foam, soil and concrete remain lossy.
**Status:** completed; corrected FarField efficiencies. The earlier 9.2 % values used a wrong FarField integration.

---

## 1. Corrected results

| Quantity | PEC | **Real copper** | Difference |
|---|---:|---:|---:|
| S11 | −5.622 dB | **−5.871 dB** | +0.25 dB |
| \(P_{\rm acc}\) | 0.36297 W | **0.37061 W** | +0.00764 W |
| \(P_{\rm far}\) | 0.04177 W | **0.04212 W** | +0.00035 W |
| **Far-field radiation efficiency** | 11.51 % | **11.36 %** | −0.15 pp / −0.06 dB |
| Total efficiency incl. mismatch | 8.35 % | **8.42 %** | +0.07 pp |
| Boundary flux tag 100 | 0.07861 W | **0.07927 W** | +0.00066 W |
| Boundary / accepted | 21.66 % | **21.39 %** | −0.27 pp |

## 2. What this means

- **PEC was not hiding the loss.** Copper changes in-pit radiation efficiency
  by **0.06 dB**. The ideal-conductor idealization was not the cause of the low
  efficiency.
- The **88.6 %** of accepted power that is not radiated is absorbed in the
  concrete/soil and near-field environment.
- The real build will be slightly worse than this because the model still omits
  copper tape adhesive/oxide/roughness, the IPEX connector and cable, moisture
  and rebar.
- The corrected **free-space copper efficiency is 90.97 %**, not 66.96 %; the
  earlier free-space value was a FarField integration error. See
  `FREE-SPACE-EFFICIENCY.md`.

## 3. Conclusion

> The antenna is **11.36 % radiation-efficient in the pit with real copper**;
> 11.51 % with PEC. The difference is negligible. The dominant loss is the
> lossy pit, not the conductor.

Artifacts:
`run_copper/postpro_probe_tierC_copper/{port-S.csv,surface-F.csv,farfield-rE.csv}`
`run_eff/postpro_probe_tierC_eff/{port-S.csv,surface-F.csv,farfield-rE.csv}`
