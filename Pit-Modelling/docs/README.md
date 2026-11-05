# Pit Modelling

Parametric, construction-accurate MATLAB models of the four RCE underground pit
archetypes, generated from configuration files and validated before they are
considered complete.

This is the test-environment half of the project. Antenna candidates and the
adaptive communication system are separate and out of scope here.

## Environment

MATLAB runs **inside the distrobox container** `debian-workstation`; it is not on
the container PATH, so `scripts/run_matlab.sh` finds it explicitly.

| Item | Value |
|---|---|
| MATLAB | R2026b Update 1, `/home/Monke/opt/MATLAB/R2026b` |
| Container | `debian-workstation` |
| Toolboxes | MATLAB base, Antenna, Communications, DSP, Signal, Parallel |
| **Absent** | **PDE Toolbox, RF Toolbox** |

No PDE Toolbox means no `createpde`, `fegeometry`, `multicuboid` or
`generateMesh`. The project therefore uses base-MATLAB geometry only:
axis-aligned box components with their own vertices, faces and material identity.
Tetrahedral meshing is a blocked deliverable, not an unimplemented option.

## Running

```bash
cd Pit-Modelling

./scripts/run_matlab.sh p0_diagnostic        # environment check
./scripts/run_matlab.sh "run_pit('R1','S1')" # one case, full pipeline
./scripts/run_matlab.sh run_all              # 4 pits x 3 soils
./scripts/run_matlab.sh run_r2_roof_sweep    # R2-01 and R2-04 at soil S2
./scripts/run_matlab.sh run_concrete_surround  # 4 pits in a concrete surround
```

Overrides: `MATLAB_CONTAINER`, `MATLAB_BIN`, `PROJ_HOST`.

MATLAB is launched with `-nodisplay -batch`, so no figure window is ever
created. Figures are written straight to file with `exportgraphics` and closed.

Useful options on `run_pit`:

```matlab
run_pit('R1', 'S1', struct('plot', false))            % skip figures
run_pit('R2', 'S2', struct('variant', 'R2-02'))       % one roof variant
run_pit('I1', 'S3', struct('strict', false))          % do not raise on FAIL
```

## Layout

```
configuration/   project paths + tolerances, material and soil databases,
                 one file per archetype, and pit_config() which normalizes
                 millimetres to metres
geometry/        box primitives and component builders
assembly/        scene assembly and bounds
validation/      dimension, volume, overlap, material and mesh checks
analysis/        volume calculations and the Markdown report writer
visualization/   assembly, section, roof, rebar, material and dimension figures
simulation_preparation/  .mat scenes, STL export, material manifests
results/         models/, figures/, reports/, stl/, material_data/
```

## Units

Configuration files are authored in **millimetres** because that is how the
construction dimensions are documented. `pit_config()` converts once, and every
geometry, validation, export and plotting function works in **metres** only.

## Configuration schema

Each archetype file returns a struct in millimetres:

| Field | Meaning |
|---|---|
| `cavity.internal_mm` | internal length, width, depth |
| `wall.thickness_mm` | wall thickness |
| `floor.thickness_mm` | floor slab thickness |
| `roof.type` | `'rcc'` or `'assembly'` |
| `roof.thickness_mm` | RCC roof thickness |
| `roof.opening` | access opening offset and size |
| `cover` | cover thickness, seating clearance, position, panel count |
| `reinforcement` | diameter, spacing, cover, layers and faces per element |
| `soil` | domain margins for the surrounding soil volume |
| `materials` | material keys for concrete, cover, steel and air |
| `provenance` | source, confidence and status for every significant value |

Changing a value and re-running regenerates the whole geometry. No geometry code
contains a dimension literal.

## Outputs

Per case (`R1-S1`, `R2-04-S2`, ...):

```
results/models/<case>.mat              authoritative scene + validation
results/reports/<case>.md              configuration, validation, components
results/reports/<case>-components.csv  component manifest
results/material_data/<case>-materials.csv
results/material_data/<case>-regions.csv
results/stl/<case>/<component>.stl     one file per component
results/figures/<case>_{assembly,cutaway,roof,rebar,materials,dimensions}.{png,pdf}
```

The `.mat` file is the source of truth. STL and CSV outputs are derived.

## Validation

`validate_geometry` must return `PASS` before a case is complete. It checks:

| Check | Rule |
|---|---|
| Internal and external dimensions | matches the configuration to 1e-9 m |
| Cavity volume | `L x W x D` |
| Component mesh volume | signed volume over the triangle mesh equals the box volume |
| Concrete volume | assembled volume equals an independent configuration formula |
| Construction interfaces | floor top at z = 0, walls on the floor, walls at roof level |
| Cover | footprint equals opening minus seating clearance |
| Overlaps | none, except reinforcement contained inside a structural solid |
| Embedded containment | every bar lies inside a solid |
| Cavity intrusion | no solid intersects the internal air region |
| Materials | every component resolves to construction and EM identities |
| Closed surface | every edge shared by exactly two triangles, no degenerate triangles |

The last check is the STL quality gate.

## Provenance discipline

The project distinguishes four kinds of value, and the reports keep them apart:

- `published` - a documented precedent
- `project` - a project decision
- `assumption` - a modelling default that has not been verified
- `unresolved` - a detail that genuinely does not exist in the specification yet

No `unresolved` item is invented. Each appears in the PROVISIONAL block of its
case report.
