# S1 closure — antenna candidates

Closed 2026-11-06. S1 = free-space design and comparison of candidate antennas at
865–867 MHz. This document is the S1 output: what was tested, what was learned,
and what enters S2.

Companions: `Antenna-materials-India-review.md`, `Material-availability-India.md`,
`Beam-steering-feasibility.md`, `../model-context/antenna-simulation-session/log.md`.

---

## 1. Result

| Rank | Candidate | Conductor | Dielectric in the gap | S11 @865 | BW | Eff | Gain |
|---|---|---|---|---|---|---|---|
| — | A0 (reference whip) | PEC | air | −21.2 dB | — | 100 % | 2.09 dBi |
| 1 | **A1-real-tuned** | **copper** | **0.8 mm FR4 + 9.2 mm air** | **−13.5 dB** | **20.0 MHz** | **93.4 %** | **8.42 dBi** |
| 2 | A1-diy | copper tape | 10 mm foam | −13.0 dB | 20.0 MHz | 96.4 % | 8.59 dBi |
| 3 | A1-real | copper | air + 4 posts | −15.0 dB | 22.5 MHz | 98.3 % | 8.69 dBi |
| 4 | A1-stands | PEC | air + 4 posts | −14.2 dB | 17.5 MHz | 99.8 % | 8.76 dBi |
| 5 | A1-air | PEC | air, no carrier | −14.8 dB | 17.5 MHz | 100 % | 8.78 dBi |
| 6 | A1-foam | PEC | 10 mm foam | −7.0 dB | 15.0 MHz | 98.5 % | 8.61 dBi |
| 7 | A1-ideal | PEC | 1.6 mm lossless | −1.5 dB | — | 100 % | 6.27 dBi |
| 8 | A1-insulator | PEC | 10 mm PTFE | −0.2 dB | — | 100 % | 5.68 dBi |
| 9 | A1-32 | PEC | 3.2 mm FR4 | −3.8 dB | — | 18.4 % | −1.09 dBi |
| 10 | A1 | PEC | 1.6 mm FR4 | −18.1 dB | 15.0 MHz | 11.2 % | −3.26 dBi |

**S1 output antenna: `A1-real-tuned`** — copper on a 0.8 mm FR4 carrier over a
9.2 mm air gap, 155.4 × 100 mm patch, 300 × 250 mm ground, probe fed 27.97 mm from
centre. **+6.3 dB over the commercial whip**, 20 MHz bandwidth, 93.4 % efficient,
built from ₹180–345 of Indian-market materials.

**DIY fallback: `A1-diy`** — copper tape on 10 mm foam, no PCB. 96.4 %, 8.59 dBi.

---

## 2. What S1 established

1. **The dielectric placement is the whole problem.** Solid 1.6 mm FR4 costs
   **9.46 dB**; the same patch with air in the gap returns 100 %. Geometry was
   never at fault — `A1-ideal` proved that by reaching 6.27 dBi at the same
   dimensions.
2. **Conductor choice is irrelevant here.** Copper costs 0.07 dB, brass 0.04 dB
   against PEC. No metal upgrade recovers the dielectric loss.
3. **The carrier must be designed in.** A 0.8 mm FR4 carrier costs 0.5 dB and
   detunes 17.5 MHz — eight times the operating band. It cannot be added later.
4. **Match and bandwidth are now closed.** A tuner bug (handle aliasing) had
   previously hidden the best design point; after fixing it, A1 moved from
   −10.7 dB / 8.8 MHz to −18.1 dB / 15 MHz.
5. **Mutual coupling is real.** A 2-element array at 0.5 λ loses 1.36 dB against
   the ideal array factor; 4 elements lose 2.72 dB.

---

## 3. Material set and layering ideology

```
        copper patch (35 µm)
   ┌─────────────────────────┐
   │ 0.8 mm FR4 carrier      │  ← holds the metal, 8 % of the gap
   ├─────────────────────────┤
   │                         │
   │   9.2 mm air            │  ← the dielectric that matters
   │   (nylon standoffs)     │
   │                         │
   ├─────────────────────────┤
   │ copper ground (35 µm)   │  ← 300 × 250 mm
   │ 1.6 mm FR4              │
   └─────────────────────────┘
```

Rule adopted: **the cavity dielectric must be air (or foam); the carrier is a
thin board, not a slab.** Every high-efficiency FR4 result in the reputable
literature follows this pattern — URSI 2024 reports 96.8 % for a 0.8 mm FR4 CPW
antenna; Positano 2024 reports 87.9 % at 868 MHz on 0.8 mm FR4 over a 13.4 mm air
gap.

---

## 4. Availability

Full list in `Material-availability-India.md`. Summary:

- 0.8 mm FR4 CCL is stocked in India (Indian Laminates, Amazon.in, IndiaMART).
- M3 × 10 mm nylon standoffs ₹32–55 per pack of 10.
- SMA edge connectors ₹20–45.
- 10 mm XPS foam available.
- Everything in `A1-real-tuned` is purchasable at hobby quantity; nothing is
  import-only.

**Sensitivity for hand builds:** ±1 mm of patch length moves resonance ~5–10 MHz;
foam εr spread of ±0.03 moves it ~10 MHz; a 2 mm gap error costs several dB of
match. A DIY build needs a trimming step and an S11 measurement.

---

## 5. Beam steering

Full study in `Beam-steering-feasibility.md`. Conclusion: **not now.**

- With the 25° HPBW element, useful scan is only **±10°**; at 30° the array loses
  more than it gains (−8 dBi for 2 elements).
- A 4-element array does not fit the 550 mm pit width.
- ESPAR is the right topology for a single-RF-path SX1262 and has a reputable
  87.9 % measured precedent at 868 MHz — but its benefit inside a 3.5 × 1.6 ×
  1.6 λ cavity is unknown.
- **Carry the fixed patch into S2; revisit steering only if S2 shows directional
  sensitivity.**

---

## 6. Gates and open items

**Blocking S2:** V13 — Palace has still never solved a problem on this machine.
The binary works inside `debian-workstation`; the trivial cavity solve has not
been run. S2.0 must complete before the exporter.

**Open technical items:**
1. Carrier modelled as an effective medium (εr 1.066) — a discrete 0.8 mm layer
   needs openEMS.
2. FR4 εr/tanδ never measured for an actual Indian batch; 4.4 vs 4.8 is unresolved.
3. Tolerances and mutual coupling modelled, not measured.
4. Foam εr is a book value (1.05); XPS varies with density.

**Recommended next steps, in order:**
1. **V13** — trivial Palace cavity, then the box-BREP exporter.
2. **S2** — R1-S2 → A1-real-tuned → R2-S2 → I1.
3. Revisit beam steering only if S2 shows nulls that a steered pattern could avoid.

---

## 7. One-paragraph summary

A patch antenna on a solid FR4 slab loses 9.46 dB and is not viable. The same
patch, built as copper on a thin FR4 carrier suspended 9–10 mm above its ground,
reaches 93.4 % efficiency and 8.42 dBi at 865 MHz — 6.3 dB better than the
commercial whip — from a bill of materials that costs under ₹350 in India. The
remaining work is not antenna design but environment: the pit will detune and
reshape this antenna, and that can only be answered with a validated 3D solver.
