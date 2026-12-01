# Project environment and tooling

Everything needed to reproduce, run and extend the LoRa pit-penetration study:
the machines, the solvers, how they are invoked, how data flows between them,
and where every artefact lives after the repository reorganisation.

Last updated 2026-11-30.

> **Hybrid tag system checkpoint:** see `hybrid-tag-system/CONTEXT.md`.
> Covers the surface-mounted tag, the 316L lid as a passive reflector, the
> credible efficiency/gain/range numbers, and the 10-year energy budget.
> Supersedes the antenna numbers in `Antenna/` and the tables below, which
> assume a whip in a pit rather than a tag flush with the paving.

> **Session reports:** see `.session/` for dated, self-contained context
> handovers. Latest: `.session/2026-11-17-full-pit-433-solve/00-INDEX.md`.

---

## 1. What this project is

A LoRa IN865 (865–867 MHz) antenna for penetration into buried water-meter
pits, replacing a 2.2 dBi commercial whip.

| Stage | Question | Outcome |
|---|---|---|
| **S1** | Which antenna, in free space? | closed — `A1-diy` / `A1-real-tuned`, +6.3 dB over A0 |
| **S2** | What does the pit do to it? | environment penalty measured (11.7 dB); antenna-coupled S11 **not yet obtained** |

---

## 2. Repository layout

```
water-meter/
├── Antenna-Modelling/          S1 — antenna design and free-space results
│   ├── design/                 A0, A1 candidates (MATLAB Antenna Toolbox)
│   ├── analysis/               impedance and pattern studies
│   ├── configuration/          substrates, project_config
│   ├── visualization/          geometry plots
│   ├── reporting/              report generators
│   ├── results/                S1 outputs only (data, designs, figures, reports)
│   ├── docs/
│   ├── make_figures.m  run_candidate.m  project_startup.m
│   └── .dump/                  S2/audit work: s2/, scripts/, .loops/, results/
│
├── Pit-Modelling/              S2 — pit environment, MATLAB side
│   ├── configuration/          pit_config, soil/concrete/material databases
│   ├── geometry/               five pits (R1, R2, A1, I1) + component builders
│   ├── assembly/               scene assembly
│   ├── simulation_preparation/ voxeliser, openEMS and Palace exporters
│   ├── validation/             eigenmode and convergence tests
│   ├── analysis/  visualization/  docs/  results/
│   ├── case_name.m  project_startup.m
│   ├── run_all.m  run_pit.m  run_concrete_surround.m  run_r2_roof_sweep.m
│   └── .dump/                  solver experiments: scripts/, handbuilt/, .loops/
│
└── Context/                    this documentation set
    ├── README.md               environment/tooling/run index
    ├── A0-DATA-SHEET.pdf       commercial whip datasheet
    ├── Antenna/                S1 antenna design and free-space documents
    ├── Pit/                    pit archetypes, progress, resonance, environment
    ├── S2-r1-a1diy-run/        consolidated S2 run report
    ├── Lit-review/             literature PDFs (predatory-purged)
    ├── model-context/          session log
    └── .dump/                  S2 solver/results documents (02-materials,
                                04-S2-solver, 05-S2-results)
```

Directories named `.dump` are **archived, not deleted**, and are off the MATLAB
path. Everything in them is reproducible from the docs.

---

## 3. Compute environment

| Item | Value |
|---|---|
| CPU | AMD Ryzen 5 7600 (6 cores / 12 threads) |
| RAM | 30 GB |
| OS | Linux 7.2.7-zen1, KDE/Wayland |
| Container | `debian-workstation` (distrobox) — used for openEMS and Palace, which need libraries not present on the host |

Memory ceiling for solver work: **8 GB peak per run**, leaving headroom.

---

## 4. Tools

### 4.1 MATLAB R2026b

Location: `/home/Monke/opt/MATLAB/R2026b/bin/matlab`

Installed toolboxes relevant here: **antenna, rf, comm, pde**.

| Capability | Available? |
|---|---|
| `patchMicrostrip`, MoM free space | yes |
| `pcbStack`, layered substrates | yes |
| Full-wave 3D volume solver | **no** — PDE Toolbox offers only `electrostatic`, `magnetostatic`, `harmonic` (all quasistatic) |
| `generateMesh(Hmin,Hmax)` graded tetrahedra | yes — the intended mesher for Palace |

**How to run:** always through a wrapper. There are **two**, one per project,
each in that project's `.dump/scripts/`:

| Wrapper | Use for |
|---|---|
| `Pit-Modelling/.dump/scripts/run_matlab.sh` | pit models, voxeliser, exporters |
| `Antenna-Modelling/.dump/scripts/run_matlab.sh` | antenna design, candidates |

```bash
cd Pit-Modelling
.dump/scripts/run_matlab.sh "project_startup; <your command>"
```

Each wrapper **walks up the tree to the folder containing `project_startup.m`**
to find its project root, so it keeps working if moved. It can also be
overridden: `PROJ_HOST=/path/to/project ./run_matlab.sh ...`

`project_startup` adds `configuration/ geometry/ assembly/ validation/ analysis/
visualization/ simulation_preparation/ scripts/` to the MATLAB path, guarding
each with `if exist` — so the now-missing `scripts/` is skipped silently, and
anything that needs it must add `.dump/scripts` explicitly.

**Known MATLAB issues:**

| Symptom | Cause / fix |
|---|---|
| `load()` fails on extensionless files | R2026b restriction — copy port data to `.txt` before `calcPort`/`calcLumpedPort` |
| `mesh(patchMicrostrip)` returns 0 vertices | the mesher rejects a 10 mm, εr 1.05 substrate |
| `multicuboid(a,b,[h1 h2])` → "Overlapping cells not supported" | stacked-region construction unavailable in this release |
| `metal('Aluminum')` silently ignored | unsupported name in this toolbox version |

### 4.2 openEMS 0.37

Location: `/home/Monke/opt/openEMS` (bin, share/CSXCAD/matlab, share/openEMS/matlab)

FDTD with a rich port library: `AddLumpedPort`, `AddCurvePort`, `AddMSLPort`,
`AddCoaxialPort`, `AddRectWaveGuidePort`, plus `CalcNF2FF`.

```bash
distrobox enter debian-workstation -- bash -lc \
  "cd <simdir> && /home/Monke/opt/openEMS/bin/openEMS model.xml"
```

**Known issues:**

- The lumped port misreports known loads (100 Ω reads 119 Ω) — documented by the
  maintainers as the termination being distributed along the port and partially
  shorted where metal overlaps. Reproduces on openEMS's own tutorial.
- A lumped port must span **exactly one cell** in its transverse directions;
  smaller collapses silently to zero width and records nothing.
- `FileType 1` dumps + `calcPort` need the `.txt` workaround above.

### 4.3 Palace

Location: `/home/Monke/opt/palace` (binary + lib), source at
`/home/Monke/opt/palace-src` (schema, examples).

FEM (MFEM) with eigenmode, driven, transient, electrostatic and magnetostatic
analyses; ports via `LumpedPort`, `WavePort`, `SurfaceCurrent`.

```bash
distrobox enter debian-workstation -- bash -lc \
  "cd <simdir> && LD_LIBRARY_PATH=/home/Monke/opt/palace/lib:\$LD_LIBRARY_PATH \
   mpirun --allow-run-as-root -np 4 /home/Monke/opt/palace/bin/palace-x86_64.bin config.json"
```

Notes:

- The config is a **positional argument**, not `-config`.
- **Always run MPI-parallel.** Single-rank order-2 OOM-killed a 162 k-hex model;
  order 1 + 4 ranks used **312 MB**.
- `UsePCShifted` does not exist in this build's schema.
- `AdaptiveTol` enables a PROM sweep but aborted with "Linearly dependent vector
  added to PROM basis" on our model — fall back to a uniform sweep.
- The `LumpedPort` `Direction` must lie **in** the port plane, not normal to it.
- Meshes are Gmsh 2.2: type-5 hexes (or type-4 tets) for volumes, type-3 quads /
  type-2 triangles for **tagged boundaries**. Volumes alone leave Palace with
  nothing to apply PEC or a port to.
- Boundary types available: `PEC`, `PMC`, `Absorbing`, `Impedance`, `Periodic`.
  Our soil outer boundary must be **`Absorbing`**, not PEC.

### 4.4 gprMax 4.0.0

Location: the project venv, `/…/water-meter/.venv`.

```bash
.venv/bin/python -m gprMax model.in --allow-underresolved
```

Notes:

- Cubic cells only (`dx = dy = dz`).
- Metal at 1e7 S/m is flagged under-resolved at 10 mm cells → needs
  `--allow-underresolved` or a lower conductivity.
- `#material: εr σ μ β name` — μ must be ≥ 1; μ = 0 raises a bare `ValueError`.
- Network ports: `#rational_network`, `#network_terminal`,
  `#network_excitation`, `#network_port` → S11/Zin written to HDF5.
  The port produces a 61-point spectrum for an isolated load but a **single
  point at 0 Hz** when the terminal is bonded to a conductor structure.
- Boxes must lie inside the domain and be at least one cell thick; 8 mm rebar
  cannot exist in 10 mm cells.

### 4.5 Elmer 26.2

Location: `/usr/local/bin/ElmerSolver`, build at `/home/Monke/opt/elmerfem/build`
(includes `VectorHelmholtz.so`).

Frequency-domain FEM. **No lumped port** — a feed would have to be written by
hand as a body force plus manual voltage/current integration.

### 4.6 NEC2C

`/usr/bin/nec2c` — thin-wire MoM, free space or over a ground. No volumetric
dielectrics, so it cannot model the pit; useful only as an independent check of
the free-space antenna.

### 4.7 Python

`/…/water-meter/.venv` — numpy, scipy, matplotlib, h5py, gprMax. Used for deck
generation, HDF5 post-processing and all figures.

---

## 5. Data flow

```
MATLAB scene model
   create_pit('R1','S2') → scene.components (boxes: material, origin, size)
                          scene.materials  (εr, μr, σ)
        │
        ├── voxelise_scene  → rectilinear voxel grid + per-material volume audit
        │      └── export_palace_mesh  → Gmsh hexes + (to be added) boundary quads
        │
        └── export_openems  → overlapping CSX boxes + priorities  → .xml
                               │
                               └── openEMS (FDTD) → port files → S11, fields

Python deck builders (handbuilt/, now .dump/handbuilt/)
   build_deck.py        openEMS deck written directly from scene.json
   build_transmission.py port-free pit transmission deck
```

Units: **the scene is in metres**; exporters convert to millimetres
(`DeltaUnit 0.001`). Mixing the two has caused an 80 m domain before.

Material priority (higher wins): steel 60 · lid 55 · concrete M30 52 ·
concrete M25 50 · paver 45 · air 40 · soil 30.

---

## 6. How to run each workflow

### S1 — antenna design and free-space results

```bash
cd Antenna-Modelling
.dump/scripts/run_matlab.sh "project_startup; run_candidate('A1','fr4');"
```

### Pit model + volume audit

```bash
cd Pit-Modelling
.dump/scripts/run_matlab.sh "project_startup; voxelise_scene('R1','S2');"
```

### openEMS deck and run

```bash
cd Pit-Modelling
.dump/scripts/run_matlab.sh "project_startup; addpath('.dump/scripts'); export_openems('R1','S2');"
```

### Palace eigenmode (validated to 1 ppm)

```bash
cd Antenna-Modelling/.dump/s2/v13_cavity
distrobox enter debian-workstation -- bash -lc \
  "cd $(pwd) && LD_LIBRARY_PATH=/home/Monke/opt/palace/lib:\$LD_LIBRARY_PATH \
   mpirun --allow-run-as-root -np 4 /home/Monke/opt/palace/bin/palace-x86_64.bin config.json"
```

Palace cases live under `Antenna-Modelling/.dump/s2/`:
`v13_cavity/`, `palace_test/`, `pit_palace/`, `pit_cavity/`, `gprmax/`.

### Palace driven sweep (S-parameters)

```bash
cd <case-dir>
distrobox enter debian-workstation -- bash -lc \
  "cd $(pwd) && LD_LIBRARY_PATH=/home/Monke/opt/palace/lib:\$LD_LIBRARY_PATH \
   mpirun --allow-run-as-root -np 4 /home/Monke/opt/palace/bin/palace-x86_64.bin driven.json"
```
Outputs: `postpro/*/port-S.csv`, `port-V.csv`, `port-I.csv`, `domain-E.csv`.

### gprMax

```bash
.venv/bin/python -m gprMax \
    Antenna-Modelling/.dump/s2/gprmax/a1_diy_exact.in --allow-underresolved
```

### Independent openEMS deck (hand-written, who does not use the exporter)

```bash
python3 Pit-Modelling/.dump/handbuilt/build_deck.py <scene.json> <out/model.xml> --cell 0.010
python3 Pit-Modelling/.dump/handbuilt/build_transmission.py <scene.json> <out/model.xml> pit
```

---

## 6a. Path map

Where the things you are most likely to need actually live now.

| Item | Path |
|---|---|
| MATLAB wrapper (pit) | `Pit-Modelling/.dump/scripts/run_matlab.sh` |
| MATLAB wrapper (antenna) | `Antenna-Modelling/.dump/scripts/run_matlab.sh` |
| Scene model / pit builders | `Pit-Modelling/geometry/`, `configuration/` |
| Voxeliser + volume audit | `Pit-Modelling/simulation_preparation/voxelise_scene.m` |
| openEMS exporter | `Pit-Modelling/simulation_preparation/export_openems.m` |
| Palace mesh exporter | `Pit-Modelling/simulation_preparation/export_palace_mesh.m` |
| Hand-built deck builders | `Pit-Modelling/.dump/handbuilt/` |
| Solver experiments (openEMS, gprMax, audits, probes) | `Pit-Modelling/.dump/scripts/` |
| Loop log + loop scripts | `Pit-Modelling/.dump/.loops/` |
| Palace / gprMax cases | `Antenna-Modelling/.dump/s2/` |
| S2 figures and mesh renders | `Antenna-Modelling/.dump/results/` |
| S1 outputs | `Antenna-Modelling/results/` (`data/`, `designs/`, `figures/`, `reports/`) |
| Python environment | `.venv/` (project root) |
| openEMS install | `/home/Monke/opt/openEMS` |
| Palace binary / libs | `/home/Monke/opt/palace/bin`, `/home/Monke/opt/palace/lib` |
| Elmer | `/usr/local/bin/ElmerSolver` |

## 7. Document index

At the root of `Context/`:

| Document | Contents |
|---|---|
| `README.md` | this file |
| `A0-DATA-SHEET.pdf` | commercial whip datasheet (2.2 dBi, 210 mm) |

In `Context/Antenna/`:

| Document | Contents |
|---|---|
| `S1-closure.md` | S1 verdict: candidate table, A1-real-tuned, DIY fallback, BOM |
| `Antenna-candidates-revised.md` | all candidates and the literature basis |
| `Antenna-simulation-plan.md` | S1 definition, S2.0 ordering |
| `Beam-steering-feasibility.md` | why ESPAR/beam-steering was rejected |
| `Antenna-deferred-work.md` | parked items |

In `Context/Pit/`:

| Document | Contents |
|---|---|
| `Pit-modelling.md` | pit archetypes and geometry semantics |
| `Pit-modelling-progress.md` | MATLAB pit model build record |
| `Pit-resonance-test.md` | R1/R2 cavity modes |
| `Concrete-moisture-scenarios.md` | the three moisture cases as spatial profiles |
| `Pit-environment-literature-review.md` | survey of pit/concrete literature |

In `Context/.dump/`:

| Document | Contents |
|---|---|
| `04-S2-solver/Solver-audit.md` | six-gate audit; port linearity failure |
| `04-S2-solver/Conversion-audit.md` | scene→openEMS, 1.2 % cell disagreement |
| `04-S2-solver/Hand-built-deck-audit.md` | independent deck, 0.00 % / 0.06 dB |
| `04-S2-solver/Palace-boundary-spec.md` | surface tags, port sheet, boundary types |
| `04-S2-solver/R1-A1-realistic-model.md` | exact geometry and materials |
| `04-S2-solver/gprMax-setup.md` | gprMax availability and slab attempts |
| `04-S2-solver/S2-validation-report.md` | slab 0.18 dB, cross-solver 0.31 % |
| `05-S2-results/S2-answer-R1.md` | the 11.7 dB environment penalty |
| `05-S2-results/S2-programme-report.md` | consolidated since-S1 narrative |
| `05-S2-results/S2-root-cause.md` | why the antenna model misbehaves |

---

## 8. Current state, in one table

| Item | State |
|---|---|
| S1 antenna design | **closed** — 8.59 dBi, +6.3 dB over A0 |
| Pit geometry, 4 pits, 3 moisture cases | built and volume-audited |
| Scene → solver conversion | validated, 0.00 % |
| Materials in solver | validated, slab 0.18 dB |
| Cavity modes (Palace) | validated, 1–5 ppm |
| R1 environment penalty | **measured, 11.7 dB** |
| Antenna-coupled S11 in R1 | **not obtained** |
| Cross-solver (gprMax) | not obtained |
| Field measurement | deferred |

The single blocker is the **feed**: a probe-fed patch is a series element in a
volume, and every solver models ports as planar cross-sections. The identified
fix is a coaxial feed with a `WavePort` on the coax cross-section, which requires
a graded mesh (0.3–0.4 mm at the pin, 10–30 mm in the soil).

## 9. Conventions and gotchas

1. **Never quote a point measurement inside the cavity.** R1 is resonant at
   865 MHz; a single cell moves by several dB. Use matched or integrated
   observables (S11, radiated power, volume average).
2. **Every result needs an error bar** — run at two grid densities.
3. **A port spans exactly one cell**, and must contact metal over an **area**.
4. **Grid planes must exist at every geometry feature** — a missing plane silently
   resizes the patch (this cost 16 dB once).
5. **Units are millimetres inside decks, metres in the scene model.**
6. **A run that completes is not a result.** Four separate "results" in this
   project were artefacts of a broken chain.
