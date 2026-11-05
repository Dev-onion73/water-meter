# RCE Pit Penetration Test — MATLAB-Only Pit Modelling Plan

Technical planning report · MATLAB R2026b Update 1 · 4 pit archetypes · Geometry, construction details, materials and EM-ready modelling

## 1. Project objective and scope

The immediate objective is to develop four representative underground pit environments as parametric, three-dimensional MATLAB models. These models will represent the physical construction of the pits and provide the geometry and material regions required for subsequent electromagnetic penetration studies.

This phase is specifically about the pits. Antenna design and antenna candidate comparisons are outside the scope of this report.

We will use MATLAB R2026b as the sole modelling environment:

- Create all pit geometry programmatically in MATLAB.
- Define concrete, steel, soil, air and paver material regions.
- Model roof slabs, access openings, covers and the special R2 roof.
- Represent reinforcement where needed.
- Generate and inspect 3D geometry and meshes.
- Validate dimensions, volumes, component placement and material assignments.
- Export simulation-ready geometry and documentation from MATLAB.

We will not make FreeCAD, openEMS, gprMax or ParaView dependencies of the pit-modelling workflow. If a required full-wave electromagnetic solver is not available natively in the installed MATLAB products, that limitation will be documented separately. We will not describe a geometry model as a completed EM simulation.

The central design principle: one reusable MATLAB modelling framework will generate all four pits from configuration files. We will not build four independent, manually maintained models.

## 2. The four pit archetypes

The four internal cavity dimensions are retained from our existing project specification.

| ID | Archetype                     | Internal length | Internal width | Internal depth | Internal volume |
| -- | ----------------------------- | --------------- | -------------- | -------------- | --------------- |
| R1 | Residential inspection pit    | 600 mm          | 450 mm         | 500 mm         | 0.135 m³        |
| R2 | Residential / utility pit     | 1200 mm         | 550 mm         | 550 mm         | 0.363 m³        |
| A1 | Agricultural / plantation pit | 600 mm          | 600 mm         | 600 mm         | 0.216 m³        |
| I1 | Industrial pit                | 1500 mm         | 1500 mm        | 1500 mm        | 3.375 m³        |
|    | Total                         |                 |                |                | 4.089 m³        |

Volumes are calculated from the proposed internal dimensions. They are cavity volumes, not external construction volumes.

### Important dimensional provenance

We need to preserve a distinction throughout the project documentation:

- R1: selected using published small inspection-chamber dimensional precedents.
- A1: selected using a published 600 × 600 mm valve-chamber precedent with a 600 mm depth.
- I1: a project-defined enlarged experimental geometry informed by larger utility chamber precedents.
- R2: a project-defined geometry based on our earlier design work.

These are representative research archetypes, not four dimensions copied from a single Indian standard. In particular, we must not claim that 1500 × 1500 × 1500 mm is a nationally prescribed industrial inspection-pit size.

## 3. Dimensional references and justification

The following references establish the engineering precedents behind the selected dimensions. The reference dimensions are not necessarily identical to our proposed pit dimensions.

### 3.1 R1 — Residential inspection pit

Published dimensional precedent

Project dimension: 600 × 450 × 500 mm internally.

Relevant references:

1. CPWD Delhi Schedule of Rates, 2023, item 19.30.1.1, describes a brick masonry inspection chamber with internal dimensions of 455 × 610 mm and a depth of 450 mm. It specifies a light-duty cover and frame, RCC top slab, foundation concrete and internal plastering.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://quickboq.in\&sz=32)

   CPWD Civil 2023+1

2. CPWD Specifications, 2009, Clause 19.4, includes a 1200 × 900 mm manhole design, with RCC, masonry, foundation and cover details. This is a larger comparator, not the basis of the R1 dimensions.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://cpwd.gov.in\&sz=32)

   cpwd.gov.in+1

3. The earlier project reference to the India Pavilion Osaka technical specifications gives a 450 × 600 mm inspection-chamber dimensional precedent for shallow installations. This is a project-specific technical specification, not a national Indian standard.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://www.indembassy-tokyo.gov.in\&sz=32)

   www\.indembassy-tokyo.gov.in



Why we retain 600 × 450 × 500 mm:

- Its plan dimensions are consistent with the scale of published small inspection chambers.
- Its 500 mm depth is close to the 450 mm CPWD precedent.
- It provides a compact residential-scale cavity for studying roof and wall penetration.

The 600 × 450 × 500 mm combination is our selected research geometry; it is not an exact copy of CPWD item 19.30.1.1.

### 3.2 R2 — Residential / utility pit

Project-defined geometry

Project dimension: 1200 × 550 × 550 mm internally.

R2 is retained from our earlier project design. We have not established a published specification that prescribes this exact internal geometry.

Its distinguishing feature is the roof assembly:

- Overall roof footprint: 1200 × 550 mm.
- Metal-reinforced access-lid region: 1020 × 550 mm.
- Remaining concrete strip: 180 × 550 mm.
- Decorative concrete pavers: 60 mm thick, covering the roof surface continuously.
- Nominal metal plate thickness: 6 mm, as a modelling assumption.

The roof dimensions add up:

\\[ 1020+180=1200\text{ mm} \\]

The 6 mm plate and 60 mm paver thickness are project modelling choices, not verified requirements from a construction standard.

R2 will be especially important because it permits us to distinguish the effects of an open access aperture, metal plate, and metal-plus-paver roof.

### 3.3 A1 — Agricultural / plantation pit

Published dimensional precedent

Project dimension: 600 × 600 × 600 mm internally.

The strongest dimensional precedent is the DCSEM Specification for Public Health Engineering Works, December 2023, published by the Directorate of Construction, Services and Estate Management, Department of Atomic Energy, Government of India.

Its schedule includes:

- 600 × 600 mm internal valve chambers.
- Depth options of 300, 450 and 600 mm.
- A 600 × 600 × 600 mm chamber is therefore explicitly represented in its schedule.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

  dcsem.gov.in+1



The specification also describes construction details for these valve chambers, including:

- 230 mm brick masonry.
- Cement mortar 1:4.
- 150 mm thick concrete foundation bed.
- 150 mm offset around the bed.
- 15 mm cement plaster with waterproofing compound on internal and external surfaces.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

  dcsem.gov.in



Important distinction: This is a valve-chamber precedent, not an agricultural pit specification. We are using the dimensional precedent to define a representative 600 mm cube for our agricultural/plantation environment.

### 3.4 I1 — Industrial pit

Project-defined enlarged geometry

Project dimension: 1500 × 1500 × 1500 mm internally.

We have not found an Indian national standard prescribing this exact dimension for a general industrial inspection pit.

Relevant larger chamber precedents include:

1. DCSEM PHE 2023 includes 1 m × 1 m and 1.2 m × 1.2 m clear internal valve-chamber options.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

   dcsem.gov.in

2. CPWD Specifications 2009 includes a 1400 × 900 mm arched manhole design and larger circular manhole drawings, including 1500 mm diameter configurations. These are not 1500 mm square pits.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://cpwd.gov.in\&sz=32)

   cpwd.gov.in

3. DCSEM PHE 2023 specifies a special precast RCC cover arrangement for chambers above 1000 × 1000 mm, with the slab divided into at least three parts or more, together with lifting hooks and a galvanised MS angle frame.&#x20;

   [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

   dcsem.gov.in



Why we retain 1500 × 1500 × 1500 mm:

- It creates a substantially larger industrial-scale cavity.
- It provides a larger roof and wall area for testing penetration and shielding effects.
- It extends the model beyond the dimensions of ordinary small inspection chambers.

This is an experimental geometry informed by larger utility chamber precedents, not a claimed standard industrial pit size.

## 4. Construction specifications to be represented

We need to distinguish the dimensions of the cavity from the thicknesses and construction details surrounding it.

The following table records our current proposed modelling specification. The thicknesses and reinforcement layouts are provisional research assumptions, unless a source is explicitly identified.

### 4.1 Wall, floor and roof construction

| Parameter                  | R1     | R2               | A1     | I1      |
| -------------------------- | ------ | ---------------- | ------ | ------- |
| Internal length            | 600 mm | 1200 mm          | 600 mm | 1500 mm |
| Internal width             | 450 mm | 550 mm           | 600 mm | 1500 mm |
| Internal depth             | 500 mm | 550 mm           | 600 mm | 1500 mm |
| Wall thickness             | 150 mm | 150 mm           | 150 mm | 200 mm  |
| Floor thickness            | 150 mm | 150 mm           | 150 mm | 200 mm  |
| Main RCC roof thickness    | 150 mm | Special assembly | 150 mm | 200 mm  |
| Proposed concrete grade    | M25    | M25              | M25    | M25     |
| Precast access-cover grade | M30    | Custom           | M30    | M30     |

Provenance of these construction values:

- The 150 mm concrete bed in the DCSEM specification is a published precedent for the foundation bed of the specified brick-masonry valve chamber. It does not prescribe a 150 mm RCC pit floor for our four archetypes.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

  dcsem.gov.in+1

- DCSEM specifies a minimum 75 mm precast RCC cover for chambers up to 600 × 600 mm, using nominal reinforcement of 100 kg/m³. This is a cover specification, not a requirement for our complete roof slab.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

  dcsem.gov.in

- The DCSEM specification treats larger-than-1000 × 1000 mm chamber covers separately, including segmented cover construction and metal framing.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

  dcsem.gov.in

- Our 150 mm and 200 mm RCC wall/floor/roof thicknesses, M25 concrete grade and M30 precast-cover grade are project modelling defaults. They have not been established as structural requirements for these four pits.

We will retain these defaults for the initial model, but keep them editable in the MATLAB configuration files.

### 4.2 Reinforcement representation

The previous proposed reinforcement layout is:

| Component              | R1, R2, A1                                     | I1                                              |
| ---------------------- | ---------------------------------------------- | ----------------------------------------------- |
| Reinforcement grade    | Fe500D                                         | Fe500D                                          |
| Roof bars              | 8 mm @ 150 mm, both directions, top and bottom | 10 mm @ 150 mm, both directions, top and bottom |
| Wall bars              | 8 mm @ 150 mm, both directions, each face      | 10 mm @ 150 mm, both directions, each face      |
| Floor bars             | 8 mm @ 150 mm, both directions, bottom         | 10 mm @ 150 mm, both directions, bottom         |
| Nominal concrete cover | 40 mm                                          | 40 mm                                           |

These reinforcement layouts are not taken from the DCSEM chamber schedule or the CPWD manhole drawings. They are provisional design assumptions from our earlier project planning.

They have not been structurally checked. We will not represent them as approved reinforcement designs or fabrication instructions.

For MATLAB modelling, each reinforcement bar will be represented as a separate geometric entity with its own material identity. This lets us preserve the construction model and later decide whether the electromagnetic model needs explicit bars, a simplified reinforcement representation or a homogenised approximation.

### 4.3 R2 special roof assembly

[poklopci za okna - poklopci za ispunu - pristupni poklopci](https://images.openai.com/static-rsc-4/HJx-xUtZREX5Zkc9SULepYjfnHyYtqZYv1SQuFc0cXyNDXTgpQ2AS7nvqHfAtLoADaxlrJaqgWUg_F0hGwJJ-iILac004aVNwBQHv-Dzh6lSTfjpWG8mIwKBcGu4wnj3NlsV3WjIpKSdkq7hkfFwAXQs6vv0hEyAjBLUJZPvEwM?purpose=inline)

[aco.hr](https://www.aco.hr/proizvodi/poklopci-za-ispunu/toptek-uniface-deep?utm_source=chatgpt.com)

R2 requires a separate modelling function rather than the standard RCC roof function.

| Layer / component       | Current specification  | Status                 |
| ----------------------- | ---------------------- | ---------------------- |
| Overall roof footprint  | 1200 × 550 mm          | Project-defined        |
| Metal access-lid region | 1020 × 550 mm          | Project-defined        |
| Concrete strip          | 180 × 550 mm           | Project-defined        |
| Metal plate             | 6 mm nominal thickness | Provisional assumption |
| Decorative pavers       | 60 mm thickness        | Project-defined        |
| Paver coverage          | Entire roof footprint  | Project-defined        |

The MATLAB geometry must preserve the interfaces between these components. We must not combine them into one homogeneous solid.

The following details remain unresolved and must be kept as configurable parameters rather than invented:

- Metal plate material and exact alloy.
- Plate support arrangement.
- Plate fastening and anchoring.
- Lid frame geometry.
- Bedding layer below the pavers.
- Whether the pavers are bonded or simply laid.
- The exact interface between the metal lid and the concrete strip.

These details matter because they can affect the electromagnetic boundary conditions.

## 5. Material specification for the pit models

We need to maintain two different types of material information:

1. Construction material properties: what the pit is physically made from.
2. Electromagnetic material properties: how those materials interact with the radio-frequency field.

The construction material identity must not be confused with an assumed dielectric constant or conductivity.

### 5.1 Construction material database

| Component               | Material            | Current modelling specification |
| ----------------------- | ------------------- | ------------------------------- |
| Walls                   | Reinforced concrete | M25, provisional                |
| Floor                   | Reinforced concrete | M25, provisional                |
| RCC roof                | Reinforced concrete | M25, provisional                |
| Precast cover           | Reinforced concrete | M30, provisional                |
| Reinforcement           | Steel               | Fe500D, provisional             |
| R2 access lid           | Mild steel          | 6 mm nominal plate              |
| R2 decorative surface   | Concrete pavers     | 60 mm                           |
| Pit interior            | Air                 | Air region                      |
| Surrounding environment | Soil                | Three separate soil scenarios   |

The DCSEM specification describes brick masonry for its referenced valve chambers. Our project models use reinforced concrete as the proposed construction representation. We should not silently substitute the DCSEM brick walls for our RCC walls simply because the DCSEM document provides useful chamber dimensions.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

dcsem.gov.in+1



### 5.2 Electromagnetic material database

The earlier project material assumptions were:

| Material scenario    | Relative permittivity \\(\epsilon_r\\) | Conductivity \\(\sigma\\) (S/m) |
| -------------------- | -------------------------------------- | ------------------------------- |
| Dry soil S1          | 3                                      | 0.00015                         |
| Intermediate soil S2 | 15                                     | 0.035                           |
| Wet soil S3          | 30                                     | 0.15                            |
| Concrete             | 5.3                                    | 0.029                           |
| Air                  | 1                                      | 0                               |

These are initial simulation assumptions, not measured material properties for the actual test site.

In particular:

- The concrete values are an earlier modelling estimate around the operating frequency, not a verified measurement of our concrete mixture.
- The three soil cases are generic scenarios, not measured dry, intermediate and wet soil samples.
- Conductivity and permittivity must be treated as frequency-dependent quantities where adequate material data are available.
- We should preserve the original assumed values in the project configuration and allow revised values to be entered without changing the geometry code.

For each material, MATLAB should store:

```
material.name
material.epsilon_r
material.conductivity
material.relative_mu
material.frequency
material.source
material.confidence
material.notes
```

This ensures that every electromagnetic material assignment has traceable provenance.

### 5.3 Soil modelling

The soil domain will surround the entire pit, not just the cavity.

We will create three interchangeable soil configurations:

- S1 — dry soil.
- S2 — intermediate-moisture soil.
- S3 — wet soil.

Each pit can be generated with each soil configuration. This creates a 4 × 3 environment matrix:

| Pit | Dry soil | Intermediate soil | Wet soil |
| --- | -------- | ----------------- | -------- |
| R1  | R1-S1    | R1-S2             | R1-S3    |
| R2  | R2-S1    | R2-S2             | R2-S3    |
| A1  | A1-S1    | A1-S2             | A1-S3    |
| I1  | I1-S1    | I1-S2             | I1-S3    |

This gives us twelve initial environment configurations.

The external soil volume will be adjustable. Its final dimensions will be determined by the simulation-domain requirements and convergence checks, not arbitrarily fixed at this stage.

## 6. MATLAB R2026b modelling architecture

We will use MATLAB for the complete pit construction and model-management workflow.

There are two distinct geometry representations.

### 6.1 Construction geometry

This represents the physical pit as it would be assembled.

It will contain:

- Four individual walls.
- Floor slab.
- RCC roof slab.
- Access opening.
- Removable access cover.
- Reinforcement bars.
- Concrete strip and metal plate for R2.
- Pavers for R2.
- External soil volume.
- Internal air cavity.

Every component will have its own identity, dimensions and material assignment.

### 6.2 Electromagnetic geometry

This representation will be generated from the construction geometry.

It will contain:

- Concrete volumes.
- Steel volumes.
- Air cavity.
- Paver volume.
- Surrounding soil volume.
- Interfaces between materials.
- Any simplified reinforcement representation that is justified for the simulation.

The construction geometry remains the reference model. The electromagnetic model is a derived representation and must not alter the original physical dimensions.

### 6.3 Coordinate system

All pits will use the same coordinate convention.

Common coordinate reference

Conceptual orientation only; not to scale.

The coordinate definitions will be:

- X = pit length.
- Y = pit width.
- Z = vertical direction.
- Internal floor reference = Z = 0.
- Internal roof reference = Z = D.
- Internal cavity bounds = `(0,0,0)` to `(L,W,D)`.

Walls, floor and roof will be generated around this internal reference.

For example, R1 with the provisional 150 mm wall and floor thicknesses will have:

- Internal length: 600 mm.
- External length: 900 mm.
- Internal width: 450 mm.
- External width: 750 mm.
- Internal depth: 500 mm.
- Floor and roof thickness: 150 mm each.

Its provisional external envelope will therefore be 900 × 750 × 800 mm, excluding any additional frame, bedding or surface finish.

For I1, using the provisional 200 mm walls and floor/roof thicknesses, the corresponding external envelope will be 1900 × 1900 × 1900 mm.

These are calculated model envelopes, not sourced construction dimensions.

### 6.4 MATLAB functionality

The available MATLAB products and the current diagnostic results give us the following starting point:

| MATLAB component           | Intended use                                                             | Current status                                                                     |
| -------------------------- | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| MATLAB base                | Parametric geometry, calculations, graphics, reports and file management | Installed                                                                          |
| PDE Toolbox                | Geometry objects and finite-element meshing                              | License test returned 1, but installation/function availability remains unverified |
| Antenna Toolbox            | Not required for this pit-only phase                                     | Installed, but outside this report's scope                                         |
| Communications Toolbox     | Not required for pit construction                                        | Installed                                                                          |
| Parallel Computing Toolbox | Parallel environment generation and parameter studies                    | Recently installed; actual parallel-pool test still required                       |
| RF Toolbox                 | Not required for construction geometry                                   | License test returned 1, but installed-product status remains unverified           |

The earlier checks did not find `multicuboid` or `fegeometry`, and PDE Toolbox did not appear in the `ver` product list. A successful license test alone does not prove that a toolbox is installed.

MathWorks documents the PDE Toolbox geometry workflow using `fegeometry`, `multicuboid`, triangulations and finite-element meshes.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.mathworks.com\&sz=32)

MATLAB & Simulink+2



We will therefore use a two-level MATLAB implementation:

Level 1 — MATLAB base geometry

Use MATLAB's native graphics and numerical geometry functionality to construct and display the pit components, maintain vertices and faces, perform geometric calculations and save the models.

Level 2 — PDE Toolbox geometry and meshing

If the installed product is verified, use its geometry and meshing functionality for the appropriate finite-element representations.

We will not make the first stage dependent on `fegeometry` or `multicuboid` until their availability has been confirmed.

## 7. MATLAB project directory structure

The project will be organised around reusable functions and independent pit configurations.

```
RCE_Pit_Modeling/
│
├── RCE_Pit_Modeling.prj
├── main.m
│
├── configuration/
│   ├── project_config.m
│   ├── R1_config.m
│   ├── R2_config.m
│   ├── A1_config.m
│   ├── I1_config.m
│   ├── material_database.m
│   └── soil_database.m
│
├── geometry/
│   ├── create_pit.m
│   ├── create_walls.m
│   ├── create_floor.m
│   ├── create_roof.m
│   ├── create_access_opening.m
│   ├── create_access_cover.m
│   ├── create_reinforcement.m
│   ├── create_r2_roof.m
│   └── create_soil_domain.m
│
├── mesh/
│   ├── generate_surface_mesh.m
│   ├── generate_volume_mesh.m
│   ├── refine_mesh.m
│   └── validate_mesh.m
│
├── validation/
│   ├── validate_dimensions.m
│   ├── validate_volumes.m
│   ├── validate_intersections.m
│   ├── validate_material_regions.m
│   └── validate_geometry.m
│
├── visualization/
│   ├── plot_pit.m
│   ├── plot_pit_cutaway.m
│   ├── plot_roof_assembly.m
│   ├── plot_reinforcement.m
│   ├── plot_material_regions.m
│   └── plot_dimensions.m
│
├── analysis/
│   ├── calculate_cavity_volume.m
│   ├── calculate_concrete_volume.m
│   ├── calculate_steel_volume.m
│   └── generate_geometry_report.m
│
├── simulation_preparation/
│   ├── create_em_geometry.m
│   ├── assign_em_materials.m
│   ├── generate_simulation_domain.m
│   └── export_simulation_data.m
│
└── results/
    ├── geometry/
    ├── meshes/
    ├── material_data/
    ├── validation/
    ├── figures/
    └── reports/
```

All configuration, geometry, validation, visualisation and analysis functions will be MATLAB `.m` files.

The primary project files will also include:

- `.mat` files containing the complete geometry data.
- MATLAB figures (`.fig`) for editable visualisation.
- PNG/PDF reports generated directly by MATLAB.
- Mesh files and material manifests for subsequent simulation use.

The `.mat` model will remain our authoritative source. Exported geometry files will be derived outputs, not the only copies of the model.

## 8. How we will construct the pits

The modelling will be done in a controlled sequence.

## Pit construction sequence

1. Define the internal cavity

   Create the exact rectangular internal dimensions using the selected pit configuration.
2. Create the floor

   Add the floor thickness below the internal floor reference.
3. Create the four walls

   Generate each wall independently, maintaining the correct internal dimensions and external thickness.
4. Create the roof

   Generate the roof slab, access opening and associated support geometry.
5. Create the access cover

   Model the removable cover separately from the roof slab.
6. Add reinforcement

   Generate individual bars, spacing, diameter and concrete cover using the provisional reinforcement configuration.
7. Create the surrounding soil

   Generate the external soil volume and retain its material identity.
8. Create the air cavity

   Preserve the internal air region as a separate volume.
9. Validate and visualise

   Check geometry, dimensions, volumes, overlaps and material boundaries.

### 8.1 R1 — First complete implementation

R1 will be our first complete MATLAB model.

It is the smallest pit and has a reasonably well-supported dimensional precedent. It is also a useful test of our geometry functions before moving to the larger and more complicated models.

R1 will contain:

1. Four 150 mm provisional RCC walls.
2. A 150 mm provisional RCC floor.
3. A 150 mm provisional RCC roof.
4. A separate roof opening.
5. A separate removable precast access cover.
6. Provisional reinforcement geometry.
7. Internal air cavity.
8. External soil domain.

The roof opening and cover dimensions must be defined as separate parameters. We should not assume that the entire roof is an opening or that a particular cover size has already been established.

### 8.2 R2 — Special roof implementation

After R1, we will implement R2.

The geometry function will construct:

- Concrete roof strip.
- Metal access lid.
- Metal plate.
- Paver layer.
- Supporting and interface geometry once defined.

We will also generate separate roof configurations for comparison:

| Case  | Roof configuration     |
| ----- | ---------------------- |
| R2-01 | Open aperture          |
| R2-02 | Metal plate only       |
| R2-03 | Metal plate and pavers |
| R2-04 | Complete roof assembly |

This is important because the roof assembly is one of the principal variables in the penetration investigation.

### 8.3 A1 — Agricultural pit

A1 will reuse the same geometry functions as R1, but with 600 mm internal dimensions in all three directions.

The model will include the provisional 150 mm wall, floor and roof construction, separate cover and reinforcement.

### 8.4 I1 — Industrial pit

I1 will use the same modelling framework but with:

- 200 mm provisional walls.
- 200 mm provisional floor.
- 200 mm provisional roof.
- Larger access-cover arrangement.
- Separate reinforcement geometry.

Its larger cover will be modelled as a separate component. We will investigate a segmented cover arrangement as a construction precedent because DCSEM specifies segmented RCC covers for chambers exceeding 1000 × 1000 mm. The exact segment dimensions will remain project parameters.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

dcsem.gov.in



## 9. Geometry validation and quality control

We will not consider a pit model complete simply because it looks correct in a 3D figure.

Each pit must pass a defined validation procedure.

| Validation          | What MATLAB must verify                         |
| ------------------- | ----------------------------------------------- |
| Internal dimensions | Exact length, width and depth                   |
| External dimensions | Correct wall, floor and roof thickness          |
| Cavity volume       | Agreement with calculated volume                |
| Wall geometry       | Four walls correctly positioned                 |
| Floor geometry      | No unintended cavity intrusion                  |
| Roof geometry       | Correct footprint and opening                   |
| Cover geometry      | Correct size, position and seating              |
| Reinforcement       | Correct diameter, spacing and cover             |
| Material assignment | Every component has the intended material       |
| Intersections       | No unintended overlaps or gaps                  |
| Soil region         | Correct relationship with external pit surfaces |
| Mesh quality        | No invalid or degenerate elements               |

### 9.1 Volume validation

For the internal cavity:

\\[ V=LWD \\]

For example, R1:

\\[ V=0.6\times0.45\times0.5 =0.135\text{ m}^3 \\]

MATLAB will calculate this independently from the configured dimensions and compare it against the geometry-derived cavity volume.

### 9.2 Geometric integrity

The validation process will specifically check:

- Wall-to-floor intersections.
- Wall-to-roof intersections.
- Cover-to-frame intersections.
- R2 plate-to-concrete interfaces.
- Paver alignment and coverage.
- Reinforcement-to-concrete placement.
- Soil-to-external-wall interfaces.

A component that is visually hidden inside another component must not be silently discarded. We need to know whether it represents a real construction interface or an unintended overlap.

### 9.3 Mesh validation

For the mesh representation, we will examine:

- Element quality.
- Mesh density.
- Boundary conformity.
- Material-region preservation.
- Mesh convergence for subsequent simulation applications.

If PDE Toolbox is available, its tetrahedral meshing functionality can be used for 3D finite-element meshes. MathWorks documents tetrahedral elements for three-dimensional PDE meshes.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://uk.mathworks.com\&sz=32)

MATLAB & Simulink+1



## 10. Parallel Computing Toolbox in our pit workflow

The recently installed Parallel Computing Toolbox will be useful once the basic geometry functions are working.

We can generate independent configurations in parallel:

- R1 with S1, S2 and S3.
- R2 with S1, S2 and S3.
- A1 with S1, S2 and S3.
- I1 with S1, S2 and S3.

The twelve configurations can be assigned as independent jobs.

We can also use parallel execution for:

- Geometry parameter sweeps.
- Alternative wall thicknesses.
- Different roof configurations.
- Soil-domain size comparisons.
- Mesh refinement studies.

However, the installation still needs a successful `parpool('Processes')` test. Your earlier output showed accessible parallel functions and an available license, but it did not yet establish that a worker pool starts successfully.

We will avoid running multiple large 3D mesh jobs simultaneously until we have measured memory use and performance.

## 11. Project execution schedule

The following is the order I recommend. Each phase has a clear completion condition.

| Phase | Work                                  | Completion condition                                 |
| ----- | ------------------------------------- | ---------------------------------------------------- |
| P0    | MATLAB environment verification       | Required MATLAB functions and toolboxes confirmed    |
| P1    | Project setup and configuration files | Four pit configurations load correctly               |
| P2    | R1 geometry                           | Complete R1 construction model                       |
| P3    | R1 validation                         | Dimensions, volumes and intersections pass           |
| P4    | R2 geometry                           | Special roof assembly completed and validated        |
| P5    | A1 geometry                           | Complete A1 model validated                          |
| P6    | I1 geometry                           | Complete I1 model validated                          |
| P7    | Soil integration                      | All four pits have three soil configurations         |
| P8    | Mesh generation                       | Validated mesh representations                       |
| P9    | Simulation preparation                | Material regions and simulation-domain data exported |
| P10   | Documentation                         | Complete model specification and validation reports  |

### Immediate next task: P0 and P1

Before writing the geometry functions, we need to establish which MATLAB geometry functions are actually accessible.

Run this diagnostic:

```
clc;

fprintf("===== MATLAB VERSION =====\n");
version

fprintf("\n===== PDE TOOLBOX =====\n");
ver('PDE')
which createpde -all
which fegeometry -all
which multicuboid -all
which generateMesh -all

fprintf("\n===== MATLAB GEOMETRY FUNCTIONS =====\n");
which patch -all
which triangulation -all
which delaunayTriangulation -all
which alphaShape -all
which polyshape -all

fprintf("\n===== PARALLEL COMPUTING =====\n");
ver('Distrib_Computing_Toolbox')
which parpool -all
which parfor -all

fprintf("\n===== EXPORT FUNCTIONS =====\n");
which stlwrite -all
which exportgraphics -all
```
KEY FINDING UPDATED AFTER THIS REPORT GENERATION (THE OUTPUT FOR THE ABOVE CODE IN CURRENT SETUP):

```
===== MATLAB VERSION =====

ans =

    '26.2.0.3433840 (R2026b) Update 1'


===== PDE TOOLBOX =====
----------------------------------------------------------------------------------------------------------
MATLAB Version: 26.2.0.3433840 (R2026b) Update 1
MATLAB License Number: 1086378
Operating System: Linux 7.2.7-zen1-1-zen #1 ZEN SMP PREEMPT_DYNAMIC Mon, 21 Sep 2026 18:51:10 +0000 x86_64
Java Version: Java is not loaded
----------------------------------------------------------------------------------------------------------
Warning: No properly formatted Contents.m file was found for toolbox 'PDE'. 
> In ver 
'createpde' not found.
'fegeometry' not found.
'multicuboid' not found.
'generateMesh' not found.

===== MATLAB GEOMETRY FUNCTIONS =====
built-in (/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/graphics/graphics/primitive/patch)
triangulation is a built-in method                                               % triangulation constructor
/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/polyfun/@polyshape/triangulation.m  % polyshape method
delaunayTriangulation is a built-in method  % delaunayTriangulation constructor
alphaShape is a built-in method  % alphaShape constructor
/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/polyfun/@polyshape/polyshape.m  % polyshape constructor

===== PARALLEL COMPUTING =====
----------------------------------------------------------------------------------------------------------
MATLAB Version: 26.2.0.3433840 (R2026b) Update 1
MATLAB License Number: 1086378
Operating System: Linux 7.2.7-zen1-1-zen #1 ZEN SMP PREEMPT_DYNAMIC Mon, 21 Sep 2026 18:51:10 +0000 x86_64
Java Version: Java is not loaded
----------------------------------------------------------------------------------------------------------
Warning: No properly formatted Contents.m file was found for toolbox 'Distrib_Computing_Toolbox'. 
> In ver 
/home/Monke/opt/MATLAB/R2026b/toolbox/parallel/cluster/cluster/parpool.m
built-in (/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/lang/parfor)

===== EXPORT FUNCTIONS =====
/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/polyfun/stlwrite.m
/home/Monke/opt/MATLAB/R2026b/toolbox/matlab/graphics/export/exportgraphics.p

```

This is important because we previously found a discrepancy between the PDE license test and the installed-product/function checks.

Once the diagnostic is complete, we can choose the correct implementation without writing code that depends on missing functions.

## 12. Expected final deliverables

At the end of this pit-modelling phase, the MATLAB project should contain the following.

## Pit modelling deliverables

Four complete 3D pit models

Required

R1

Residential

R2

Special metal roof

A1

Agricultural

I1

Industrial

Additional outputs

- Parametric geometry source code.
- Separate construction components.
- Material database and provenance.
- Soil scenario configurations.
- Reinforcement geometry.
- 3D assembly and cutaway figures.
- Validated surface and volume meshes, where supported.
- Geometry and material validation reports.
- MATLAB-native project documentation.
- Simulation-ready geometry datasets.

The final model should let us change a pit dimension or material parameter in its configuration file and regenerate the entire corresponding geometry without manually editing the geometry functions.

## 13. Reference register

The following are the principal references used to establish the dimensional and construction precedents.

| Reference                                                    | Relevant information                                            | Application                               |
| ------------------------------------------------------------ | --------------------------------------------------------------- | ----------------------------------------- |
| CPWD DSR 2023, item 19.30.1.1                                | 455 × 610 mm internal inspection chamber, 450 mm deep           | R1 precedent                              |
| CPWD Specifications 2009, Clause 19.4                        | 1200 × 900 mm manhole and 1400 × 900 mm arched manhole drawings | Larger chamber construction comparison    |
| DCSEM PHE Specification 2023, valve-chamber schedule         | 600 × 600 mm chamber with 600 mm depth                          | A1 precedent                              |
| DCSEM PHE Specification 2023, construction clauses 4.17–4.18 | Bed, masonry, plaster and precast cover arrangements            | Construction details and cover precedents |
| DCSEM PHE Specification 2023, larger cover clause            | Segmented RCC covers for chambers above 1000 × 1000 mm          | I1 cover modelling                        |
| Earlier India Pavilion Osaka technical specification         | 450 × 600 mm inspection chamber precedent                       | R1 dimensional comparison                 |

Primary source documents:

1\. [DCSEM — Specification for Public Health Engineering Works, December 2023](https://dcsem.gov.in/resources/uploads/public_health_engg_work/DCSEM_PHE_SPECIFICATION_DEC_2023_19163235441701429746.pdf?utm_source=chatgpt.com). See the valve chamber construction clauses, cover clauses and chamber schedule.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dcsem.gov.in\&sz=32)

dcsem.gov.in+2



2\. [CPWD Specifications, Volume 2, 2009](https://cpwd.gov.in/Publication/Specs2009V2.pdf?utm_source=chatgpt.com). See Sub-head 19, Drainage, particularly Clauses 19.3 and 19.4 and the manhole drawings.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://cpwd.gov.in\&sz=32)

cpwd.gov.in+2



3\. [CPWD Delhi Schedule of Rates, Volume II, 2021](https://cpwd.gov.in/Publication/DSR_2021_Vol_II_ENGLISH_Dir.pdf?utm_source=chatgpt.com). See item 19.30 for the 455 × 610 mm inspection chamber. The 2023 item description is also available in the cited DSR listing.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://cpwd.gov.in\&sz=32)

cpwd.gov.in+1



4\. [MathWorks — Geometry and Mesh, R2026b](https://www.mathworks.com/help/pde/geometry-and-mesh.html?utm_source=chatgpt.com). Reference for MATLAB geometry and meshing workflows.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.mathworks.com\&sz=32)

MATLAB & Simulink



5\. [MathWorks — fegeometry, R2026b](https://www.mathworks.com/help/pde/ug/fegeometry.html?utm_source=chatgpt.com). Reference for finite-element geometry objects and supported geometry sources.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.mathworks.com\&sz=32)

MATLAB



6\. [MathWorks — Mesh Data, R2026b](https://www.mathworks.com/help/pde/ug/mesh-data.html?utm_source=chatgpt.com). Reference for 2D triangular and 3D tetrahedral finite-element meshes.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://uk.mathworks.com\&sz=32)

MATLAB & Simulink



## 14. Final engineering position

The four pit dimensions are retained. We are not redesigning the archetypes at this stage.

However, our documentation will explicitly distinguish:

- Published dimensional precedents.
- Project-selected internal dimensions.
- Provisional structural construction assumptions.
- Unverified electromagnetic material parameters.
- Details that remain unresolved.

The first objective is not to produce four attractive 3D pictures. It is to produce four geometrically accurate, parametrically controlled and traceable MATLAB pit models.

The correct order is:

R1 → validation → R2 → A1 → I1 → soil integration → meshing → simulation preparation.

We should begin with R1 and establish the modelling framework there. Once R1 passes its geometric validation, the same functions can generate the other three archetypes.
