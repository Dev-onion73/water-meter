# Antenna Candidates — Revised

Revision of the antenna platform list in `Context/.dump/Antenna-research-approach.md`
(P0–P3), against the literature recorded in `Context/Literature-Review.xlsx`,
`Context/Lit-review/Beam-steering-and-smart-antenna-Lit/paper-list (1).MD` and
`Context/Lit-review/LP-Radio-Literatures/`, and against the pit geometry now
modelled in `Pit-Modelling/`.

It does not replace the research plan. Approach B then A, the B1–B5 work
packages, the PDR-primary maximin objective and the exhaustive-search-first
sequencing all stand. What changes is **which hardware platforms enter the first
experimental round**, and why.

Everything marked **[derived]** is my own calculation or inference from the
context, not a claim taken from the source documents.

---

## 1. Constraints the candidates must satisfy

### From the research plan

| Constraint | Source |
|---|---|
| 868 MHz, SX1262, single RF path | .dump/Antenna-research-approach.md §B3 |
| Commercial reference 2.2 dBi whip (LWC-868-RD-RA-SMA-PLUG-02) | §B2 |
| PDR primary; maximin over environments; also RSSI, SNR, S11, efficiency, energy per successful packet | §B4 |
| Exhaustive state search before any learning algorithm | §B3 |
| SX1262 can drive a switched ESPAR or an external beamforming network, but **not** an independently fed active array | §B3 |
| Candidate must be compared fixed-vs-adaptive, not only antenna-vs-antenna | §B5, deliverable B6 |

### From the literature verdict

| Constraint | Source |
|---|---|
| Circular polarisation is the most transferable idea from the smart-antenna literature; it mitigates polarisation mismatch in reflective, metallic environments | mining-05-00014 verdict: "CP is a proven, low-cost method to mitigate polarization mismatch in metallic/wet pits" |
| Butler-matrix beam steering works, but at 868 MHz the network and array scale roughly 6× larger than the 5.5 GHz reference | mining-05-00014, nedil2010/2014 verdicts: "Butler matrix is too large at sub-GHz" |
| Beam direction toward the escaping path matters more than raw gain | Li 2025 (through-wall, 53° tilt). In our geometry this is met by mounting flat toward the roof rather than by tilting the antenna |
| Rebar mesh dominates concrete loss and is geometry-dependent | Choroszucho 2024: two rows at 150 mm spacing cut field intensity up to 65% |
| RIS, MI, LF magnetoelectric, UWB, mmWave and THz are all recorded as out of scope for a battery end-node | Literature-Review.xlsx verdicts |
| Standing-wave nulls, not just path loss, are the thing to mitigate | Literature-Review.xlsx "Current Verdict" |

### From the pit models **[derived]**

At 868 MHz, λ₀ = 345.4 mm. In the pit materials: concrete (εr 5.3) λ = 150.0 mm,
dry soil (εr 3) λ = 199.4 mm, wet soil (εr 30) λ = 63.1 mm.

Internal cavity dimensions in wavelengths:

| Pit | Internal L×W×D | In λ₀ | Lowest cavity mode | Opening | Opening in λ₀ |
|---|---|---|---|---|---|
| R1 | 600×450×500 | 1.74 × 1.30 × 1.45 | ≈ 416 MHz | 400×250 | 1.16 × 0.72 |
| A1 | 600×600×600 | 1.74 cube | ≈ 354 MHz | 400×400 | 1.16 |
| R2 | 1200×550×550 | 3.47 × 1.59 × 1.59 | ≈ 208 MHz | lid 1020×550 | 2.95 × 1.59 |
| I1 | 1500×1500×1500 | 4.34 cube | ≈ 141 MHz | 1200×1200 | 3.47 |

Four consequences that were not in the original plan:

1. **Every pit is a multimode resonant cavity at 868 MHz, not a free-space box.**
   R1's lowest mode is at 416 MHz, so by 868 MHz it supports many modes. Antenna
   input impedance and radiation pattern *inside* the pit will differ
   substantially from free-space values, and will change with pit size, antenna
   position and lid state. In-situ S11 measurement is not optional, it is the
   first thing to do.
2. **The rebar mesh sits at exactly one guided wavelength.** Concrete
   λ = 150.0 mm and the modelled bar spacing is 150 mm. The mesh is therefore at
   the boundary between a shielding grid and a diffraction grating, so the result
   will be strongly polarisation-dependent. This is an argument for testing
   linear vertical vs horizontal vs circular, not just gain.
3. **R2-04 is effectively a closed metal box.** The 1020 × 550 mm steel plate
   covers the whole aperture flush, with a 180 mm concrete strip at one end. Any
   antenna inside has no direct opening: the only paths are the concrete strip,
   the lid seam and lateral soil. R2-01 (open aperture) is the ceiling for R2;
   the pair brackets the problem exactly.
4. **Antenna size is a hard filter in R1.** A 260 mm ESPAR occupies a large part
   of a 600 × 450 mm cavity and will couple strongly into the walls. A λ/2-spaced
   2×2 array with its feed network is comparable to the cavity itself.

---

## 2. Audit of the original P0–P3 ladder

| Original | Verdict | Reason |
|---|---|---|
| **P0** commercial whip 2.2 dBi | **Keep, unchanged** | Only true reference point; required for free-space vs in-pit comparison |
| **P1** fixed patch | **Keep, split in two** | One LP and one CP build. Polarisation is the strongest transferable result in the literature and the rebar mesh makes it pit-specific |
| **P2** 4-state ESPAR | **Keep, re-specify steering plane** | The cited study steers azimuth. For a pit the dominant escape is upward, so the useful axis is elevation tilt. Azimuth-only steering would test the wrong degrees of freedom |
| **P3** active phased array | **Defer, and change the architecture** | Not drivable from a single RF path (stated in §B3). Replace the *first* array experiment with a passive switched-beam Butler-fed array, which is compatible with one TX chain. Active arrays stay a later option |
| — | **Add** fixed antenna + switchable matching network | Directly addresses the cavity-detuning risk [derived] and the S11 metric already in §B4 |
| — | **Add** mounting position as an experimental axis | R2-04's sealed lid makes "antenna inside the cavity" an assumption worth testing rather than a given |

The ladder becomes a set of **A-candidates** rather than a strict sequence,
because A1/A2 are cheap parallel builds while A3/A5 are hardware projects.

---

## 3. Revised candidate set

Approximate footprints are first-order estimates at 868 MHz on a low-loss
substrate **[derived]**, to be replaced by real designs.

| ID | Candidate | Polarisation | Approx. footprint | Reconfigurable | SX1262 compatible | Primary question it answers |
|---|---|---|---|---|---|---|
| A0 | Commercial whip, 2.2 dBi (datasheet) | Linear, vertical | 210 mm, 5/8-wave, base coil | No | Yes, direct | Absolute reference, and free-space vs in-pit detuning |
| A1 | Fixed linearly polarised patch, mounted flat facing the roof | Linear | ≈ 150 × 150 mm with ground | No | Yes | Does directivity toward the roof improve PDR over an omni whip? |
| A2 | Fixed circularly polarised patch (truncated-corner or dual-feed) | Circular | ≈ 180 × 180 mm with feed | No | Yes | Does polarisation robustness matter in a rebar-lined, metallic enclosure? |
| A3 | Four-state switched parasitic array (ESPAR) | Linear, steerable | ≈ 260 × 260 mm | Yes, 4–5 states | Yes, switched | Does pattern reconfiguration beat the best fixed pattern? |
| A4 | Fixed patch + switchable matching network | Linear | ≈ 180 × 180 mm | Yes, impedance states | Yes, switched | Is the limiting factor pattern, or impedance detuning in the cavity? |
| A5 | Passive Butler-fed 2×2 array (switched beam) | Linear or CP | ≈ 450 × 450 mm incl. network | Yes, 4 beams | Yes, switched | Does a true array add anything over ESPAR? |
| A6 | Active phased array | — | > 600 mm + N RF chains | Yes, continuous | **No**, needs new RF front-end | Deferred to a later phase |

### Sizing against the pits **[derived]**

| Candidate | R1 (600×450×500) | A1 (600³) | R2 (1200×550×550) | I1 (1500³) |
|---|---|---|---|---|
| A0 whip | Fits easily | Fits easily | Fits easily | Fits easily |
| A1 / A2 patch | Fits | Fits | Fits | Fits |
| A3 ESPAR | Fits, but fills much of the cavity | Fits | Fits | Fits |
| A4 patch + match | Fits | Fits | Fits | Fits |
| A5 Butler array | Marginal — comparable to the cavity | Fits, tight | Fits | Fits |
| A6 active array | Does not fit | Does not fit | Marginal | Fits |

This is the main reason to stage the work: R1 is the first pit in the plan and
also the one that rejects the larger platforms. The small-pit candidates (A0–A4)
should be the initial set regardless of what happens later in I1.

### Mounting position

Add as a second axis, not a separate antenna:

| Position | Meaning | Where it matters |
|---|---|---|
| M1 | Inside the cavity, near the opening | All pits |
| M2 | Under the lid, aligned with the concrete strip | R2-04, where the plate seals the aperture |
| M3 | External, on or above the pavers | Only viable if the product allows a feed through the lid |

M2 exists because the only dielectric window in the R2-04 lid is the 180 mm
concrete strip (0.52 λ₀ in air, 1.2 λ in concrete). An antenna deliberately
placed under that strip is a testable hypothesis, not a design we should assume.

---

## 4. Revised comparison matrix

Replaces the §B5 table. Each row isolates one variable.

| # | Comparison | Holds constant | Research question |
|---|---|---|---|
| 1 | A0 free space vs A0 in each pit | Antenna, radio settings | How much do the cavity and lid detune the antenna? (S11, and PDR at fixed distance) |
| 2 | A0 vs A1 | Position M1, radio | Does directivity toward the roof help through the escape path? |
| 3 | A1 vs A2 | Gain class, position | Does circular polarisation measurably reduce loss and null depth? |
| 4 | A1 vs A4 | Pattern, position | Is the first-order problem impedance, not pattern? |
| 5 | best fixed (A1/A2/A4) vs A3 best state | Position | Does pattern reconfiguration beat the best static choice? |
| 6 | A3 fixed state vs A3 adaptive | Everything | **Does adaptation itself add value?** (the core Phase B claim) |
| 7 | A3 vs A5 | Position, switched-beam paradigm | Does a real array beat a parasitic array at this size? |
| 8 | R2-01 vs R2-04 | Everything else | What does a sealed metal lid cost? |
| 9 | S1 vs S2 vs S3 vs C1 | Everything else | Sensitivity to the surrounding medium |

Rows 2–6 are the ones that justify the research programme. Rows 8–9 are where the
modelling work already done becomes directly useful: those eighteen environments
are the `E` in the maximin objective.

---

## 5. Decision gates

The original plan sequences work; it does not say when to stop a branch. These
gates are proposals:

**Gate 1 — after A0 in-situ measurements.**
If in-pit S11 stays inside the radio's tolerance across all four pits and both
lid states, A4 is demoted and effort goes to pattern work. If S11 moves
substantially with pit and lid, A4 becomes mandatory and should lead.

**Gate 2 — after A1 vs A2.**
If there is no measurable PDR or null-depth difference between linear and
circular, drop CP from the Phase A design space and record that polarisation
robustness is not the limiting mechanism here.

**Gate 3 — after A3 fixed vs adaptive.**
If adaptation does not beat the best fixed state by more than run-to-run
variance, the adaptive premise fails in this environment. Phase A then focuses on
the antenna itself — for example high-permittivity loading, aperture coupling
through the strip, or a lid-integrated structure — rather than on control.

**Gate 4 — before A5.**
Only build the Butler array if row 5 shows pattern matters *and* A3's resolution
is the identified limitation. Otherwise it cannot answer a question that A3 has
not already answered.

---

## 6. What I would build first

In order, and deliberately small:

1. **A0 characterisation.** Commercial whip, S11 and RSSI in free space and in
   every pit, both lid states of R2. No new hardware. This is B1/B2 and it costs
   essentially one measurement campaign.
2. **A1 and A2.** Two patches, one LP and one CP, same substrate and ground size.
   These are the cheapest builds that test the two most likely mechanisms.
3. **A3.** The ESPAR, once the fixed candidates establish what "good" looks like.
4. **A4** only if Gate 1 demands it, otherwise it stays a contingency.
5. **A5/A6** deferred.

Do not start with the array. At this wavelength the array is a mechanical and
feed-network project that will consume the time needed for the measurements that
actually decide the research direction.

---

## 7. Points to resolve before hardware is ordered

Each item below blocks a specific decision, not the whole programme. For every
one I state what the answer changes, what I need, and the default I will assume
if it stays unanswered so the work is not held up.

### 7.1 Fabrication route

**Why it blocks.** At 868 MHz the substrate sets both the patch dimensions and
the achievable efficiency, and the campaign is trying to resolve dB-scale PDR
differences.

| Substrate | Typical patch (1.6 mm) | Loss penalty vs ideal | Tolerance risk |
|---|---|---|---|
| FR4, εr ≈ 4.4, tanδ ≈ 0.02 | ≈ 70 × 55 mm | roughly 2–4 dB of efficiency | εr varies ±0.2 between batches, shifting resonance by several MHz |
| Rogers RO4003C, εr 3.55, tanδ ≈ 0.0027 | ≈ 87 × 70 mm | order of magnitude lower | tight, but more expensive and harder to machine |

A lossy substrate can erase the very effect being measured, and worse, it can
make A1 and A2 incomparable unless both are built on the same material and
ground size. This is the difference between "CP helps" and "the CP board was
lossier".

**Options.** In-house milling (fast iteration, ±0.1 mm typical) · in-house
etching (cheap, slower, chemical handling) · PCB house (high accuracy, one to
two weeks per iteration) · off-the-shelf patches (fast, but no control over
polarisation or substrate, and unlikely to give a matched LP/CP pair).

**What I need.** Which route is available, what copper-clad stock is on hand,
what tolerance the route gives, and the expected turnaround per iteration.

**Default if unanswered.** FR4, milled in-house, identical 150 × 150 mm ground
for A1 and A2; record the substrate loss as a known bias in every result.

### 7.2 VNA availability

**Why it blocks.** Gate 1 is entirely an S11 question. Without measurement you
cannot:

- quantify how much the cavity detunes the antenna,
- distinguish "this pattern is bad" from "this antenna is 10 dB out of match in
  this pit",
- compare A1 and A2 fairly, because circular polarisation needs axial ratio and
  return loss measured, not inferred from PDR,
- verify that a candidate which performs badly is not simply mistuned.

Also, in-situ S11 must be measured **with the antenna installed in the pit**, so
portability matters as much as accuracy.

**Options.** No instrument · handheld class (NanoVNA-H covers 10 kHz–1.5 GHz,
relative accuracy around ±0.5 dB, battery powered, usable at the pit) · lab
instrument (better absolute accuracy and calibration, but scheduling and no
field use).

For our purpose — comparing detuning across pits and candidates — relative
behaviour is what matters, so a handheld class unit plus a calibration kit is
sufficient.

**What I need.** Whether a VNA exists or can be borrowed, which model, whether a
calibration kit is included, and whether it can leave the bench.

**Default if unanswered.** Plan on a handheld unit being available. If it is not,
Gate 1 is dropped, a fixed mismatch margin is added to every link budget, and the
campaign is explicitly recorded as link-metric-only.

### 7.3 Mounting repeatability in the test pits

**Why it blocks.** λ/4 at 868 MHz is 86 mm, and R1 is only 1.3–1.7 λ across. In a
cavity that small, moving the antenna by a quarter wavelength moves it through
the standing-wave pattern. Without a defined and repeatable position, run-to-run
variance will be larger than the differences between candidates, and the
comparison becomes noise.

Three things must be fixed, not one:

1. **Position** (x, y, z) relative to the pit frame, including height below the
   opening.
2. **Orientation**, i.e. which axis the linear polarisation follows. The pit
   models use +x along length, +y across, +z up; the campaign should adopt the
   same convention.
3. **Cable routing.** In a cavity this small the feed cable is part of the
   antenna; a different dressing is a different antenna. It has to be routed
   identically every time and recorded.

**Options.** A bracket or jig per pit (best) · free placement with a measured
datum (faster, confounded) · mounting on the lid (a different axis, see 7.4).

**What I need.** Are the four test environments real pits or constructed
mock-ups? If mock-ups, brackets are straightforward. If real pits, is a
temporary jig acceptable? And what position tolerance is realistic — ±10 mm and
±5° would be a reasonable target.

**Default if unanswered.** One nominal position per pit, 100 mm below the
opening, centred in plan, vertical polarisation, cable dressed along the wall
away from the antenna. Position recorded for every trial.

### 7.4 Internal antenna inside the sealed R2 case

**Why it blocks.** In R2-04 the metal plate covers the full aperture, so an
internal antenna has no direct opening. If the product architecture is
"internal only, lid always closed", then R2-04 is a hard limit that no antenna
candidate can overcome, and the resolution is architectural rather than
electromagnetic. That would redirect Phase A.

**Options and what each means.**

| Architecture | Consequence |
|---|---|
| Internal antenna only, lid sealed | R2-04 becomes a documented failure case. Useful negative result, but the design space for that pit is closed |
| Antenna mounted on the lid with a feed through the plate | Practical fix; introduces sealing, corrosion and serviceability questions |
| External antenna on the paver surface, cabled through | Viable, but adds cable loss and an installation step |
| Passive repeater or metasurface on the lid underside | Literature-supported fallback, zero power, but adds a component to the BOM |

**What I need.** The intended product architecture: is the meter sealed with no
penetration in service? And is the metal lid specific to R2 or common to
municipal installations? The second answer decides whether R2-04 is an edge case
or the main case.

**Default if unanswered.** Treat internal mounting as the baseline, report R2-04
as the lower bound of achievable performance, and keep the lid-mounted and
external positions as documented hypotheses rather than designs.

### 7.5 ESPAR switching and the state budget

**Why it blocks.** The number of controllable states sets the size of the
exhaustive search in B3 and the number of trials in B5. It also decides the
control hardware: PIN diodes need bias lines and a driver, which is power and
wiring inside a battery-operated node.

| Mechanism | States | Cost / risk |
|---|---|---|
| PIN diodes switched from MCU GPIO | 4 beams + omni, discrete | Simple, proven at this frequency; needs bias network and ~mA per diode |
| Varactors | Continuous, sampled | Needs a DAC and per-unit calibration; more states to search |
| MEMS switches | 4 or more | Low loss but expensive and less available at 868 MHz |
| External switch board vs integrated | — | Board is easier to iterate; integrated is what the product would use |

**Duty-cycle constraint, which is easy to miss.** The Indian 865–867 MHz band
carries a 1% duty cycle. At SF9 / 125 kHz a LoRa packet is roughly 60–100 ms of
airtime, so one hour of operation permits on the order of 360–600 packets in
total, across everything. If one configuration evaluation is five states × 30
packets = 150 packets, only two to four complete evaluations are possible per
hour. That must be designed into B3 and B5 from the start, not discovered during
fieldwork.

**What I need.** Preferred switching mechanism, number of states to make
controllable, the power budget for the switch network, and confirmation of how
the duty cycle is applied (per device per hour, or per band).

**Default if unanswered.** Five states (four directional plus omni) via PIN
diodes driven from MCU GPIO, and a trial plan sized to the duty-cycle budget.

### 7.6 Frequency of record

**Why it blocks.** Three different numbers are currently in play: the modelling
uses 868 MHz, the commercial reference antenna is an 868 MHz part, and the
Indian de-licensed band is 865–867 MHz. Operating at 868 would sit 1–3 MHz above
the band. For a narrowband patch this is not negligible — a 1% bandwidth antenna
covers roughly 8.6 MHz, so 2 MHz is about a quarter of its usable bandwidth.

**Options.**

| Choice | Consequence |
|---|---|
| 868 MHz | Matches the reference antenna datasheet and the current models; outside the de-licensed band, so field use needs justification |
| 866 MHz centre | Compliant; 0.23% shift, dimensionally irrelevant but shifts S11 curves and cavity/null positions |
| Sweep 865–867 | Characterises bandwidth and null structure; more measurements |

**Recommendation.** Make **866 MHz the single frequency of record** for both
measurement and modelling. The modelling change is one line
(`cfg.em.frequency_hz` in `project_config.m`), and the material constants move
by a negligible amount over 2 MHz. Keeping one number everywhere removes a
silent inconsistency between the two halves of the project. Use 868 only when
quoting a datasheet.

**What I need.** Confirmation of the band plan actually being used, whether the
SX1262 region settings reach 866 with the chosen bandwidth, and whether any ETA
or testing condition pins the frequency.

**Default if unanswered.** 866 MHz as the frequency of record, with S11 swept
865–867 MHz.

### 7.7 Cross-cutting constraints

Two things sit across all six answers and are worth deciding once:

- **Statistical power.** PDR comparisons need enough packets that the confidence
  interval is narrower than the effect being claimed. A few dozen packets per
  state is not enough; the duty-cycle budget above has to be divided between
  states, environments and repeats.
- **Temporal variability.** Soil moisture and temperature drift between sessions.
  Candidates must be compared within a session wherever possible, and the
  medium condition recorded, or the S1/S2/S3/C1 comparison will be confounded
  by the weather.

---

## 8. Summary of changes

| Original | Revised |
|---|---|
| P0, P1, P2, P3 sequential ladder | A0–A6 candidate set; A0–A4 in the first round, A5 gated, A6 deferred |
| One fixed patch | Two patches, linear and circular, because polarisation is the strongest literature transfer |
| ESPAR steers azimuth | Steering plane re-specified for a vertical escape path |
| Active phased array as P3 | Passive Butler-fed array offered as the first array experiment, because SX1262 has one RF path |
| Antenna list only | Antenna list plus mounting-position axis, driven by the R2 sealed-lid finding |
| No stated stopping rules | Four decision gates tied to measurable outcomes |
