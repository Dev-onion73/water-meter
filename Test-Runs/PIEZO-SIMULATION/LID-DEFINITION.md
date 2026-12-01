# R02 metal lid — fixed simulation definition (v1)

**Date:** 2026-11-23  
**Status:** definition for modelling; not a construction drawing  
**Primary source:** `Context/KSP-600600-rev1.3-2.pdf` — Kent Solo Paver Manhole KSP 600/600, 06/2024  
**Supersedes:** the earlier R2 “1020 × 550 mm, 6 mm mild-steel plate” assumption in `Context/Pit/Pit-modelling.md`.

---

## 1. What the lid actually is

R02 uses a **Kent Solo Paver KSP600/600/80** single-tray lift-out recessed cover.

It is **not** a 152 mm (6-inch) solid steel plate.
It is **not** a flat 6 mm steel plate with pavers sitting on top.
It is a **stainless-steel tray inside a stainless-steel frame**, with the tray recessed and filled with pavers and bedding.

### Canonical product

| Parameter | Value | Source / status |
|---|---|---|
| Product | Kent Solo Paver Manhole **KSP600/600/80** | Datasheet |
| Type | Single-tray lift-out recessed cover for paved areas | Datasheet |
| Material | **Grade 316L stainless steel** | Datasheet |
| Clear opening | **600 × 600 mm** | Datasheet |
| Visible frame size | **700 × 700 mm** | Datasheet |
| Overall flange size | **800 × 800 mm** | Datasheet drawing |
| Frame depth | **98 mm** | Datasheet drawing |
| Tray depth | **80 mm** | Datasheet |
| Frame/tray edge | **6 mm visible frame edge and tray edge** | Datasheet |
| Tray bottom sheet | **not stated** — 6 mm is an assumption, not a datasheet value | Open item |
| Paver fill | **50–60 mm deep pavers with bedding** | Datasheet |
| Bedding | Mortar/bedding, thickness not stated | Open item |
| Seal | **Unsealed** standard | Datasheet |
| Loading | FACTA B (5 t, 101 kN test); EN124 B125 (5 t, 125 kN test) | Datasheet |
| Lifting | 4 corner lifting points, typically 80 × 80 mm with M12 threads | Datasheet |
| Sides | Tapered to prevent jamming | Datasheet |
| Flange | Full perimeter flange | Datasheet |

### Cross-section, top to bottom

1. **Pavers** — 50–60 mm, decorative concrete/stone blocks.
2. **Bedding/mortar** — thin layer, thickness to be measured/assumed.
3. **Tray bottom** — continuous stainless sheet; thickness not stated.
4. **Tray sidewalls** — 80 mm deep, tapered.
5. **Frame** — 98 mm deep, 700 mm visible, 800 mm overall flange, 6 mm visible edge.
6. **Surrounding concrete / pit roof** — the frame seats on the perimeter.
7. **Pit cavity** — air below the tray.

The **only exposed metal at the top surface is the 6 mm frame/tray edge**. The tray bottom is covered by bedding and pavers.

---

## 2. Three separate models, three different geometries

Do not mix these.

### Model A — material coupon (validation)

Purpose: validate the piezo-elastic model and the 316L acoustic path.

| Parameter | Value |
|---|---|
| Plate | 6 mm thick **316L** stainless coupon |
| Plan size | 150 × 150 mm, or 150 mm diameter |
| Layers | PZT — 30 µm epoxy — 316L — 30 µm epoxy — PZT |
| PZT | 14 mm diameter × 0.4 mm PZT-4 benchmark; later 20/25 mm candidates |
| Support | free-free or soft spring; PML/absorbing boundary |
| Receiver | 50 Ω load |
| Paver | **none** |
| Frame/tray | **none** |

This is the only model where the acoustic path is metal-only. The 6 mm coupon thickness is a **declared test assumption**.

### Model B — tray submodel (metal + paver path)

Purpose: model the actual KSP tray centre, where the PZT is under the tray bottom.

| Parameter | Value |
|---|---|
| Tray bottom | 600 × 600 mm, thickness to be confirmed |
| Tray sidewalls | 80 mm deep, tapered |
| Pavers | 50–60 mm, with bedding |
| Frame | 98 mm deep, 800 × 800 overall flange |
| PZT location | underside of tray bottom, centred |
| Receiver location | top of paver, or embedded in a paver; to be defined |
| Acoustic path | steel tray bottom + bedding + paver; **not metal-only** |
| Support | perimeter frame seating; not clamped |

This is the model that answers “does the real lid work?”, but the paver/bedding path must be included. A metal-only plate model will overestimate the link.

### Model C — full R02 lid assembly

Purpose: 3D effects, frame, concrete strip, pit, soil, water.

| Component | Included |
|---|---|
| KSP frame | 800 × 800 overall, 700 visible, 98 deep |
| KSP tray | 600 × 600 clear, 80 deep |
| Pavers + bedding | 50–60 mm + bedding |
| Surrounding concrete roof | R02 roof/cavity |
| Pit walls/floor | R02 pit |
| Soil/water | environmental cases |
| PZT location | defined per concept |

This is **not** the first model. It is only credible after Models A and B.

---

## 3. Material definition

### 316L stainless steel

Use a single, documented set. Initial values from the RPI/Wilt FE work:

| Property | Value | Status |
|---|---|---|
| Density | 8000 kg/m³ | literature |
| Young’s modulus | 193 GPa | literature |
| Poisson ratio | 0.28 | literature |
| Longitudinal speed | 5553 m/s | derived |
| Acoustic impedance | 44.4 MRayl | derived |
| Attenuation | ~1 dB/m at 1 MHz (or 3.55 dB m⁻¹ MHz⁻² Rayleigh) | assumption; verify for 316L |

The exact alloy/condition is **316L**, not mild steel. The old R2 mild-steel assumption is retired.

### Paver and bedding

These are **not** metal and must not be merged into the steel.

| Material | Initial assumption | Status |
|---|---|---|
| Paver | concrete/stone, E ≈ 30 GPa, ρ ≈ 2300 kg/m³, ν ≈ 0.2 | placeholder |
| Bedding/mortar | E ≈ 10–20 GPa, ρ ≈ 1800–2000 kg/m³, high damping | placeholder |
| Paver thickness | 50–60 mm | datasheet |
| Bedding thickness | 10–20 mm | assumption |

Paver and bedding properties dominate the tray-bottom path. They must be measured or sensitivity-tested before any absolute claim.

### Air / soil / concrete

Use the existing R02 environment definitions, but keep them separate from the lid.

---

## 4. Acoustic path — the critical definition

There are three possible paths. They are not equivalent.

### Path 1 — coupon (metal only)

```
PZT-1 → 30 µm epoxy → 6 mm 316L → 30 µm epoxy → PZT-2
```

Use for model validation and the 3 mm/6 mm metal-barrier benchmark.

### Path 2 — frame edge (metal only, narrow)

```
PZT-1 → 6 mm frame/tray edge → PZT-2
```

This is a true 6 mm metal path, but the available area is only the **6 mm frame/tray edge**, not the full 600 × 600 lid. It may be mechanically and acoustically small.

### Path 3 — tray bottom (metal + paver)

```
PZT-1 → tray bottom → bedding → 50–60 mm paver → receiver
```

This is the path through the actual centre of the KSP tray. It includes a **paver and bedding**, so it is not a 6 mm steel-only path. It will have additional attenuation, reflection, and mode conversion.

**Decision for modelling:**

1. Validate with **Path 1 (coupon)**.
2. Model **Path 2 (frame edge)** if a metal-only through-lid path is required.
3. Model **Path 3 (tray bottom)** for the actual paver-filled product.
4. Do not label Path 3 as a 6 mm steel barrier.

---

## 5. Boundary conditions

### Coupon (Model A)

- PZT pair coaxial, bonded with 30 µm epoxy.
- Free-free or soft spring support; document which.
- PML/absorbing boundary at the plate edges.
- Transmit electrode: `V = Vin`; ground on opposite face.
- Receive electrode: floating potential with **50 Ω** load.
- No paver, no frame, no concrete.

### Tray (Model B)

- Frame seats on the perimeter; not a fixed clamp.
- Tray sidewalls free/contacting frame.
- Pavers and bedding included as layers.
- Top surface radiates to air; bottom radiates into pit air.
- Receiver load defined; no floating conductor.
- Check sensitivity to frame seating stiffness.

### Full lid (Model C)

- Frame on the R02 roof/perimeter.
- Pit walls/floor and soil as separate domains.
- Water/wet case as a separate environmental scenario.
- No clamped boundary unless the real installation is clamped.
- Report reaction forces at supports.

---

## 6. What is superseded

The earlier R2 model in `Context/Pit/Pit-modelling.md` says:

- roof 1200 × 550 mm;
- metal access-lid region 1020 × 550 mm;
- concrete strip 180 × 550 mm;
- 6 mm mild-steel plate;
- 60 mm pavers.

That is **not** the KSP600/600 product. It is now a **legacy R2 roof concept**, not the R02 lid definition.

The KSP definition supersedes it for the piezo lid:

- 600 × 600 clear opening;
- 700 × 700 visible frame;
- 800 × 800 overall flange;
- 80 mm tray;
- 316L;
- 50–60 mm pavers with bedding;
- 6 mm visible frame/tray edge.

---

## 7. Open items that must be resolved before calling the full lid credible

1. **Fit conflict:** KSP clear opening is **600 mm**, but the existing R2 pit internal width is **550 mm**. A 600 mm opening cannot fit inside a 550 mm cavity without overhanging. Resolve whether:
   - R02 is actually a wider pit (≥600 mm internal), or
   - the lid is a KSP450 (450 × 450 clear, 550 × 550 visible), or
   - the KSP600 frame sits over a wider roof opening and the 550 mm dimension is wrong.
2. **Tray bottom thickness:** the datasheet gives 6 mm for the visible frame/tray edge, not the tray bottom sheet. Measure or obtain the drawing before using 6 mm for the tray bottom.
3. **PZT location:** under the tray bottom, on the frame edge, or embedded in a paver. Each gives a different acoustic path.
4. **Receiver location:** above the paver, inside a paver, or on the frame. This changes the path and load.
5. **Paver/bedding properties:** material, thickness, moisture, and whether bonded or loose.
6. **Seal:** the standard lid is unsealed; water ingress and corrosion matter.
7. **Frame seating:** how the 800 × 800 flange bears on the R02 roof/concrete strip.
8. **Loading/preload:** pavers and traffic load change the contact and acoustic coupling.

Until 1–4 are fixed, the full-lid model is not defined. The **coupon** is defined now.

---

## 8. Fixed definition for the next simulation

Use this unless the user changes it:

```
Lid: Kent Solo Paver KSP600/600/80
Material: 316L stainless steel
Clear opening: 600 x 600 mm
Visible frame: 700 x 700 mm
Overall flange: 800 x 800 mm
Frame depth: 98 mm
Tray depth: 80 mm
Frame/tray edge: 6 mm visible
Paver: 50-60 mm with bedding
Seal: unsealed
Load class: FACTA B / EN124 B125 (5 t)

First model: 6 mm 316L coupon, 150 x 150 mm
PZT: 14 mm x 0.4 mm PZT-4 benchmark
Bond: 30 µm epoxy
Receiver: 50 ohm
Support: free-free or soft spring
Boundary: PML/absorbing
```

The first credible result is the **coupon**, not the full KSP tray.
