# Appendix A — detailed numbers

## RF

```
delta = sqrt(2 / (omega * mu * sigma))
```

At 865 MHz, sigma = 1.35 MS/m, mu_r = 1:

- δ = **14.73 µm**
- 6 mm / δ = **407.4 skin depths**
- attenuation = **3538.6 dB**

This is a bulk calculation. It is not a seam measurement.

## Acoustic

- Steel absorption bound: **<0.2 dB**.
- Old 0.004 dB: a residual, not a mass law.
- Mass-law air-loaded 6 mm steel at 10 kHz: about **71 dB** for context.

## Antenna

- Feed: **100 + 7j Ω**, mismatch **0.52 dB**.
- Pattern: **11.90 dBi peak**, **5.94 dBi horizon**.
- Capped alternative: **7.21 dBi**. Do not mix with the raw pattern.
- Efficiency: **99.9%** method; pair incomplete.

## Acoustic gate

| dataset | band | ΔV2 | ΔP_load | ΔIL | gate |
|---|---|---:|---:|---:|---|
| 240 | narrow | −0.47% | +1.70% | +0.048 dB | PASS |
| 240 | wide | +2.42% | +11.83% | +0.029 dB | FAIL |
| 600 | narrow | +68.51% | +159.13% | −4.895 dB | FAIL |
| 600 | wide | +100.42% | +289.74% | −6.109 dB | FAIL |

## Contact

| dataset | case | ΔIL vs perfect |
|---|---|---:|
| 240 | 30 µm, E=1 GPa | +1.59 dB |
| 240 | 30 µm, E=100 GPa | −0.03 dB |
| 600 | 30 µm, E=1 GPa | +1.39 dB |
| 600 | 30 µm, E=100 GPa | −0.09 dB |

## Energy

- Tag: **268 mAh / 10 years**.
- Pit real drive: **0.007 Wh / 10 years**.
- Pit system upper: **0.3 Wh / 10 years**.
- Legacy 304,000 mAh: wrong.
