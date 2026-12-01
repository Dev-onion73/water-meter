# Open questions and next steps

Ordered by how much they block. None of these is resolved.

---

## 1. The A1 vs R1 penetration divergence — is it physics or artefact?

**Why it matters.** If real, A1's deeper cavity has a lateral-escape regime that
the flux plane does not see, and `eta_pen` is not a valid penetration metric for
deep pits. If artefact, the metric needs fixing before any report uses it.

**Evidence.** At low positions A1's η_rad/η_pen ratio is 10–566×, versus 1.5× for
R1. Both converge to ~1.5–1.8× near the lid.

**How to settle it.**

1. Read the raw `surface-F.csv` for both pits — the value is signed and the
   magnitude is used. Check for cancellation.
2. Compare the flux plane geometry: R1 plane at z=0.750 m (250 mm above
   ceiling), A1 at z=0.900 m (300 mm above ceiling); R1 plane spans
   2.1 × 1.95 m, A1 1.2 × 1.1 m.
3. Inspect the Paraview fields at a low A1 position to see where the power goes.
4. Consider a second flux plane closer to the lid, or a surface integral over
   the cavity walls, to separate "escaped through the lid" from "absorbed in
   the walls".

**Do not publish the 566× figure until this is resolved.**

---

## 2. Is the 433 MHz band the right choice for India?

**Why it matters.** The entire current campaign is 433 MHz. India's LoRa
allocation is **IN865, 865–867 MHz**.

**Status.** The 433 work is scientifically valid but may not be deployable in
India without justification. The repo's own
`Context/Antenna/Antenna-candidates-revised.md` §7.6 recommends **866 MHz as the
single frequency of record**.

**Options.**

- Keep 433 for physics, replicate a subset at 866 for the India case.
- Or pivot the campaign to 866.

**Note:** the 1 % duty cycle at IN865 is a hard constraint on any field trial
(≈360–600 packets/hour at SF9/125 kHz).

---

## 3. No matched 433-vs-865 comparison exists

**Why it matters.** Every claim about which frequency penetrates better is
currently unsupported. All candidate pairings have at least one broken leg:

| Pair | Problem |
|---|---|
| 433 @ 82.85 % vs 865 @ 17.02 % | vacuum materials vs non-converged |
| 433 @ 6.69 % vs 865 @ 11.51 % | non-converged vs different mesh tier |
| 433 @ 38.29 % vs 865 @ 11.51 % | different meshes, PEC vs copper, no dry/wet sweep at 865 |

**How to settle it.** One matched pair: same pit, same position, same mesh
ladder, same material resolution, same convergence settings, differing only in
frequency. Two solves, ~30 min each.

---

## 4. The 5 non-converged cases

```
r1_c1_ext-c-d_pit-c-d_a1-433_z0200_tierC
r1_c1_ext-c-d_pit-c-n_a1-433_z0200_tierC
r1_c1_ext-c-d_pit-c-n_a1-433_z0300_tierC
r1_c1_ext-c-d_pit-c-w_a1-433_z0200_tierC
a1_c1_ext-c-d_pit-c-d_a1-433_z0000_tierC
```

All were run under `MaxSize=30`. They are queued for automatic retry
(`MAX_ATTEMPTS=2`). If they fail again at `MaxSize=50`, they need a different
mitigation — candidates: raise `MaxIts` above 2000, or accept a looser `Tol`
for those geometries and record it explicitly.

---

## 5. I1 memory is at the edge

I1 projects **18.3 GB**, marginally over the 18 GB gate, against 26 GB
available. No I1 case has been solved yet.

**Watch:** the first I1 solve's `peak_mem_gb`. If it exceeds ~20 GB, the
memories ladder must be re-run for I1 (70 → 80 mm) before committing 270 cases.

---

## 6. Where is the research contribution?

**Unresolved and important.** Every architecture evaluated was either prior art
or physically futile:

| Idea | Verdict |
|---|---|
| Novel antenna | Not novel — scaled A1-Diy |
| Passive backscatter relay | Loses 0.4–16.6 dB in these pits |
| Through-pipe RF | 1439 dB/m below cutoff |
| Beam narrowing / array | R1 at 97 % of its 8.5 dBi ceiling |
| Smaller patch (PTFE) | No in-pit benefit; cavity sets the pattern |
| ESPAR in R1 | Cavity clips it |

**Candidate contributions, in order of defensibility:**

1. **A methods / negative-results paper.** Two prior results in this repo were
   wrong (vacuum materials; non-converged solves) and both were quoted as real.
   A note on how material assignment and convergence silently corrupt
   buried-antenna FEM would be genuinely useful.
2. **The moisture-resolved penetration dataset** — 5 pits × 18 material cases ×
   40 positions, audited and converged. Publish as a dataset.
3. **The cavity-ceiling negative result** — R1 cannot be improved by beam
   shaping, with a closed-form basis (4πA/λ²). Kills a design direction cheaply.
4. **The India geometry grounding** — CPWD/DCSEM-derived archetypes with
   resolved materials is unusual in the literature.

**Not a contribution:** another antenna, another repeater, or novely-by-obscurity
in the 433 MHz backscatter gap.

---

## 7. India-specific field data does not exist

Your own `Context/Pit/Pit-environment-literature-review.md` §4 states it plainly:

| Wanted | Found |
|---|---|
| Moisture distribution in Indian water-meter pits | nothing peer-reviewed, open |
| Standing-water frequency in Indian pits | consumer/utility web pages only |
| Concrete ε/σ at 865 MHz in situ | nothing at this frequency |
| Chamber RH/temperature | tunnel studies only |

The three moisture scenarios remain **project-selected, mechanism supported,
magnitudes unmeasured**. One instrumented pit through one monsoon cycle would
convert that into measured precedent — and would be the most defensible novel
contribution available to this project.

---

## 8. Lid-mounted antenna never modelled

**Why it matters.** The highest-value untested architecture. Removing the pit
path entirely is the only option that does not pay a second hop or fight the
cavity ceiling.

**Evidence supporting it.** The cover costs only 0.3–6.3 dB (75 mm of M30),
so a lid-mounted antenna should land near 2 dB penalty instead of 3–19 dB.

**Cost:** one solve on the existing harness.
