# Beam-steering feasibility with patch antennas at 865–867 MHz

Created 2026-11-06. Companion to `S1-closure.md`.
Question: **is a patch-based beam-steering antenna worth pursuing for IN865 LoRa
pit penetration, before committing to S2?**

---

## 1. Method

Two topologies were examined:

1. **Phase-steered linear array** of the realistic element (`A1-real-tuned`,
   155.4 × 100 mm, 8.42 dBi, 25° HPBW), spacing λ/2 = 173 mm.
   - Boresight gain and mutual-coupling penalty from the Antenna Toolbox
     (`scripts/probe_array4.m`).
   - Scan behaviour from the array factor combined with the measured element
     pattern (the toolbox array object's coordinate convention made steered cuts
     unreliable, so the scan law is computed analytically).
2. **ESPAR** — one driven patch with switched parasitic patches, which is what a
   single-RF-path SX1262 can actually drive. Assessed against the measured
   literature precedent (Positano et al., *Front. Antennas Propag.* 2024:
   4-beam ESPAR at 868 MHz, **87.9 % measured total efficiency**).

---

## 2. Array gain including mutual coupling

| Configuration | Ideal gain | Toolbox gain | Coupling penalty |
|---|---|---|---|
| Single element | 8.42 dBi | **8.42 dBi** | — |
| 2 elements, 0.5 λ | 11.43 dBi | **10.07 dBi** | **−1.36 dB** |
| 4 elements, 0.5 λ | 14.44 dBi | **11.72 dBi** | **−2.72 dB** |

At λ/2 spacing the elements are strongly coupled. **A 4-element array delivers
+3.3 dB over a single patch, not the +6 dB the array factor promises.**

---

## 3. Scan behaviour — the decisive result

Element pattern modelled as cosⁿθ with n = 28.9 for a 25° HPBW; array factor for
d = λ/2; coupling penalty from the table above.

| Scan angle | 2-el, 25° element | 4-el, 25° element | 2-el, 60° element | 4-el, 60° element |
|---|---|---|---|---|
| 0° | **10.1 dBi** | **11.7 dBi** | 7.2 dBi | 8.8 dBi |
| 10° | 8.1 | 9.8 | 6.8 | 8.5 |
| 15° | 5.7 | 7.4 | 6.4 | 8.1 |
| 20° | 2.3 | 3.9 | 5.8 | 7.5 |
| 30° | **−8.0** | **−6.3** | 4.1 | 5.8 |
| 45° | −33.4 | −31.8 | −0.1 | 1.5 |

**With the 25° element, steering is useful only to about ±10°.** Beyond 15° the
element pattern roll-off exceeds the array gain entirely. A narrower beam cannot
be steered far without losing more than it gains — the classic scan-loss problem,
made severe here because the element is already directive.

Widening the element to ~60° HPBW (a much smaller patch, ~5.5 dBi) restores
useful scanning but gives up 3 dB at boresight and still only reaches ~5.8 dBi at
30°.

**No configuration beats the fixed patch pointed at the target** for the
boresight case: 8.42 dBi fixed, versus 10.1 dBi for a 2-element array at 0° but
5.7 dBi at 15°.

---

## 4. Physical fit

| Configuration | Aperture along the array axis | Fits R2? |
|---|---|---|
| Single patch | 155 mm | Yes |
| 2-element, 0.5 λ | 328 mm | Yes (550 mm width) |
| 4-element, 0.5 λ | 674 mm | **No** across 550 mm; yes along 1200 mm |

R2 cavity is 1200 × 550 × 550 mm; the metal lid aperture is 1020 × 550 mm.

---

## 5. ESPAR option

ESPAR avoids phase shifters entirely: one driven element, parasitic elements
switched between short and open to reshape the pattern. That matches the SX1262's
single RF path, which is the decisive practical advantage.

Evidence: Positano et al. built a four-beam ESPAR at 868 MHz on 0.8 mm FR4 over a
13.4 mm air gap — the same construction family as our `A1-real-tuned` — and
measured **87.9 % total efficiency**, VSWR ≤ 2 over 843–875 MHz.

What is **not** established: the gain of that ESPAR is well below a fixed patch
aimed correctly, and no reputable measurement exists of ESPAR behaviour inside a
pit-sized cavity.

---

## 6. The caveat that decides this

R2 is **3.5 × 1.6 × 1.6 λ** at 865 MHz. That is a resonant cavity, not free space.
Inside it:

- The pattern is set by cavity modes and the lid aperture, not by the free-space
  array factor.
- Steering may produce nulls rather than gain, because moving the source pattern
  changes which cavity mode is excited.
- Any free-space steering benefit computed here is therefore an **upper bound on
  nothing** — it cannot be transferred to the pit without a full-wave in-pit
  solve.

This is exactly what S2 exists to answer.

---

## 7. Verdict

| Option | Feasibility | Recommendation |
|---|---|---|
| Fixed patch (`A1-real-tuned`) | Proven in S1 | **Proceed to S2** |
| 2-element phase-steered array | Buildable, but useful scan only ±10°, +1.7 dB at boresight | Not worth it for a fixed up-looking installation |
| 4-element array | Does not fit the 550 mm width; +3.3 dB | Rejected on geometry and coupling |
| ESPAR | Matches the single RF path; 87.9 % measured precedent at 868 | **Revisit after S2**, if S2 shows directional sensitivity |
| Wide-element array (60°) | Usable ±30° scan but lower gain | Only if S2 proves steering matters |

**Recommendation: do not build beam steering now.** Carry `A1-real-tuned` into
S2 as a fixed, roof-facing antenna. Revisit ESPAR only if S2 shows that pit
penetration is direction-sensitive — for example if rebar produces nulls that a
steered pattern could avoid.

---

## 8. What S2 must answer before any steering decision

1. Does the in-pit pattern have direction-dependent nulls or lobes?
2. Is the dominant path through the lid aperture, the concrete strip, or the
   rebar gaps?
3. Does the antenna position within the cavity matter more than its pattern
   (i.e. would moving it 100 mm beat steering it 15°)?
4. Is the link margin short enough that 1.7 dB of array gain would matter at all?

Until at least (1) and (3) are answered, steering hardware is premature.
