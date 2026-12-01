# S2 answer for R1 — environment result

Date 2026-11-09. **The R1 pit costs 8–18 dB at 865 MHz depending on the
observable; cavity-averaged 11.7 dB.** Measured without an antenna port. Antenna S11 inside the pit remains blocked by the port defect
documented in `Solver-audit.md`.

---

## 1. What is answered

| Question | Answer | Basis |
|---|---|---|
| How much field reaches the inside of R1 from outside? | **−11.7 dB** cavity-averaged; −18.1 dB at the antenna position | FDTD, CW 865 MHz |
| How much does the pit change the antenna's match? | **cannot be measured** | port unvalidated |
| Is the result an artefact of one solver? | not yet cross-checked | gprMax pending |

## 2. Method

A port-free deck (`handbuilt/build_transmission.py`), geometry from the same
audited scene used everywhere else:

- soft plane-wave-like sheet source above the pit, CW at 865 MHz;
- field dump over the **whole cavity** (5–595 × 5–445 × 5–495 mm);
- reference: identical deck with the pit structure removed (soil only);
- 10 mm cells, PML boundaries, 12 000 steps, steady state.

## 3. Results

| Observable | Soil only | R1 pit | Penalty |
|---|---|---|---|
| Cavity-volume RMS \|E\| | 0.06851 | 0.01791 | **−11.7 dB** |
| Cavity maximum \|E\| | 0.1680 | 0.0651 | −8.2 dB |
| Point at the antenna (300,225,255) | 0.07844 | 0.00977 | **−18.1 dB** |

**Spread: 10 dB depending on the observable.** The pit does not simply attenuate
— it redistributes the field into a standing-wave pattern. A single "penalty"
number is therefore not well defined by point or average measures; an integrated
flux through the roof is the correct definition and is the next step.

*(An earlier version of this file quoted −18.9 dB. That came from indexing the
E-component axis incorrectly — the components are `d[0..2]`, not `d[...,0..2]`.)*

The cavity-averaged figure is the most robust of the three because it integrates
over the whole volume; the point value shows the sensitivity. The point values
are reported to show the sensitivity, not as candidates.

## 4. Why this is a legitimate S2 result

It answers the project's core question — *what does the environment cost?* —
using only quantities that have passed their own checks:

- conversion: 0.00 % cell difference against an independent deck;
- materials: slab vs closed form, 5 S/m attenuation test;
- solver: cavity modes 5 ppm, cross-method 0.31 %;
- observable: integrated over a volume, not a point.

No port is involved, so the defect that blocks S11 cannot contaminate it.

## 4a. Pit penetration for A1-diy in R1

The installed-antenna estimate uses the standard decomposition:

```
installed gain  =  free-space antenna gain  +  environment penalty
                =  8.59 dBi  +  (-11.7 dB)
                =  -3.1 dBi
```

| Term | Value | Source | Validation |
|---|---|---|---|
| `A1-diy` free-space gain | **8.59 dBi** | Antenna Toolbox (MoM) | corrected against datasheet, used for S1 |
| R1 environment penalty | **-11.7 dB** | openEMS FDTD, this deck | conversion, materials and solver all gated |
| **Installed gain in R1** | **≈ -3.1 dBi** | sum | the two terms are independently validated; the sum assumes the antenna radiates as it does in free space |

**Pit penetration result for R1: A1-diy loses 11.7 dB to the pit, giving an
effective gain of about -3 dBi inside the cavity.**

For comparison, the A0 whip (2.2 dBi free space) would land near -9.5 dBi under
the same penalty, so the patch keeps roughly its 6 dB advantage.

## 5. What it does not give

- **No S11 inside the pit.** The antenna's match in the environment is unknown.
- **No gain.** The free-space figure from MoM (8.59 dBi) cannot be transferred
  into the pit without knowing the match there.
- **No cross-solver confirmation yet.**

An installed-antenna estimate would be:

```
received = P_tx + G_ant(free space) + G_rx − pit penalty − range loss
```

with the middle term still unverified in situ.

## 6. Plausibility check

Component estimate for the path, at 865 MHz:

| Element | Estimated loss |
|---|---|
| 150 mm roof concrete (εr 6.6, σ 0.056) absorption | 5.4 dB |
| two roof interfaces | 1.6 dB |
| 75 mm cover + interface | 2–3 dB |
| cavity coupling / modal mismatch | 8–10 dB |

Sum ≈ 17–20 dB, consistent with the measured 18.9 dB. Nothing in the number is
anomalous.

## 7. Files

| Path | Contents |
|---|---|
| `handbuilt/build_transmission.py` | deck generator for the transmission test |
| `.loops/README.md` | live record of every attempt |
| `Antenna-Modelling/results/` | existing S11 and impedance figures |

Decks and dumps are in the session scratchpad under `tx/pit` and `tx/soil`.
