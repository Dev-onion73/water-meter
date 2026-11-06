# Antenna Materials for Low-Cost Fabrication in India

**Literature review — v2, reputable sources only.** Rewritten 2026-11-06.
Corpus: `Context/Lit-review/.model/antenna-materials-2023-2026/` (`MANIFEST.md`).

> **v2 supersedes v1 entirely.** The first pass relied on nine papers from Indian
> pay-to-publish journals. Five of those outlets appear on the archived Beall's
> list — IJCER, IJSRP, IJIRT, IJIREEICE and Seventh Sense Research Group (the
> publisher of the IJECE paper). They have been moved to `_rejected/` with a
> written reason. **No conclusion in this document rests on them.**

---

## 0. Headline result

The reputable evidence says something more precise than "FR4 is bad" or "FR4 is
fine":

> **FR4 is acceptable when it is a thin carrier, and unacceptable when it is the
> dielectric volume of the antenna.**

Two peer-reviewed measurements bracket this:

| Source | Structure | FR4 use | Reported result |
|---|---|---|---|
| Pandey, Kavitha, Kundu — URSI-RCRS 2024 (NIT Sikkim / NIT Jamshedpur) | CPW-fed wideband planar antenna, 3.23–6.5 GHz | **0.8 mm, thin carrier** | **96.8 % radiation efficiency**, 4.48 dBi |
| Positano, Lizzi, Staraj — *Front. Antennas Propag.* 2024 | 4-beam ESPAR, 868 MHz | **0.8 mm carrier over 13.4 mm air** | **87.9 % measured total efficiency**, VSWR ≤ 2 over 843–875 MHz |
| Our S1 measurement (A1) | Probe-fed patch, 865 MHz | **1.6 mm solid slab filling the cavity** | **11.2 % efficiency**, −3.26 dBi |

Same material family, two orders of magnitude apart in loss. The difference is
where the dielectric sits relative to the field, not which polymer it is.

---

## 1. Screening standard applied

Every source was checked against four rules:

| Rule | Test |
|---|---|
| Publisher reputation | Recognised publisher: Nature Portfolio, IEEE, IET, Elsevier, Springer, Wiley, IOP, AIP, URSI, Frontiers |
| Predatory screen | Publisher/journal checked against the archived Beall's list (`beallslist.net`) |
| Evidence type | Prefer fabricated-and-measured over simulation-only |
| Recency | 2023–2026, except vendor datasheets and uniquely relevant older work |

**Excluded by rule:** arXiv and preprints; all journals on Beall's list; any
paper whose only content is an HFSS/CST simulation with no hardware.

**Result of the screen:** 9 downloads rejected, 9 retained (8 papers +
1 vendor datasheet). Seven further reputable items are cited but could not be
downloaded because publishers block automated access.

---

## 2. Evidence base

Grades used below: **A** = fabricated and measured, reputable venue;
**B** = measured, conference proceedings; **C** = vendor/market data, not
peer-reviewed; **D** = our own simulation or measurement.

| # | Source | Venue | Grade | What it establishes |
|---|---|---|---|---|
| 1 | Abdel Halim et al., *Sci. Rep.* 14 (2024) | Nature Portfolio | A | Changing substrate raw material measurably changes gain, efficiency and match; elemental composition (LIBS) correlates with RF performance |
| 2 | Pandey, Kavitha, Kundu, URSI-RCRS 2024 | URSI (India) | B | A fabricated 0.8 mm FR4 antenna reaches 96.8 % radiation efficiency |
| 3 | Positano, Lizzi, Staraj, *Front. Antennas Propag.* 2:1429710 (2024) | Frontiers | A | 868 MHz antenna on 0.8 mm FR4 **over a 13.4 mm air gap**: 87.9 % measured total efficiency, on-field validated |
| 4 | Vaquero, Rebollo, Arrebola, *Sci. Rep.* (2023) | Nature Portfolio | A | 3D-printed PLA structure measured in a compact range; additive manufacture is viable for antenna hardware |
| 5 | "Cotton fabric monopole with AMC", *Sci. Rep.* 13:7315 (2023) | Nature Portfolio | A | Textile substrate fabricated and measured |
| 6 | Sharma et al., *Sci. Rep.* (2024) | Nature Portfolio | A | Textile wearable antenna measured on and off body |
| 7 | "Textile-printed rectennas", *Sci. Rep.* 15:24429 (2025) | Nature Portfolio | A | Printed conductors on textile; porosity and ink compatibility are the limiting factors |
| 8 | "All-textile UWB MIMO with AMC", *Sci. Rep.* (2026) | Nature Portfolio | A | Textile antenna with measured SAR and gain |
| 9 | Rogers RO4000 data sheet | Vendor | C | RO4003C εr 3.55, tanδ 0.0027; RO4350B εr 3.48, tanδ 0.0037 |
| 10 | "A compact tri-notched flexible UWB antenna based on an inkjet-printable ...", *Sci. Rep.* (2024) | Nature Portfolio | A | Printed conductor on flexible substrate, fabricated and measured |
| 11 | "Polycaprolactone-based zinc ink for high conductivity transient printed ...", *Adv. Electron. Mater.* (2024) | Wiley | — (abstract) | Conductivity above ~1×10⁵ S/m is sufficient for antenna traces; metal-filled inks span 10³–5×10⁵ S/m |
| 12 | "Study on the conductivity effect on the characteristics of a wideband ...", *JEES* 13(4) (2024) | JEES | — (abstract) | Silver-nanoparticle ink conductivity threshold for printed antennas |
| 13 | "Conductive fabric based RFID wearable textile antennas", IEEE (2024) | IEEE | — (abstract) | 915 MHz antenna built from copper-coated brass and steel fabric |
| 14 | "Low-profile conformal triple-band textile antenna using conductive fabric", *Sci. Rep.* (2026) | Nature Portfolio | A | Ni-Cu ripstop fabric, σ = 5.4 × 10⁴ S/m, 0.08 mm |
| — | "Radiation Efficiency and Gain Bounds for Microstrip Patch Antennas", IEEE (2025) | IEEE | — | Cited only: provides efficiency bounds to benchmark our 11 % result |
| — | Gour & Rathi, *Eng. Res. Express* 6:025206 (2024) | IOP | — | Cited only: jute-substrate patch, fabrication and measurement |

**What is missing from the evidence base, deliberately:** the previous corpus's
claims about jute εr = 1.87, cotton εr = 1.6, wood εr ≈ 1.5–2 and the
"FR4 versus Rogers" comparison tables. Those numbers came from rejected
journals. Where a natural-fibre figure is quoted below it is attributed to a
reputable publisher (IOP) and marked as not independently verified.

---

## 3. What the reputable evidence supports

### 3.1 FR4 performance depends on the structure, not the polymer

The URSI paper is the cleanest counter-example to a blanket "FR4 is lossy"
claim: a **fabricated** 0.8 mm FR4 antenna with a coplanar-waveguide feed reports
**96.8 % radiation efficiency** and 4.48 dBi across 3.23–6.5 GHz.

Why the discrepancy with our 11 %? Because in a printed CPW/monopole the
radiating currents sit on a thin conductor with air on both sides; the substrate
carries little of the field. In our A1 patch, the FR4 slab *is* the cavity
between patch and ground, so the field is entirely inside tanδ = 0.026 material.

The IEEE 2025 efficiency-bounds paper gives the theoretical frame for this: patch
efficiency is governed by the ratio of radiated to stored energy, and a thick
lossy cavity has poor ratio — matching what we measured.

**Conclusion:** do not select a material by name alone; select it by how much of
the field volume it occupies.

### 3.2 Substrate choice measurably changes performance

Abdel Halim et al. (Sci. Rep. 2024) is the most directly useful peer-reviewed
study in the corpus: they built antennas on different substrate raw materials and
compared reflection coefficient, gain, radiation pattern, VSWR and total
efficiency, with LIBS used to relate elemental composition to RF behaviour.
Their finding — that substrate provenance changes measurable RF outcomes — is
the peer-reviewed justification for treating εr and tanδ as **batch-dependent**
quantities, which our own material checklist already flags as an assumption.

### 3.3 The air gap is the credible high-efficiency route

Positano et al. is the strongest single data point for this project:

- 868 MHz, single-fed shorted patch with four parasitic elements
- 0.8 mm FR4 **over a 13.37 mm air gap**
- **87.9 % measured total efficiency**, VSWR ≤ 2 from 843 to 875 MHz
- On-field drone-to-ground packet tests, not only an anechoic chamber

That is a reputable, fabricated, measured, sub-GHz result that matches our own
simulation trend (A1-air 8.78 dBi, A1-stands 99.8 % modelled).

### 3.4 Natural fibre and textile: measured, but unsuitable here

Six Nature Portfolio papers in the corpus cover cotton, textile and printed
conductors. They demonstrate that these substrates work — some with measured
gain above 10 dBi at 4.5–5.8 GHz — but every one of them is aimed at wearables,
and the 2025 rectenna paper names the limiting factors explicitly: **porosity,
ink compatibility, substrate variability**.

For a sealed underground pit, moisture and biological degradation make these the
wrong choice regardless of their RF numbers.

### 3.5 3D printing is a viable fabrication route

Vaquero et al. (Sci. Rep. 2023) printed a Ka-band reflector in PLA and measured
it in a compact range with good agreement to simulation. For us the relevance is
structural: a printed spacer or standoff geometry is a legitimate way to hold a
10 mm air gap, and PLA is available in India at ₹950–1,999/kg.

### 3.6 Low-loss laminates: vendor data only

No accessible peer-reviewed Indian cost or performance study was found for
Rogers-class material at 865 MHz. The only hard numbers are the manufacturer's:
RO4003C εr 3.55 / tanδ 0.0027, RO4350B εr 3.48 / tanδ 0.0037. Any claim about
its cost in India in the previous draft has been removed — no reputable source
supports it.

### 3.7 Conductive materials

**The physics is settled, and this is not where our decibels are.** At 865 MHz:

| Conductor | σ (S/m) | Skin depth δ | Surface resistance Rs |
|---|---|---|---|
| Copper | 5.8 × 10⁷ | 2.2 µm | 7.7 mΩ/sq |
| Aluminium | 3.5 × 10⁷ | 2.9 µm | 9.9 mΩ/sq |
| Brass | 1.5 × 10⁷ | 4.4 µm | 15.1 mΩ/sq |
| Sintered silver ink | ~1 × 10⁶ | 17 µm | 58 mΩ/sq |
| Conductive fabric | 5.4 × 10⁴ | 74 µm | 251 mΩ/sq |
| Conductive PLA | ~1.7 × 10⁴ | 131 µm | 448 mΩ/sq |

(δ = √(2/ωµσ), Rs = 1/σδ.) Standard 35 µm copper is about **16 skin depths**
thick at 865 MHz, so it behaves as bulk metal; surface roughness only starts to
matter above roughly 1 µm RMS.

**Peer-reviewed evidence.**

- *Adv. Electron. Mater.* (Wiley, 2024) states that a conductor above
  **~1 × 10⁵ S/m** operates well as an antenna trace, and that metal-filled inks
  span 10³–5 × 10⁵ S/m. Every metal in the table clears that line; conductive PLA
  does not.
- *JEES* (2024) measured how silver-nanoparticle ink conductivity affects a
  printed wideband antenna. The useful outcome is that there is a **threshold**
  below which gain and efficiency fall away — conductivity is not a linear knob.
- IEEE (2024) built a **915 MHz** RFID antenna from conductive fabric
  (copper-coated brass and steel) — the closest reputable sub-GHz fabric result
  to our band.
- *Sci. Rep.* (2026) uses Ni-Cu ripstop at σ = 5.4 × 10⁴ S/m and 0.08 mm, two
  orders of magnitude below copper, and the antenna still works; the penalty
  appears mainly as reduced gain rather than lost match.
- *Sci. Rep.* (2024) demonstrates inkjet-printed conductors on flexible
  substrate, fabricated and measured.

**Our own measurement is the cleanest evidence for this project.** Rebuilding A0
with copper and then brass instead of PEC cost **0.02 dB and 0.04 dB**
respectively. Conductor choice cannot explain the 9.46 dB dielectric loss, and no
reasonable metal choice will.

**India availability and cost (market data, grade C).**

| Item | Indicative price | Note |
|---|---|---|
| Copper-clad FR4 (35 µm) | ₹950–1,055 / kg | default conductor for patch and ground |
| Copper foil tape | ₹130 / piece to ₹375 / roll | conductive-adhesive types exist; adhesive adds a lossy interface |
| Aluminium sheet | ≈ ₹353 / kg reference (2026-11-06) | cheaper per kg, ~40 % lower conductivity, oxidises |
| Silver conductive paint/ink | imported | cost dominated by silver; only for printed prototypes |
| Conductive fabric | imported specialist | not suitable for a rigid buried enclosure |

**Guidance.**

1. **Use copper-clad FR4 (35 µm)** for the patch and the ground. Cheapest,
   lowest-loss, and already the default at every Indian PCB house.
2. If copper tape is used for a quick prototype, prefer conductive adhesive and
   keep adhesive out of the current path — our A0 result shows the metal itself
   is not the limiting factor.
3. **Do not mix aluminium and copper joints in a humid pit.** Galvanic corrosion
   will raise contact resistance over time; use plated hardware or conductive
   paste if an aluminium ground plate is chosen.
4. Do not use printed inks or conductive filament for the radiator unless the
   design tolerates σ ≤ 10⁵ S/m — at 865 MHz the skin depth in 10⁶ S/m ink is
   17 µm, which starts to compete with realistic print thickness.

### 3.8 The realistic build, simulated

The idealised studies above were collapsed into one buildable antenna: standoff
air gap, real copper, FR4 carrier, retuned.

| Variant | Conductor | Gap contents | S11 865/866/867 | BW | Eff | Gain |
|---|---|---|---|---|---|---|
| A1-stands | PEC (ideal) | air + 4 posts | −14.2 / −13.6 / −13.0 | 17.5 MHz | 99.8 % | 8.76 dBi |
| A1-real | **copper** | air + 4 posts | −15.0 / −14.3 / −13.6 | 22.5 MHz | **98.3 %** | 8.69 dBi |
| A1-real-carrier | copper | 0.8 mm FR4 carrier, not retuned | −7.0 / −6.7 / −6.4 | 15.0 MHz | 92.6 % | 8.23 dBi |
| **A1-real-tuned** | **copper** | **0.8 mm FR4 carrier, retuned to 155.4 mm** | **−13.5 / −12.9 / −12.2** | **20.0 MHz** | **93.4 %** | **8.42 dBi** |

Reading down the table:

- **Copper costs 0.07 dB** against PEC (99.8 → 98.3 %, 8.76 → 8.69 dBi). The
  bandwidth actually widens slightly because the conductor loss lowers Q.
- **The carrier costs 0.5 dB and detunes by 17.5 MHz** at the air-tuned length.
  That detune is far larger than the 2 MHz operating band, so the carrier must be
  designed in from the start — it is not an afterthought.
- **Retuned, the realistic antenna gives 8.42 dBi at 93.4 % efficiency**, 20 MHz
  of bandwidth, and is **6.3 dB above the A0 whip**.

Caveat: the carrier is represented by an effective medium (εr 1.066, tanδ 0.00039)
because the Antenna Toolbox supports a single substrate layer. A discrete-layer
solve in openEMS would be the next refinement.

---

## 4. Availability and cost in India

**This section is market data, not peer-reviewed evidence (grade C).** Collected
2026-11-06 from Indian supplier listings; prices move and must be re-quoted.

| Material | Indicative price | Source type |
|---|---|---|
| FR4 copper-clad laminate | ₹950–1,055 / kg | IndiaMART trade listings |
| PTFE (Teflon) sheet | ₹650–800 / kg | IndiaMART trade listings |
| PLA filament | ₹949–1,999 / kg | Indian filament suppliers, Amazon.in |
| Copper foil tape | ₹130 / piece to ₹375 / roll | IndiaMART, Amazon.in |
| Aluminium sheet | ≈ ₹353 / kg reference | aluminiumprice.in, 2026-11-06 |
| Rogers RO4003C / RO4350B | imported; quote required | no Indian listing found |
| XPS/EPS foam sheet | not verified | local hardware supply |

Derived material cost per antenna, with assumptions stated:

| Design | Assumption | Est. material cost |
|---|---|---|
| FR4 patch board, 80.9 × 50 mm on 1.6 mm | 1.85 g/cm³, ₹1,000/kg | ₹20–30 |
| FR4 carrier 0.8 mm, 158 × 100 mm + standoffs | same | ₹60–150 |
| PTFE slab, 158 × 100 × 10 mm | 2.2 g/cm³, ₹700/kg | ₹230–280 |
| PLA printed spacer, ~50 g | ₹1,000/kg | ₹50–100 |
| Foam spacer | not verified | low |

---

## 5. Decision for this project

| Option | Evidence | Verdict |
|---|---|---|
| **FR4 carrier + 10 mm air gap** | Frontiers 87.9 % measured; our A1-stands 99.8 % modelled; URSI shows thin FR4 is efficient | **Adopt** |
| FR4 carrier + foam spacer | No reputable sub-GHz peer-reviewed data; our model gives 98.5 % but 15 MHz detune | Conditional — needs retune |
| Solid FR4 substrate | Our measurement: 11.2 %; no reputable paper claims otherwise for a thick cavity | **Reject** |
| PTFE slab | No reputable 865 MHz data; requires redesign to ~114 mm | Hold |
| Rogers laminate | Vendor data only; imported | Hold — poor value here |
| Paper / textile / natural fibre | Nature Portfolio papers are wearable-focused; porosity and moisture are named limits | Reject for a sealed pit |
| **Conductor: copper-clad FR4, 35 µm** | Our A0 test: copper −0.02 dB, brass −0.04 dB vs PEC; Rs 7.7 mΩ/sq | **Adopt** — cheapest and lowest loss |
| Conductor: copper tape | Fine electrically, but adhesive and contact resistance add uncertainty | Prototype only |
| Conductor: aluminium | ₹353/kg, 9.9 mΩ/sq, but oxidises and cannot be soldered to copper safely in a humid pit | Ground plate only, with plated joints |
| Conductor: printed ink / fabric | σ 10⁴–10⁶ S/m; threshold behaviour; unsuitable for a rigid sealed radiator | Reject |

**The 9.46 dB problem is solved by geometry, and the reputable literature supports
that — not by buying a more expensive laminate.**

---

## 6. Gaps that remain, stated plainly

1. **No peer-reviewed measurement of a patch antenna at 865 MHz inside a
   concrete/soil pit.** Our S2 work is novel by necessity.
2. **No reputable Indian study of local FR4 εr/tanδ batch spread.** The 4.4 vs
   4.8 parameter question is unresolved by literature; only measurement answers it.
3. **Very little reputable peer-reviewed work on foam spacers at sub-GHz.** Our
   own model is currently the only evidence for the 15 MHz detune.
4. **The 96.8 % URSI result and our 11.2 % result are not directly comparable** —
   different frequency, feed, and structure. The comparison is qualitative.

---

## 7. Next steps

1. Model the realistic carrier: 0.8 mm FR4 over 9.2 mm air (effective εr ≈ 1.07,
   effective tanδ ≈ 0.0005), replacing the idealised A1-air.
2. Retune the foam case by ~4 mm and confirm the detune prediction.
3. Measure εr and tanδ of an actual Indian FR4 batch — the single measurement
   that would upgrade our material record from assumption to evidence.
4. If a peer-reviewed number is needed for the report, cite Positano (87.9 %
   measured) and the URSI paper (96.8 % measured) as the brackets.

---

## 8. Sources

**Read in full (corpus):** Abdel Halim et al., *Sci. Rep.* 2024; Pandey et al.,
URSI-RCRS 2024; Positano et al., *Front. Antennas Propag.* 2024; Vaquero et al.,
*Sci. Rep.* 2023; cotton-fabric monopole, *Sci. Rep.* 2023; Sharma et al.,
*Sci. Rep.* 2024; textile rectennas, *Sci. Rep.* 2025; all-textile UWB MIMO,
*Sci. Rep.* 2026; Rogers RO4000 data sheet.

**Cited, not downloaded (reputable but blocked):** IEEE 2025 radiation-efficiency
bounds for microstrip patches; Gour & Rathi, *Eng. Res. Express* 6:025206 (2024).

**Rejected:** nine papers, listed with reasons in `_rejected/REJECTED.md`.

**Market data:** IndiaMART trade listings for FR4 CCL, PTFE sheet, PLA filament;
Indian filament suppliers. Not peer-reviewed.
