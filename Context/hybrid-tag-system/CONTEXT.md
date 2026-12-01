# Hybrid tag system — knowledge transfer checkpoint

**Date:** 2026-11-30
**Status:** LoRa/antenna section complete with credible numbers; piezo link
unmeasured; Palace solve blocked.
**Supersedes:** the antenna numbers in `Context/Antenna/` and the Pit/README
tables. Those assumed a whip in a pit; this is a surface-mounted tag.

> Read `RESULTS.md` for the numbers and their confidence. Read this file for
> the design, the reasoning, and the mistakes worth not repeating.

---

## 1. What the system is

A cableless, through-metal link for a sealed water-meter pit.

```
        ┌──────────── paving surface = grade ────────────┐
        │   TAG (replaces one paver, battery inside)      │
        │     antenna: 133 mm printed dipole, flush       │
        ├─────────────────────────────────────────────────┤
        │   PCB 1.6 mm   ·   tag body                     │
        │   ▓ boss Ø25 (clamp)                            │
        │   ● piezo b35 Ø35 clamped on the tray floor     │
        ├───────── 316L tray floor (passive reflector) ────┤
        │   6 mm steel wall, 600 × 600 clear opening      │
        │   700 × 700 flange                              │
        └─────────────────────────────────────────────────┘
             ↓  piezo carries DATA (signal), not power
        PIT UNIT (driver, mains-powered)
```

**The tag is not powered by the piezo.** Repeatedly corrected. The piezo carries
signal only; the tag has its own battery. The lid is a **passive reflector** —
explicitly not an active counterpoise or ground plane.

---

## 2. Geometry, per KSP-600600-rev1.3-2

| item | value |
|---|---|
| clear opening | 600 × 600 mm |
| flange | 700 × 700 mm |
| tray depth | 80 mm |
| steel | 6 mm, 316L |
| bedding | 20 mm |
| paver | 60 mm (3 × 3 grid of 200 mm) |
| **antenna plane** | **z = 80 mm = tray rim = paving surface** |
| tray floor | z = 0, the reflector |

Bedding + paver = 80 mm = tray depth, so the paver surface is **flush with the
rim**. Nothing sits above the antenna. **There is no aperture loss.**

The tag replaces one whole 200 mm paver. The PCB is recessed 1.6 mm into the tag
so the copper is flush with the surface.

---

## 3. Results — headline

| quantity | value | confidence |
|---|---|---|
| Antenna efficiency | **99.4 %** (−0.03 dB) | **high** |
| Reflector gain | **+4 to +5 dB** | **high** |
| Mismatch loss | **0.52 dB** (100 + 7.4j Ω) | **high** |
| Tag energy, 10 yr | **268 mAh** | **high** |
| Piezo link IL | 35.5 ± 0.5 dB | medium |
| Range | **≤ 1.4 km** | low — clutter not modelled |
| Pit-side drive energy | **0.3 Wh** / 10 yr | medium |

**The tag battery is a real constraint.** A CR2032 (225 mAh) fails at ~8 years;
a CR2477 (1000 mAh) gives 37. Earlier "8,386 years" claims came from a unit bug.

**The pit side is trivial.** ~1 µW average. The piezo moves microwatts of real
power; it does not relay the radio burst.

---

## 4. Why each number is trustworthy (or not)

### 4.1 Efficiency — high confidence

Method: **matched-mesh difference**. Two runs, identical mesh and identical
excitation, one lossy one lossless. The ratio cancels the far-field truncation
error exactly.

```
P_rad(lossy) / P_rad(lossless)
free space  : 99.4 %
600 mm lid  : 99.5 %
```

Absolute `P_rad/P_acc` from this openEMS build is **not** usable — it returns
~13 % for a lossless PEC radiator. The reference deck in this repo shows the
same defect (0.72 %). Only the ratio is meaningful.

### 4.2 Reflector gain — high, but bounded not fitted

A passive plate cannot beat its own image ceiling:

```
Dmax ≤ 2.15 + 20log|2 sin(2πh/λ)|
```

| h | ceiling | simulated | credible | gain |
|---:|---:|---:|---:|---:|
| 60 mm | 7.12 | 12.86 | **6.22** | +4.2 dB |
| 80 mm | 8.11 | 12.03 | **7.21** | +5.2 dB |
| 86 mm | 8.17 | 11.81 | **7.27** | +5.3 dB |
| 110 mm | 7.37 | 10.97 | **6.47** | +4.5 dB |
| ≥140 mm | invalid | — | **not quoted** | — |

The simulation values exceed the ceiling by 5 dB, so they are capped there and a
+0.9 dB calibration bias removed (free space reads 2.9 dBi vs 2.0 textbook).
Above 0.35λ the 600 mm plate is only 1.7λ across, diffraction fills the
predicted null, no bound exists, and **no number is quoted**.

### 4.3 Range — low confidence, upper bound only

| model | range |
|---|---:|
| free space (d⁻²) | 903 km ← **invalid** |
| two-ray ground (d⁻⁴), h₁=20 mm | **1.4 km** |
| radio horizon | 6.7 km |

FSPL has no horizon and no ground term, so it diverges. At 865 MHz with the
antenna at the surface (h₁ ≈ 0) the ground-reflected ray cancels the direct ray.
1.4 km is an upper bound; clutter, rain, and tag self-shadowing are excluded.
Real 865 MHz LoRa at this height typically gives hundreds of metres.

### 4.4 Piezo link — medium, and the dominant risk

35.5 ± 0.5 dB through 6 mm 316L, converged n=48→80 (0.19 dB spread).
But the FEM assumes **bulk PZT-4 d31** and an **idealised bond**. Neither is
measured. The loss sits in the exponent of every energy figure:

| IL | 10-yr pit energy |
|---:|---:|
| 30 dB | 247 Wh |
| **35.5 dB** | **875 Wh of signal energy** → but see §5 |
| 40 dB | 2.5 kWh |

A 4.5 dB error is **3×** on the answer.

---

## 5. Mistakes made in this session — read before reusing any number

These are documented so they are not repeated. Each produced a plausible-looking
wrong answer that survived several turns.

1. **Far-field box inside the near field.** The nf2ff surface sat 0.58λ from the
   antenna and cut through the 600 mm plate. Dmax was inflated 2–6 dB. Refining
   the box showed Dmax still falling at 1.5λ (3.64 → 2.92 → 2.64 dBi).
2. **Quoting S11 from one mesh** when it swung 4.5 dB across four meshes.
   The *impedance* is stable; S11 inherits mesh sensitivity.
3. **`J/V/3600` labelled mAh.** That is Ah. Every capacity was 1000× too small,
   producing "8,386 year" battery life. Caught only because two figures that
   should have matched disagreed.
4. **Dividing tag radio energy by piezo IL** and calling it pit consumption.
   Assumed the piezo relays the 25 mW burst. It carries data; the tag has its
   own battery. Off by 2,800×.
5. **Reporting FSPL range as a result.** 903 km exceeds the radio horizon, which
   should have failed the smell test immediately.
6. **Claiming an aperture loss.** The spec puts the antenna flush with the
   paving. Nothing is above it. The 80 mm below is the reflector.
7. **Image-theory sign error.** For a *horizontal* dipole over PEC the null is at
   λ/4 and the peak at λ/2 — the opposite of the vertical case.

---

## 6. Palace — blocked, and why

Palace is installed (`~/opt/palace`, v0.18.1) and the existing Metal-Lid runs
work. The lid case does not converge:

- GMRES stalls at ratio 0.997/iteration (needs ~3,400 its for 1e-4, limit 2,000)
- Cause: 316L skin depth is **14.7 µm** at 865 MHz; smallest cell is **600 µm**
- The correct fix is a lossy **impedance boundary** (Rs = 50.3 mΩ/sq)
- Palace rejects it: `Unknown impedance boundary attributes!`
- Because the mesh has **no tagged steel surfaces** — only outer boundary (100)
  and antenna sheets (201/202/203)

To unblock: emit steel↔air interface quads with their own physical tags in
`export_palace_mesh.m`. That is a change to shared code.

**Everything in `RESULTS.md` predates or is independent of this.** None of the
headline numbers depend on the Palace solve.

---

## 7. Mesh — validated, volumes exact

`mesh/` holds the source of truth: `mesh_audit.json` (grid planes, materials,
counts) and `audit.txt`.

| material | mesh | expected |
|---|---:|---:|
| steel | 0.00409 | 0.00413 |
| bedding | 0.00719 | 0.00720 |
| paver | 0.01920 | 0.01920 |
| tag | 0.00234 | 0.00234 |

1.45 M cells, 3 × 3 mm in-plane / 0.6 mm vertical at the clamp, graded outward.
Aspect kept ≤ 50:1 and only in the far-field air. Earlier meshes had 170:1
aspect (which thrashed) and 50 mm walls instead of 6 mm.

Three silent geometry errors were fixed: 50 mm walls, pavers snapping by 2.4 %,
and the antenna being resized from 133 × 12 mm to 135.6 × 10 mm by grid snapping.

---

## 8. Contents of this directory

```
Context/hybrid-tag-system/
├── CONTEXT.md              this file
├── RESULTS.md              numbers + confidence, self-contained
├── LOSS.md                 the lossy-vs-lossless efficiency method
├── figures/
│   ├── 01-lid-clamp-section.png    piezo/boss/tag vertical section
│   ├── 02-lid-iso.png              full lid, iso
│   ├── 03-antenna-flush.png        dipole flush with the tag surface
│   ├── 04-height-sweep.png         Dmax and S11 vs height
│   └── 05-loss.png                 efficiency breakdown
├── mesh/
│   ├── mesh_audit.json     grid, materials, volume audit
│   └── audit.txt           human-readable
├── results/
│   ├── antenna_*.json      12 current openEMS runs (converged only)
│   ├── credible.json       bounded directivity table
│   └── lifetime.json       10-year energy model
├── scripts/
│   ├── lid_mesh.py         generates the mesh (source of truth)
│   ├── lid_palace_case.m   builds the Palace case from the mesh
│   ├── antenna_dipole_over_plate.m   openEMS deck
│   ├── lifetime.py         10-year energy budget
│   ├── credible_numbers.py bounded/calibrated results
│   └── range_model.py      two-ray vs FSPL, and why FSPL fails
└── webviews/
    ├── lid-mesh-3d.html    WebGL mesh viewer with clip planes
    ├── antenna-results.html   sweep / loss / S11 charts
    └── antenna-concept.html   conceptual stack diagram
```

All webviews are offline single files with data inlined. Open directly; no
server, no network.

---

## 9. What is NOT established

- **No bench measurement of any kind.** No bonded coupon, no S21, no real `d31`,
  no measured Q, no measured received voltage. Every acoustic number is FEM.
- **Real bender `d31`** is assumed bulk PZT-4. This is the largest single risk.
- **Bond/contact layer** is idealised. Dry contact was analysed (a 1 µm air gap
  costs 19.9 dB, not 94.6) but never measured.
- **Range** is an upper bound with no clutter model.
- **Thermal** was analysed and is not a driver at realistic underground swings
  (~15 K → ~0.1 dB resonance drift). Sealing/condensation remains open.
- **Patent/conference**: core through-metal piezo link is not patentable; prior
  art includes US9455791B2, US10594409B2, TDK Acoustic Data Link. TRL 2 met,
  TRL 3 not, because there is no bench data.

---

## 10. Next actions, in order of value

1. **Bonded-coupon S21 measurement.** One bench test replaces the assumed `d31`
   and the idealised bond. Worth more than any further simulation, and it
   collapses the 3× uncertainty on every energy figure.
2. **Tag the steel surfaces in the exporter**, then re-run Palace with the
   impedance boundary. Only needed if the lid's dielectric loading matters.
3. **Outdoor range trial** at fixed heights to replace the clutter-free bound.
4. **Decide the boss/piezo load path.** The boss is Ø25 on a Ø35 piezo, so the
   load is ring-shaped on the ceramic. Real buzzers are loaded over the full
   face. This may crack the disc under ~100 kgf.
