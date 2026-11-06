# Material availability in India — build list

Compiled 2026-11-06. Paired with `Antenna-materials-India-review.md` (evidence)
and `Material-parameters-checklist.md` (parameters). **All prices are market
data, not peer-reviewed**, and must be re-quoted at purchase.

Acceptance rule for this document: every dimension either has a purchasable
source, or an explicit substitution with the retune it implies.

---

## 1. Required dimensions (from `A1-real-tuned`)

| Item | Spec | Why this value |
|---|---|---|
| Patch carrier | 0.8 mm FR4 CCL, 35 µm copper | thin carrier, minimal dielectric in the gap |
| Patch | 155.4 × 100 mm copper | tuned for 865 MHz |
| Gap | 10 mm air | sets bandwidth and efficiency |
| Ground | 300 × 250 mm, copper or aluminium | ≈ λ/4 margin beyond the patch |
| Feed | SMA edge, 50 Ω, coax probe | probe at 27.97 mm from centre |
| Standoffs | M3 × 10 mm nylon, 4 off | holds the gap |

---

## 2. What is actually available

| Item | Found | Thickness options | Indicative price | Source type |
|---|---|---|---|---|
| FR4 CCL 0.8 mm | **Yes** — Indian Laminates (41 × 49 in, 25 µm Cu), Amazon.in (0.8 mm 35/0), IndiaMART | 0.8 / 1.0 / 1.2 / 1.6 mm | ₹900 / retail sheet; ₹950–1,055 / kg bulk | Trade listings |
| FR4 CCL 1.6 mm | Yes | 1.6 / 3.2 mm | ₹950–1,055 / kg | Trade listings |
| XPS foam 10 mm | Yes — JSM Composites, hardware stores, Amazon foam board | 10 / 12 / 15 / 20 mm | ₹1,850 / m² from composites supplier; far less as insulation board | Trade listings |
| Aluminium sheet 1.5 mm | Yes — local metal suppliers | 1.0 / 1.5 / 2.0 mm | ≈ ₹353 / kg reference | Market reference |
| Copper foil tape | Yes | 6 / 8 / 10 / 25 mm widths | ₹130 / piece – ₹375 / roll | Trade listings |
| M3 × 10 mm nylon standoff | Yes — Atlantis Robotics, ElectronicsComp | 10 / 12 / 15 mm | ₹32–55 per pack of 10 | Trade listings |
| SMA female edge-mount | Yes — Graylogix, Integrative, Amazon.in | for 1.6 mm PCB | ₹20–45 each | Trade listings |
| PTFE sheet 10 mm | Possible, not hobby quantity | 1–50 mm | ₹650–800 / kg | Trade listings |
| Rogers RO4003C | Import only | 0.5–1.6 mm | quote required | — |

**Verdict:** the entire `A1-real-tuned` build is purchasable in India at hobby
quantity. Nothing in the critical path is import-only.

---

## 3. Substitution rules and their cost

Derived from `scripts/probe_diy_tolerance.m` (coarse 2.5 MHz sweep, so treat
frequencies as ±1.25 MHz).

| If you can only get | Instead of | Effect | Action |
|---|---|---|---|
| 1.0 / 1.2 mm FR4 carrier | 0.8 mm | small εr shift; carrier is 10–12 % of the gap | retune length, re-check bandwidth |
| 12 mm foam | 10 mm | −~5 MHz, wider bandwidth | retune length |
| 8 mm foam | 10 mm | +~10 MHz, match degrades to ≈ −7 dB | retune, verify bandwidth |
| 1.0 mm aluminium | copper ground | +0.2 % conductor loss at most | none |
| 15 mm standoffs | 10 mm | +~8 MHz, bandwidth up | retune |

**Measured sensitivity (foam build, `A1-diy`):**

| Change | Resonance | S11 @865 | Note |
|---|---|---|---|
| nominal | ~870 MHz | −13.2 dB | tuned build |
| patch +1 mm | ~855 MHz | −13.5 dB | ~5–10 MHz per mm |
| patch −1 mm | ~875 MHz | −7.3 dB | match degrades |
| foam εr 1.03 | ~875 MHz | −9.9 dB | batch spread matters |
| foam εr 1.08 | ~862 MHz | −15.7 dB | — |
| gap 12 mm | ~865 MHz | −34 dB | wider gap, better match |
| gap 8 mm | ~875 MHz | −6.8 dB | too tight |

**Implication:** a hand-built version will not land on 865 MHz by accident. It
needs a trimming step and a way to measure S11 (VNA or a borrowed one).

---

## 4. Bill of materials

### PCB build (`A1-real-tuned`)

| Item | Qty | Approx. cost |
|---|---|---|
| 0.8 mm FR4 CCL, 160 × 110 mm | 1 | ₹60–100 (fab) |
| 1.6 mm FR4 CCL, 300 × 250 mm ground | 1 | ₹80–150 |
| M3 × 10 mm nylon standoffs | 4 | ₹20–50 |
| SMA edge connector | 1 | ₹20–45 |
| **Total** | | **₹180–345** |

### DIY build (`A1-diy`, no PCB)

| Item | Qty | Approx. cost |
|---|---|---|
| XPS foam 10 mm, 160 × 110 mm | 1 | ₹20–60 |
| Copper foil tape | 1 roll | ₹130–375 |
| Aluminium sheet 1.5 mm, 300 × 250 mm | 1 | ₹80–120 |
| M3 nylon standoffs | 4 | ₹20–50 |
| SMA connector + short coax | 1 | ₹60–120 |
| **Total** | | **₹310–725** |

The DIY route is *not* cheaper than a PCB once copper tape is bought by the
roll; its value is availability and speed, not cost.

---

## 5. Open items

- [ ] Confirm 1.0 mm and 1.2 mm CCL stock locally (only 0.8 and 1.6 verified).
- [ ] Confirm 12 mm and 15 mm XPS at hardware quantity.
- [ ] Decide surface finish for the copper in a humid pit (ENIG or conformal coat).
- [ ] Confirm whether an S11 measurement (VNA) is accessible for trimming.
