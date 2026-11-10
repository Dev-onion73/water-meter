# Antenna Simulation & Test Plan

Next-phase plan for the antenna work: candidate definitions, the two modelling
stages, the simulation-derived test protocol, and the order of work.

Companion documents:

- `../.dump/Antenna-research-approach.md` — original research plan (Approach B
  then A, work packages B1–B5, Phase A deliverables).
- `Antenna-candidates-revised.md` — candidate revision and rationale.
- `Antenna-deferred-work.md` — items deliberately postponed to the field
  phase.
- `../Pit/Pit-modelling-progress.md` — the finished pit environments this plan
  consumes.

**Correction notice.** The approximate antenna footprints quoted in
`Antenna-candidates-revised.md` were first-order and too small. The sizes in
section 3 below are recomputed for 865 MHz and supersede them.

---

## 1. Phase status and scope

Current phase: **software simulation**. No hardware is being designed, built or
measured yet. Every physical activity — fabrication, VNA measurement, mounting
hardware, field trials — is recorded in the deferred-work register.

Within the simulation phase there are three stages:

| Stage | Question | Output |
|---|---|---|
| S1 | Can each candidate be designed and matched at 865–867 MHz in isolation? | candidate designs, S11 and pattern sets |
| S2 | How does each candidate behave inside each pit? | in-situ S11, escape-path gain, comparative field levels |
| S3 | Which candidates earn a place in the field campaign? | shortlist, predicted ranking, measurement protocol |

---

## 2. Fixed parameters (fixtures)

These are decisions, not open questions. Everything downstream assumes them.

| Fixture | Value | Source |
|---|---|---|
| Frequency band | 865–867 MHz | Indian de-licensed LoRa band |
| Test order | 865 → 866 → 867 MHz | Decision |
| Reference frequency for modelling | 865 MHz | Decision, start of the band |
| Radio | SX1262, single RF path | Existing hardware |
| Reference antenna | Commercial whip, 2.2 dBi (LWC-868-RD-RA-SMA-PLUG-02) | Existing hardware |
| Substrate for designs | Default FR4, 1.6 mm | Design-level decision |
| Antenna location | Inside the pit | Design intent |
| Cable routing | Through the pit by any means | Decision; not a constraint |
| R2 roof transmission | Metal plate covers the lid aperture only; concrete roof section plus pavers is the transmission path | Clarification |
| R2 provenance | Modelled closely on a real field pit | Clarification |
| R1/A1/I1 provenance | Published guidelines and government documents | `../Pit/Pit-modelling.md` |
| Pit set | 18 validated environments (4 pits × 3 soils + 2 R2 variants + 4 concrete surround) | `../Pit/Pit-modelling-progress.md` |

### Clarifications register

| # | Question | Status | Resolution |
|---|---|---|---|
| 1 | Fabrication route | Design-level decision made | Start from the default substrate (FR4). Physical build deferred |
| 2 | VNA availability | Deferred | Final in-field question; out of the loop for now |
| 3 | Mounting repeatability | Deferred | Software phase; antenna inside the pit; no jig — a jig is not feasible |
| 4 | R2 lid transmission | Answered | Plate covers the aperture only; concrete section and pavers remain a path |
| 5 | ESPAR | Deferred | After the fixed candidates are tested against the pit environments |
| 6 | Frequency | Answered | 865–867 MHz; test 865, then 866, then 867 |

---

## 3. Candidate set and sizes at 865 MHz

λ₀ at 865 MHz = 346.6 mm. Wavelengths in the modelled media: concrete 150.5 mm,
dry soil 200.1 mm, wet soil 63.3 mm.

| ID | Candidate | Practical size at 865 MHz | Enters S1 now? |
|---|---|---|---|
| A0 | Commercial whip, 2.2 dBi (datasheet) | 210 mm, 5/8-wave, base loading coil; ground 120 x 120 mm (assumed) | **Yes** — modelled to datasheet |
| A1 | Fixed LP patch, mounted facing the roof (boresight +z) | patch ≈ 105 × 82 mm; ground ≥ 210 × 165 mm | **Yes** |
| A2 | Fixed CP patch (truncated corner or dual feed) | A1 footprint + 10–15 %; same ground class | **Yes** |
| A3 | 4-state switched parasitic array (ESPAR) | ≈ 300 × 300 mm incl. ground | No — deferred |
| A4 | Fixed patch + switchable matching | A1/A2 footprint + matching network | Spec only |
| A5 | Butler-fed 2×2 array | ≈ 450 × 450 mm incl. feed network | No — gated |
| A6 | Active phased array | > 600 mm + N RF chains | No — out of scope |

Reference sizes on the low-loss alternative, for comparison: Rogers RO4003C
1.6 mm gives a patch ≈ 115 × 93 mm on a ≥ 230 × 185 mm ground.

**Why the ground plane matters.** In a 600 × 450 × 500 mm cavity the ground plane
is a significant fraction of the wall area and behaves as part of the antenna.
Ground-size sensitivity is therefore a simulated metric, not a build detail.

**Mounting positions.** M1 = inside the cavity near the opening, applied to all
pits. M2 = inside, under the concrete section of the R2 roof rather than under
the metal plate. M3 (external, above the pavers) is recorded as considered and
set aside, since the antenna is intended to be inside the pit.

---

## 4. Stage S1 — antenna in isolation

**Tool.** MATLAB Antenna Toolbox 26.2 (`design(patchMicrostrip, …)`,
`sparameters`, `pattern`, `impedance`, `efficiency`, `axialRatio`). Free space or
layered substrate only — it cannot surround the antenna with pit materials.

**Per-candidate tasks**

**A0 is characterised, not designed, and it goes first.** Model the commercial
whip from its datasheet geometry (≈ 87 mm radiator over a ground plane),
simulate S11 and pattern at 865, 866 and 867 MHz, and record the result as the
free-space reference. Every other candidate is judged against this, so it is
built before any design work starts.

The numbered tasks below apply to A1 and A2:

1. Design at 865 MHz on FR4; record dimensions and feed point.
2. Sweep 840–890 MHz to see S11 across the band and how much margin 866 and 867 have.
3. Produce pattern cuts (azimuth and elevation), realized gain, directivity, efficiency.
4. For A2, axial ratio on boresight and over the main beam.
5. Ground-plane sensitivity: repeat at minimum acceptable ground and at 1.5× that size.
6. Repeat the design on an ideal lossless substrate as an upper bound, so any
   difference between A1 and A2 can be attributed correctly.

**Proposed acceptance thresholds (S1)**

| Metric | Threshold | Rationale |
|---|---|---|
| S11 at 865, 866, 867 | ≤ −10 dB at all three | the campaign must hold the whole band, not one point |
| −10 dB bandwidth | ≥ 8.6 MHz | covers 865–867 with margin |
| Radiation efficiency | ≥ 60 % on FR4; ≥ 80 % on low-loss | FR4's loss tax must be visible, not hidden |
| CP axial ratio (A2) | ≤ 3 dB on boresight | below 3 dB the polarisation argument is meaningful |
| Pattern availability | main beam steerable/pointable toward +z | the escape path is upward for R1/A1/I1 |

These are proposals; they must be agreed before designing, otherwise every
candidate can be declared a success after the fact.

**Deliverables.** A one-page spec per candidate — A0 included — with dimensions,
feed, substrate, and simulated S11/gain/efficiency at the three frequencies,
plus a comparison table referenced to A0. Stored under the antenna project
directory once it exists.

---

## 5. Stage S2 — antenna inside the pit

**Why a second stage.** Antenna Toolbox cannot place the antenna inside concrete,
rebar and soil. S2 needs a full-wave solver with lossy materials.

**Solver situation — verified.** Palace v0.18.1, openEMS v0.37.0 and gmsh 4.13.1
all run inside the `debian-workstation` container. See
`../.dump/04-S2-solver/Simulation-tech-stack.md` for the evidence.

**Palace and openEMS — revised roles (2026-11-07).** Palace was originally named
the reference solver on the grounds that a tetrahedral mesh frees the geometry
from axis-aligned boxes. That argument does not apply here: every pit component
is a box, and the exporter's face-driven rectilinear grid represents them
exactly. After M3, the practical split is:

- **openEMS — production solver.** Time domain, handles conductivity natively,
  runs R1 in 21 s.
- **Palace — lossless verification.** The mesh writer is validated to 1 ppm, and
  lossless pit eigenmodes solve in 89 s. Lossy pit eigenmodes fail: the inner
  linear solve does not converge (residual stuck at 2.4×10⁻⁵ against 10⁻¹⁰) with
  steel-grade conductivity in a complex shift-invert problem.

Evidence: `S2-exporter-progress.md` §M3.

**Validation status.** V13 closed on 2026-11-07: Palace solved a 300 × 200 ×
150 mm cavity to within 6 ppm (`V13-palace-validation.md`), and the exporter's
mesh writer was subsequently validated to 1 ppm. The pit itself then exposed the
solver's real limit — lossy eigenmodes fail to converge — which is why the roles
above were revised.

**Integration approach — build a volume model, not a surface.** Palace needs a
tetrahedral volume mesh with material regions, so the bridge is:

```
scene struct  →  box-based BREP per material region  →  gmsh  →  Palace config
```

Every component already carries a material key, so region assignment is direct.
Do not route through STL: touching shells create coincident faces that degrade
the tetrahedral mesh. The same box data also feeds openEMS for the cross-check,
so one exporter serves both.

The exporter can live entirely in MATLAB: the installed openEMS build ships a
MATLAB API that was verified end to end, and `system()` now works for Palace.
Neither solver requires leaving MATLAB.

The antenna is mounted **flat, facing up** into the roof — the beam is meant to
penetrate the roof, so no tilt is required in the model. This removes the tilt
question entirely rather than relying on the solver to absorb it.

**Single source of truth for the antenna.** Both the MATLAB model and the solver
model are generated from one parameter set. Neither may contain hand-edited
dimensions, because two independently edited models diverge silently.

| Field | Purpose |
|---|---|
| Substrate: εr, tanδ, thickness | sets patch dimensions and loss |
| Patch length, width, feed type and feed position | the design itself |
| Ground-plane size | part of the antenna in a small cavity |
| Polarisation | linear or circular, and the reference axis |
| Mounting position (x, y, z) and orientation (+z up) | repeatability across cases |
| Frequency set (865, 866, 867 MHz) | one number everywhere |

S1 writes this set; S2 consumes it. Any result that cannot name the parameter set
it came from is not reportable.

**Domain and mesh sizing at 865 MHz.** λ in concrete is 150.5 mm. The mesh is
graded by region rather than uniform:

| Region | Element edge | Why |
|---|---|---|
| Antenna and feed | 5–10 mm | resolves the radiator, the feed and the current distribution |
| Concrete walls, floor, roof | 25–30 mm (λ/5–λ/6) | through-material propagation |
| Roof interface (R2 strip and plate edge) | 10–15 mm | small features and high field gradient |
| Outlying soil | 60–100 mm | bulk medium, low gradient |

Order-of-magnitude tet counts for this grading: 10^5–10^6 for R1 and R2, and low
10^6 for I1. These are estimates — the first mesh of each pit gets measured, not
trusted.

**Convergence rule.** Refine each region once and require the reported metric to
move by less than 0.5 dB. No candidate comparison is reported before that.

For the openEMS cross-check the equivalent FDTD cost is a λ/20 voxel (7.5 mm):

| Pit | Domain (approx.) | Uniform FDTD cells |
|---|---|---|
| R1 | 2.1 × 1.95 × 1.1 m | ~11 M |
| A1 | 2.1 × 2.1 × 1.2 m | ~12 M |
| R2 | 2.7 × 2.05 × 1.3 m | ~15 M |
| I1 | 3.5 × 3.5 × 2.3 m | ~67 M — ~7–8 GB operator memory, slow but feasible |

I1 is the case where the choice matters. In FDTD it fits in memory but takes
much longer and gives no mesh grading where the geometry needs it; Palace with a
graded tetrahedral mesh is preferred for accuracy and turnaround, not because
FDTD is impossible.

**Metrics, in priority order**

1. **In-situ S11** — how far the cavity detunes a design that was matched in free
   space. A0 is measured first here too, because it establishes the detuning
   baseline against which A1/A2 are read. This is the first number to look at,
   because a detuned antenna radiates a pattern that is not the designed one.
2. **Realized gain toward the escape path** — the opening for R1/A1/I1, the
   concrete section for R2. Peak gain is not the metric of interest.
3. **Field magnitude at receiver points above the pit** — 3–5 positions matched to
   the intended B1 receiver matrix, giving a comparative link level.
4. **Energy balance** — radiated versus absorbed in walls, rebar and soil.

**Order of work.** A0 in R1-S2 first (detuning baseline, simplest case), then A1
in R1-S2, then A1-S1, then R2-S2 (the interesting case), then I1 only once the
mesh approach is stable. A0 is then repeated in A1, R2 and I1 to complete the
baseline across pits.

---

## 6. Stage S3 — simulation-derived test protocol

The simulation phase must hand the field phase a protocol, not just pictures.

**Metrics carried forward**

| Metric | Role |
|---|---|
| PDR | primary outcome in the field |
| Relative link level (simulated) | predicted ranking, used to shortlist |
| In-situ S11 | diagnosis when a candidate underperforms |
| RSSI, SNR | field observables |
| Energy per successful packet | battery consequence |

**Receiver positions.** Above the lid at a fixed set of heights and lateral
offsets, identical for every candidate: propose 1 m, 3 m and 8 m above grade,
each at centre and at two lateral offsets. These map onto the B1 position matrix.

**Bandwidth of the test.** Every candidate measured at 865, 866 and 867 MHz, in
that order, at the fixture position.

**Duty-cycle budget.** 1 % duty cycle in 865–867 MHz allows roughly 360–600
packets per hour in total at SF9 / 125 kHz. With five antenna states and 30
packets per state, only 2–4 complete evaluations are possible per hour. The
protocol must be sized to this from the start.

**What simulation cannot provide, and must be measured.** Lid seams and joint
gaps, moisture ingress and its change over time, cable dressing, installation
tolerance, and the true material properties. These are recorded as measurement
tasks, not modelling tasks.

---

## 7. Experiment matrix

One variable per row. Rows 1–7 are simulation; rows 8–9 are field.

| # | Comparison | Variable isolated | Stage |
|---|---|---|---|
| 1 | A0 free space vs A0 in R1/A1/R2/I1 | cavity detuning | S2 |
| 2 | A0 vs A1 in each pit | directivity | S2 |
| 3 | A1 vs A2 in each pit | polarisation | S2 |
| 4 | A1 vs A4 in R1 | matching versus pattern | S2 |
| 5 | R2-01 vs R2-04, same antenna | cost of the metal plate | S2 |
| 6 | R1-S1/S2/S3/C1, same antenna | medium sensitivity | S2 |
| 7 | 865 vs 866 vs 867, same antenna | in-band behaviour | S1 + S2 |
| 8 | fixed state vs ESPAR states | pattern reconfiguration | Field |
| 9 | ESPAR fixed vs adaptive | adaptation itself | Field |

---

## 8. Decision gates

Gates are field-phase stopping rules; none binds during simulation.

| Gate | Evaluated after | Rule | Consequence if failed |
|---|---|---|---|
| G1 | In-situ S11 of A0 in all pits | If detuning stays within the radio's tolerance, matching work stops | If not, A4 leads and pattern work pauses |
| G2 | A1 vs A2 | If no measurable difference in link level or null depth | CP leaves the Phase A design space |
| G3 | A3 fixed vs adaptive | Adaptation must beat the best fixed state by more than run-to-run variance | Phase A targets the antenna, not control |
| G4 | Before A5 is built | Only if pattern is proven to matter and A3 resolution is the limitation | Array is not built |

---

## 9. Work breakdown

| ID | Work | Deliverable | Depends on |
|---|---|---|---|
| S1.0 | Model A0 from datasheet geometry | free-space S11/pattern reference | — |
| S1.1 | Design A1 LP patch at 865 MHz on FR4 | dimensions, S11, pattern | S1.0 |
| S1.2 | Design A2 CP patch, same substrate and ground | dimensions, S11, axial ratio | S1.1 |
| S1.3 | Frequency sweep 840–890 MHz for A1/A2 | S11 curves, bandwidth | S1.1, S1.2 |
| S1.4 | Ideal-substrate upper-bound variants | comparison table | S1.1 |
| S2.0 | Demonstrated Palace solve on trivial geometry (cavity or free space) | one completed run with extractable output | — |
| S2.1 | Scene → Palace model pipeline (BREP + gmsh mesh + config) | one pit meshed and solved | S2.0 |
| S2.2 | R1-S2 mesh-convergence study | convergence report | S2.1 |
| S2.3 | A1 in R1, A1, R2, I1 | in-situ S11, escape-path gain | S2.2 |
| S2.4 | A2 in the same environments | comparison against A1 | S2.3 |
| S2.5 | A0 in all environments | detuning baseline | S2.2 |
| S3.1 | Shortlist and predicted ranking | 2–3 candidates with effect sizes | S2.3, S2.4 |
| S3.2 | Measurement protocol | protocol document | S3.1 |
| A.0 | Align the model reference frequency to 865 MHz | `project_config` and databases updated | — |

---

## 10. Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Full-wave solver unavailable | S2 collapses | **Resolved**: Palace 0.18.1, openEMS 0.37 and gmsh 4.13.1 all verified in the container. Remaining risk is the hand-built openEMS binary breaking on a container upgrade |
| Palace pipeline complexity (port setup, absorbing boundary, mesh regions) | setup errors surface late | build one reference case end to end before batching the matrix |
| Antenna Toolbox cannot reproduce our pit materials | S2 incomplete | Palace model built from the scene struct, not from toolbox extensions |
| FR4 loss masks A1/A2 differences | wrong conclusion at Gate 2 | simulate ideal-substrate variants as an upper bound |
| Cavity detuning shifts the pattern | misleading gain comparisons | report in-situ S11 alongside every gain figure |
| I1 mesh too large | long runs, poor convergence | graded mesh, symmetry, reduced domain; I1 last |
| Duty cycle limits field trials | too few evaluations per session | size the protocol to ~2–4 evaluations per hour |

---

## 11. What this plan deliberately does not do

- It does not design the ESPAR, the Butler array or the active array.
- It does not specify fabrication, connectors or enclosures.
- It does not assume a VNA will be available.
- It does not claim any simulation result yet: everything above is intended work.
