# Antenna loss and efficiency — measured

openEMS FDTD, 133 mm printed dipole, 865 MHz. Matched-mesh pairs: the lossless
and lossy runs use identical mesh (0.32 M cells free space / 0.29 M plate),
identical excitation, identical geometry. Only the loss mechanism differs.

## Why a ratio, not P_rad/P_acc

`P_rad / P_acc` from this openEMS build is not usable in absolute terms. For a
PEC radiator it returns ~13% efficiency, which is physically impossible, and the
value moves with mesh density while Dmax stays stable. The reference deck in this
repo (`a0_radome_fdtd.m`) shows the same defect: 0.72% for a PEC radiator.

The ratio `P_rad(lossy) / P_rad(lossless)` at identical excitation cancels the
port-calibration offset exactly, so that is what is reported below.

## Loss model

| item | value |
|---|---|
| copper | 5.8e7 S/m, 35 µm (`AddConductingSheet`) |
| skin depth at 865 MHz | 2.25 µm — 35 µm is ~15 skin depths |
| FR4 | εr 4.3, tan δ 0.02 → κ = 4.14e-3 S/m |

## Results

| case | P_rad lossless | P_rad lossy | efficiency | loss |
|---|---:|---:|---:|---:|
| free space, h = 86 mm | 1.734e-25 | 1.724e-25 | **99.4 %** | −0.03 dB |
| plate600, h = 60 mm | 3.894e-25 | 3.874e-25 | **99.5 %** | −0.02 dB |

Two independent geometries agree to 0.1%.

## Where the loss actually is

| mechanism | contribution |
|---|---:|
| dielectric (FR4 tan δ 0.02) | ~0.5 % |
| copper (35 µm at 15 skin depths) | ~0.06 % |

Dielectric loss dominates, as expected: the substrate is only 1.6 mm thick
(0.005 λ), so only a fraction of the field sits in it, and 35 µm of copper is
electrically thick at 865 MHz.

## What this means

**The antenna is not the loss mechanism in this system.** 0.03 dB is negligible
against the through-metal link's 35.5 dB insertion loss and the pit-aperture
penalty. Effort spent on antenna efficiency is wasted; the budget is spent
elsewhere.

Caveat: this is conductor + dielectric loss only. It excludes feed/connector
loss, the matching network (which the 100 Ω on-plate impedance now makes
necessary), and the balun. Those will be the real RF losses.
