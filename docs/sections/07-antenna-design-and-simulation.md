# 7. Antenna design and simulation

[Main report](../REPORT.md) · [Documentation index](../README.md)

The antenna is a **133 mm printed dipole**. It sits flush with the paving surface, about 80 mm above the tray floor. The steel tray floor is a passive reflector.

The openEMS FDTD model gives:

| quantity | value | status |
|---|---:|---|
| feed impedance | about **100 + 7j Ω** | simulated, mesh-stable |
| mismatch loss | **0.52 dB** | simulated |
| peak directivity | **11.90 dBi** at 66° elevation | simulated |
| gain at horizon | **5.94 dBi** | simulated |
| dielectric fill penalty | **1.31 dB** for εr 3 | one matched pair |
| radiation efficiency | about **99.9%** | method result; pair incomplete |

The horizon result is important. A horizontal dipole over an infinite perfect ground has a null at the horizon. The 600 mm plate is only **1.73λ** across at 865 MHz. The infinite-plane model does not apply. Diffraction fills the null. The simulation gives about **5.94 dBi** at the horizon.

This is a simulation result. It is not a measured pattern. The report does not claim a measured antenna.

The efficiency method uses a matched lossy/lossless pair. The ratio cancels the solver calibration error. The method is credible. The current evidence tree does not contain a complete matched pair. The paper must not use “99.9% efficient tag” as a headline. It can say “simulated antenna-only efficiency” with the caveat, or omit the number.

The metal-lid cross-check is independent. A separate campaign changed the lid from concrete to steel. The radiation efficiency changed by only **−0.04 dB**. The steel reflects rather than absorbs. This supports the antenna model.

---
