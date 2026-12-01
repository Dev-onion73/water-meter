# Dry-contact cases on the 600 mm lid — n=64

Relative study only: n=64 is not mesh-converged. Same b35, 30 Vpp, Q=30, 2200 Ω, clamped edges; 5 points 9.5–10.5 kHz.

| case | gap µm | E GPa | mean IL dB | Δ vs perfect dB | mean V2 | P_load |
|---|---:|---:|---:|---:|---:|---:|
| perfect_bond | 0 | 0 | 40.220 | +0.000 | 1.3836e-01 | 4.6622e-06 |
| contact_1um_e1gpa | 1 | 1 | 40.276 | +0.056 | 1.3755e-01 | 4.6095e-06 |
| contact_1um_e10gpa | 1 | 10 | 40.221 | +0.001 | 1.3835e-01 | 4.6623e-06 |
| contact_30um_e1gpa | 30 | 1 | 41.606 | +1.385 | 1.1950e-01 | 3.4941e-06 |
| contact_30um_e100gpa | 30 | 100 | 40.127 | -0.094 | 1.3986e-01 | 4.7626e-06 |

The contact layer is a continuum effective-medium approximation. The air-gap cases are omitted because the continuous air-layer model was non-monotonic and is not a reliable physical gap model.
