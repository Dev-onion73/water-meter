# Novelty assessment — piezo through-metal lid link

**Date:** 2026-11-20
**Basis:** `PRIOR-ART.md`, `REVIEW.md`
**Not legal advice.** A patent attorney must perform a claim-level search and FTO
analysis.

## 1. The broad concept is not novel

A **piezoelectric through-metal data/power link** is already disclosed by:

- **US5982297A** (Welle/Aerospace, priority 1997, **expired 2017**): transducer
  pair across a solid medium, bidirectional data and power, embedded
  sensor/actuator.
- **US20100027379A1** (UTWC), **US9455791B2** (full-duplex), **US20140161169A1**
  (OFDM), **US10594409B2** (curved surfaces), **US20130032415A1** (tapping),
  **US8681587B2** (mounting), **US9054826B2** (adaptive power/data),
  **US20150049587A1** (full-duplex/power/frequency tracking).
- **TDK ADL** and **Varuni Systems** commercially demonstrate through-metal
  acoustic data/power.
- The counted **Piezo-Antenna** paper (IEEE TAP 2025) reports a 100 kbps
  antenna-coupled piezo-barrier link, reinforcing the known link physics.

A claim to “a piezo link through a metal lid” would read on this prior art.

## 2. The application is also partly known

Water-meter through-lid communication is prior art/commercial:

- **US10749241B2** — antenna outside, bracket through a **hole** in the lid.
- **Aclara TTL antenna** — metal lid with a drilled hole.
- **Mueller TTL-A** — 1¾″–1⅞″ hole.

These disclose the **problem** and a **hole-based RF solution**, not a no-hole
piezo solution, and not an outside LoRa relay.

## 3. Feature matrix

Legend: ● disclosed, ○ not disclosed, ? unclear.

| Feature | Welle | UTWC/full-duplex/OFDM | TDK/Varuni | Water-meter TTL | Our concept |
|---|:---:|:---:|:---:|:---:|:---:|
| Piezo through-metal | ● | ● | ● | ○ | ● |
| Power + data | ● | ●/? | ●/? | ○ | ● |
| Bidirectional/full-duplex | ● | ● | ? | ○ | ● |
| 6-inch (152 mm) steel | ? | ? | ? | ○ | ● |
| Water-meter lid | ○ | ○ | ○ | ● | ● |
| No hole | ● | ● | ● | ○ | ● |
| Outside LoRa relay | ○ | ○ | ○ | ? | ● |
| Transducer mount/seal | ● | ● | ? | ○ | ● |
| Commercial product | ○ | ○ | ● | ● | ○ |

No single reference has all features. That does **not** make the combination
non-obvious.

## 4. Obviousness risk

An examiner could combine:

- **Welle / UTWC / RPI** (piezo through-metal data/power), with
- **US10749241B2 / Aclara / Mueller** (water-meter through-lid communication
  problem and hole-based solution), and
- **TDK/Varuni** (commercial through-metal acoustic data/power),

because:

- the motivation to avoid a hole/penetrator is explicit;
- a piezo link is a known alternative when RF cannot penetrate metal;
- the water-meter lid problem is known;
- the outside LoRa relay is a routine radio integration.

The combination is likely **obvious** unless there is an unexpected technical
effect, e.g. measured 6-inch steel performance or PDR that a hole/antenna cannot
match.

## 5. Narrow claim space

A defensible claim would need **measured, non-obvious** features such as:

1. a **6-inch steel lid transducer mount/seal** that maintains coupling under
   water, corrosion, pavers and service;
2. **thick-wall acoustic channel equalisation** for 152 mm steel;
3. a **power/data protocol** that powers an outside LoRa tag from the acoustic
   link;
4. **outside LoRa packaging** integrated with the lid/paver;
5. **water-meter data mapping** and duty-cycle operation;
6. a **no-hole, water-tight** lid assembly with a defined acoustic path.

Even these may be rejected as obvious; the strongest case needs comparative
measured data against the hole/antenna baseline.

## 6. FTO

- **US5982297A is expired (2017)**; it is prior art, not a blocking patent.
- Later RPI/UTWC/full-duplex/OFDM/curved patents and TDK/Varuni commercial
  positions require a counsel-led FTO search; statuses in `MANIFEST.md` are
  marked “verify.”
- A product may need a licence or design-around even if a narrow claim is novel.

## 7. Recommendation

1. **Do not file/claim** “piezo through a metal lid” or “water-meter lid piezo
   link” broadly.
2. **Do not assume** the combination is novel because no single reference has all
   features.
3. **Build a claim chart** against US5982297A, US9455791B2, US20140161169A1,
   US10594409B2, US10749241B2 and TDK/Varuni.
4. **Measure the 6-inch steel effect**: data rate, power, coupling, paint/water,
   temperature, and PDR versus the hole/antenna baseline.
5. **File only if** the measured effect is clearly beyond the prior art;
   otherwise use a defensive publication or design-around.

**Bottom line:** the generic link is not novel; the only plausible space is a
narrow, measured, 6-inch-lid + outside-LoRa integration. That is a technical and
patent-risk question, not a wording question.
