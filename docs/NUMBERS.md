# Numbers — the paper's single source of truth

All values are copied from the public top-level `.results` tree. A number with a caveat is not a headline.

## Physics

| quantity | value | status | source |
|---|---:|---|---|
| RF bulk attenuation, 6 mm 316L at 865 MHz | **3538.6 dB** | closed form | [rf-skin-depth.json](../.results/numbers/physics/rf-skin-depth.json) |
| skin depth | **14.7 µm** | closed form | same |
| steel acoustic absorption at 10 kHz | **<0.2 dB** | conservative bound | [acoustic-steel.json](../.results/numbers/physics/acoustic-steel.json) |
| old 0.004 dB claim | **not a mass law** | do not use | same |

## Antenna

| quantity | value | status | source |
|---|---:|---|---|
| feed impedance | **100 + 7j Ω** | simulated, mesh-stable | [h86](../.results/numbers/antenna/antenna_plate600_quick_L133_h86.json) |
| mismatch loss | **0.52 dB** | simulated | same |
| peak directivity | **11.90 dBi at 66°** | simulated | [h80](../.results/numbers/antenna/antenna_plate600_quick_L133_h80.json) |
| horizon gain | **5.94 dBi** | simulated | same |
| dielectric fill penalty | **1.31 dB** | one pair | [er3](../.results/numbers/antenna/antenna_plate600_quick_L133_er3_h80.json) |
| radiation efficiency | **~99.9%** | method; pair incomplete | [loss.md](../.results/reports/findings/loss.md) |
| metal-lid cross-check | **−0.04 dB, n=8** | independent campaign | [metal](../.results/numbers/metal/metal-comparison.csv) |

## Acoustic

| quantity | value | status | source |
|---|---:|---|---|
| 240 mm narrow, n=64 → n=80 | **36.529 → 36.577 dB** | **converged, PASS** | [convergence](../.results/numbers/acoustic/convergence.csv) |
| 240 mm wide, n=64 → n=80 | **35.254 → 35.283 dB** | IL stable; P gate FAIL | same |
| 600 mm narrow, n=64 → n=80 | **42.196 → 37.301 dB** | **not converged, FAIL** | same |
| 600 mm wide, n=64 → n=80 | **43.292 → 37.183 dB** | **not converged, FAIL** | same |
| 600 mm n=96 reference | **35.971 dB** | reference only; not rerun | [n96](../.results/numbers/acoustic/600_n96_reference.json) |
| dry contact, 240 mm, 30 µm/E=1 GPa | **+1.59 dB** | relative, n=64 | [contact-240](../.results/numbers/acoustic/contact-240.csv) |
| dry contact, 600 mm, 30 µm/E=1 GPa | **+1.39 dB** | relative, n=64 | [contact-600](../.results/numbers/acoustic/contact-600.csv) |

## Energy

| quantity | value | status | source |
|---|---:|---|---|
| tag energy, 10 years | **268 mAh** | arithmetic | [tag-budget](../.results/numbers/energy/tag-budget.json) |
| CR2477 | **1000 mAh** | datasheet class | same |
| pit drive, real | **0.007 Wh** | arithmetic | [pit-budget](../.results/numbers/energy/pit-budget.json) |
| pit drive, system upper | **0.3 Wh** | arithmetic, bad amplifier | same |
| legacy pit value | **304,000 mAh** | **wrong; do not use** | same |

## Negative results

| result | value | status |
|---|---:|---|
| cold wake handshake | **168 s** | negative |
| modes below 10 kHz | **185** | analytical |
| local mode spacing | **43 Hz** | analytical |
| bench measurements | **0** | limitation |
