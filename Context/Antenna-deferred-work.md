# Deferred Work Register — Antenna Programme

Items deliberately postponed so they do not leak into the current phase. Each
entry records why it is deferred, what triggers it, and what decision it will
inform when it comes back.

Companion documents:

- `Context/Antenna-simulation-plan.md` — the active plan.
- `Context/Antenna-candidates-revised.md` — candidate revision and rationale.
- `Context/.dump/Antenna-research-approach.md` — original research plan.

**Rule for using this file.** A deferred item is not forgotten and not rejected.
It is parked with an explicit trigger. When the trigger event happens, the item
moves into the active plan with its inputs already listed here.

---

## 1. Current phase boundary

| In scope now | Out of scope now |
|---|---|
| Antenna design and matching in simulation | Fabrication of any antenna |
| In-pit full-wave modelling | Any VNA or S11 measurement |
| Candidate comparison on simulated metrics | Physical mounting hardware |
| Protocol design for the field campaign | Field trials and packet statistics |
| Fixed candidates A0, A1, A2, A4 spec | ESPAR, arrays |

Field-phase items are listed below. Each has a trigger rather than a date,
because the phase transition is defined by results, not by calendar.

---

## 2. Register

### D1 — Fabrication route and physical build

| Field | Entry |
|---|---|
| Status | Deferred (physical). Design-level decision already taken |
| Decision already made | Designs start on the default substrate, FR4 1.6 mm |
| Why deferred | It is a build activity; nothing in simulation needs a physical board |
| Trigger to revisit | When a candidate shortlist exists and hardware is to be ordered |
| Decision it informs | Substrate, tolerance, whether A1 and A2 can share a fabrication route |
| Inputs needed | Available mill/etch/PCB-house route, copper-clad stock, achievable tolerance, turnaround |
| Done looks like | Two patches (A1, A2) in hand, measured to be within tolerance of the design |

Note: the substrate choice affects measured efficiency by roughly 2–4 dB on FR4
versus a low-loss laminate. If A1 and A2 are built on different substrates, the
LP/CP comparison is confounded. That is a build-phase constraint to honour.

### D2 — VNA and S11 measurement

| Field | Entry |
|---|---|
| Status | Deferred |
| Why deferred | Final in-field question; the current phase has no hardware to measure |
| Trigger to revisit | First field session, or as soon as an antenna exists physically |
| Decision it informs | Gate G1: is cavity detuning the limiting mechanism, or is pattern? |
| Inputs needed | Instrument model, calibration kit, portability to the pit |
| Done looks like | In-situ S11 curves for A0 in all four pits and both R2 lid states |

Without this item, G1 cannot be evaluated and the candidate ordering falls back
to link metrics alone. That consequence is accepted for now, not ignored.

### D3 — Mounting repeatability and jigs

| Field | Entry |
|---|---|
| Status | Deferred |
| Why deferred | Simulation phase; no physical placement is being performed |
| Known constraint | A jig is **not feasible** for the real pits. Do not plan around one |
| Established intent | Antenna sits inside the pit; cable routed through the pit by any means |
| Trigger to revisit | First field session |
| Decision it informs | Whether candidates can be compared at all, or whether position variance dominates |
| Inputs needed | How the antenna will be held in place, position recording method, cable dressing convention |
| Done looks like | A documented, repeatable position and orientation per pit, recorded for every trial |

Relevant scale: λ/4 at 865 MHz is 86.6 mm, while R1 is only 1.3–1.7 λ across. In
that cavity, a quarter-wavelength of position change moves the antenna through
the standing-wave pattern, so position variance is not a minor error term.

### D4 — ESPAR platform (A3)

| Field | Entry |
|---|---|
| Status | Deferred to a later phase by explicit decision |
| Why deferred | The fixed candidates must be tested against the current pit environments first |
| Trigger to revisit | After A1, A2 and the A4 decision are complete and a baseline exists |
| Decision it informs | Gate G3: does adaptation beat the best fixed state? |
| Inputs needed | Switching mechanism (PIN diode versus varactor), number of states, bias/control board, power budget |
| Done looks like | A platform with repeatable, controllable states, characterised in free space before going into a pit |

Design specification can be written now even though the build is deferred: four
directional states plus one omni, discrete, PIN-switched, footprint around
300 × 300 mm including ground.

### D5 — Butler-fed 2×2 array (A5)

| Field | Entry |
|---|---|
| Status | Deferred and gated |
| Why deferred | It cannot answer a question that A3 has not already answered |
| Trigger to revisit | Only if the ESPAR results show pattern matters *and* its steering resolution is the identified limitation |
| Decision it informs | Whether a true array adds value over a parasitic array at this size |
| Inputs needed | Feed-network design, substrate for the couplers, switching arrangement |
| Done looks like | Four switched beams, characterised for insertion loss and isolation before pit testing |

Size warning: at 865 MHz the network and aperture together are in the 450 mm
class, which is comparable to the R1 cavity and larger than its opening.

### D6 — Active phased array (A6)

| Field | Entry |
|---|---|
| Status | Out of scope for the current programme |
| Why deferred | SX1262 has a single RF path; independent per-element control requires additional RF hardware |
| Trigger to revisit | Post-Phase-B, and only if Phase A identifies phase control as the required degree of freedom |
| Decision it informs | Whether continuous beam control is worth a new RF front-end |
| Inputs needed | Multi-channel coherent TX design, phase/amplitude control, power budget |
| Done looks like | Not defined yet — deliberately |

### D7 — RIS, magnetic induction, LF magnetoelectric

| Field | Entry |
|---|---|
| Status | Rejected for a battery-operated end node |
| Why | Literature verdicts record these as out of scope: RIS needs a surface and alignment, MI needs custom coils and delivers very low data rates, LF ME antennas need exotic materials and provide bps |
| Revisit only if | The fixed and reconfigurable antenna routes both fail to close the link in a pit |
| Decision it informs | Fallback architecture |
| Inputs needed | None at present |

---

## 3. Not deferred — for clarity

These are sometimes mistaken for field items but are active now:

- Choosing the candidate set and its sizes.
- Designing A1 and A2 and evaluating their simulated performance.
- Building the scene-to-solver export path.
- Deciding the frequency of record and the in-band test order.
- Writing the measurement protocol that the field phase will execute.
- Defining the decision gates and their thresholds.

---

## 4. Pending alignment (simulation phase)

Not a deferral, but an open action carried from the earlier phase:

| Item | Current state | Required |
|---|---|---|
| Reference frequency in the pit model | `project_config.m`, `material_database.m` and `soil_database.m` reference 868 MHz | Align to 865 MHz and add the 865/866/867 test set, so modelling and measurement share one number |
| Frequency documentation | Some Context and `docs/` text still says 868 MHz | Update to the 865 MHz reference with the 865–867 band |

This is a one-line change in the configuration plus documentation edits; it does
not alter any geometry. It should be done before S2 results are reported, so
that the reported frequency and the simulated frequency agree.

---

## 5. Re-entry checklist

When a deferred item is picked up:

1. Confirm the trigger condition has actually been met.
2. Re-read the "decision it informs" line and check the decision is still open.
3. Collect the listed inputs before starting; missing inputs usually mean the
   item is not ready.
4. Record the outcome in the active plan, and mark the item closed here.

---

## 6. Summary

| ID | Item | Trigger |
|---|---|---|
| D1 | Fabrication build | Candidate shortlist, hardware ordered |
| D2 | VNA / S11 | First field session |
| D3 | Mounting and position convention | First field session; no jig feasible |
| D4 | ESPAR | After A1/A2/A4 baseline |
| D5 | Butler array | Only if A3 shows resolution is the limitation |
| D6 | Active array | Post-Phase-B |
| D7 | RIS / MI / LF | Only if antenna routes fail |
