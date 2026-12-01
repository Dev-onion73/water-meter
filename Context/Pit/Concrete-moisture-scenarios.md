# Concrete moisture scenarios

Created 2026-11-06, revised 2026-11-07. Defines three concrete cases that span
the best-to-worst spectrum **including spatial variation**, so the "common" case
is a gradient rather than a volume average.

---

## 1. The gap this closes

| Medium | Before | Now |
|---|---|---|
| Soil | S1/S2/S3 moisture states | unchanged |
| Concrete | one uniform value (5.3 / 0.029) | **three scenarios with spatial profiles** |
| Concrete surround (C1) | one value | follows the concrete scenario |

Concrete is the dominant material in the RF path, so a single uniform number was
the largest unquantified uncertainty in the pit model.

## 2. Why composition specs were not the answer

IS 456 and IS 10262 specify **strength and mix proportions** — grades, w/c ratio,
cement content. They say nothing about permittivity or conductivity.

At 865 MHz concrete's EM behaviour is governed by **free water**: dry concrete is
εr ≈ 4.5 and almost lossless; near-saturated concrete is εr ≈ 10–12 and heavily
lossy. Grade matters only through porosity and water retention. Mix design
therefore informs the physical description, not the EM values — so the scenarios
are indexed by **moisture distribution**, with the grade kept as context.

## 3. The three scenarios

### Case 1 — Best: dry, well-cured, uniform

Well-cured design mix, above the water table, dry season, sealed lid, no
condensation.

| Region | εr | σ (S/m) | 150 mm, one way |
|---|---|---|---|
| all | 4.5 | 0.005 | −1.3 dB |

Uniform. Upper bound on transparency.

### Case 2 — Common: vertical gradient with a wet side

Site-mixed M20–M25 in equilibrium with sub-soil humidity. Floor wettest, walls
wet at the base and drying upward, roof drier because it drains. One wall assumed
~20 % wetter (shaded or drainage side).

| Region | Zone | εr | σ (S/m) | 150 mm, one way |
|---|---|---|---|---|
| roof | full | 4.8 | 0.010 | −1.7 dB |
| wall, upper third | z 0.66–1.0 | 5.0 | 0.015 | −2.2 dB |
| wall, middle third | z 0.33–0.66 | 6.0 | 0.035 | −4.7 dB |
| wall, lower third | z 0–0.33 | 8.0 | 0.080 | −9.5 dB |
| floor | full | 9.0 | 0.120 | −12.4 dB |
| *effective bulk* | — | *6.6* | *0.056* | *—* |

**This is the case that matters.** The effective bulk value is a volume average
and **understates loss through the floor and lower walls**, because attenuation
is exponential — averaging dilutes the wet layers.

### Case 3 — Worst: near-saturated, cracked, monsoon

Post-monsoon or high water table: pores near-saturated throughout, standing water
film at the floor, wet cracks and joints as lossy channels, condensation on the
roof underside.

| Region | εr | σ (S/m) | 150 mm, one way |
|---|---|---|---|
| roof | 10.0 | 0.150 | −16.0 dB |
| walls | 11.0 | 0.180 | −16.0 dB |
| floor | 11.0 | 0.180 | −16.0 dB |
| defects (cracks/joints) | 12.0 | 0.250 | −20.4 dB |
| *effective bulk* | *10.7* | *0.176* | *—* |

### Saturated stress case (not part of the matrix)

| εr 14, σ 0.30 | 150 mm, one way: −19.7 dB | reported as a bound only |
|---|---|---|

## 4. What the gradient does to the link

Attenuation doubles for the two-way link (uplink and downlink each pay it):

| Path through 150 mm | One way | **Two way** |
|---|---|---|
| Dry concrete | −1.3 dB | −2.6 dB |
| Common: roof | −1.7 dB | **−3.3 dB** |
| Common: wall, middle | −4.7 dB | −9.4 dB |
| Common: wall, lower | −9.5 dB | −19.1 dB |
| Common: floor | −12.4 dB | **−24.8 dB** |
| Worst: anywhere | −16.0 dB | −32.0 dB |

**In the common case, going up through a dry roof costs −3.3 dB round trip while
going sideways through the wet lower wall costs −19 dB.** A 16 dB difference.

That is not a subtle effect. It says:

1. The antenna should face **up**, and sit **near the roof**, not on the floor.
2. Lateral paths through the lower walls are effectively closed in the common case.
3. Any design that relies on sideways leakage (e.g. through a wall joint) is
   betting on the one direction that is usually the wettest.

## 5. Patchiness beyond the gradient

The gradient is the dominant spatial structure, but two others matter:

- **One wall wetter than the others** (shading, drainage side, cracked joint).
  Modelled at the scenario level in Case 2; per-wall assignment is a refinement
  for the exporter.
- **Cracks and joints** — thin, preferentially wet, and therefore lossy. Listed
  as a defect region in Case 3. They do not create a low-loss path; they create a
  *higher*-loss one, which is easy to assume wrong.

## 6. Implementation

| File | Change |
|---|---|
| `concrete_database.m` | three scenarios, each with `effective` bulk values and a `profile` (region, band, εr, σ) |
| `material_database.m` | applies the scenario's **effective** values to M25, M30, pavers |
| `soil_database.m` | C1 surround follows the scenario |
| `pit_config.m` | `opts.concrete` = `dry` / `std` / `wet`; exposes `mcfg.concrete_profile` |

```matlab
m = pit_config('R1', 'S2');                              % std (backward compatible)
m = pit_config('R2', 'S2', struct('concrete','wet'));
m.concrete_profile                                       % region-wise table for the exporter
```

**Exporter rule:** a component's volume is split into z-bands at the profile
boundaries (66 %, 33 % of wall height), and each band receives the material for
that zone. Until that exists, the effective bulk value is used and the result is
labelled as approximate.

**Backward compatible:** the default `std` keeps the project's original
5.3 / 0.029 bulk values, so all existing pit results remain valid. Verified: R1
builds with 21/21 checks passing under every scenario.

## 7. S2 run matrix

4 pits × 3 soils × 3 concrete = 36 is unnecessary. Proposed:

| Set | Pits | Soil | Concrete | Runs |
|---|---|---|---|---|
| Baseline | R1, R2, A1, I1 | S2 | std | 4 |
| Monsoon | R1, R2, A1, I1 | S2 | wet | 4 |
| Ideal bound | R1 | S2 | dry | 1 |
| Surround | R1 | C1 | std + wet | 2 |

**11 runs**, giving a defensible uncertainty band. Add the gradient split once
the exporter supports z-bands — Case 2 is where a real pit actually sits.

## 8. Provenance

- Values: **project-selected**, confidence *medium*. They span the published
  moisture range; they are not measurements of a site sample.
- The concrete-water-content paper in `../Lit-review/` should be mined for
  its moisture curves before these values are quoted in a report. That would
  upgrade the provenance from *project-selected* to *published precedent*.
- The gradient structure is physical reasoning, not measured data: moisture
  rises by capillary action and dries from the exposed surface downward.
