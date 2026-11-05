# Model specification

Reference document for what the four pit models represent, what they do not
represent, and where every number came from.

## 1. Archetypes

| ID | Archetype | Internal L x W x D | Cavity volume | External envelope |
|---|---|---|---|---|
| R1 | Residential inspection pit | 600 x 450 x 500 mm | 0.135 m3 | 900 x 750 x 800 mm |
| R2 | Residential / utility pit, special roof | 1200 x 550 x 550 mm | 0.363 m3 | 1500 x 850 x 910 mm (both variants) |
| A1 | Agricultural / plantation pit | 600 x 600 x 600 mm | 0.216 m3 | 900 x 900 x 900 mm |
| I1 | Industrial pit | 1500 x 1500 x 1500 mm | 3.375 m3 | 1900 x 1900 x 1900 mm |

### Dimensional provenance

**R1 - published precedent, project-selected dimensions.**
Plan dimensions are consistent with the scale of published small inspection
chambers. CPWD DSR 2023 item 19.30.1.1 describes a 455 x 610 mm chamber at 450 mm
depth. The 600 x 450 x 500 mm combination is the project's chosen research
geometry, not a copy of that item.

**R2 - project-defined.** Retained from earlier project design. No published
specification prescribes this internal geometry.

**A1 - published precedent, project-selected.** The DCSEM PHE Specification
(December 2023) valve-chamber schedule includes 600 x 600 mm chambers at 300,
450 and 600 mm depth. This is a valve-chamber precedent, not an agricultural pit
specification, and it is used only to place the geometry at a realistic scale.
The DCSEM chambers are brick masonry; this project models reinforced concrete, so
the DCSEM construction details are not substituted.

**I1 - project-defined enlarged geometry.** Informed by larger utility chamber
precedents (DCSEM 1.0 x 1.0 and 1.2 x 1.2 m valve chambers; CPWD 1400 x 900 mm
arched manholes and 1500 mm circular manholes). It must not be described as a
nationally prescribed industrial inspection-pit size.

## 2. Construction assumptions

| Parameter | R1 | R2 | A1 | I1 | Status |
|---|---|---|---|---|---|
| Wall thickness | 150 mm | 150 mm | 150 mm | 200 mm | assumption |
| Floor thickness | 150 mm | 150 mm | 150 mm | 200 mm | assumption |
| RCC roof thickness | 150 mm | n/a | 150 mm | 200 mm | assumption |
| Concrete grade | M25 | M25 | M25 | M25 | assumption |
| Cover grade | M30 | n/a | M30 | M30 | assumption |
| Access opening | 400 x 250 | 1020 x 550 | 400 x 400 | 1200 x 1200 | project / assumption |
| Cover thickness | 75 mm | n/a | 75 mm | 100 mm | see per-pit notes |

The 75 mm cover follows a published precedent for precast RCC covers on chambers
up to 600 x 600 mm (DCSEM PHE 2023). That precedent does not establish a cover
size for these pits, and it does not apply at the I1 span.

Wall, floor and roof thicknesses, grades and the reinforcement layout are
modelling defaults from earlier project planning. They have not been structurally
checked and are not construction instructions.

## 3. R2 roof assembly

R2 does not have a roof slab spanning the walls. The **walls rise to the roof
concrete and metal lid surface level** (700 mm above the internal floor), forming
a continuous ring that the lid bears on. Nothing is left unclad at the perimeter.

The concrete strip is part of the lid structure and is present in **every**
variant. Paver coverage depends on the variant: the open-aperture case leaves the
lid uncovered so the aperture is genuinely open, while the complete assembly
covers the entire top with no cutout.

| Component | Specification | Status |
|---|---|---|
| Concrete strip | 180 x 550 mm, full internal width | project-defined |
| Strip thickness | 150 mm | assumption |
| Metal lid region | 1020 x 550 mm | project-defined |
| Metal plate | 6 mm nominal, flush with the strip top | assumption |
| Wall ring top level | 700 mm above internal floor (D + strip) | project |
| Pavers | 60 mm layer over the entire top | project |

Variants:

| Case | Lid layers present | Paver coverage | Structure top |
|---|---|---|---|
| R2-01 | Concrete strip, **no metal plate** (open aperture) | ring with cutout at the lid | 760 mm |
| R2-04 | Concrete strip + flush metal plate (complete) | entire top, no cutout | 760 mm |

Both variants have the same envelope (1500 x 850 x 910 mm), the same concrete
volume and the same reinforcement. They differ in the 6 mm metal plate and in
paver coverage, so the pair compares an open aperture against the finished,
fully covered lid.

Paver volumes follow directly: 0.0765 m3 when covering the whole 1500 x 850 mm
top (R2-04), and 0.04284 m3 for the ring around the 1020 x 550 mm aperture
(R2-01).

Genuinely unresolved and deliberately not invented:

- metal plate alloy
- plate support arrangement
- plate fastening and anchoring
- lid frame geometry
- bedding layer below the pavers
- whether pavers are bonded or dry-laid
- the interface between the metal lid and the concrete strip
- whether an RCC lid base exists beneath the plate (parameter present, value 0)

These appear in every R2 report.

## 4. Reinforcement

The layout is the earlier project planning assumption:

| Component | R1, R2, A1 | I1 |
|---|---|---|
| Grade | Fe500D | Fe500D |
| Roof bars | 8 mm @ 150 mm, both layers, both directions | 10 mm @ 150 mm, both layers |
| Wall bars | 8 mm @ 150 mm, both faces, both directions | 10 mm @ 150 mm, both faces |
| Floor bars | 8 mm @ 150 mm, bottom layer, both directions | 10 mm @ 150 mm, bottom layer |
| Concrete cover | 40 mm | 40 mm |

Perpendicular layers are stacked one bar diameter apart so bars never occupy the
same space at a crossing. Roof bars are generated per roof strip, so no bar
crosses the access opening.

This layout has **not** been structurally checked. It is not an approved
reinforcement design and not a fabrication instruction.

## 5. Materials

Construction identity and electromagnetic identity are stored separately. The
construction grade must never be read as a dielectric constant.

| Material | Construction identity | eps_r | sigma (S/m) | mu_r | Confidence |
|---|---|---|---|---|---|
| concrete_M25 | M25 RCC, provisional | 5.3 | 0.029 | 1 | low |
| concrete_M30 | M30 precast, provisional | 5.3 | 0.029 | 1 | low |
| steel_Fe500D | Fe500D bars, provisional | 1 | 1.0e7 | 1 | none |
| steel_mild_lid | 6 mm mild steel plate | 1 | 1.0e7 | 1 | none |
| concrete_paver | 60 mm concrete pavers | 5.3 | 0.029 | 1 | low |
| air | pit interior | 1 | 0 | 1 | high |

| Medium | eps_r | sigma (S/m) | Confidence |
|---|---|---|---|
| S1 dry soil | 3 | 0.00015 | low |
| S2 intermediate soil | 15 | 0.035 | low |
| S3 wet soil | 30 | 0.15 | low |
| C1 concrete surround | 5.3 | 0.029 | low |

The concrete and soil values are earlier project simulation estimates around
868 MHz, not measurements. Steel conductivity is a typical-value placeholder.
The three soils are generic scenarios, not sampled soils, and C1 applies the
same concrete estimates used for the pit walls to the whole surrounding domain.
Permittivity and conductivity are frequency dependent in reality;
single-frequency values are used here and flagged as such.

## 6. Surrounding medium

The medium surrounds the pit as a bottom slab, four side slabs and an optional
top ring. Slabs touch the pit exterior but never overlap it, so no boolean
subtraction is needed and every exterior interface stays explicit.

Three soil scenarios (S1, S2, S3) and one fully concrete surround (C1) share the
same domain geometry and margins. C1 represents the pit cast into a larger
concrete mass rather than set in soil. It keeps its own material identity so the
structural concrete volume check for the pit itself is unaffected.

Domain margins (600 mm side, 300 mm below for R1/R2/A1; 800/400 for I1) are
initial modelling assumptions. The final domain size must follow
simulation-domain convergence checks.

`run_all` covers the 12 soil cases; `run_concrete_surround` produces the four C1
cases.

## 7. Validation criteria

A model is complete only when `validate_geometry` returns PASS:

- internal and external dimensions match the configuration to 1e-9 m
- cavity volume equals `L x W x D` to 1e-9 relative
- each component's mesh encloses its stated box volume to 1e-9 relative
- assembled concrete volume equals an independent configuration formula
- no unintended overlap between solid components
- every reinforcement bar is fully contained in a structural solid
- no solid intrudes into the internal air region
- every component resolves to a material with construction, EM and provenance
- every surface is closed: each edge shared by exactly two triangles

## 8. Blocked deliverables

- **Tetrahedral / volume meshing.** Requires PDE Toolbox, which is not installed.
  Only surface triangulation is produced. No case report claims a volume mesh.
- **Electromagnetic results.** No solver is part of this workflow. STL and
  material manifests are prepared for a later solver, and nothing here is an EM
  simulation.
- **Segmented I1 cover.** DCSEM specifies segmented RCC covers with lifting hooks
  and a galvanised MS angle frame for covers above 1000 x 1000 mm. A single panel
  is modelled; the segmented arrangement and frame are documented gaps.

## 9. What these models are not

They are not buildable specifications, structural designs, or verified
representations of any specific installed pit. They are parametric research
archetypes whose geometry is traceable to either a published precedent or an
explicit project assumption.
