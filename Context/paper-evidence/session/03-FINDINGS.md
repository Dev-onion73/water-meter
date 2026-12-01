# Findings, invalid prior results, and corrections

Split into three parts:

- **§A** — verified findings from this session.
- **§B** — prior results in this repo that are **invalid and must not be quoted**.
- **§C** — errors made *during this session*, recorded so they are not repeated.

---

# §A — Verified findings

## A1. Coarsening preserved the geometry

The R1 gate reported **506,863 cells** and the built mesh had **529,568 nodes
— identical to the S8 mesh** the earlier reference was measured on. The refactor
moved nothing.

## A2. Measured efficiency, 433 MHz, real materials, converged

R1, external concrete dry (`ext-C-D`), copper:

| Case | η_rad | η_pen |
|---|---:|---:|
| soil S1 / pit C-D / z0 | 38.29 % | 6.75 % |
| C1 / pit C-D / z0 | 19.73 % | 3.25 % |
| C1 / pit C-D / z100 | 22.40 % | 5.35 % |
| C1 / pit C-D / z300 | 35.11 % | 23.13 % |
| C1 / pit C-D / z400 | 42.41 % | 32.67 % |
| C1 / pit C-D / z480 | 41.85 % | 30.69 % |
| C1 / pit C-N / z0 | 5.77 % | 1.32 % |
| C1 / pit C-N / z480 | 18.94 % | 16.23 % |
| C1 / pit C-W / z0 | 0.99 % | 0.29 % |
| C1 / pit C-W / z100 | 1.70 % | 0.63 % |

A1, external dry, copper:

| Case | η_rad | η_pen |
|---|---:|---:|
| C1 / pit C-D / z100 | 28.04 % | 1.08 % |
| C1 / pit C-D / z200 | 32.46 % | 0.33 % |
| C1 / pit C-D / z300 | 39.84 % | 3.86 % |
| C1 / pit C-D / z400 | 44.06 % | 16.34 % |
| C1 / pit C-D / z500 | 43.78 % | 25.67 % |
| C1 / pit C-D / z580 | 42.31 % | 23.29 % |
| C1 / pit C-N / z0 → z300 | 7.65 → 14.48 % | 0.15 → 1.10 % |

**All values are far from the invalid 80 % band**, as expected for real
materials.

## A3. Moisture versus position — moisture dominates

Within R1, same geometry, external concrete dry:

| Effect | dB |
|---|---:|
| Position z=0 → z=480, dry | **3.3** |
| Position z=0 → z=480, standard | **5.2** |
| Moisture dry → standard at z=0 | **5.3** |
| Moisture dry → **wet** at z=0 | **13.0** |

**Moisture is the dominant term, at low antenna height.** Position matters more
once the antenna is already near the lid.

## A4. A1 and R1 have different penetration behaviour

At low positions, A1's upward flux is much lower relative to its radiated
power than R1's:

| Case | η_rad | η_pen | ratio |
|---|---:|---:|---:|
| R1 z300 dry | 35.11 % | 23.13 % | 1.5× |
| A1 z300 dry | 39.84 % | 3.86 % | 10.3× |
| A1 z200 standard | 11.67 % | 0.02 % | 566× |

Both pits converge on η_rad/η_pen ≈ 1.5–1.8× near the lid (z≥500 mm). The
divergence is confined to low positions in the deeper A1 cavity.

**This is a lead, not a finding.** Two candidate explanations, not yet
distinguished:

- physical: A1's deeper 600×600×600 cavity lets power escape laterally, so the
  flux plane above the lid sees little;
- artefact: net signed flux cancels differentially on the larger A1 plane.

Note the non-monotonic A1 sequence (1.08 → 0.33 → 3.86 %) looks more like
interference than a smooth geometric trend. **Do not build on this until
checked against the raw `surface-F.csv` and the field solutions.**

## A5. Beamwidth and the cavity ceiling

Measured from the converged free-space far field:

| Plane | −3 dB | −10 dB |
|---|---:|---:|
| E (φ=0°) | 29° | 52° |
| H (φ=90°) | 36° | 74° |

Directivity **8.28 dBi** free space, **7.81 dBi** in-pit.

Aperture ceiling, D_max = 4πA/λ²:

| Aperture | Area | D_max |
|---|---:|---:|
| patch alone | 0.0615 m² | 2.1 dBi |
| ground plane | 0.1750 m² | 6.6 dBi |
| **R1 cavity** | 0.2700 m² | **8.5 dBi** |
| A1 cavity | 0.3600 m² | 9.8 dBi |
| I1 cavity | 2.2500 m² | **17.7 dBi** |

**R1 is at 97 % of its cavity ceiling.** Beam narrowing cannot help inside R1.
I1 has ~9 dB of headroom.

## A6. Substrate

| Quantity | Value |
|---|---|
| XPS foam εr / tan δ | 1.05 / 0.001 |
| Loss per 20 mm pass | **0.0016 dB** |
| Q | 1000 |
| Patch | 307.68 × 199.76 mm |
| Ground | 500 × 350 mm |
| Foam thickness | 20 mm |
| Feed offset | 70 mm |

Foam is ~95 % air. Patch size is set by εr (L ∝ 1/√εr); bandwidth by thickness.
Raising εr shrinks the patch and cuts bandwidth together.

## A7. 2-inch copper tape

| Element | Strips | Nominal width | Trim per seam |
|---|---:|---:|---:|
| Patch (307.68 × 199.76) | 4 × 50.8 | 203.2 mm | 1.15 mm |
| Ground (500 × 350) | 7 × 50.8 | 355.6 mm | 0.93 mm |

Total 4.73 m (6.15 m with 30 % waste). A 25 ft roll suffices.

## A8. Backscatter break-even

At 433 MHz, meter +14 dBm, tag 300 mm from the antenna:

```
tag overhead = 14.7 dB (hop) + 3 dB (Γ²) + 2 dB (coupling) = 19.7 dB
```

| Scenario | Direct | Via tag | Result |
|---|---:|---:|---:|
| Dry concrete (3.1 dB pit) | −43.8 dBm | −60.4 dBm | **16.6 dB worse** |
| Standard (6.5 dB) | −47.2 | −60.4 | 13.2 dB worse |
| Wet concrete (19.3 dB) | −60.0 | −60.4 | **0.4 dB worse** |
| 30 dB metal lid | −70.7 | −60.4 | 10.3 dB better |
| 40 dB cast iron lid | −80.7 | −60.4 | 20.3 dB better |

**Verdict: futile for concrete pits with a cover. Sound for metal lids.**

## A9. Through-pipe RF

Circular waveguide cutoff (water-filled, εr 78.5):

| Pipe | f_c | 433 MHz |
|---|---:|---:|
| DN20 | 0.99 GHz | below cutoff |
| DN25 | 0.79 GHz | below cutoff |
| DN50 | 0.40 GHz | barely above |

Below cutoff the wave is evanescent: **DN20 = 1439 dB/m.** Above cutoff, water
itself absorbs 0.09–92 dB/m depending on conductivity.

**Verdict: not viable wirelessly.** A coaxial-on-pipe arrangement works
(1.8 dB/10 m) but requires a wire.

## A10. India scope

| Item | Finding |
|---|---|
| Regulatory band | IN865, 865–867 MHz, de-licensed, ≤ 500 mW ERP |
| Duty cycle | **1 % per channel** — binding constraint |
| 433 MHz | **Not the India LoRa band** |
| Programme fit | Jal Jeevan Mission deploys IoT water monitoring at 868 MHz ISM |
| Geometry grounding | R1 ← CPWD DSR 2023 item 19.30.1.1; A1/I1 ← DCSEM PHE 2023 |

---

# §B — Prior results that are INVALID

These exist in the repo and have been quoted. Do not use them.

## B1. S8 "82.85 % in-pit efficiency" — VACUUM MATERIALS

**File:** `Antenna-Modelling/results/S8-433-pit-sweep/`
**Also quoted in:** `reports/SWEEP-433.md` §1, §2, §3.

The config assigns εr 1.0 / σ 0.0 to soil and all three concrete volumes.
Verified against the mesh's `$PhysicalNames`:

```
tag 1: "S2"            config says eps_r=1.0  sigma=0.0   <- wrong
tag 2: "air"           config says eps_r=1.0  sigma=0.0   (correct)
tag 3: "concrete_M25"  config says eps_r=1.0  sigma=0.0   <- wrong
tag 4: "concrete_M30"  config says eps_r=1.0  sigma=0.0   <- wrong
tag 5: "foam_xps"      config says eps_r=1.05 sigma=5.05e-5 (correct)
```

The pit was **electromagnetically transparent**. That is why the result
(82.85 %) sits 1.7 points from the free-space figure (84.58 %). A real pit costs
far more.

**Consequence:** `SWEEP-433.md` §3 concludes "the lower frequency is dramatically
better in the pit" by comparing 82.85 % (vacuum) against 17.02 % (non-converged).
**Both sides of that comparison are invalid.**

## B2. 865 MHz position sweep — NON-CONVERGED

**File:** `Antenna-Modelling/results/S5-position-sweep/`

All 7 cases `did NOT converge in 1000 iterations`:

| Case | Residual |
|---|---:|
| z0100 | 2.5e-3 |
| z0200 | 4.7e-3 |
| z0300 | 4.2e-3 |
| z0375 | 1.0e-3 |
| z0400 | 1.5e-2 |
| z0425 | 5.9e-2 |
| z0500 | 9.7e-2 |

The widely quoted **17.02 % at z0400** is one of these.

Note: the *postprocessing* is correct — an independent re-analysis reproduced
the CSV exactly. Only convergence is in question.

## B3. S7 433 in-pit 6.69 % — NON-CONVERGED

`Antenna-Modelling/results/S7-433-rescaled/pit/` — residual 2.0e-3,
`MaxIts=1000` exhausted.

## B4. S2 probe `run_copper` (11.36 %) — NON-CONVERGED

`Antenna-Modelling/results/S2-probe-run/run_copper/` — did not converge.
The PEC variant `run_eff` **did** converge (687 iters, 11.51 %) and is the only
sound 865 MHz in-pit figure.

## B5. What survives

| Result | Status |
|---|---|
| Free space 433 copper, 3 m box: **84.58 %** | **valid** (1127 iters) |
| Free space 433 copper, 1.5 m box: 79.08 % | valid but superseded (truncated box) |
| Free space 865 PEC: **90.49 %** | **valid** (582 iters) |
| In-pit 865 PEC tierC: **11.51 %** | **valid** (687 iters) |
| In-pit 865 tierB/BC: 10.19 / 10.13 % | valid (692 / 844 iters) |
| 433 MHz campaign (this session) | valid where `status == OK` |

---

# §C — Errors made during this session

Recorded so a future session does not inherit them. **The Palace measurements
are sound; the derivations from them were repeatedly wrong.**

## C1. 865 MHz penalty applied to a 433 MHz question

Quoted "9.0 dB pit penalty" as if it applied at 433 MHz. Corrected value from
the 433 campaign: **3.0–19.3 dB depending on moisture**. The corrected
backscatter verdict is 0.4–16.6 dB worse, not 12–22 dB.

## C2. Free-space path loss for a near-ground link

Reported ranges of "138–7781 km" using n=2. At 433 MHz near ground the exponent
is **n ≈ 3.5–4**. Corrected: **1.1–8.7 km**. Inflated ~50×.

## C3. Beamwidth-compression model violated power conservation

First two attempts omitted the k² Jacobian factor. One version even predicted
capture *decreasing* with narrowing, and the k→∞ limit did not approach 100 %.
Corrected model: `P_new(θ) = k²·P(kθ)`.

Also: the original "22.2 % of radiated power fits the cone" was wrong (it
averaged over φ instead of integrating solid angle). Correct value ≈ **52 %**.

## C4. Percentage points read as dB

Claimed "z=0 → z=480 is worth +16 dB" from 19.73 % → 41.85 %. Those are
percentage points; the real gain is **3.3 dB**. This also inverted the
conclusion: moisture (13 dB) dominates position (3–5 dB), not the reverse.

## C5. R1's opening described as an open hole

Stated "concrete lid with a hole". Wrong. `create_access_cover.m` seats a
**75 mm M30 cover** in the opening with 2 mm clearance. The escape path is
**through 75 mm of concrete**, not free air. The opening is a *thinner* region
of the roof (75 mm vs 225 mm), not a gap.

The backscatter conclusion survives on corrected numbers, but the mechanism
stated was wrong.

## C6. "A1 flux anomaly" partly built on bad data

Initially cited `a1_c1_ext-c-d_pit-c-d_a1-433_z0000` at η_rad 28.20 % with
η_pen 0.81 % as evidence. That case **did not converge** and is now
`FAIL_NOT_CONVERGED`. The anomaly in §A4 still appears in converged A1 cases,
but the strongest example was invalid.

## C7. Two writers to one CSV

Driver appended rows while the summarizer rewrote the file, producing a
33-column header over 41-column rows. Fixed: the summarizer is the sole writer.

## C8. `MaxSize=30` regression (own configuration error)

Lowered `MaxSize` from 50 to 30 during planning to "save memory". It caused
GMRES to stall at ~10 % residual on hard geometries, producing plausible-looking
but meaningless results (η_rad 0.11 %). Measured memory was 13.0 GB either way.

**Lesson: `MaxSize` controls convergence, not memory. The resolution ladder
controls memory.**
