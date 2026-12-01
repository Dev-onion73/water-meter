# 8. Acoustic model and the 240 mm coupon

[Main report](../REPORT.md) · [Documentation index](../README.md)

The acoustic model is a 3D Q1 hex finite-element model. It uses:

- a 240 mm or 600 mm square 316L plate;
- a b35 transducer: 35 mm brass base, 25 mm ceramic element;
- a coaxial through-thickness TX/RX pair;
- exact electrode node sets;
- 30 Vpp drive;
- Q=30 for the plate, Q=500 for the buzzer;
- 2200 Ω receiver load;
- clamped plate edges;
- a perfect bonded brass/steel contact in the baseline model.

The 240 mm coupon is a **full 3D mesh**, not a 2D or analytical shortcut. It has 16,656 hex elements at n=64 and 26,016 at n=80. It has 21,465 and 33,305 nodes.

The 240 mm coupon results:

| band | n=64 | n=80 | ΔV2 | ΔP_load | ΔIL | gate |
|---|---:|---:|---:|---:|---:|---|
| narrow 9–11 kHz | 36.529 dB | 36.577 dB | −0.47% | +1.70% | +0.048 dB | **PASS** |
| wide 5–20 kHz | 35.254 dB | 35.283 dB | +2.42% | +11.83% | +0.029 dB | **FAIL** |

The narrow band is mesh-converged. The wide band has a stable band-average IL, but the load-power gate fails. The 240 mm coupon is a credible narrow-band benchmark. It is not the product lid.

The coupon is useful because it isolates the local stack. The same Q1 element, the same b35, the same Q, and the same load converge on the coupon. This shows that the Q1 element is not the only problem. The 600 mm plate introduces a different modal problem.

---
