# 10. Dry-clamp contact study

[Main report](../REPORT.md) · [Documentation index](../README.md)

The baseline model uses a perfect bonded brass/steel interface. The product design uses a dry metal-to-metal clamp. The study added a thin contact layer to model a finite interface stiffness.

The effective stiffness is:

\[
k = \frac{E}{t}
\]

The contact study is a continuum effective-medium approximation. It is not a rough-surface contact model.

### 240 mm coupon, 5 points 9.5–10.5 kHz

| case | effective stiffness | mean IL | Δ vs perfect |
|---|---:|---:|---:|
| perfect bond | infinite | 35.756 dB | — |
| 1 µm, E=1 GPa | 1.0e15 N/m³ | 35.830 dB | +0.074 dB |
| 1 µm, E=10 GPa | 1.0e16 N/m³ | 35.761 dB | +0.005 dB |
| 30 µm, E=1 GPa | 3.3e13 N/m³ | 37.345 dB | +1.589 dB |
| 30 µm, E=100 GPa | 3.3e15 N/m³ | 35.722 dB | −0.033 dB |

### 600 mm lid, n=64, 5 points 9.5–10.5 kHz

| case | effective stiffness | mean IL | Δ vs perfect |
|---|---:|---:|---:|
| perfect bond | infinite | 40.220 dB | — |
| 1 µm, E=1 GPa | 1.0e15 N/m³ | 40.276 dB | +0.056 dB |
| 1 µm, E=10 GPa | 1.0e16 N/m³ | 40.221 dB | +0.001 dB |
| 30 µm, E=1 GPa | 3.3e13 N/m³ | 41.606 dB | +1.385 dB |
| 30 µm, E=100 GPa | 3.3e15 N/m³ | 40.127 dB | −0.094 dB |

The conclusion is consistent:

- A stiff dry contact is almost identical to a perfect bond.
- A compliant contact costs about 1.4–1.6 dB.
- A real air gap is much worse, but the continuous-air-layer model is non-monotonic and not reliable. It must not be quoted as a physical gap loss.
- The real contact stiffness is not measured. A bench test is necessary.

The contact numbers are relative studies at n=64. The 600 mm absolute level is not converged. The contact does not fix the mesh problem.

---
