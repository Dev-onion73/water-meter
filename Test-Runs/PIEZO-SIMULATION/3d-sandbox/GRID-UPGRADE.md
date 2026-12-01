# Non-uniform grid — how the real parts became testable

**Date:** 2026-11-25

---

## The problem this fixed

The mesh was a **uniform** grid: `h = 600 / n`. For a patch to be conforming, its
half-width had to be an exact multiple of `h`. That coupled two things that
should be independent:

- **how big the transducer is** (a physical fact from the datasheet)
- **how fine the mesh is** (a numerical choice)

The result was that only 20 mm patches could run at n=60. Everything real needed
n≥120:

| part | required n | practical? |
|---|---:|---|
| 20 mm baseline | 60 | yes |
| **15 mm buzzer** | 120 | no ( >8 GB, >8 min ) |
| **27 mm buzzer** | 240 | no |
| **35 mm buzzer** | 240 | no |
| **50 mm buzzer** | 240 | no |

So the candidate study could only ever test a patch size I had invented. The
parts you can actually buy were untestable.

## The fix: breakpoints, not divisors

`grid1d.py` builds each axis as a set of intervals with **exact planes at every
patch edge and centre**. `n` now only controls how finely the intervals *between*
breakpoints are subdivided, so patch size is independent of resolution.

```python
bp = [x - hw, x, x + hw, ...]      # every patch edge
ax = build_axis(0.6, bp, n_target)
```

Verified: patch widths come out **exact to machine precision** at n=60.

| part | axis elements | patch width | relative error | max aspect |
|---|---:|---:|---:|---:|
| 15 mm | 60 | 15000.0 µm | 8.5e-16 | 1.4 |
| 27 mm | 60 | 27000.0 µm | 1.4e-16 | 2.0 |
| 35 mm | 60 | 35000.0 µm | **0.0** | 1.2 |
| 40 mm | 60 | 40000.0 µm | 1.8e-16 | 1.0 |
| 50 mm | 60 | 50000.0 µm | 2.9e-16 | 1.5 |

Aspect ratios stay ≤2.0, so mesh conditioning is not compromised. Resolution is
concentrated where the field varies (under the transducers) and relaxed where it
does not (the plate interior between them).

## What this enables

Every datasheet part now runs at n=60 in ~20-40 s and ~2 GB:

```
python3 one_point.py --n 60 --nz 4 --q 30 --candidate b35
  → patch=35mm  dof=55965  V2=3.05e-04  IL=57.9 dB  peak=2.04GB  all mesh checks pass
```

## Candidate set, reduced to datasheet-verified parts

Only parts whose numbers come from a parsed product page are kept:

| key | part | provenance |
|---|---|---|
| **b15** | 15 mm buzzer | datasheet: 10 kHz, 0.42 mm brass, 8 nF, ≤100 Ω, 30 Vpp |
| **b27** | 27 mm buzzer | same family |
| **b35** | 35 mm buzzer | same family, **plus a stated ~25 mm ceramic diameter** |

**Removed**, and why:

| removed | reason |
|---|---|
| b40, b50 | Robu pages were Cloudflare-blocked; specs were guessed from the family pattern |
| b20 | modelling baseline, not a purchasable part — and the non-uniform axis makes it unnecessary |
| big_ceramic | hypothetical |

`ref_pzt4` is retained but flagged **not a design point**: its thickness
resonance is 5.3 MHz, so at 10 kHz it models nothing physical.

## The remaining assumption, stated plainly

The datasheets do **not** give the ceramic thickness or `d31`. The model uses
`t_pzt = 0.5 mm` for all three parts, which is an **assumption**, recorded in
each candidate's `notes`.

So of the model's inputs:

| input | source |
|---|---|
| patch size (15/27/35 mm) | **datasheet** ✓ |
| resonance 10 kHz | **datasheet** ✓ |
| capacitance 8 nF | **datasheet** ✓ |
| max drive 30 Vpp | **datasheet** ✓ |
| **ceramic thickness** | **assumed 0.5 mm** |
| **PZT material constants** | **bulk PZT-4 proxy, not a unimorph** |
| **mechanical Q** | **assumed 30** |
| **sheet thickness** | **assumed 6 mm** |

Three assumptions remain, and they are the same three that bound every absolute
number this sandbox produces. The grid problem is solved; those are measurements,
not code.
