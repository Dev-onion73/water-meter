# Forensic progression report — water-meter through-lid telemetry

**Compiled:** 2026-11-30
**Method:** filesystem mtimes, `git log`, dated document headers, session handovers,
and artefact counts. Every date below is sourced, not recalled.
**Evidence bundle:** `evidence/` in this directory.
**Scope:** project inception (2026-09-05) to the present working tree.

---

## 0. The one-paragraph summary

The project began as **"design a better LoRa antenna for a buried water-meter pit"**
and ended as **"build a surface-mounted tag that crosses a 6 mm steel lid acoustically
and talks LoRa outward."** Four architecture pivots drove that change, and each pivot
was forced by a measured result rather than a preference. Between those pivots the
project produced a large amount of validated machinery — 207 meshes, 1,215 result
files, 239 documents — and one number that has never been obtained: a bench
measurement of anything.

---

## 1. Chronology at a glance

```
2026-09-05  ── Lit review opens (11 PDFs, LPWAN / underground / soil)
2026-09-21  ── second corpus wave (beam-steering, smart antennas)
                    │
2026-11-05  ── tooling foundation: openEMS API notes, pit internals,
                    │   simulation decisions, environment-verified
2026-11-06  ── S1 CLOSED: antenna candidates
                    │   A1-diy 8.59 dBi, +6.3 dB over A0 whip
2026-11-07  ── S2 opens: pit geometry, moisture scenarios, cavity resonance
2026-11-09  ── S2 answer: R1 pit penalty −11.7 dB (cavity-averaged)
                    │   ⚠ port defect: antenna S11 in pit never obtained
2026-11-10  ── first commit "Phase-1-in-simulation-sample"
                    │   Palace tier A/B/C runs, 34 probe scripts, mesh audits
2026-11-11  ── passive backscatter relay evaluated → REJECTED (prior art)
2026-11-12  ── efficiency report: in-pit 11.36 %, free space 90.97 %
2026-11-13..18 ── Full-Pit campaigns: 720 meshes @433, 433-vs-865 comparison
                    │   ⚠ vacuum-material bug and non-converged solves found
2026-11-17  ── session handover: "do not quote 82.85 %"
                    │
2026-11-20  ── PIVOT 1: piezo through-metal link proposed (PLAN.md)
                    │   piezo corpus opens (17 patents, 1 paper)
2026-11-22..24 ── 2D axisymmetric piezo stack; FreeFEM; Palace; fullstack gates
2026-11-23  ── PIVOT 2: lid redefined — KSP600/600 tray, not a 6-inch plate
                    │   PIVOT 3: metal lid dominates → 10 kHz benders
2026-11-25  ── 3D sandbox: hex mesh, exact electrodes, reciprocity proven
                    │   convergence fails (+48822 %) → diagnosed as picket fence
2026-11-26..28 ── band-averaged observable; Q measurement kit; system budgets
2026-11-29  ── antenna-over-plate openEMS sweep (12 runs)
                    │
2026-11-30  ── PIVOT 4: hybrid tag architecture consolidated
                    │   LID-PALACE built (Palace blocked: no steel surfaces)
                    │   efficiency reproduced; elevation pattern measured
                    │   hybrid-tag-rx prior-art corpus opened
                    │   THIS REPORT
```

---

## 2. Stage-by-stage, with evidence

### Stage 0 — Literature and question framing (2026-09-05 → 2026-09-21)

| date | artefact | what it fixed |
|---|---|---|
| 09-05 | 11 PDFs in `Context/Lit-review/` | LPWAN, underground propagation, soil sensing, concrete transparency |
| 09-06 | 15 more in `LP-Radio-Literatures/` | LoRa/LPWAN technology reviews, mining IoT |
| 09-21 | `Beam-steering-and-smart-antenna-Lit/` | soil wireless, buried magnetoelectric antennas, beamforming |

**What this established:** the problem space is *underground-to-aboveground LoRa*, and
the literature gap is Indian water-meter pits specifically. This survives to the present
day — `Pit-environment-literature-review.md` (11-07) still says no peer-reviewed survey
of water-meter pits exists.

### Stage 1 — Tooling and environment (2026-11-05)

`Context/model-context/` four documents in one day: `openems-api-notes.md`,
`pit-model-internals.md`, `simulation-decisions.md`, `environment-verified.md`.

**Significance:** this is where the solver stack was chosen — MATLAAB R2026b + openEMS
+ Palace + gprMax + FreeFEM. It also records the *first* hard-won lessons (the lumped-port
misreporting, the `-config` flag being positional for Palace).

### Stage 2 — S1: antenna design, closed (2026-11-06)

`Context/Antenna/S1-closure.md`. Result:

| antenna | efficiency | gain |
|---|---:|---:|
| A0 commercial whip | 100 % | +2.09 dBi |
| A1 patch, solid 1.6 mm FR4 | **11.2 %** | −3.26 dBi |
| A1-real-tuned, 0.8 mm FR4 over 9.2 mm air | 93.4 % | 8.42 dBi |
| A1-diy copper tape on 10 mm foam | 96.4 % | **8.59 dBi** |

**The S1 finding that echoes through the whole project:** dielectric *placement*, not
material choice, decides performance. Solid FR4 costs 9.46 dB. This exact mechanism
returns in Stage 8 as the "1.3 dB vs 10 dB" dielectric-fill question for the lid.

### Stage 3 — S2: the pit environment (2026-11-07 → 2026-11-09)

Four pit archetypes built and volume-audited (R1, R2, A1, I1); three moisture scenarios
(C-D dry, C-N normal, C-W wet); cavity resonance validated against Palace to 1–5 ppm.

**S2 answer (2026-11-09):** the R1 pit costs **−11.7 dB** cavity-averaged at 865 MHz,
−18.1 dB at the antenna position. Field is redistributed into standing waves, so a single
penalty number is not well defined.

**The blocker that ended this branch:** the antenna-coupled S11 could never be obtained.
The feed is a probe-fed patch modelled as a series element, and every solver models ports
as planar cross-sections. `Context/README.md` §8 states it plainly — *"The single blocker
is the feed."*

### Stage 4 — Solver campaigns and the bug discoveries (2026-11-10 → 2026-11-18)

This is the largest stage by volume and the most bruising.

| campaign | scale | outcome |
|---|---|---|
| Palace tier A/B/C (R1) | 34 `probe_api*.m` scripts, mesh audits | convergence tiers established |
| Full-Pit-Run-433 | **720 meshes**, 47 GB, 22+ solves | converged subset usable |
| Full-Pit-Run-865 | 43 solves | comparison track |
| Metal-Lid-433 / 865 | 12 matched pairs | metal lid vs concrete cover |
| COMPARISON-433-vs-865 | 41 matched cases | 865 better on η_rad by 1.33 dB mean |

**Two invalidating bugs found in this window**, both recorded in the 11-17 session
handover (`Context/.session/2026-11-17-full-pit-433-solve/`):

1. **The "82.85 % in-pit efficiency" was a vacuum-box result.** The config assigned
   vacuum (εr 1, σ 0) to soil and all three concrete volumes. Verified against the mesh's
   own `$PhysicalNames`.
2. **The 865 MHz position sweep was never converged.** All 7 cases exhausted
   `MaxIts=1000`. The quotable 17.02 % at z=0400 is one of them.

The handover's own verdict on the derivations, which is unusually honest and worth
preserving: *"The underlying Palace measurements are sound. The derivations from them
have a poor record."*

**Also in this window (2026-11-11):** the passive backscatter relay was evaluated and
**rejected on prior art** — US11271324B2 (BT), WO2026025138A1 (Landis+Gyr), Talla 2017.
This is the project's first prior-art-driven architecture kill.

### Stage 5 — PIVOT 1: the piezo through-metal link (2026-11-20)

`Test-Runs/PIEZO-SIMULATION/PLAN.md`. The reasoning: the lid is a Faraday cage, so the
radio must live outside it, and the only way through 6 mm of steel without a hole is
sound.

Same day: `Context/Lit-review/.model/piezo-through-metal-lid-2026/` opens — **17 patents,
1 peer-reviewed paper, 3 grey documents, 2 commercial sources.** Verdict: the generic
piezo through-metal link is **not novel** (Welle US5982297A, expired 2017).

**This is the moment the project's centre of gravity moved from RF to acoustics.**

### Stage 6 — PIVOT 2 and 3: lid redefinition and the 10 kHz decision (2026-11-23)

`LID-DEFINITION.md` corrected a major geometry error: the product is a **Kent Solo Paver
KSP600/600/80 recessed tray**, not a "152 mm solid steel plate." It explicitly supersedes
the earlier `1020 × 550 mm, 6 mm mild-steel plate` assumption.

`PLAN.md` case A then fixed the transducer: Robu buzzers, **10 kHz**, 0.42 mm brass,
8 nF, 30 Vpp. The `3D-STATUS.md` and `6MM-RANKING.md` documents show why this mattered —
the earlier work had been running at **4.70 MHz and 1.85 MHz**, both physically
impossible for these parts.

`6MM-RANKING.md` also records an important negative: the 35/50 mm buzzers are **bending
mode, not thickness mode**, and cannot be ranked with the thickness-mode proxies.

### Stage 7 — 3D piezo machinery (2026-11-24 → 2026-11-28)

Two parallel routes were built:

| route | approach | outcome |
|---|---|---|
| `fullstack/` (parent) | 2D modal interface reduction | 2D exact to +0.134 %; **3D fails** — −85 % vs 2D, not self-consistent |
| `3d-sandbox/` | PZT directly in the 3D hex mesh | mesh + elastic gates pass; piezo gates mostly pass |

The sandbox's real achievements, all reproducible:

- conforming bond by construction (49/49 shared nodes)
- exact equipotential electrodes, no penalty
- reciprocity exact to **3.6 × 10⁻¹⁷**
- passivity `Re(Zin) > 0`
- 8 bugs found and documented in `CONVERGENCE.md` and `P4-P5-STATUS.md`

**The convergence crisis and its diagnosis.** `V2(n=60) = 3.397e-07` vs
`V2(n=120) = 1.662e-04` — a **+48,822 %** change. Diagnosis: the 600 mm plate has
**185 flexural modes below 10 kHz** with 43 Hz local spacing; at Q = 500 the half-power
bandwidth (20 Hz) is narrower than the mode spacing, so the response is a **picket fence**
and a point value measures "how close 10 kHz is to mode #k of this particular mesh."
The fix was a **band-averaged observable**, not a finer mesh.

The result was then given three Q values rather than one, because Q was assumed:

| Q | ⟨IL⟩ dB | spread across band |
|---:|---:|---:|
| 500 | 53.8 | 254× |
| 100 | 56.8 | 21.7× |
| 30 | 62.4 | 4.5× |

### Stage 8 — The tag, and PIVOT 4 (2026-11-29 → 2026-11-30)

On 11-29 the work moved to the **surface-mounted tag**: a 133 mm printed dipole flush
with the paving, the tray floor as a passive reflector. Twelve openEMS runs.

On 11-30 (this session) the numbers were re-verified against the artefacts:

| claim | status after check |
|---|---|
| antenna efficiency 99.4 % | **reproduced** — 99.92 % free space, 99.45 % over plate, matched-mesh pairs now archived |
| reflector gain +4 to +5 dB | **measured** — +5.94 dBi at horizon, +11.90 dBi peak at 66° elevation |
| dielectric fill costs 10 dB | **refuted** — measured 1.3 dB (air gap 11.90 dBi vs εr 3 10.58 dBi) |
| piezo IL 35.5 dB | **band-dependent** — reproduces exactly as 30.93 dB over 9.5–10.5 kHz |
| piezo plate size | **wrong in every archive** — all use 240 mm; 600 mm is 15 dB worse |
| "30 Vpp" drive | **15× mislabelled** — `vin=1.0` means 2 Vpp |
| cold-wake tag | **not viable** — 168 s to accumulate handshake energy on the real lid |

Also on 11-30: `LID-PALACE/` was built (1.45 M cells) and **Palace failed** —
`Unknown impedance boundary attributes!` because the mesh has no tagged steel↔air
surfaces. And `Context/Lit-review/.model/hybrid-tag-rx-2026/` opened, finding that
the tag architecture is **already published** (Schaechtle et al., *Sensors* 2026).

---

## 3. The four pivots, and what forced each

| # | pivot | forced by | evidence |
|---|---|---|---|
| 1 | RF in pit → **acoustic through lid** | the lid is a Faraday cage (−3539 dB at 865 MHz) | closed-form skin depth; `CONTEXT.md` |
| 2 | "6-inch plate" → **KSP600 recessed tray** | datasheet read properly | `LID-DEFINITION.md` |
| 3 | thickness mode (MHz) → **10 kHz benders** | the actual purchasable parts | `PLAN.md`, `3D-STATUS.md` |
| 4 | piezo link → **hybrid tag** (acoustic in, LoRa out) | the tag is the only place the RF budget closes | `CONTEXT.md`, this session |

**Observation:** every pivot was a *correction of an inherited assumption*, not a new
idea. The 6-inch plate was never real; the MHz operating point was never purchasable;
the "82.85 %" was a vacuum box. The project's progress has been substantially
**subtractive** — removing wrong numbers — and that is a legitimate form of progress
but it is not the kind that produces a deliverable on its own.

---

## 4. Where the project actually stands

### What is solid

| item | value | confidence |
|---|---|---|
| 6 mm 316L is RF-opaque | −3539 dB (407 skin depths) | **high** — closed form |
| 6 mm 316L is acoustically transparent | 0.004 dB mass law | **high** — closed form |
| Antenna efficiency | 99.9 % | **high** — reproduced, archived |
| Elevation pattern | +5.94 dBi horizon, +11.9 peak | **high** — measured |
| Impedance / mismatch | 100 + 7.4j Ω, 0.52 dB | **high** — mesh-stable |
| Dielectric fill penalty | 1.3 dB | **medium** — one pair of runs |
| Tag energy budget | 207–551 mAh/10 yr by SF | **medium** — arithmetic on assumed currents |
| Pit-side budget | 1.5 mW avg, 0.4 mAh piezo | **high** — arithmetic |

### What is not solid

| item | problem |
|---|---|
| **Piezo forward link** | not converged (+190 % at n=96); every archive uses a 240 mm coupon, 15 dB optimistic |
| **Piezo IL quoted as 35.5 dB** | band-dependent (30.9 / 35.5 / 45.8 / 62.4 across bands and plate sizes) |
| **Any "30 Vpp" result** | 15× mislabelled; the archives are 2 Vpp |
| **Cold-wake tag** | 168 s to handshake; not viable as designed |
| **LoRa range** | free-space ceiling only; realistic 300–600 m at SF10 with clutter |
| **Palace lid solve** | blocked — no tagged steel surfaces |
| **Any bench measurement** | **none. Zero. In the entire project.** |

### The three structural blockages

1. **The port problem (RF).** Never solved. Probe-fed patch cannot be ported in a
   volume; the identified fix (coax + WavePort + graded mesh) was never implemented.
2. **The convergence problem (piezo).** Diagnosed correctly (picket fence) but the
   converged band average was never run — only 9 sample points on a 185-mode band.
3. **The measurement problem (everything).** No S21, no measured Q, no bonded coupon,
   no field trial. TRL 3 requires experimental demonstration; the project has none.

---

## 5. Volumetrics, for perspective

| item | count / size |
|---|---:|
| repository total | **41 GB** |
| Antenna-Modelling | 29 GB |
| Test-Runs | 12 GB |
| Context (docs + corpora) | 370 MB |
| Pit-Modelling | 100 MB |
| `.msh` meshes (tracked tree) | 207 |
| JSON result files | 1,215 |
| Markdown documents | 239 |
| Python scripts | 120 |
| MATLAB / FreeFEM sources | 247 |
| git commits | **3** |
| tracked files in `Test-Runs/` | **0** |

**Two observations that matter more than the rest of this table:**

- **41 GB of work, 3 commits.** All of `Test-Runs/` (12 GB) is untracked.
  `Context/hybrid-tag-system/` is untracked. The most recent commit is 2026-11-10 —
  twenty days and four pivots ago.
- **1,215 result files, 0 measurements.** Every number is simulated.

---

## 6. The through-line

Strip away the pivots and one question has been asked since 2026-09-05:

> *How does a LoRa signal get out of a sealed steel water-meter lid?*

| stage | proposed answer | status |
|---|---|---|
| S1/S2 | better antenna in the pit | penalty −11.7 dB; port blocked |
| 11-11 | passive backscatter relay | rejected on prior art |
| 11-20 | piezo through-metal link | not novel; link unmeasured |
| 11-23 | same, at 10 kHz on the KSP tray | machinery built; not converged |
| 11-30 | hybrid tag: acoustic in, LoRa out, from the paving surface | architecture published by others; **numbers still missing** |

The project has converged on the right architecture — a surface tag is the only place
the RF budget closes and the only place the lid is not an obstacle. What it has not done
is measure anything, and every remaining uncertainty reduces to that.

---

## 7. If this were handed to a new engineer tomorrow

The three things to do, in order, and why:

1. **Bonded-coupon S21 with a measured Q, on 6 mm 316L, at 10 kHz and at ~1 MHz.**
   Collapses the piezo uncertainty from ±10 dB to ±2 dB and simultaneously answers the
   carrier-frequency question that four documents have argued about without data.
2. **Commit the tree.** 41 GB unversioned is a single-disk-failure from gone.
3. **Run the band average properly** — 41 points, n = 48/64/96. The machinery exists;
   only the sample count was too low.

Everything else — the patent question, the range number, the cold-wake redesign — is
downstream of those three and cannot be settled without them.

---

## 8. Contents of this directory

```
Context/progression-map/
├── PROGRESSION.md          this file
├── TIMELINE.csv            machine-readable chronology, one row per dated artefact
├── ARTEFACTS.md            inventory: what exists, where, how big
├── PIVOTS.md               the four pivots, with the forcing evidence
└── evidence/
    ├── 01-git-log.txt              commit history and status
    ├── 02-file-dates.txt           earliest-file chronology
    ├── 03-doc-dates.txt            all dated document headers
    ├── 04-inventory.txt            counts, disk, artefact tallies
    └── 05-pivot-sources.txt        the key quotes from each pivot document
```
