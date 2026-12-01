# 433 vs 865 MHz — matched metal-lid comparison

Matched cases with both bands converged: **8**.
433 non-converged: **2**; 865 non-converged: **2**.

Geometry: R1/A1/I1 replace the concrete cover with a 6 mm mild-steel lid
and 2 mm clearance. R2-04 already contains a 6 mm steel access plate in
both campaigns; the metal variant removes the 60 mm paver slab, so
R2-04-metal is the exposed-plate case. The paver-covered R2-04 is the
baseline in REPORT.md. Same pit, position and mesh ladder, with the scaled
antenna: 433 uses 307.68 × 199.76 mm on 500 × 350 mm ground, 20 mm foam;
865 uses 154.02 × 100 mm on 300 × 250 mm ground, 10 mm foam.

Δ values are 10·log10(865/433) for efficiencies and 865 − 433 for dB
quantities. Positive Δη means higher efficiency at 865; negative ΔS11
means a better match at 865. Non-converged runs are excluded from every
matched statistic.

## Summary (matched converged pairs)

| Quantity | Mean Δ | Median Δ | n |
|---|---:|---:|---:|
| η_rad, dB | -0.04 | -0.32 | 8 |
| η_pen, dB | -1.81 | -2.42 | 8 |
| η_total, dB | -1.13 | -1.42 | 8 |
| S11, dB | 6.14 | 3.77 | 8 |
| Directivity, dB | 3.15 | 2.63 | 8 |
| Gain, dB | 3.11 | 3.34 | 8 |

## By pit / path (mean Δ)

| Path | n | Δη_rad dB | Δη_pen dB | Δη_total dB | ΔS11 dB |
|---|---:|---:|---:|---:|---:|
| A1/C1/C-D/C-D | 1 | -0.52 | 2.97 | -1.38 | 9.45 |
| A1/C1/C-D/C-W | 1 | 1.87 | -3.24 | 1.14 | 5.87 |
| R1/C1/C-D/C-N | 1 | -0.35 | -2.90 | -1.79 | 3.91 |
| R2-04/C1/C-D/C-D | 5 | -0.26 | -2.26 | -1.41 | 5.98 |

## Matched cases

| Path | z m | η_rad 433 | η_rad 865 | Δη_rad dB | η_pen 433 | η_pen 865 | Δη_pen dB | η_tot 433 | η_tot 865 | S11 433 | S11 865 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1/C1/C-D/C-D | 0.30 | 24.12 | 21.40 | -0.52 | 1.19 | 2.35 | 2.97 | 23.57 | 17.14 | -16.47 | -7.02 |
| A1/C1/C-D/C-W | 0.30 | 0.97 | 1.49 | 1.87 | 0.05 | 0.02 | -3.24 | 0.92 | 1.19 | -12.93 | -7.06 |
| R1/C1/C-D/C-N | 0.30 | 4.54 | 4.18 | -0.35 | 1.37 | 0.70 | -2.90 | 3.81 | 2.52 | -7.92 | -4.01 |
| R2-04/C1/C-D/C-D | 0.00 | 20.63 | 24.70 | 0.78 | 2.36 | 4.08 | 2.38 | 15.62 | 14.90 | -6.14 | -4.02 |
| R2-04/C1/C-D/C-D | 0.10 | 22.05 | 23.27 | 0.24 | 2.94 | 3.19 | 0.36 | 20.00 | 18.29 | -10.33 | -6.69 |
| R2-04/C1/C-D/C-D | 0.20 | 24.23 | 22.72 | -0.28 | 3.59 | 2.29 | -1.95 | 24.14 | 12.33 | -24.47 | -3.40 |
| R2-04/C1/C-D/C-D | 0.30 | 27.19 | 21.31 | -1.06 | 5.20 | 2.27 | -3.61 | 22.99 | 16.42 | -8.12 | -6.40 |
| R2-04/C1/C-D/C-D | 0.40 | 26.43 | 21.04 | -0.99 | 7.33 | 1.04 | -8.48 | 16.53 | 10.28 | -4.26 | -2.91 |

## R2-04 sweep (metal lid)

| z m | η_rad 433 | η_rad 865 | η_pen 433 | η_pen 865 | η_tot 433 | η_tot 865 | S11 433 | S11 865 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 20.63 | 24.70 | 2.36 | 4.08 | 15.62 | 14.90 | -6.14 | -4.02 |
| 0.10 | 22.05 | 23.27 | 2.94 | 3.19 | 20.00 | 18.29 | -10.33 | -6.69 |
| 0.20 | 24.23 | 22.72 | 3.59 | 2.29 | 24.14 | 12.33 | -24.47 | -3.40 |
| 0.30 | 27.19 | 21.31 | 5.20 | 2.27 | 22.99 | 16.42 | -8.12 | -6.40 |
| 0.40 | 26.43 | 21.04 | 7.33 | 1.04 | 16.53 | 10.28 | -4.26 | -2.91 |
| 0.50 | 1.87 | 19.69 | 0.60 | 2.27 | 1.48 | 13.54 | -6.81 | -5.05 |

## Non-converged (excluded)

- I1/S2/C-D z0.70: 433 OK, 865 FAIL_NOT_CONVERGED
- R1/C1/C-D/C-D z0.30: 433 OK, 865 FAIL_NOT_CONVERGED
- R1/C1/C-D/C-W z0.30: 433 FAIL_NOT_CONVERGED, 865 OK
- R2-04/C1/C-D/C-D z0.50: 433 FAIL_NOT_CONVERGED, 865 OK
