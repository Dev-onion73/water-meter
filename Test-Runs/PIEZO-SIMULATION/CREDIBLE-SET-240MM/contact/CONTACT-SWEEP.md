# Dry-clamp contact matrix — 240 mm coupon

Continuum contact-layer approximation; not a rough-surface contact-mechanics model. 240 × 240 × 6 mm plate, b35, 30 Vpp, Q=30, 2200 Ω, clamped edges, 5 points 9.5–10.5 kHz.

| case | gap µm | E GPa | mean IL dB | Δ vs perfect dB | mean V2 | P_load |
|---|---:|---:|---:|---:|---:|---:|
| perfect_bond | 0 | 0 | 35.756 | +0.000 | 3.3197e-01 | 3.9457e-05 |
| air_gap_1um | 1 | 0.00014 | 71.905 | +36.149 | 5.7854e-03 | 1.2862e-08 |
| air_gap_5um | 5 | 0.00014 | 51.873 | +16.117 | 3.9854e-02 | 3.7947e-07 |
| air_gap_30um | 30 | 0.00014 | 73.341 | +37.585 | 4.2781e-03 | 5.2397e-09 |
| contact_1um_e1gpa | 1 | 1 | 35.830 | +0.074 | 3.2963e-01 | 3.8922e-05 |
| contact_1um_e10gpa | 1 | 10 | 35.761 | +0.005 | 3.3181e-01 | 3.9422e-05 |
| contact_30um_e1gpa | 30 | 1 | 37.345 | +1.589 | 2.8504e-01 | 2.9342e-05 |
| contact_30um_e100gpa | 30 | 100 | 35.722 | -0.033 | 3.3266e-01 | 3.9578e-05 |

The air-gap cases are an upper bound on contact loss; the stiff-contact cases are the optimistic dry-clamp limit. The real clamp lies between the measured surface/preload state, which is not yet known.

## Model limitation

The continuous air-layer cases are **not monotonic**: 1 µm gives 71.9 dB, 5 µm gives 51.9 dB, 30 µm gives 73.3 dB. A solid low-modulus layer is not a reliable physical model of a rough partial-contact gap, and those air numbers should not be quoted as a gap loss. The metal-contact cases (E = 1–100 GPa) are monotonic and are the useful part of this matrix. A proper gap model needs a contact-spring/rough-surface formulation or a bench measurement.
