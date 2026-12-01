# Water-meter lid telemetry — end-to-end technical report

**Document ID:** WM-LID-2026-12  
**Status:** Conference evidence report  
**Date:** 2026-12-02  
**Target venue:** ICTIAIR 2027  
**Writing style:** ASD-STE100 Simplified Technical English style. This is not a certified STE document.

---

## 1. Executive summary

This report records the complete technical work on a cableless telemetry link for a sealed water-meter pit. The link uses a steel lid as a frequency-selective window. Radio at 865 MHz cannot cross the lid. Sound at 10 kHz can cross the steel, but the transducer and the contact dominate the loss.

The study has four main results.

1. The 6 mm 316L lid is effectively opaque to 865 MHz radio. The calculated bulk attenuation is about **3539 dB**. The skin depth is about **14.7 µm**.
2. The same steel absorbs less than **0.2 dB** at 10 kHz. The steel is not the acoustic barrier. The acoustic link loss comes from transducer conversion, mismatch, and contact.
3. A 240 mm coupon with the b35 stack is **mesh-converged** in the 9–11 kHz band. The band-average insertion loss is **36.53 dB** at n=64 and **36.58 dB** at n=80. The 5% gate passes.
4. The full 600 mm lid plate is **not mesh-converged**. The n=64 to n=80 change is **+68.5%** in mean V2 and **+159%** in mean load power. The acoustic insertion loss is therefore a **bounded estimate**, not a converged result.

The report also records a dry-contact study. A stiff contact is within **0.1 dB** of a perfect bond. A compliant 30 µm contact at 1 GPa costs about **1.4–1.6 dB**. A true air gap is not reliably modelled by the continuum layer. A bench test is necessary.

The report separates four claim classes:

- **primary** claims that the paper can defend;
- **secondary** claims that need a caveat;
- **negative** results that are legitimate contributions;
- **do-not-use** numbers that must not appear in the paper.

The architecture is at **TRL 2**. It is not at TRL 3, because no bench measurement exists.

---

## 2. Problem and scope

A water utility must read a meter inside a sealed pit. The pit has a steel access lid. The lid protects the meter from traffic, water, and dirt. The lid also seals the pit. A drilled hole for an antenna breaches the seal. A hole can also trigger a Legal Metrology re-verification.

The project asks one question:

> How can data leave a sealed steel water-meter pit without a hole?

The project does not try to replace the meter. It does not try to power the meter. It provides a data path from the pit to a surface tag.

The representative product is a **Kent Solo Paver KSP600/600/80** tray. The tray is 316L stainless steel. The clear opening is **600 × 600 mm**. The visible frame is **700 × 700 mm**. The overall flange is **800 × 800 mm**. The tray depth is **80 mm**. The datasheet gives **6 mm** for the visible frame edge and tray edge. The tray-bottom thickness is **not stated**. The study uses 6 mm for the tray floor as a declared assumption.

The study has these limits:

- no bench measurement of the acoustic link;
- no measured dry-contact stiffness;
- no measured antenna pattern;
- no measured range;
- no full KSP600 tray, frame, tag, paver, or battery assembly model.

These limits are part of the result. They are not hidden.

---

## 3. System architecture and signal flow

The system has two sides and one barrier.

```
PIT SIDE                        6 mm 316L LID                    SURFACE SIDE
meter / MCU / piezo driver  →  acoustic signal  →  piezo receiver
                                                        ↓
                                                   wake detector
                                                        ↓
                                                       MCU
                                                        ↓
                                                  LoRa transceiver
                                                        ↓
                                                  133 mm antenna
                                                        ↓
                                                   LoRa gateway
```

The pit side is mains-powered. It drives a piezo transducer at about 10 kHz. The acoustic signal crosses the steel tray floor. A second piezo transducer on the tag receives the signal.

The tag is **not powered by the piezo**. The piezo carries signal only. The tag has its own battery, MCU, wake detector, and LoRa radio. The lid is a **passive reflector** for the antenna. The lid is not an active ground plane.

The signal flow has five layers:

1. **Physical layer:** pit unit, piezo pair, steel tray floor, boss, tag, antenna.
2. **Acoustic layer:** 10 kHz carrier, transducer conversion, contact, plate modes.
3. **Digital layer:** detection, demodulation, framing, LoRa packet, ACK.
4. **Power layer:** mains pit supply, tag battery, signal-only piezo.
5. **RF layer:** 865 MHz LoRa from the tag to the gateway.

The tag is a cross-PHY bridge. It receives acoustically and transmits by radio. It does not relay the acoustic waveform directly.

---

## 4. RF physics: the lid is a Faraday cage

At 865 MHz, the skin depth in 316L is about **14.7 µm**. The tray floor is 6 mm thick. The thickness is about **407 skin depths**.

The calculated bulk attenuation is:

\[
A = 8.686 \times \frac{t}{\delta} \approx 3539\ \text{dB}
\]

This is a closed-form bulk calculation. It assumes a continuous 316L sheet with conductivity about **1.35 MS/m** and relative permeability 1. It does not model seams, gaps, or the frame. It is not a measurement of a real lid.

The result is still robust. A radio inside the pit cannot close a link through a continuous 6 mm steel floor. The exact number is less important than the order of magnitude.

The RF result drives the architecture. The radio must live outside the lid. The only place with a practical RF path is the paving surface.

---

## 5. Acoustic physics: steel is not the barrier

At 10 kHz, the steel absorbs very little sound. The study uses a conservative upper bound of **0.2 dB** for 6 mm of steel. The earlier value of **0.004 dB** is not a mass-law transmission loss. It is a rounding residual from an energy-chain decomposition. A mass-law estimate for a 6 mm steel plate in air at 10 kHz is about **71 dB**. The bonded path is not an air-loaded plate.

The acoustic link loss is dominated by:

- transducer conversion;
- electrical and mechanical mismatch;
- the contact between the transducer and the steel;
- plate modes and modal density.

The important claim is:

> The steel is not the acoustic barrier. The loss is in the transducer and the contact.

This claim does not need a precise 0.004 dB. It needs the upper bound and the loss decomposition.

---

## 6. Lid geometry and assumptions

The KSP600 tray is a recessed tray. Pavers and bedding fill the tray. The tag replaces one paver. The antenna is flush with the paving surface.

| item | value | status |
|---|---:|---|
| clear opening | 600 × 600 mm | datasheet |
| visible frame | 700 × 700 mm | datasheet |
| overall flange | 800 × 800 mm | datasheet |
| tray depth | 80 mm | datasheet |
| frame depth | 98 mm | datasheet |
| tray floor thickness | 6 mm | **assumption** |
| steel grade | 316L | datasheet |
| load class | FACTA B / EN124 B125 | datasheet |
| paver fill | 50–60 mm with bedding | datasheet |
| seal | unsealed | datasheet |

There are two open geometry issues.

1. The KSP600 clear opening is 600 mm. The R2 pit internal width is 550 mm. A 600 mm opening cannot fit a 550 mm cavity without overhang. The fit is unresolved.
2. The tray-bottom thickness is not stated. The study uses 6 mm. This is a declared assumption, not a measured value.

The paper must state both issues.

---

## 7. Antenna design and simulation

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

## 8. Acoustic model and the 240 mm coupon

The acoustic model is a 3D Q1 hex finite-element model. It uses:

- a 240 mm or 600 mm square 316L plate;
- a b35 transducer: 35 mm brass base, 25 mm ceramic element;
- a coaxial through-thickness TX/RX pair;
- exact electrode node sets;
- 30 Vpp drive;
- Q=30 for the plate, Q=500 for the buzzer;
- 2200 Ω receiver load;
- clamped plate edges;
- a perfect bonded brass/steel contact in the baseline model.

The 240 mm coupon is a **full 3D mesh**, not a 2D or analytical shortcut. It has 16,656 hex elements at n=64 and 26,016 at n=80. It has 21,465 and 33,305 nodes.

The 240 mm coupon results:

| band | n=64 | n=80 | ΔV2 | ΔP_load | ΔIL | gate |
|---|---:|---:|---:|---:|---:|---|
| narrow 9–11 kHz | 36.529 dB | 36.577 dB | −0.47% | +1.70% | +0.048 dB | **PASS** |
| wide 5–20 kHz | 35.254 dB | 35.283 dB | +2.42% | +11.83% | +0.029 dB | **FAIL** |

The narrow band is mesh-converged. The wide band has a stable band-average IL, but the load-power gate fails. The 240 mm coupon is a credible narrow-band benchmark. It is not the product lid.

The coupon is useful because it isolates the local stack. The same Q1 element, the same b35, the same Q, and the same load converge on the coupon. This shows that the Q1 element is not the only problem. The 600 mm plate introduces a different modal problem.

---

## 9. The 600 mm lid and the convergence failure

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

## 10. Dry-clamp contact study

The baseline model uses a perfect bonded brass/steel interface. The product design uses a dry metal-to-metal clamp. The study added a thin contact layer to model a finite interface stiffness.

The effective stiffness is:

\[
k = \frac{E}{t}
\]

The contact study is a continuum effective-medium approximation. It is not a rough-surface contact model.

### 240 mm coupon, 5 points 9.5–10.5 kHz

| case | effective stiffness | mean IL | Δ vs perfect |
|---|---:|---:|---:|
| perfect bond | infinite | 35.756 dB | — |
| 1 µm, E=1 GPa | 1.0e15 N/m³ | 35.830 dB | +0.074 dB |
| 1 µm, E=10 GPa | 1.0e16 N/m³ | 35.761 dB | +0.005 dB |
| 30 µm, E=1 GPa | 3.3e13 N/m³ | 37.345 dB | +1.589 dB |
| 30 µm, E=100 GPa | 3.3e15 N/m³ | 35.722 dB | −0.033 dB |

### 600 mm lid, n=64, 5 points 9.5–10.5 kHz

| case | effective stiffness | mean IL | Δ vs perfect |
|---|---:|---:|---:|
| perfect bond | infinite | 40.220 dB | — |
| 1 µm, E=1 GPa | 1.0e15 N/m³ | 40.276 dB | +0.056 dB |
| 1 µm, E=10 GPa | 1.0e16 N/m³ | 40.221 dB | +0.001 dB |
| 30 µm, E=1 GPa | 3.3e13 N/m³ | 41.606 dB | +1.385 dB |
| 30 µm, E=100 GPa | 3.3e15 N/m³ | 40.127 dB | −0.094 dB |

The conclusion is consistent:

- A stiff dry contact is almost identical to a perfect bond.
- A compliant contact costs about 1.4–1.6 dB.
- A real air gap is much worse, but the continuous-air-layer model is non-monotonic and not reliable. It must not be quoted as a physical gap loss.
- The real contact stiffness is not measured. A bench test is necessary.

The contact numbers are relative studies at n=64. The 600 mm absolute level is not converged. The contact does not fix the mesh problem.

---

## 11. Energy, protocol, and cold wake

The tag energy budget is **268 mAh over 10 years** for one reading per hour at 14 dBm and 280 ms airtime. A CR2477 cell has about **1000 mAh**. A CR2032 cell has about **225 mAh** and fails at about 8 years. An AA Li-SOCl2 cell has about 2600 mAh.

The pit-side piezo drive is about **0.007 Wh over 10 years** for the real 1.05 mW drive. The 0.3 Wh system upper bound includes a badly matched linear amplifier. The legacy 875 Wh and 304,000 mAh values are wrong. They divided the tag radio energy by the piezo link loss.

The piezo carries signal only. The tag has its own battery.

The protocol uses a 10 kHz carrier. The b35 bandwidth is about **222 Hz** at Q=30. The narrow bandwidth limits the packet size and the ACK.

The cold-wake variant fails. A cold tag needs about **168 seconds** to accumulate enough energy for a handshake. The tag must have a battery and a low-power listening mode. The cold-wake concept is not viable as designed.

---

## 12. Prior art and novelty

The closest prior art is **Schaechtle et al., Sensors 26(23):7376 (2026)**. Their “Beep2Blue” system uses an acoustic link through 1.6 mm steel and a radio outward. It includes a wake-up receiver, half-duplex operation, and a battery budget.

The architecture is therefore not novel. The paper must cite Schaechtle. It must not claim the acoustic-through-metal link as new.

Other relevant prior art:

- US10749241B2 — water-meter through-lid radio with a drilled hole.
- US5982297A — foundational ultrasonic through-metal data/power patent, expired.
- US10594409B2 — through-metal data link.
- US9455791B2 — acoustic data link.
- US11271324B2 and US6617976B2 — pit-cover and pit-lid antenna references.
- CRADLE 2021 — hybrid RF/acoustic passive tag.
- US20200098967 / US11302859B2 — zero-power piezo wake circuit.

The open gap is not the link physics. The open gap is the **surface-side integration**: the flush tag, the dry clamp, the load path, the battery, and the water-meter lid. The paper should claim only the measured or computed integration work. It should not claim novelty over the architecture.

The patent position is separate. The architecture is not patentable. A specific load-decoupling mount might be. That claim needs measured S21 versus load, thermal cycles, and 101 kN. No such measurement exists.

---

## 13. Claim ledger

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

## 14. Limitations and TRL

The work is at **TRL 2**. The concept is formulated. The parts are physically plausible. The local stack has a converged coupon result. The full plate is not converged. The dry clamp is not measured. The antenna is simulated. The range is an estimate. There is no bench link.

TRL 3 requires experimental proof. The required test is a dry-clamped coupon S21 with measured preload, Q, and contact. The 240 mm coupon is the best first test. The 600 mm lid test follows with the real boss, frame, 101 kN load, and thermal cycles.

The paper can be a credible Q4 systems paper if it states these limits. It cannot be a measured-link paper.

---

## 15. Reproducibility and file map

The public evidence tree is `.results/`. The documentation tree is `docs/`. The old symlink view is in `.dump/results-pre-paper` and is not public.

Key files:

- `.results/numbers/acoustic/240_*` — 240 mm results.
- `.results/numbers/acoustic/600_*` — 600 mm results.
- `.results/numbers/acoustic/convergence.csv` — gate table.
- `.results/numbers/acoustic/contact-240.csv` and `contact-600.csv` — contact matrix.
- `.results/numbers/antenna/` — selected openEMS JSON.
- `.results/numbers/physics/` — RF and acoustic calculations.
- `.results/numbers/energy/` — corrected energy budgets.
- `.results/figures/` — publication figures.
- `.results/webviews/` — offline interactive pages.
- `.results/techstack/` — code that produced the numbers.
- `.results/reports/` — selected source reports.
- `.results/Survey/` — cited literature and patents.

The `.results` tree contains real files. It contains no symlinks. Every Markdown link is relative and resolves in the GitHub UI.

---

## 16. Conference submission

The target venue is **ICTIAIR 2027**, the Second International Conference on Technological Innovation and AI Research.

| item | detail |
|---|---|
| dates | 24–26 February 2027 |
| mode | online |
| submission | 13 December 2026 |
| notification | 20 January 2027 |
| camera-ready | 10 February 2027 |
| proceedings | IET Conference Proceedings |
| indexing | Scopus, SJR Q4 (2025) |
| template | IET Word or LaTeX |
| length | 4–6 pages; up to 8 with fee |
| review | double-blind, three reviewers |
| similarity | below 30% |
| platform | Microsoft CMT |

The paper should use the systems framing. It should not be an antenna-only paper. It should cite Schaechtle 2026. It should call all simulations “simulated.” It should state the 600 mm non-convergence and the missing bench measurement.

The strongest paper is a partial-result systems paper:

> A sealed steel lid is a frequency-selective window. The RF budget closes only at the paving surface. The surface antenna is a credible simulation. The 240 mm coupon converges. The 600 mm lid does not. The dry clamp needs a bench test. The architecture is TRL 2.

That is a defensible paper.
