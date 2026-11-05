# Pit Modelling — Progress Record

Status of the pit-environment modelling work described in
`Context/Pit-modelling.md`. This document records what has been built, the
decisions taken, the numbers produced, and what remains open.

Scope remains exactly as planned: **the pit sample space only**. Antenna
candidates, the adaptive control loop and propagation simulation are separate
(`.dump/Antenna-research-approach.md`) and are not part of this codebase.

---

## 1. Where the work stands

| Item | State |
|---|---|
| MATLAB project | Complete and runnable |
| Archetypes modelled | 4 of 4 (R1, R2, A1, I1) |
| Surround media | 4 (S1 dry, S2 intermediate, S3 wet, C1 concrete) |
| Complete cases generated | 18 |
| Validation | 21 checks per case, all passing |
| Exports | `.mat`, ASCII STL, Markdown + CSV reports, PNG/PDF figures, material manifests |
| Meshing | Surface only — volume meshing blocked (no PDE Toolbox) |

Base matrix (12), R2 roof variants (2) and concrete-surround set (4) all
regenerate deterministically from configuration files.

---

## 2. Environment and toolchain

| Item | Value |
|---|---|
| MATLAB | R2026b Update 1 (`26.2.0.3433840`) |
| Install path | `/home/Monke/opt/MATLAB/R2026b` |
| Execution | distrobox container `debian-workstation` (Debian trixie, podman) |
| Toolboxes present | MATLAB base, Antenna, Communications, DSP, Signal, Parallel |
| Toolboxes **absent** | **PDE Toolbox, RF Toolbox** |
| Verified absent functions | `createpde`, `fegeometry`, `multicuboid`, `generateMesh` |
| Verified present | `patch`, `triangulation`, `delaunayTriangulation`, `alphaShape`, `polyshape`, `stlwrite`, `exportgraphics`, `parfor` |

MATLAB is not on the container's PATH; `scripts/run_matlab.sh` locates it and
launches with `-nodisplay -batch`, so no figure window can be created. The
project lives on an external drive that is visible inside the container at the
same absolute path (verified by `p0_diagnostic`).

The absence of PDE Toolbox is the single most consequential environment fact:
the whole modelling approach is built on base-MATLAB geometry rather than
`fegeometry`. It is recorded as a limitation, not worked around by pretending.

---

## 3. Codebase

52 MATLAB source files, no dependencies beyond base MATLAB.

```
Pit-Modelling/
├── project_startup.m              paths, headless defaults
├── run_pit.m                      one case: build → validate → export → report
├── run_all.m                      12 soil cases
├── run_r2_roof_sweep.m            R2-01 and R2-04 at soil S2
├── run_concrete_surround.m        4 pits in medium C1
├── case_name.m                    output naming
├── configuration/                 paths, tolerances, material and medium DBs,
│                                  four archetype configs, pit_config normalizer
├── geometry/                      box primitive and component builders
├── assembly/                      scene assembly and bounds
├── validation/                    five check groups + aggregator
├── analysis/                      volume calculations, report writer
├── visualization/                 six figure types
├── simulation_preparation/        .mat, STL and manifest export
├── scripts/                       run_matlab.sh, p0_diagnostic.m, check_stl.py
├── results/                       generated artefacts
└── docs/                          README and model specification
```

---

## 4. Modelling framework

**Component model.** Every physical part is one or more axis-aligned cuboids
carrying its own vertices, faces, material key, role and provenance. There is no
CSG, no boolean subtraction and no solver geometry object. This survives the
absence of PDE Toolbox and exports cleanly to STL.

**Roles.** `solid` (walls, slabs, pavers, soil), `embedded` (reinforcement inside
concrete), `void` (air cavity, used for region mapping and intrusion tests, never
exported).

**Units.** Archetype configuration files are authored in **millimetres** because
that is how construction dimensions are documented. `pit_config()` converts once;
all geometry, validation, export and plotting code works in **metres** only.

**Coordinate convention.** Internal cavity occupies `(0,0,0)` to `(L,W,D)`.
Floor slab below `z = 0`, walls around the internal footprint, roof above
`z = D`. External envelope is the internal dimension plus wall thickness on each
side.

**Geometry decomposition.** Openings and rings are never cut out of a parent
solid; they are built as non-overlapping strips. The roof around an access
opening is four strips, the paver ring is four strips, and the surrounding medium
is six slabs. Every interface is therefore explicit and every component remains a
closed manifold.

**Determinism.** No randomness anywhere. Bar positions, volumes and report text
are identical on every run; verified by hashing reports across reruns.

---

## 5. Pit archetypes

| ID | Archetype | Internal L × W × D | Cavity volume | External envelope |
|---|---|---|---|---|
| R1 | Residential inspection pit | 600 × 450 × 500 mm | 0.135 m³ | 900 × 750 × 800 mm |
| R2 | Residential / utility, special roof | 1200 × 550 × 550 mm | 0.363 m³ | 1500 × 850 × 910 mm |
| A1 | Agricultural / plantation pit | 600 × 600 × 600 mm | 0.216 m³ | 900 × 900 × 900 mm |
| I1 | Industrial pit | 1500 × 1500 × 1500 mm | 3.375 m³ | 1900 × 1900 × 1900 mm |

### Dimensional provenance

- **R1 — published precedent, project-selected.** Scale consistent with published
  small inspection chambers (CPWD DSR 2023 item 19.30.1.1: 455 × 610 mm at 450 mm
  depth). The 600 × 450 × 500 mm combination is the project's own research
  geometry, not a copy of that item.
- **R2 — project-defined**, retained from earlier design. No published
  specification prescribes this internal geometry.
- **A1 — published precedent, project-selected.** DCSEM PHE Specification
  (December 2023) lists 600 × 600 mm valve chambers at 300/450/600 mm depth. That
  is a valve-chamber precedent, not an agricultural pit specification. The DCSEM
  chambers are brick masonry; this project models reinforced concrete and does
  not substitute the DCSEM construction details.
- **I1 — project-defined enlarged geometry** informed by larger chamber
  precedents (DCSEM 1.0 × 1.0 and 1.2 × 1.2 m valve chambers; CPWD 1400 × 900 mm
  arched manholes, 1500 mm circular manholes). It is **not** a nationally
  prescribed industrial pit size and is never described as one.

### Construction assumptions

| Parameter | R1 | R2 | A1 | I1 | Status |
|---|---|---|---|---|---|
| Wall thickness | 150 | 150 | 150 | 200 mm | assumption |
| Floor thickness | 150 | 150 | 150 | 200 mm | assumption |
| RCC roof thickness | 150 | n/a | 150 | 200 mm | assumption |
| Concrete grade | M25 | M25 | M25 | M25 | assumption |
| Cover grade | M30 | n/a | M30 | M30 | assumption |
| Access opening | 400 × 250 | 1020 × 550 | 400 × 400 | 1200 × 1200 mm | project / assumption |
| Cover thickness | 75 | n/a | 75 | 100 mm | published / assumption |
| Reinforcement | 8 @ 150 | 8 @ 150 | 8 @ 150 | 10 @ 150 mm | provisional |

None of the reinforcement has been structurally checked. It is a geometric
placeholder for the electromagnetic model, not a fabrication design.

---

## 6. R2 roof assembly

R2 has no roof slab spanning the walls. The **walls rise to the roof concrete and
metal lid surface level**, forming a continuous ring that the lid bears on. This
was a correction made after inspection: the original model stopped the walls at
the cavity roof, leaving the lid edge unclad.

Vertical stack (internal floor at `z = 0`):

| Element | Extent | Notes |
|---|---|---|
| Cavity roof level | z = 550 mm | top of internal cavity |
| Wall ring top | z = 700 mm | D + strip thickness |
| Concrete strip | z = 550–700 mm, x = 0–180 mm, full width | part of the lid, present in **every** variant |
| Metal plate | z = 694–700 mm, x = 180–1200 mm, full width | 6 mm nominal, flush with strip top |
| Pavers | z = 700–760 mm | 60 mm, over the whole external top |

Two variants remain:

| Case | Metal plate | Paver coverage | Structure top |
|---|---|---|---|
| R2-01 | none — open aperture | ring with cutout exactly at the lid (0.04284 m³) | 760 mm |
| R2-04 | 6 mm, flush | full slab over the entire top, no cutout (0.0765 m³) | 760 mm |

`R2-04` is the default for the matrix (cases `R2-S1/S2/S3`, `R2-C1`). Both
variants share the same envelope, concrete volume and reinforcement; they differ
in the plate and in paver coverage, which is what makes the pair a controlled
comparison of an open aperture against a finished, fully covered lid.

Unresolved and deliberately not invented: plate alloy, plate support and
fastening, lid frame geometry, paver bedding/bonding, the lid-to-strip interface,
and whether an RCC lid base exists beneath the plate (parameter present, value 0).
These appear in the PROVISIONAL block of every R2 report.

---

## 7. Surrounding media

The medium surrounds the pit as a bottom slab, four side slabs and an optional
top ring, touching the pit exterior without overlapping it. The same geometry and
margins apply to every medium (600 mm side, 300 mm below for R1/R2/A1; 800/400
for I1) — a modelling assumption pending domain-convergence study.

| Key | Medium | εr | σ (S/m) | μr | Confidence |
|---|---|---|---|---|---|
| S1 | Dry soil | 3 | 0.00015 | 1 | low |
| S2 | Intermediate-moisture soil | 15 | 0.035 | 1 | low |
| S3 | Wet soil | 30 | 0.15 | 1 | low |
| C1 | Concrete surround | 5.3 | 0.029 | 1 | low |

C1 represents the pit cast into a larger concrete mass rather than set in soil.
It deliberately keeps its **own material identity** rather than reusing
`concrete_M25`, so the structural concrete-volume check for the pit itself stays
correct. Geometrically the pit and the surround are separate regions with an
explicit interface; a true monolithic cast would need different topology.

All three soils are generic scenarios, not sampled soils. The concrete values are
earlier project estimates, not measurements of this mix. Single-frequency values
at 868 MHz are used and flagged as such.

---

## 8. Generated cases (18)

### Base matrix — 4 pits × 3 soils

| Case | Envelope | Concrete | Reinforcement | Components |
|---|---|---|---|---|
| R1-S1 / S2 / S3 | 900 × 750 × 800 mm | 0.39 m³ | 0.00319539 m³ | 135 |
| R2-S1 / S2 / S3 | 1500 × 850 × 910 mm | 0.6366 m³ | 0.00572826 m³ | 136 |
| A1-S1 / S2 / S3 | 900 × 900 × 900 mm | 0.489 m³ | 0.00423885 m³ | 152 |
| I1-S1 / S2 / S3 | 1900 × 1900 × 1900 mm | 3.196 m³ | 0.035078 m³ | 314 |

### R2 roof variants (soil S2)

| Case | Envelope | Concrete | Reinforcement | Components |
|---|---|---|---|---|
| R2-01-S2 | 1500 × 850 × 910 mm | 0.6366 m³ | 0.00572826 m³ | 138 |
| R2-04-S2 | 1500 × 850 × 910 mm | 0.6366 m³ | 0.00572826 m³ | 136 |

### Concrete surround (medium C1)

| Case | Envelope | Concrete | Reinforcement | Components |
|---|---|---|---|---|
| R1-C1 | 900 × 750 × 800 mm | 0.39 m³ | 0.00319539 m³ | 135 |
| R2-C1 | 1500 × 850 × 910 mm | 0.6366 m³ | 0.00572826 m³ | 136 |
| A1-C1 | 900 × 900 × 900 mm | 0.489 m³ | 0.00423885 m³ | 152 |
| I1-C1 | 1900 × 1900 × 1900 mm | 3.196 m³ | 0.035078 m³ | 314 |

The medium changes only material assignment, so component counts and structural
volumes are identical between a pit's soil cases and its concrete case. The
concrete-volume figure above is the pit structure only; the C1 surround is
excluded by material identity.

Rebar counts: R1 119, R2 122, A1 136, I1 298 bars.

---

## 9. Validation

A case is only complete when `validate_geometry` returns `PASS`. Every case
currently passes 21 checks:

| Group | Checks |
|---|---|
| Dimensions | external envelope min/max, cavity bounds min/max, internal L/W/D, cover footprint, construction interfaces |
| Volumes | cavity volume, per-component mesh volume, assembled concrete versus an independent formula, reinforcement cross-sections, roof-assembly parts |
| Intersections | pairwise overlap audit, embedded-bar containment |
| Materials | every component resolves to a material, every material has construction + EM + provenance, provisional accounting |
| Mesh | closed surface (each edge in exactly two triangles), no degenerate triangles |

Distinctive points:

- **Concrete volume is cross-checked by formula** derived from the configuration
  alone, not by summing the components being tested. Formula and geometry must
  agree to 1e-9 relative.
- **Overlaps are only permitted** for reinforcement inside a structural solid;
  construction interfaces must touch, never overlap.
- **The air cavity must not be intruded on** by any solid.
- **The closed-surface test is the STL gate**: a component that fails it is
  considered unfit for export.

### Independent audit

`scripts/check_stl.py` re-parses every exported STL outside MATLAB, verifies
edge pairing, recomputes the enclosed volume and compares it against the
component manifest. Worst relative error observed: **1.2e-11** (I1). This is a
deliberately separate implementation, not a re-run of the same check.

---

## 10. Provenance discipline

Every value that could be mistaken for a verified fact carries a record:

| Status | Meaning |
|---|---|
| `published` | backed by a documented precedent |
| `project` | a deliberate project decision |
| `assumption` | modelling default, unverified |
| `unresolved` | genuinely absent from the specification |

`unresolved` items are never invented. Each appears in the PROVISIONAL block of
the case report and on the component itself, so a reader cannot mistake an
assumed thickness for a specified one.

---

## 11. Outputs and reproducibility

Per case, 18 cases in total:

```
results/models/<case>.mat                authoritative scene + validation
results/reports/<case>.md                configuration, validation, components
results/reports/<case>-components.csv    component manifest
results/material_data/<case>-materials.csv
results/material_data/<case>-regions.csv
results/stl/<case>/<component>.stl       one file per component
results/figures/<case>_{assembly,cutaway,roof,rebar,materials,dimensions}.{png,pdf}
```

| Artefact | Count | Size |
|---|---|---|
| Models | 18 | 588 KB |
| Reports | 18 (+18 component CSVs) | 592 KB |
| STL directories | 18 | 13 MB |
| STL files | 3 204 | — |
| Figures | 108 PNG + 108 PDF | 85 MB |
| Material/region manifests | 36 | 468 KB |

Reproducibility: rerunning any case reproduces byte-identical reports and
component CSVs. The STL exporter clears its target directory first, so a
component-naming change cannot leave a stale file masquerading as current output.

### Runtime (this machine, headless)

| Run | Cases | Time |
|---|---|---|
| `run_all` (matrix) | 12 | 116 s |
| `run_r2_roof_sweep` | 2 | 18 s |
| `run_concrete_surround` | 4 | 37 s |
| **Total** | **18** | **~171 s** |

Per case: ~8.8 s for R1/R2/A1, ~10 s for I1. Bulk runners print one line per
case with status and seconds, then a total.

---

## 12. Decision log

Revisions made during the work, in order, with the reason:

1. **Base-MATLAB geometry instead of PDE geometry.** PDE Toolbox is absent despite
   a passing licence test. Box components were chosen over `fegeometry`; volume
   meshing was scoped out explicitly.
2. **R2 walls raised to lid level.** Inspection showed the lid edge unclad: walls
   stopped at the cavity roof while the roof assembly sat above the internal
   footprint only. Walls now rise to 700 mm, forming the sill the lid bears on.
   Concrete volume rose from 0.544 to 0.6366 m³ as a consequence.
3. **R2-02 and R2-03 removed.** With the concrete strip always present, "plate
   only" and "plate plus pavers" without a strip described configurations that do
   not exist in the design. Two variants remain: open aperture and complete.
4. **Paver coverage made variant-specific.** The open-aperture case keeps a ring
   cut out at the lid so the aperture is genuinely open; the complete assembly
   covers the full top with no cutout.
5. **Cutaway produced for every case.** With fully covered tops, the section is
   the only view that shows the cavity, so it is generated for all cases rather
   than only the open-aperture one.
6. **Silent, headless execution.** Figures are created invisible and MATLAB runs
   with `-nodisplay`; bulk runs are quiet and report status plus runtime.
7. **Concrete surround added as medium C1**, with its own runner rather than
   joining the matrix, so the soil matrix stays orthogonal and the new condition
   is explicit.
8. **Exporter clears stale STL; stale manifests purged** after variant renames.

---

## 13. Limitations and open items

**Structural / construction**

- Reinforcement layout is provisional and not structurally checked.
- Wall, floor and roof thicknesses, concrete grades and cover sizes are modelling
  defaults, not verified requirements.
- R2 lid details (alloy, support, fastening, frame, bedding, lid base) unresolved.
- I1 cover is a single panel; DCSEM specifies segmented covers with lifting hooks
  and an MS angle frame above 1000 × 1000 mm. Not modelled.

**Electromagnetic**

- All εr and σ values are earlier estimates, not measurements.
- Single-frequency values at 868 MHz; no dispersion.
- Reinforcement is modelled as explicit bars; no decision yet on whether the EM
  model should use bars, a simplified mesh or a homogenised layer.
- Surround domain margins have not been through a convergence study.
- C1 surround and pit are separate regions even though both are concrete; a
  monolithic cast would need single-solid topology.

**Tooling**

- No volume/tetrahedral meshing: PDE Toolbox absent. Surface triangulation only.
- No EM solver in this workflow. STL and material manifests are prepared for one,
  but nothing here is a simulation result.

---

## 14. Next steps

Immediate, in this codebase:

1. Domain-convergence check: regenerate one case with larger medium margins and
   confirm nothing in the structure or the region map depends on the margin.
2. Decide the reinforcement representation for EM work (explicit bars vs
   simplified vs homogenised) and provide that as an export option.
3. Optional: parameter sweep harness for wall thickness and opening size, reusing
   `pit_config` overrides.

Beyond this codebase, the pit sample space feeds the antenna programme described
in `.dump/Antenna-research-approach.md`:

4. B1 experimental protocol, using these archetypes as the test matrix.
5. Antenna platform work (commercial reference → fixed patch → ESPAR → active
   array) and the receiver-feedback adaptation loop.

---

## 15. Commands

```bash
cd Pit-Modelling

./scripts/run_matlab.sh p0_diagnostic          # environment check
./scripts/run_matlab.sh "run_pit('R1','S1')"   # one case, full pipeline
./scripts/run_matlab.sh run_all                # 12 soil cases
./scripts/run_matlab.sh run_r2_roof_sweep      # R2-01 and R2-04 at S2
./scripts/run_matlab.sh run_concrete_surround  # 4 pits, medium C1
./scripts/run_matlab.sh "run_pit('R2','S2',struct('variant','R2-01','plot',false))"
python3 scripts/check_stl.py R1-S1             # independent STL audit
```

Options on `run_pit`: `variant`, `plot`, `export`, `report`, `save`, `verbose`,
`strict`. Bulk runners default to `verbose = false`.

---

## 16. Related documents

- `Context/Pit-modelling.md` — the original modelling plan this work implements.
- `Context/.dump/Antenna-research-approach.md` — antenna programme that consumes these
  environments.
- `Pit-Modelling/docs/README.md` — operational documentation.
- `Pit-Modelling/docs/model-specification.md` — full specification with
  provenance tables.
