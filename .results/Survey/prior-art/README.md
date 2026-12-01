# Piezo through-metal link for a sealed 6-inch water-meter lid

**Created:** 2026-11-20
**Location:** `Context/Lit-review/.model/piezo-through-metal-lid-2026/`
**Scope:** piezoelectric/acoustic through-metal data and power links; 6-inch steel lid; water-meter lid integration; outside LoRa relay.
**Status:** corpus/prior-art screen; **not legal advice**; not an exhaustive patentability or FTO opinion.

---

## Bottom line

The **generic piezo through-metal data/power link is not novel**. The foundational
US patent is **US5982297A** (Welle / Aerospace, 1997, **expired 2017**), and the
field has later patents (UTWC, full-duplex, OFDM, curved-wall, tapping, transducer
mounting), technical reports (RPI, ORNL), and commercial activity (TDK ADL,
Varuni Systems). The counted peer-reviewed corpus is thin: **one** open IEEE TAP
paper (Piezo-Antenna, 2025) reporting a 100 kbps bench/model link.

There is **no water-meter piezo through-lid product** and no single reference found
for a **6-inch steel water-meter lid + piezo power/data + outside LoRa relay**.
That is an **integration gap**, not a new link physics. The commercial water-meter
market currently solves the metal-lid problem by **drilling a hole and fitting a
through-the-lid RF antenna** (Aclara, Mueller; US10749241B2). The piezo route is
differentiated by keeping the lid unpenetrated.

**Do not claim the generic piezo link.** A narrow claim would have to focus on the
6-inch lid transducer mount/seal, thick-wall channel equalisation, power/data
protocol, outside LoRa packaging and water-meter integration. Obviousness/FTO risk
is high; see `NOVELTY.md`.

---

## Files

| File | Contents |
|---|---|
| `MANIFEST.md` | Screening rules, counted/grey/patent/commercial buckets, access log summary, exclusions, policy |
| `papers/` | 1 counted peer-reviewed paper (Piezo-Antenna, IEEE TAP 2025) |
| `REVIEW.md` | Technical literature review and what it does/does not establish |
| `SIMULATION-REVIEW.md` | Simulation-specific review: 2D axisymmetric/3D FEM, exact electrodes, receiver loads, PML, validation, and the gap for 5.28 MHz/3 mm and 6 mm lids |
| `simulation/` | Local full text and access notes for the simulation review |
| `PRIOR-ART.md` | Patent/commercial search, patent table, feature matrix, closest-reference analysis |
| `NOVELTY.md` | Feature-by-feature novelty/obviousness assessment and FTO note |
| `FEASIBILITY-2026-11-20.md` | 6-inch steel feasibility, link budget, test plan, negative findings |
| `patents/` | 17 patent HTML/PDF records and per-patent notes for the closest references |
| `00-normative-grey/` | RPI thesis and ORNL through-wall reports (grey, not peer-reviewed) |
| `commercial/` | TDK ADL and Varuni Systems pages |
| `water-meter/` | Aclara and Mueller through-the-lid antenna documents |
| `_rejected/` | MDPI context papers excluded by publisher policy, with reasons |
| `metadata/` | Access-blocked/paywalled source metadata |
| `access-log.md` | Exact download outcomes |
| `search-log.md` | Queries and search results |
| `3D viewer` | `Test-Runs/PIEZO-ANTENNA-VIEWER/index.html` — exploded construction/free-cam viewer |

---

## What the system would look like

1. A piezo transducer bonded or dry-coupled to the **inside** face of the 6-inch lid.
2. A matching transducer on the **outside** face.
3. Acoustic power/data through the steel; no hole.
4. An outside tag with a **LoRa radio** (or backscatter modulator) and antenna.
5. A standard LoRa receiver a few feet away.
6. A lid/transducer mount that survives water, corrosion, pavers and service.

The link is **acoustic**, so it is not a WPC radio transmitter; the outside LoRa
hop still needs ETA, and a water meter still needs BIS IS 779/QCO and Legal
Metrology model approval/verification if used for billing. Those are separate from
this corpus.
