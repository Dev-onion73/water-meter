# Claims — allowed and forbidden wording

This file is the paper's claim contract. A number can appear in the paper only if it appears here with a status and an evidence path.

## Primary claims

| ID | Claim | Allowed wording | Evidence |
|---|---|---|---|
| C1 | RF opacity | “At 865 MHz, 6 mm of 316L has a calculated bulk attenuation of about 3539 dB.” | `../.results/numbers/physics/rf-skin-depth.json` |
| C2 | Acoustic steel absorption | “The steel absorbs less than 0.2 dB at 10 kHz. The steel is not the acoustic barrier.” | `../.results/numbers/physics/acoustic-steel.json` |
| C3 | Surface feed | “The simulated feed impedance is about 100 + 7j Ω, with 0.52 dB mismatch.” | `../.results/numbers/antenna/antenna_plate600_quick_L133_h86.json` |
| C4 | Surface pattern | “The FDTD pattern gives 11.90 dBi peak and 5.94 dBi at the horizon. The 600 mm plate is only 1.73λ, so the infinite-plane null does not apply.” | `../.results/numbers/antenna/antenna_plate600_quick_L133_h80.json` |
| C9 | 240 mm coupon | “A 240 mm coupon with the same stack converged at 36.5 dB in the 9–11 kHz band.” | `../.results/numbers/acoustic/convergence.csv` |
| C13 | Tag energy | “The tag needs 268 mAh over 10 years. A CR2477 covers it.” | `../.results/numbers/energy/tag-budget.json` |
| C15 | Cold wake | “The cold-wake variant needs 168 seconds for a handshake and is not viable.” | `../docs/sections/11-energy-protocol-and-cold-wake.md` |
| C16 | Modal density | “The 600 mm plate has 185 flexural modes below 10 kHz, with 43 Hz spacing.” | `../.results/reports/limitations/piezo-convergence.md` |
| C17 | Mesh audit | “The lid mesh has 1.45 million cells and closes to 8e−12.” | `../.results/numbers/mesh/mesh_audit.json` |
| C18 | TRL | “The architecture is at TRL 2. It is not at TRL 3.” | `LIMITATIONS.md` |

## Secondary claims

| ID | Claim | Caveat | Evidence |
|---|---|---|---|
| C5 | Antenna efficiency | 99.9% is antenna-only; the matched pair is incomplete. | `../.results/reports/findings/loss.md` |
| C6 | Dielectric fill | One matched pair; 1.31 dB. | `../.results/numbers/antenna/antenna_plate600_quick_L133_er3_h80.json` |
| C7 | Metal reflector | Independent campaign; −0.04 dB, n=8. | `../.results/numbers/metal/metal-comparison.csv` |
| C8 | Pit penalty | −11.7 dB cavity average; point values spread. | `../.results/reports/findings/s2-answer-r1.md` |
| C10 | 240 wide band | IL stable; load-power gate fails. | `../.results/numbers/acoustic/convergence.csv` |
| C11 | 600 lid | Bounded ~37 dB; not converged. | `../.results/numbers/acoustic/600_n80_narrow_9_11.json` |
| C12 | Dry clamp | Stiff contact near perfect; compliant contact +1.4–1.6 dB; real contact unmeasured. | `../.results/numbers/acoustic/contact-600.csv` |

## Negative results

- The 600 mm plate is not mesh-converged.
- The cold-wake variant fails.
- The continuous air-gap model is not reliable.
- No bench measurement exists.

## Do not use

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
