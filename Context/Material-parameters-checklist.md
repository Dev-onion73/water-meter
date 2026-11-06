# Material Parameter Checklist

Status: **working document**. Created 2026-11-06.
Scope: every material that enters an electromagnetic model in this project, the
parameters needed for each, and what we currently hold versus what is missing.

Related documents:
- **`Antenna-materials-India-review.md`** — India-specific materials literature
  review (2023–2026) with cost and availability data
- `Pit-modelling.md` §5 — material database and provenance rule
- `Pit-modelling-progress.md` §materials — pit medium table
- `Simulation-tech-stack.md` L14 — "all εr and σ are assumptions"
- `Antenna-candidates-revised.md` §substrate table
- `model-context/antenna-simulation-session/log.md` — A0 radome sweep

---

## 0. How to use this document

Every material entry must carry a **provenance status**, using the same four
values as the geometry work:

| Status | Meaning |
|---|---|
| **P** published precedent | value taken from a paper, standard, or handbook |
| **S** project-selected | a deliberate choice for this project (e.g. "we will use RO4003C") |
| **A** project-assumption | a plausible number nobody verified |
| **U** unresolved | needed but not yet obtained |

A material entry is **complete** only when it has:

```
material.name
material.epsilon_r          complex or real part
material.loss              tan_delta OR conductivity (state which)
material.frequency         the frequency the value is valid at
material.relative_mu       usually 1
material.provenance        P / S / A / U
material.source            citation, datasheet revision, or "assumed"
material.notes             moisture, temperature, anisotropy, batch spread
```

Conversion between the two loss conventions:

```
sigma = 2*pi*f*eps0*eps_r*tan_delta
eps0  = 8.8541878128e-12 F/m
```

Both conventions are in use across the project: the pit model stores
conductivity in S/m, the patch model stores loss tangent. Any value entering
either model must be converted and the conversion recorded.

---

## 1. A0 — the commercial whip (LWC-868-RD-RA-SMA-PLUG-02)

Datasheet held: `Context/A0-DATA-SHEET.pdf`. It gives mechanics only —
210 × φ10 mm, SMA(M), < 20 g, plastic/black housing, −30 to 60 °C. **No
electrical material data at all.**

### 1.1 Radiator conductor

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Conductivity | σ | S/m | conductor loss | copper 5.8e7, brass 1.5e7 | A |
| Plating | — | — | loss, corrosion | unknown | U |
| Wire diameter | d | mm | Q, bandwidth | 1–2 mm inferred | A |

- [ ] Confirm metal (brass vs copper vs steel) — likely brass, affects loss by
      ~0.04 dB only, low priority
- [ ] Confirm wire diameter — matters more than metal for Q
- **Measured impact:** PEC → copper → brass costs 0.00 / 0.02 / 0.04 dB.
  **Priority: low.**

### 1.2 Base loading coil

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Inductance | L | nH | matching | 39.9 (back-solved) | S |
| Q at 865 MHz | Q_L | — | coil loss | not modelled | U |
| Self-resonance | f_SRF | MHz | validity | not modelled | U |

- [ ] Obtain Q_L (typical air-core at 865 MHz: 100–200)
- **Measured impact:** a Q of 100 adds roughly 0.1–0.2 dB. **Priority: low.**

### 1.3 Housing / radome plastic

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Relative permittivity | εr | — | detuning | 2.5 | A |
| Loss tangent | tanδ | — | dielectric loss | 0.01 | A |
| Wall thickness | t | mm | detuning, loss | solid φ10 assumed | A |
| Tube geometry | — | — | detuning | solid cylinder r = 5 mm | A |

- [ ] Identify plastic (ABS, PC, PVC, TPU?) — εr 2.4–3.2, tanδ 0.005–0.02
- [ ] Wall thickness (likely 1–2 mm, not solid)
- [ ] Whether the tube is flush with the ground plane or stands off
- **Measured impact (FDTD, solid tube):** detuning dominates — resonance pushed
  **below 780 MHz** (85+ MHz), match collapses from −6.7 to −0.4 dB; loss is only
  **0.2–0.3 dB per doubling of tanδ**.
  **Priority: high — geometry of the housing matters more than its εr.**

### 1.4 SMA connector

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Insertion loss | — | dB | link budget | not modelled | U |
| Characteristic impedance | Z0 | Ω | match | 50 (nominal) | S |
| Dielectric | εr | — | minor | PTFE, 2.1 | P |

- **Priority: low** (~0.05–0.1 dB at 865 MHz).

---

## 2. A1 / A2 — PCB patch antennas

### 2.1 Laminate (the substrate)

This is the single highest-impact material in S1: it accounts for **9.46 dB** of
efficiency on FR4.

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Relative permittivity @ 1 GHz | εr | — | patch length | 4.8 | A |
| Loss tangent @ 1 GHz | tanδ | — | efficiency, Q | 0.026 | A |
| Thickness | h | mm | bandwidth, efficiency | 1.6 / 3.2 | S |
| εr tolerance (batch) | ±Δεr | — | resonance spread | not set | U |
| Dk frequency slope | — | 1/GHz | off-band behaviour | not set | U |
| Moisture absorption | — | % | in-pit drift | not set | U |
| CTE | — | ppm/K | mechanical only | — | — |

Candidate materials to obtain data for:

| Material | εr @1 GHz | tanδ @1 GHz | Note | Status |
|---|---|---|---|---|
| Generic FR4 | 4.2–4.6 | 0.017–0.025 | uncontrolled, batch spread ±0.2 | A |
| Isola 370HR | ~4.04 | ~0.021 | cheap, common in India | U |
| ITEQ IT-180A | ~4.1–4.3 | ~0.014 | better loss | U |
| Rogers RO4003C | 3.55 | 0.0027 | ~10× lower loss | U |
| Rogers RO4350B | 3.66 | 0.0037 | common, easier to source | U |
| Air / foam gap | ~1.0 | ~0 | best efficiency, largest patch | S (option) |

- [ ] Pull the vendor datasheet for **one** named laminate and enter its 1 GHz
      values with revision and date
- [ ] Record the εr tolerance band, not just the nominal
- [ ] Record Dk vs frequency slope if the datasheet gives a curve
- [ ] Decide the S1 baseline laminate (currently "generic FR4", which is not a
      purchasable material)
- **Priority: highest.** This is the S1 blocker and the largest single loss term.

### 2.2 Conductor (patch, ground, feed)

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Conductivity | σ | S/m | conductor loss | PEC in model; copper 5.8e7 | P |
| Thickness | t | µm | conductor loss | 35 (1 oz) | S |
| Surface roughness | Ra | µm | loss at 865 MHz | not modelled | U |
| Plating / finish | — | — | corrosion, contact | none chosen | U |

At 865 MHz the skin depth is **2.2 µm in copper**, so 35 µm foil is ~16 skin
depths and behaves as bulk metal. Surface resistance:

| Conductor | σ (S/m) | δ | Rs |
|---|---|---|---|
| Copper | 5.8e7 | 2.2 µm | 7.7 mΩ/sq |
| Aluminium | 3.5e7 | 2.9 µm | 9.9 mΩ/sq |
| Brass | 1.5e7 | 4.4 µm | 15.1 mΩ/sq |
| Sintered silver ink | ~1e6 | 17 µm | 58 mΩ/sq |
| Conductive fabric | 5.4e4 | 74 µm | 251 mΩ/sq |

**Measured in this project (A0):** PEC → copper costs **0.02 dB**, PEC → brass
**0.04 dB**. Conductor choice is not a lever on the 9.46 dB dielectric loss.

**India availability (market data, 2026-11-06):** copper-clad FR4 ₹950–1,055/kg;
copper foil tape ₹130/piece to ₹375/roll; aluminium ≈ ₹353/kg reference.

- [ ] Keep copper-clad FR4 (35 µm) as the default conductor
- [ ] If aluminium is used for a ground plate, specify plated joints — do not
      bolt aluminium directly to copper in a humid pit (galvanic corrosion)
- [ ] Decide surface finish for the copper in a wet environment (bare copper
      tarnishes; ENIG or conformal coat)
- **Priority: low for loss, medium for corrosion.**

**Evidence:** *Adv. Electron. Mater.* (2024) places the useful conductivity
threshold for antenna traces at ~1×10⁵ S/m; *JEES* (2024) shows a threshold
effect for printed silver ink; IEEE (2024) demonstrates a 915 MHz antenna on
conductive fabric. Full discussion in `Antenna-materials-India-review.md` §3.7.

### 2.3 Solder mask / conformal coating

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| εr / tanδ | — | — | detuning | not modelled | U |
| Thickness | t | µm | detuning | not modelled | U |

- **Priority: low** at 865 MHz, but should be stated as an omission.

---

## 3. Pit environment (S2)

These materials sit directly in the radio path and currently carry the widest
uncertainty in the project.

### 3.1 Concrete (structural walls/floor and the C1 surround)

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Relative permittivity | εr | — | refraction, path loss | 5.3 | A |
| Conductivity | σ | S/m | attenuation | 0.029 | A |
| Moisture content | — | % | εr, σ (dominant driver) | not set | U |
| Age / curing | — | days | free water | not set | U |
| Reinforcement density | — | kg/m³ | effective εr, σ | not set | U |
| Frequency dependence | — | — | validity at 865 | not set | U |

- [ ] Concrete εr and σ **at 865 MHz, at the site's moisture state**
- [ ] Confirm whether the pit concrete is M25 as assumed in the model
- [ ] Separate "dry concrete" from "wet concrete" as two cases, like the soils
- Known literature in corpus: *"Study on Radio Wave Transparency Improvement of
  Concrete Focusing on Internal Water Content"* — extract its εr/σ vs moisture
  curves and record page references.
- **Priority: highest among environment materials.**

### 3.2 Soil (three moisture states)

| State | εr | σ (S/m) | Status | Used for |
|---|---|---|---|---|
| S1 dry | 3 | 1.5e-4 | A | surround medium |
| S2 intermediate | 15 | 0.035 | A | surround medium |
| S3 wet | 30 | 0.15 | A | surround medium |

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Bulk density | ρ | kg/m³ | εr via mixing models | not set | U |
| Volumetric water content | θ | % | εr, σ | not set | U |
| Clay / mineral fraction | — | % | σ, dispersion | not set | U |
| Frequency dependence | — | — | validity | not set | U |

- [ ] Replace generic S1/S2/S3 with values tied to a soil type (e.g. sandy
      loam) and a water content
- [ ] Note that σ of wet soil (0.15 S/m) gives a skin depth of only ~30 mm at
      865 MHz — the wet case is effectively a shield and deserves a sanity check
- **Priority: high** — the three cases span 30 dB of path loss.

### 3.3 Rebar (steel reinforcement)

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Conductivity | σ | S/m | reflection, shielding | 1e7 | A |
| Relative permeability | µr | — | — | 1 | A |
| Bar diameter | d | mm | shielding | 8 | A |
| Spacing | s | mm | grating behaviour | 150 | A |
| Cover depth | c | mm | path length | not set | U |

Critical geometric fact already established: at 865 MHz, λ in concrete = 150 mm,
so **rebar at 150 mm spacing sits exactly on the λ resonance/grating boundary**.
Small errors in spacing or εr move the pit between "transparent" and "shield".

- [ ] Measure or obtain the real bar spacing and diameter for the R2-style pit
- [ ] Confirm whether mesh or loose bar is used
- **Priority: high, and it is a geometry parameter as much as a material one.**

### 3.4 Pavers

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Relative permittivity | εr | — | reflection, 60 mm layer | not set | U |
| Conductivity | σ | S/m | loss | not set | U |
| Thickness | t | mm | phase shift | 60 | S |

- [ ] Identify paver type (concrete block, natural stone, clay)
- **Priority: medium** — 60 mm is 0.35 λ in concrete-like material.

### 3.5 Metal access lid and frame

| Parameter | Symbol | Unit | Used for | Current | Status |
|---|---|---|---|---|---|
| Conductivity | σ | S/m | shielding | steel/cast iron | A |
| Thickness | t | mm | shielding | not set | U |
| Aperture size | — | mm | leakage path | 1020 × 550 (R2 model) | S |
| Gap / contact resistance | — | Ω | leakage | not set | U |
| Paint / coating | — | — | contact | not set | U |

- [ ] Actual lid dimensions and any gap at the frame
- **Priority: high** — the lid is the primary aperture in R2.

### 3.6 Ancillary

| Item | Parameter | Status |
|---|---|---|
| Water table / standing water in pit | depth, εr → 80 | U |
| Cable and gland | εr, loss, routing | U |
| Sealant / grout | εr | U |
| Ambient temperature range | −30 to 60 °C stated for A0 only | A |

---

## 4. Frequency dependence — non-negotiable requirement

Every entry above is only valid at the frequency it was measured. The project
operates 865–867 MHz, and S2 will model broadband behaviour.

- [ ] Record the measurement frequency for every value
- [ ] Flag any value borrowed from a 1 MHz or 2.4 GHz datasheet
- [ ] Where a dispersion model exists (Debye, Djordjevic–Sarkar in openEMS),
      prefer it over a single point

---

## 5. What we already hold

| Source | Contents | Covers |
|---|---|---|
| `A0-DATA-SHEET.pdf` | mechanics only | A0 housing, connector |
| `Literature-Review.xlsx` | paper matrix | entry point for all published values |
| `Lit-review/` (15 entries) | concrete water content, underground MI communication, mining IoT, through-wall UWB | concrete, soil, underground propagation |
| Model constants in `Pit-modelling.md` | εr/σ for 3 soils + concrete | environment (assumed) |
| Model constants in `project_config.m` | FR4, ideal, FR4-3.2 | substrate (assumed) |
| Measured in-project | A0 gain/VSWR vs datasheet; FR4 loss 9.46 dB; radome detuning | A0, FR4 |

**We hold no manufacturer datasheet for any laminate, no measured dielectric
sample, and no site material survey.**

---

## 6. Priority order (by modelled sensitivity)

| Rank | Material | Parameter | Why it ranks here |
|---|---|---|---|
| 1 | Laminate | tanδ | 9.46 dB in S1; decides whether the patch is viable |
| 2 | Soil | θ → εr, σ | spans 30 dB across S1/S2/S3 |
| 3 | Concrete | moisture → εr, σ | primary roof penetration path |
| 4 | Rebar | spacing, diameter | 150 mm ≈ λ; decides shield vs window |
| 5 | Metal lid | aperture, gap | the R2 leakage path |
| 6 | Housing plastic | εr, wall thickness | 85 MHz detuning, 0.2–0.3 dB loss |
| 7 | Pavers | εr, σ | 0.35 λ layer |
| 8 | Copper / connector / solder mask | σ, loss | < 0.3 dB combined |

---

## 7. Acquisition plan

### Obtainable now, no measurement
- [ ] Rogers RO4003C / RO4350B datasheets — vendor PDFs, 1 GHz values
- [ ] Isola 370HR, ITEQ IT-180A datasheets
- [ ] Extract concrete εr/σ vs moisture from the corpus paper already held
- [ ] Extract soil dielectric models (ITU-R P.527, Dobson, Topp) as published
      precedent rather than guesses

### Requires site information
- [ ] Concrete mix and age for the R2-style pit
- [ ] Rebar layout drawing
- [ ] Lid dimensions and gap
- [ ] Soil type and seasonal water table

### Deferred (measurement route)
- [ ] Open-ended coaxial probe or VNA transmission measurement of a concrete
      and a soil sample — currently parked with the VNA deferral (L15)

---

## 8. Status summary

| Domain | Entries complete | Entries assumed | Entries missing |
|---|---|---|---|
| A0 | 1 (connector Z0) | 6 | 4 |
| Substrate | 0 | 4 | 8 |
| Pit | 0 | 8 | 9 |

Nothing in the project currently has a **published-precedent** material value
with a traceable citation except steel conductivity and PTFE εr.
