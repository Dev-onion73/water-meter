# R2-04 (metal lid) antenna candidate comparison

R2-04 is the complete roof assembly: 60 mm paver slab over a 6 mm metal plate
over the 1020 x 550 mm lid region, with a 180 x 550 mm concrete strip. In the
metal campaign the pavers were removed to expose the 6 mm plate, with 2 mm
clearance. The paver-covered counterpart in `REPORT.md` contains the same 6 mm
plate, so the R2-04 metal case isolates the effect of removing the paver cover,
not of adding metal.

Matched converged positions: **5/6**. The 433 z0500 run is
`FAIL_NOT_CONVERGED` and is excluded; all six 865 positions converged. There is
therefore no valid six-point metal-lid mean.

| z m | η_rad 433 | η_rad 865 | η_pen 433 | η_pen 865 | η_total 433 | η_total 865 | S11 433 | S11 865 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 20.63 | 24.70 | 2.36 | 4.08 | 15.62 | 14.90 | -6.14 | -4.02 |
| 0.10 | 22.05 | 23.27 | 2.94 | 3.19 | 20.00 | 18.29 | -10.33 | -6.69 |
| 0.20 | 24.23 | 22.72 | 3.59 | 2.29 | 24.14 | 12.33 | -24.47 | -3.40 |
| 0.30 | 27.19 | 21.31 | 5.20 | 2.27 | 22.99 | 16.42 | -8.12 | -6.40 |
| 0.40 | 26.43 | 21.04 | 7.33 | 1.04 | 16.53 | 10.28 | -4.26 | -2.91 |
| 0.50 | FAIL | 19.69 | FAIL | 2.27 | FAIL | 13.54 | FAIL | -5.05 |

## Read

- **433 wins η_total at every matched position z0–z400.** The five-point means
  are **19.86 % (433) vs 14.44 % (865)**, a **+1.41 dB** advantage to the 433
  (pairwise mean Δη_total = −1.41 dB with the 865/433 sign convention).
- η_pen: **4.28 % vs 2.57 %**, **+2.21 dB** to the 433. η_rad: **24.11 % vs
  22.61 %**, only **+0.28 dB**.
- The 433's S11 is better on average (**−10.66 vs −4.68 dB**), including the
  z200 point at −24.47 dB.
- The 865 has higher directivity and gain (+3.15 dB / +3.11 dB mean), but that
  does not recover the mismatch loss captured by η_total.
- **Do not quote a six-point metal mean.** The 433 z0500 run did not converge;
  its reported 1.87 % η_rad is invalid. The concrete z0500 case needed the
  stronger preconditioner (MaxSize 80, complex coarse solve, MG cycle 3, AMS 2,
  MaxIts 6000, Tol 1e-4) to converge, so the metal z0500 needs the same retry
  before the endpoint can be added.
- **Antenna-level winner:** 433-scaled A1-diy on η_total and η_pen.
  **In-band/system winner:** 865 A1-diy, because 500 mW vs 10 mW ERP is +17 dB,
  which outweighs the roughly 1.4 dB metal-lid antenna penalty. The 865
  candidate still needs matching/ground work; its S11 is ~6 dB worse than the
  433 across R2-04.

## Paver-covered vs exposed plate

The same five z0–z400 positions in the paver-covered R2-04 — which already has
the 6 mm steel plate under the 60 mm pavers — give **19.88 % (433) vs 14.47 %
(865)**, **+1.38 dB** to the 433. The exposed-plate case gives **+1.41 dB**.
The absolute coupling moves slightly, but the ranking and the ~1.4 dB gap are
unchanged. The six-point paver-covered mean is only +1.17 dB because 865 wins
z500; the exposed 433 z500 is the missing point.

Concrete-lid counterpart: see `REPORT.md`. The full metal matched-case table is
in `METAL-REPORT.md`.

3D viewers for both R2-04 variants, both bands, with free-fly camera:
`Test-Runs/METAL-VIEWERS/index.html`.
