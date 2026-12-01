# 9. The 600 mm lid and the convergence failure

[Main report](../REPORT.md) · [Documentation index](../README.md)

The 600 mm model is the actual tray-plate geometry. It is still a bare plate, not the full KSP600 assembly. It uses the same stack and the same physics as the 240 mm coupon.

The 600 mm results:

| band | n=64 | n=80 | ΔV2 | ΔP_load | ΔIL | gate |
|---|---:|---:|---:|---:|---:|---|
| narrow 9–11 kHz | 42.196 dB | 37.301 dB | +68.5% | +159.1% | −4.895 dB | **FAIL** |
| wide 5–20 kHz | 43.292 dB | 37.183 dB | +100.4% | +289.7% | −6.109 dB | **FAIL** |

The gate is the project’s 5% test on mean V2 and mean load power. The 600 mm model fails by a wide margin. A finer archived n=96 reference still changes V2 by **+18.2%** and load power by **+47.0%** against n=80. The model is not converged at affordable meshes.

The best available perfect-bond estimate is about **37 dB** at n=80. It is a **bounded estimate**, not a converged number. The paper must not write “the 600 mm lid is 37.3 dB.”

The failure is a real result. The 600 mm plate has **185 flexural modes below 10 kHz** and about **43 Hz** local mode spacing. The band average helps, but it does not remove the modal sensitivity. The correct conclusion is:

> The 600 mm acoustic link is not mesh-converged. The absolute insertion loss is not established. The steel is not the barrier. The uncertainty is in the model and the contact.

---
