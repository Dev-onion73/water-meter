# 3D piezo sandbox — how to use it

**Scope:** piezo-to-piezo acoustic transmission through the 6 mm 316L lid.
**No RF stage, no rectifier, no system model.** This answers one question: given
a drive on one patch, what arrives at another patch.

---

## 1. Quick start

```bash
cd Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics

python3 study.py list                    # what can be tested
python3 study.py single                  # one operating point
python3 study.py candidates --q 30       # screen every candidate
python3 study.py arrays --q 30           # compare array layouts
python3 study.py converge                # nz convergence check
```

Everything runs as **isolated subprocesses with an address-space cap**, so an
over-large configuration reports `FAILED` and exits instead of taking the
machine down.

## 2. The physics

| item | value | status |
|---|---|---|
| Plate | 600 × 600 × 6 mm 316L | 6 mm is an **assumption** (datasheet gives the frame edge only) |
| Patch | 20 mm square, 0.5 mm PZT | 20 mm is a *model* element, not a purchased part |
| Frequency | 10 kHz (band 9.5–10.5 kHz) | the resonance of the actual buzzers |
| Electrodes | exact equipotential node sets | no penalty anywhere |
| Metal | the ground electrode | tray is grounded |
| Receiver | floating equipotential + load | unloaded = singular, by physics |
| Damping | Rayleigh, stiffness-proportional | Q is **assumed**; Q=30 is the realistic guess |

Method: Q1 hexahedral finite elements, 2×2×2 Gauss, complex harmonic solve,
Schur complement on the electrical DOFs, direct sparse factorisation.

## 3. Mesh sizing — the one rule you must follow

The plate spacing `h = 600/n` must divide **exactly** both the patch half-width
and every patch centre. With 20 mm patches at x = 150 / 450 mm:

```
n = 60 → h = 10.0 mm     ← use this
n = 120 → h = 5.0 mm
n = 180 → h = 3.33 mm
n = 240 → h = 2.5 mm
```

Other `n` values are **refused** with an explicit message. This is deliberate: a
patch that silently changes size with `n` makes a convergence study meaningless.
If you need a different patch size, `candidates.grid_requirements()` tells you
which `n` values are legal before you run anything.

### Measured cost on this machine (30 GB, 12 cores)

| configuration | dof_φ | peak RAM | time |
|---|---:|---:|---:|
| n=60, nz=2 | 34 k | 0.9 GB | 5 s |
| **n=60, nz=4** | **56 k** | **2.0 GB** | **~20 s** |
| n=60, nz=6 | 78 k | 3.6 GB | ~40 s |
| n=120, nz=4 | 224 k | >8 GB | **>8 min — not usable** |

**Work at n=60.** Use nz=4, and confirm with nz=6. Do not attempt n=120 on this
machine; the LU fill-in is 176 M entries and the solves exceed 8 minutes.

## 4. What `nz` means, and why 4 is the floor

`nz` is the number of elements through the plate thickness. This matters a lot:

| nz | V2 (n=60) | change |
|---:|---:|---:|
| 2 | 1.709e-04 | — |
| **4** | **2.200e-04** | **+34.4 %** |
| 6 | 2.316e-04 | +5.3 % |

**`nz = 2` is wrong by a third.** Q1 hexahedra cannot represent plate bending
with under two elements through the thickness. `nz = 4` is the first usable
value; `nz = 6` is the safe one. This is now the default.

## 5. Adding a candidate

Candidates live in `candidates.py` as data:

```python
"b35": Candidate(
    key="b35", label="35 mm buzzer", patch_side_mm=35, t_pzt_mm=0.5,
    provenance="datasheet: 10kHz, 0.42mm brass, 8nF, <=100R, 30Vpp",
    notes="the reference candidate"),
```

To test a new part, add an entry — no physics code changes. Two caveats:

- **Material is a homogeneous PZT-4 block proxy.** A real bender is a
  brass/ceramic unimorph whose effective `d31` is not a bulk PZT `d31`. Absolute
  coupling is therefore optimistic; **the ranking between candidates is more
  trustworthy than any single number.**
- **The 40 mm and 50 mm Robu pages were blocked**, so those entries are marked
  `UNVERIFIED`. Only the 15/27/35 mm pages were actually parsed.

## 6. Adding an array layout

Layouts are also data:

```python
"line_1x4": ArrayLayout(
    key="line_1x4", label="1 TX + 3 RX in a line, 100 mm pitch",
    entries=(("TX", 150.0, 300.0), ("RX1", 250.0, 300.0),
             ("RX2", 350.0, 300.0), ("RX3", 450.0, 300.0))),
```

Rules:

- names starting with `TX` are **driven**; everything else is a **receiver**
- coordinates are **millimetres**, snapped to the grid
- patches must not overlap and must lie inside the plate
- all patches share `r_patch` (the grid is uniform)

Every receiver gets its own floating electrode, its own load, its own `V2` and
its own delivered power. Results come back as `v2_all` / `p_load_all` dicts plus
a `p_load_total`.

## 7. Reading the output

For a band sweep the useful fields are:

| field | meaning |
|---|---|
| `v2_mean` | band-averaged receiver voltage — **the primary result** |
| `il_mean` | band-averaged insertion loss, `10log10(P_in / P_load)` |
| `p_load_mean` | band-averaged power into the load |
| `p_load_total_mean` | summed over all receivers (arrays) |
| `re_zin_min` | passivity check, must be > 0 |
| `mesh_checks` | all must pass, especially `no orphan nodes` |

**Quote insertion loss, not V2.** V2 depends on the load; power does not.

## 8. What is trustworthy and what is not

### Trustworthy

- mesh geometry, conforming bonds, no orphans — exact to 2e-16
- **reciprocity** — the assembled operator is symmetric to 3.6e-17
- passivity — `Re(Zin) > 0` at every computed frequency
- floating-electrode behaviour — V2 responds to load as it must
- **relative comparisons** between candidates, layouts, distances

### Not trustworthy yet

| caveat | impact |
|---|---|
| **Q assumed** (not measured) | **±9 dB** across Q = 500…20 |
| homogeneous PZT-4, not a unimorph | absolute coupling optimistic |
| **6 mm thickness assumed** | rescaled entirely if the sheet is 3 mm |
| no air radiation | few dB, one-sided |
| plate sides **clamped** (real lid rests on a frame) | raises Q, inflates response |
| n=60 only; no in-plane convergence | unknown, probably <15 % |

**The single biggest unknown is Q.** It is a bench measurement (swept-sine
impedance on one bonded part), not something the model can settle.

## 9. Known-dead ends — do not retry

| approach | why it failed |
|---|---|
| FreeFEM `on()` on internal faces | merged meshes lose internal labels; `int2d(Th,label)` returns **exactly 0** |
| FreeFEM `gmshload3` / `load "gmsh"` | does not exist in this FreeFEM build |
| volume-penalty electrodes | source voltage drifts 1.0002 → 1.1777 V with mesh |
| GMRES iterative solve | stalls on 3D elasticity, residual plateaus at 0.16 |
| `MMD_AT_PLUS_A` ordering | 9.4 s vs COLAMD 4.9 s on the real operator |
| modal superposition | needs >185 modes below 10 kHz; 120 modes reach only 8.8 kHz, V2 came out 0.06× |
| polar (quarter-disc) mesh | axis node shared across θ leaves thousands of unmatched internal faces |
| sub-element masks (`r <= r0`) | quadrature captures the wrong area; gave 3.13× error and a zero-area dead zone |

## 10. File map

| file | role |
|---|---|
| `study.py` | **front door** — candidate / array / convergence studies |
| `one_point.py` | one configuration, isolated process, memory-capped |
| `sweep.py` | drives `one_point.py` over a list |
| `candidates.py` | parts and layouts as data |
| `hexmesh.py` | structured hex mesh, grid-locked patches, geometric gates |
| `piezo3d.py` | Q1 hex piezo assembly, exact electrodes, Schur solve |
| `bench_solver.py` | solver-ordering benchmark |
| `modal.py` | modal solver (documented dead end) |
| `mesh_gate.edp` / `solve_gate.edp` | independent FreeFEM cross-checks |
