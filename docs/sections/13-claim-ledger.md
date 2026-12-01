# 13. Claim ledger

[Main report](../REPORT.md) · [Documentation index](../README.md)

### Primary claims

| ID | claim | allowed wording |
|---|---|---|
| C1 | RF opacity | “At 865 MHz, 6 mm of 316L has a calculated bulk attenuation of about 3539 dB.” |
| C2 | Steel acoustic absorption | “The steel absorbs less than 0.2 dB at 10 kHz. The steel is not the acoustic barrier.” |
| C3 | Surface antenna feed | “The simulated feed impedance is about 100 + 7j Ω, with 0.52 dB mismatch.” |
| C4 | Surface antenna pattern | “The FDTD pattern gives 11.90 dBi peak and 5.94 dBi at the horizon. The 600 mm plate is only 1.73λ, so the infinite-plane null does not apply.” |
| C9 | 240 mm coupon | “A 240 mm coupon with the same stack converged at 36.5 dB in the 9–11 kHz band.” |
| C13 | Tag energy | “The tag needs 268 mAh over 10 years. A CR2477 covers it.” |
| C15 | Cold wake | “The cold-wake variant needs 168 seconds for a handshake and is not viable.” |
| C16 | Modal density | “The 600 mm plate has 185 flexural modes below 10 kHz, with 43 Hz spacing.” |
| C17 | Mesh audit | “The lid mesh has 1.45 million cells and closes to 8e−12.” |
| C18 | TRL | “The architecture is at TRL 2. It is not at TRL 3.” |

### Secondary claims

| ID | claim | caveat |
|---|---|---|
| C5 | Antenna efficiency | 99.9% is an antenna-only method result; the matched pair is incomplete. |
| C6 | Dielectric fill | 1.31 dB is one matched pair. |
| C7 | Metal reflector | −0.04 dB, n=8, independent campaign. |
| C8 | Pit penalty | −11.7 dB cavity average; point values spread by about 10 dB. |
| C10 | 240 mm wide band | IL stable, but the load-power gate fails. |
| C11 | 600 mm lid | Bounded ~37 dB; not converged. |
| C12 | Dry clamp | Stiff contact is near perfect; compliant contact costs 1.4–1.6 dB; real contact is not measured. |

### Negative results

- The 600 mm plate is not mesh-converged.
- The cold-wake variant fails.
- The 600 mm plate has a dense modal spectrum.
- The continuous air-gap model is not reliable.
- No bench measurement exists.

### Do not use

- 0.004 dB “mass law.”
- 35.5 dB as the 600 mm lid.
- 875 Wh or 304,000 mAh pit energy.
- 82.85% in-pit efficiency.
- 17.02% at z=0400.
- `measured_q.json` as a measurement.
- The air-gap 71.9 dB as a physical gap loss.
- The stale `04-height-sweep.png`.
- “Measured” for any FDTD result.
- “1.4 km range” as a measured result.

---
