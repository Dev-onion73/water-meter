# Simulation Tech Stack — Final Report and Validation

**Version:** 1.0 · **Validated:** 2026-11-05 · **Scope:** the antenna simulation
programme (stages S1–S3) built on top of the validated pit models.

Every claim in this report was executed on this machine. Nothing is quoted from
documentation alone. The raw command output behind each validation item is in
`model-context/environment-verified.md`; the timestamped history of decisions is
in `model-context/antenna-simulation-session/log.md`.

---

## 0. Executive summary

| Question | Answer |
|---|---|
| Is the stack validated? | **Yes for S1.** One gap remains before S2. |
| Reference full-wave solver | **Palace** (FEM) v0.18.1 |
| Cross-check solver | openEMS (FDTD) v0.37.0 |
| Antenna design tool | MATLAB Antenna Toolbox 26.2 |
| Where it runs | Distrobox container `debian-workstation` (Debian trixie) |
| Validation result | 19 pass · 2 fail under one accepted limitation · 1 not exercised |

The two failures (V11, V18) are the same thing — no GPU compute path — and fall
under accepted limitation L17. The single unexercised item (V13) is a Palace
solve: the binary and its dependencies are verified, but no problem has been run
through it. That is harmless for S1, which never calls Palace, and it is the first
task of S2.

---

## 1. Execution model

Everything runs **inside the container**. `$HOME` is shared with the host, so
`~/opt/openEMS`, `~/opt/palace` and `~/opt/MATLAB` are the same files on both
sides; the container is what executes them.

| | Host (Arch) | Container (Debian trixie) |
|---|---|---|
| MATLAB R2026b | installed at `~/opt/MATLAB/R2026b` | **executed here** |
| openEMS | also at `/usr/bin` (Arch package) | **executed here** from `~/opt/openEMS` |
| FreeCAD + EMStudio | not used | **executed here** |
| python | 3.14 | 3.13.5 |

Host copies are incidental and never called by the workflow. Mixing the two is
the easiest way to get inconsistent results, so the rule is absolute: container
paths only.

Because MATLAB and both solvers share one filesystem and one process namespace,
MATLAB can invoke a solver directly with no transfer step.

---

## 2. Verified inventory

| Component | Version | Location | Role |
|---|---|---|---|
| MATLAB | R2026b Update 1 (26.2.0.3433840) | `~/opt/MATLAB/R2026b` | orchestration, geometry, reporting |
| Antenna Toolbox | 26.2 | MATLAB toolbox dir | A0–A4 design and free-space analysis |
| openEMS | v0.37.0-38-gd686f1d | `~/opt/openEMS/bin` | FDTD cross-check |
| CSXCAD | v0.7.0-8-g626b99f | `~/opt/openEMS/lib` | geometry and material model |
| openEMS python venv | python 3.13.5 + `CSXCAD`, `openEMS` | `~/opt/openEMS/venv` | deck authoring (python) |
| openEMS MATLAB API | same build | `~/opt/openEMS/share/{CSXCAD,openEMS}/matlab` | deck authoring (MATLAB) |
| AppCSXCAD | same build | `~/opt/openEMS/bin` | GUI model viewer |
| Palace | v0.18.1-415-ge085f9199 | `~/opt/palace/bin` | **reference full-wave (FEM)** |
| MPI | Open MPI 5.0.7 | container `/usr/bin/mpirun` | Palace launcher |
| gmsh | 4.13.1 | container `/usr/bin/gmsh` | meshing for Palace |
| FreeCAD | 1.0.0 | container | geometry front end |
| EMStudio | repo install | `~/.local/share/FreeCAD/Mod/EMStudio` | GUI workflow for both solvers |
| python (container) | 3.13.5 | `/usr/bin/python3` | diagnostics, post-processing |
| NEC2 (`nec2c`) | 1.3.1 | container `/usr/bin` | wire MoM — available, not needed |
| Elmer | 26.2 | `/usr/local/bin/ElmerSolver` | FEM — available, not needed |
| FastHenry | 3.0.1 | `~/opt/FastHenry2/bin` | PEEC — available, not needed |
| OpenFOAM | v2512 | container | CFD — out of scope |

---

## 3. Validation record

Each item was actually run. `PASS` means it produced the expected result; `FAIL`
means it did not, with the limitation it falls under; `NOT RUN` means
deliberately not exercised, with what it blocks.

| ID | Check | Method | Result |
|---|---|---|---|
| V1 | Container identity recorded for pinning | podman `containers.json` | **PASS** — `debian:trixie`, image id `e94e0ef0…c38c8` |
| V2 | MATLAB launches headless in the container | `run_matlab.sh` (`-nodisplay -batch`) | **PASS** |
| V3 | MATLAB release and product set | `p0_diagnostic.m` | **PASS** — R2026b; PDE and RF Toolbox absent, as designed for |
| V4 | Antenna Toolbox capability | method inventory on `patchMicrostrip` | **PASS** — `design`, `sparameters`, `pattern`, `efficiency`, `impedance`, `mesh`, `optimize` and the rest present |
| V5 | MATLAB can spawn processes | `system('/bin/echo hi')` | **PASS after fix** — initially failed 127 for *every* command because `SHELL=bash`; guarded in `project_startup.m` |
| V6 | openEMS MATLAB API solves a deck | `openems_matlab_smoke.m` | **PASS** — 2873 cells, 200 timesteps, completed |
| V7 | openEMS binary runs in the container | `openEMS --help` | **PASS** — v0.37.0-38, CSXCAD v0.7.0-8 |
| V8 | openEMS resolves container libraries | `ldd` inside the container | **PASS** — own libs from `~/opt`, rest from `/lib/x86_64-linux-gnu` |
| V9 | openEMS solves a deck (python path) | `openems_smoke.py` | **PASS** — 54 cells, 200 timesteps, completed |
| V10 | CSXCAD python bindings import | `import CSXCAD, openEMS` | **PASS** (venv interpreter) |
| V11 | openEMS GPU engine | `--engine=gpu` | **FAIL** — "no GPU plugin", "no usable device" (L17) |
| V12 | Palace binary and dependencies | `palace --version` | **PASS** — v0.18.1; MPI 5.0.7, MFEM 4.10, HYPRE 3.2, PETSc/SLEPc 3.26 |
| V13 | **Palace end-to-end solve** | — | **NOT RUN** — blocks S2, not S1 |
| V14 | MPI launcher available | `which mpirun` | **PASS** — `/usr/bin/mpirun` |
| V15 | gmsh meshes a solid | `-3` on a 100 mm cube | **PASS** — 235 nodes, 743 tets, no ill-shaped elements |
| V16 | FreeCAD + EMStudio present and detecting | `freecadcmd --version`, `detect_all()` | **PASS** — finds openems, palace, gmsh, nec2, elmer, fasthenry |
| V17 | GPU devices passed into the container | `/dev/nvidia0`, `/dev/dri` | **PASS** — RTX 3060 visible |
| V18 | GPU user-space runtime | `/sbin/ldconfig -p`, `/etc/OpenCL/vendors` | **FAIL** — zero NVIDIA libraries, no OpenCL ICD (L17) |
| V19 | Resource envelope measured | `nproc`, `free`, `df` | **PASS** — 12 cores, 30 GB RAM (~18 free), 225 GB free |
| V20 | Host/container installs kept separate | path rule + `check_solvers.py` | **PASS** — resolved paths reported per run |
| V21 | Pit models validated | 18 cases × 21 checks | **PASS** — see `Pit-modelling-progress.md` |
| V22 | Determinism of generated artefacts | report hashes across reruns | **PASS** — byte-identical |

### 3.1 Status summary

| Status | Count | Items |
|---|---|---|
| PASS | 19 | V1–V10, V12, V14–V17, V19–V22 |
| FAIL (accepted limitation) | 2 | V11, V18 — both are L17 |
| NOT RUN | 1 | V13 |

### 3.2 Gaps and what they block

**V13 — Palace has never solved a problem here.** Everything around it is
verified: the binary runs, MPI is present, gmsh meshes. But no config has been
executed. Consequences:

- **S1 is unaffected.** S1 uses Antenna Toolbox only.
- **S2 cannot start in earnest** until a Palace solve is demonstrated — ideally a
  trivial cavity or free-space case, before any pit geometry.
- It is the first task of S2, ahead of the exporter.

**V11 / V18 — no GPU compute path.** Hardware is present and passed through; the
user-space stack is not, and no installed solver has a GPU backend. Covered by
L17; not blocking. Reasoning in §7.1.

---

## 4. Capability matrix

| Question | Antenna Toolbox | openEMS | Palace | EMStudio |
|---|---|---|---|---|
| Antenna design and matching, free space | **yes** | laborious | no | via solver |
| Antenna inside the pit with concrete, rebar, soil | **no** | **yes** | **yes** | yes |
| Layered substrate, finite ground | yes | yes | yes | yes |
| Wire antennas (A0 class) | yes | yes | possible | yes |
| Arbitrary curved or tilted geometry | yes (analytic) | staircased | **yes** | depends |
| S11 in situ | no | yes | yes | yes |
| Far-field pattern in a lossy environment | no | yes | yes | yes |
| Volume mesh export | no | no | needs gmsh | — |
| Results back into MATLAB | native | HDF5 / CSV | CSV | no |

The decisive row is the second: **only Palace or openEMS can place the antenna
inside the pit.** Palace is the reference because it meshes arbitrary geometry, so
no configuration depends on the antenna being axis-aligned. The antenna is in
fact mounted flat facing the roof, so no staircase exists in the planned design
either way.

---

## 5. Setup and configuration

### MATLAB

```bash
cd Pit-Modelling
./scripts/run_matlab.sh "<command>"
```

Overrides: `MATLAB_CONTAINER`, `MATLAB_BIN`, `PROJ_HOST`. The wrapper sets
`-nodisplay -batch`, so no figure window is created.

### openEMS — python path

```bash
distrobox enter debian-workstation -- \
  ~/opt/openEMS/venv/bin/python /absolute/path/to/deck.py
```

The venv is container-native (python 3.13.5, `--system-site-packages`). The
container's system python has no `CSXCAD`; do not use it.

### openEMS — MATLAB path

```matlab
addpath('~/opt/openEMS/share/CSXCAD/matlab');
addpath('~/opt/openEMS/share/openEMS/matlab');
setenv('PATH', ['~/opt/openEMS/bin:' getenv('PATH')]);
% InitFDTD → SetGaussExcite → SetBoundaryCond → InitCSX → DefineRectGrid
% → AddMetal / AddExcitation → WriteOpenEMS → RunOpenEMS
```

`RunOpenEMS` appends `--legacyHDF5Dumps` itself, so dumps are MATLAB-readable.

**Prerequisite:** `SHELL` must be an absolute path. `project_startup.m` enforces
`SHELL=/bin/bash`; without it every `system()` call returns 127.

### Palace — reference solver

Pipeline: `scene → BREP per material region → gmsh → config.json → palace → CSV`.

```bash
distrobox enter debian-workstation -- \
  ~/opt/palace/bin/palace -np 1 config.json
```

`mpirun` is the default launcher; `-serial` avoids MPI. The outer boundary must
be absorbing for radiation problems — a closed PEC box correctly radiates
nothing, which is an easy way to get a meaningless result.

### EMStudio

Detects every backend. Resolution order: FreeCAD preference → `EMSTUDIO_<KEY>`
environment variable → `PATH` → known directories. Setting `EMSTUDIO_OPENEMS` or
`EMSTUDIO_PALACE` to an absolute path is the simplest override.

### Machine resources

| Resource | Value | Implication |
|---|---|---|
| CPU | 12 cores | adequate for FDTD multithreading and modest FEM |
| Memory | 30 GB total, ~18 GB free | R1/R2 FDTD comfortable; I1 fits but is slow; FEM limited by mesh size |
| Disk | 225 GB free | field dumps are the space risk, not meshes |
| GPU hardware | RTX 3060 + Raphael iGPU; `/dev/nvidia0`, `/dev/dri` passed through | present |
| GPU compute | not usable as installed | CPU-only solves |

---

## 6. Usage guidelines

1. **One source of truth for geometry.** The pit `scene` struct is authoritative;
   generate solver models from it, never hand-built geometry.
2. **Build the volume model, not a surface.** One BREP per material region for
   gmsh/Palace. Do not route through STL — coincident faces degrade a tet mesh.
3. **Container paths only.** Never call the host's `/usr/bin/openEMS`.
4. **Record the frequency with every result.** Band 865–867 MHz; the pit model
   still references 868 in `project_config.m` and needs aligning.
5. **Convergence before comparison.** No ranking until mesh refinement moves the
   metric by less than the agreed tolerance (0.5 dB proposal).
6. **Keep heavy artefacts out of version control.** Dumps and meshes under
   `results/` or scratch.

---

## 7. Limitations and dispositions

| # | Limitation | Disposition | Handling |
|---|---|---|---|
| L1 | No PDE Toolbox, no RF Toolbox | Accepted | Not needed for S1–S3; PDE only if the FEM must live inside MATLAB, RF only for A4 network synthesis |
| L2 | Antenna Toolbox cannot model pit materials | Mitigated | Palace is reference; S1/S2 boundary explicit |
| L3 | openEMS is rectilinear | Mitigated | Palace reference; antenna flat, no staircase |
| L4 | Two antenna descriptions can drift | Mitigated (process) | Single parameter set feeds both models |
| L5 | CSXCAD API differs from tutorials | Mitigated | Documented with failing and corrected calls |
| L6 | Large grids, especially I1 | Mitigated | Graded tet mesh plan; convergence rule |
| L7 | openEMS 32-bit operator limit | Mitigated | Palace has none; FDTD confined to small cases |
| L8 | openEMS GPU engine unavailable | Accepted | No GPU plugin in either installed build; FDTD is CPU-only |
| L9 | openEMS is a hand-built binary | Mitigated | Provenance and rebuild path recorded; container pinned |
| L10 | venv interpreter provenance | Resolved | Container-native python 3.13.5 |
| L11 | Host and container have parallel installs | Mitigated | Container-path rule; `check_solvers.py` exposes the resolved path |
| L12 | Palace setup is more complex than openEMS | Mitigated | One reference case before batching; boundary/port checks listed |
| L13 | FEM memory scales with mesh quality | Accepted | Size by element edge; measure peak RSS on the reference case |
| L14 | All εr and σ are assumptions | Accepted (data gap) | Provenance tagged; measurement is the only fix; medium treated as a parameter sweep |
| L15 | No VNA, antenna or field data | Deferred | `Antenna-deferred-work.md` with triggers |
| L16 | MATLAB `system()` failed with 127 | Resolved | `SHELL=bash` → guarded in `project_startup.m`; verified |
| L17 | GPU hardware present, compute path absent | Accepted (addressable) | Needs NVIDIA user-space libs in the container plus a Palace CUDA rebuild; not required — see §7.1 |

### 7.1 Why the GPU is not needed now

- Meshing and setup are CPU-only and consume much of the turnaround; only the
  solve accelerates.
- Solve sizes are modest: FDTD 11–67 M cells, FEM 10⁵–10⁶ tets.
- The card has **12 GB VRAM** against **30 GB system RAM** — I1 could hit VRAM
  limits rather than gain.
- The matrix is embarrassingly parallel: several CPU jobs across 12 cores beat one
  GPU job at a time.
- GPU does not touch L13 (mesh quality) or L14 (material data).

Revisit when a measured reference case makes turnaround the bottleneck, the mesh
fits comfortably in VRAM, and a GPU build can be made without disturbing the
working CPU install.

---

## 8. Sign-off

**Certified:** the stack is validated for **S1** — free-space antenna design,
matching and comparison at 865/866/867 MHz using Antenna Toolbox, with results
exportable to S2.

**Not certified:** **S2** until V13 passes. A Palace solve must be demonstrated
(trivial geometry first, then one pit) before any in-pit result is reported.

**Conditions of validity:**

1. The container is not upgraded without re-running this validation — the openEMS
   build is hand-built against the current base.
2. `project_startup.m` remains in force, so `SHELL` is absolute.
3. The single-source-of-truth rule for antenna geometry is honoured.
4. Any change to solver binaries is followed by a re-run of V1–V22.

---

## 9. Quick reference

| Task | Command |
|---|---|
| MATLAB, any project command | `./scripts/run_matlab.sh "<expression>"` |
| Check all backends | `distrobox enter debian-workstation -- python3 Pit-Modelling/scripts/check_solvers.py` |
| openEMS python smoke test | `distrobox enter debian-workstation -- ~/opt/openEMS/venv/bin/python Pit-Modelling/scripts/openems_smoke.py` |
| openEMS MATLAB smoke test | `./scripts/run_matlab.sh openems_matlab_smoke` |
| openEMS version | `distrobox enter debian-workstation -- ~/opt/openEMS/bin/openEMS --help` |
| Palace version | `distrobox enter debian-workstation -- ~/opt/palace/bin/palace --version` |
| gmsh version | `distrobox enter debian-workstation -- gmsh --version` |
| FreeCAD version | `distrobox enter debian-workstation -- freecadcmd --version` |
| STL audit of a pit case | `python3 Pit-Modelling/scripts/check_stl.py R1-S1` |

---

## 10. Related documents and change log

**Related**

- `Context/Antenna-simulation-plan.md` — active plan, stages S1–S3.
- `Context/Antenna-candidates-revised.md` — candidate set and rationale.
- `Context/Antenna-deferred-work.md` — field-phase register.
- `Context/Pit-modelling-progress.md` — the 18 validated environments.
- `Context/model-context/` — working notes, raw outputs, API gotchas.
- `Context/model-context/antenna-simulation-session/log.md` — timestamped history.

**Change log**

| Version | Change |
|---|---|
| 0.1 | Initial inventory and verification |
| 0.2 | Palace promoted to reference solver; openEMS to cross-check; antenna mounted flat |
| 0.3 | Limitations converted to a disposition register; GPU corrected from "unavailable" to "hardware present, compute path absent" |
| 1.0 | Final: validation record V1–V22, explicit sign-off, S1/S2 certification boundary |
