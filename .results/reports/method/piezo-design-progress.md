# 3D sandbox — detailed design record and progress

**Project:** water-meter — piezo-to-piezo acoustic link through a 6 mm 316L lid
**Directory:** `Test-Runs/PIEZO-SIMULATION/3d-sandbox/`
**Date:** 2026-11-25
**Status:** P1–P3 credible (mesh + elastic transfer). P4–P5 in progress.

---

## 0. Why this sandbox exists

The parent directory holds a parallel effort that reduces the PZT to a **2D
modal interface operator** and couples it to a 3D plate. That route is stuck:
the lumped Robin interface was 185× too stiff, and the modal distributed
interface is still 6.9× low against the 2D monolithic reference.

This sandbox takes the opposing route: **put the PZT in the 3D mesh directly**,
so there is no interface operator to get wrong. It is scoped to the coupon/lid
plate only, not the full tray, and it exists to (a) answer whether the link
closes and (b) provide a ground truth the interface route can be validated
against.

Isolation rules are in `README.md`. In short: write only inside this directory,
use `isolate.sh` to pin CPU to cores 8–11, never signal a process you did not
start, and never touch the parent's `agent-dashboard/`.

---

## 1. Design decisions, and why each was made

### 1.1 Geometry: the lid plate, not a coupon

The real R02 lid is a **Kent Solo Paver KSP600/600**, 316L stainless:

| Parameter | Value | Source |
|---|---|---|
| Clear opening | 600 × 600 mm | datasheet |
| Visible frame | 700 × 700 mm | datasheet |
| Overall flange | 800 × 800 mm | datasheet |
| Tray depth | 80 mm | datasheet |
| Frame depth | 98 mm | datasheet |
| Frame/tray edge | 6 mm visible | datasheet |
| **Tray-bottom sheet** | **not stated** | — |

The pavers are **removed** in the intended installation, so the acoustic path is
metal-only: `PZT — 30 µm epoxy — 316L tray bottom — 30 µm epoxy — PZT`.

Consequences:

- The paver path (Model B) and the pit (Model C) are **out of scope**. The pit is
  acoustically irrelevant: 316L→air transmits 3.7×10⁻⁵ of incident power, so the
  pit is a free surface to within 4×10⁻⁵.
- **6 mm is an assumption**, not a datasheet value. Every result is tagged
  `thickness: 6mm-assumed`. If the sheet turns out to be 3 mm, all thickness
  resonances double in frequency.

### 1.2 Frequency: 10 kHz

Driven by the actual hardware. Three of the six Robu candidates parsed
successfully, and all three are the **same part family**:

| | 15 mm | 27 mm | 35 mm |
|---|---|---|---|
| Resonant frequency | 10 ± 0.5 kHz | 10 ± 0.5 kHz | 10 ± 0.5 kHz |
| Plate | 0.42 mm brass | 0.42 mm brass | 0.42 mm brass |
| Capacitance | 8 nF ±30 % | 8 nF ±30 % | 8 nF ±30 % |
| Impedance @ res | ≤100 Ω | ≤100 Ω | ≤100 Ω |
| Max drive | 30 Vpp | 30 Vpp | 30 Vpp |
| SPL | 85 dB @ 10 cm | 85 dB @ 10 cm | 85 dB @ 10 cm |

(The 40 mm and 50 mm pages were blocked by Cloudflare; by pattern they are the
same family.)

This is not a frequency we chose — it is the resonance of the parts. The 2D
effort had been operating at 4.70 MHz and 1.85 MHz, both of which are
**physically impossible for these parts** (a thickness-mode disc at 10 kHz would
need 213 mm of ceramic).

What 10 kHz buys:

| Constraint | At 10 kHz | At 1.85 MHz |
|---|---|---|
| PZT to meet thickness mode | 213 mm (absurd) | 1.15 mm (fine) |
| Bender works? | **yes** — it bends | no, it is off-resonance |
| Flexural λ in 6 mm 316L | **75 mm** | 3 mm |
| Array λ/2 spacing | **37 mm** | 1.5 mm (impossible) |
| 600 mm lid mesh at 12/λ | **~4.4 k hex** | ~174 M (impossible) |

So 10 kHz is the only regime where cheap buzzers, arrays, and a full-lid 3D model
are simultaneously possible.

### 1.3 Mesh: square Cartesian, not polar

The first attempt (by a prior agent) used a **polar quarter-disc**: rings from
the axis out to R, swept through θ. It failed with

```
RuntimeError: 3984 unlabelled faces, e.g. z=[0.00075] r=[0.]
```

Root cause, diagnosed and reproduced: at the axis the node `(0, θ, z)` is shared
across **all** θ. Each angular sector then emits a **prism** collared at that
single axis node. Adjacent sectors triangulate their side quads differently, so
they do not cancel in the boundary-face extraction, leaving thousands of spurious
internal faces at `r = 0`.

That is not a tuning problem — a polar sweep through a single axis node is not a
valid closed mesh. It is fixable (leave a small hole and cap it) but it is
**avoidable entirely**, because:

**At 10 kHz the real lid is 8 flexural wavelengths across, so a square 600 mm
plate meshes in ~4.4 k hexahedra with no axis at all.**

| | polar quarter-disc | square Cartesian |
|---|---|---|
| axis singularity | fatal | none |
| bender boundary | needs a ring of nodes | grid-snapped, exact |
| mesh size at 10 kHz | — | 4–20 k hex |
| implementation | intricate | trivial |

Decision: **square Cartesian**, plate 600 × 600 × 6 mm, implicitly quarter- or
full-model as needed.

### 1.4 Bond: conforming by construction

A bonded bender on a plate needs a **conforming** interface — the two bodies must
share nodes, or the interface must carry a penalty/Lagrange term. The project's
credibility rules forbid the penalty route (a volume penalty previously drifted
the source electrode from 1.0002 to 1.1777 V).

The mesh gate enforces conforming by **snapping the bender footprint to the plate
grid**:

```python
h   = L / n
kb  = round(ab / h);  abq = kb * h      # bender half-width, snapped
i1  = round(x1 / h);  x1q = i1 * h      # TX centre, snapped
```

Then the bender is built as a separate `mesh3` with **exactly** the nodes of the
plate's top surface inside the footprint, and merged with `+`. Shared nodes merge
automatically, so the bond carries no penalty term and no interpolation error.
The gate proves it: **49 of 49 expected bonded-plane nodes are present**.

---

## 2. What has been built

### 2.1 Files

| File | Role |
|---|---|
| `README.md` | isolation contract + credibility criteria |
| `isolate.sh` | CPU-pinned wrapper (cores 8–11), concurrency cap 2 |
| `status.py` | atomic structured progress reporting |
| `dashboard.py` | rich TUI, live, honest ETA |
| `test_dashboard.py` | 26 regression tests |
| `physics/mesh_gate.edp` | plate + 2 bonded patches; area/volume/bond checks |
| `physics/run_mesh_gate.py` | writes params, runs, enforces gate |
| `physics/solve_gate.edp` | harmonic elastic two-patch transfer |
| `physics/run_solve_gate.py` | frequency sweep, gate |
| `physics/meshwrite.py` | Python → Medit `mesh3` writer (inherited, verified) |
| `FINDINGS.md` | condensed results + FreeFEM traps |
| `results/*.json` | gate numbers |
| `logs/*.log` | solver stdout |

### 2.2 Mesh gate — PASS

`physics/mesh_gate.edp`, `n=100`, `nb=6` → `nv=30799`, `nt=120864`.

| Check | Result |
|---|---|
| plate top area | rel **6.9e-13** |
| plate bottom area | rel **6.9e-13** |
| bender electrode area | rel **−3.5e-15** |
| total volume | rel **8.1e-12** |
| **nodes on bonded plane (TX)** | **49 / 49 exact** |
| merged nodes vs sum | 30799 < 30897 → 98 shared |

The bond is provably conforming: the mesh is 98 nodes smaller than the sum of its
parts, and exactly the expected 49 interface nodes exist.

### 2.3 Elastic transfer gate — PASS

`physics/solve_gate.edp`, `n=20`, `nb=2`, dof 25815, Q = 500, plate sides fixed.

TX bender applies a uniform transverse traction to its top face (F = 1 N); RX
bender reports the mean transverse displacement over its top face.

| f (kHz) | uTX (m/N) | uRX (m/N) | ratio |
|---:|---:|---:|---:|
| 8.0 | 1.699e-09 | 1.768e-10 | 0.104 |
| 9.0 | 1.443e-09 | 1.358e-10 | 0.094 |
| 9.5 | 1.317e-09 | 9.951e-11 | 0.076 |
| **10.0** | **4.204e-09** | **2.388e-09** | **0.568** |
| 10.5 | 1.480e-09 | 4.243e-10 | 0.287 |
| 11.0 | 9.391e-10 | 3.144e-11 | 0.034 |
| 12.0 | 5.747e-10 | 3.884e-10 | 0.676 |

Peak is **exactly at 10 kHz**; `uRX` rises **24×** from 9.5 → 10 kHz. This is the
resonant behaviour expected from a 10 kHz bender driving the plate, and it is the
first credible two-patch through-plate result from this sandbox.

Reference: infinite-plate point impedance `8√(D·ρh)` = **3403 N·s/m**
(frequency independent).

---

## 3. FreeFEM behaviours that cost time

Recorded so they are never re-learned.

| Trap | Correct form |
|---|---|
| `getARGV.idp` is **not installed** in FreeFEM 4.15 here | write a `*_params.idp` and `include` it |
| identifiers **reject underscores** | `uTX`, not `u_TX` (silent compile error) |
| `^` is **integer XOR**, never power | `w2 = w*w` |
| complex arithmetic against a real `matrix` fails | declare a complex `fespace`, assemble there |
| real RHS into a complex solve fails | copy element-wise into `complex[int]` |
| `mesh2` is not a type | `mesh` |
| `reffaceup` labels a whole face | one `mesh3` per region, then `+` |
| `set(A, solver=GMRES)` **stalls** on 3D elasticity | residual plateaued at 0.16 over 6000 iters; use `sparsesolver` |
| UMFPACK on complex 3D exhausts memory fast | dof 185 k OOM'd; dof 26 k fine |
| **merged meshes lose internal interface faces** | `int2d(Th, 20)` returns **0** after `+` |

That last row is the important one and it is the same wall the whole project has
been hitting: **FreeFEM cannot address an internal face as a boundary label**.
The plate metal is the ground electrode, and its shared nodes with the bender are
interior to the merged mesh. This means the electrode set has to be imposed as a
**node set**, not as a surface label — which FreeFEM cannot do through `on()`.

---

## 4. P4/P5 approach: why the physics moves to Python

Because of the internal-face limitation above, the piezo stage cannot be done in
FreeFEM without a penalty, which the credibility rules forbid. The approach
already proven in this codebase is the 2D one: **assemble in NumPy/SciPy and
impose electrodes as exact DOF reductions**.

So P4/P5 will:

1. **Generate the mesh in Python** (structured hex, same snapping as the FreeFEM
   gate) — plate layers over the full 600 × 600, plus bender layers only inside
   the two footprints.
2. **Assemble** hexahedral Q1 elements with 2×2×2 Gauss: mechanical `K`, mass
   `M`, piezo coupling `Kuφ`, dielectric `Kφφ`.
3. **Impose electrodes exactly**: TX top = `Vin`, everything at `z ≤ T` = 0 V
   (the grounded metal), RX top = one floating DOF with the load admittance.
   No penalty anywhere.
4. **Solve** the coupled complex system and extract `Zin`, blocked force, `V2`,
   `P_load`.

Validation before any piezo result is believed: **the elastic-only case must
reproduce the FreeFEM elastic transfer** (uRX = 2.39e-9 m/N at 10 kHz). If Q1
hex disagrees materially, the element is the suspect — the project's own history
found Q1 hex 21 % high on plate bending — and the fix is refinement, not tuning.

### Material note

The real part is a **brass/ceramic unimorph**, not a homogeneous PZT block. It is
modelled as PZT-4 initially, which will overestimate the coupling. The material
is a placeholder to be replaced once the effective unimorph properties
(`d31`, brass thickness, ceramic diameter) are known. Every piezo number is
tagged `material: pzt4-block-proxy`.

---

## 5. Credibility gates and current status

| Gate | Status | Value |
|---|---|---|
| isolation: no writes outside sandbox | PASS | verified |
| mesh: analytic areas/volume | **PASS** | 8e-12 |
| mesh: bond conforming | **PASS** | 49/49 nodes |
| elastic: resonance at 10 kHz | **PASS** | 24× jump |
| piezo: elastic-only reproduces FreeFEM | pending | — |
| piezo: passivity `Re(Zin) > 0` | pending | — |
| piezo: reciprocity | pending | — |
| piezo: mesh convergence < 5 % | pending | — |

---

## 6. Honest limitations of the current model

1. **Plate sides are clamped.** The real lid rests on a KSP frame — far softer.
   Clamping raises Q and inflates the resonant response. Must be replaced by an
   absorbing or frame-like support before any absolute number is quoted.
2. **No air radiation.** At 10 kHz the lid radiates from both faces; roughly
   300 N·s/m against 3403, i.e. a few percent per face. Needs an impedance
   boundary.
3. **Drive force is assumed.** The 1 N blocked force in the elastic gate is not
   derived from 30 Vpp on the actual part. P4 replaces it.
4. **6 mm thickness is an assumption**, not a datasheet value.
5. **PZT-4 block proxy** for a brass/ceramic unimorph.
6. **Q = 500 assumed.** Real bender Q is likely 20–100; lower Q means a wider but
   much weaker resonance.
7. **No temperature, prestress, bond voids, or paver load.**
8. **The 38 µW figure in `FINDINGS.md` is not a deliverable** — see (1)–(3), (6).

---

## 7. Next steps, in order

1. **P4a** Python hex assembler; reproduce the FreeFEM elastic transfer.
2. **P4b** Add piezo coupling to the TX bender; drive at 30 Vpp; extract `Zin(f)`
   and the blocked force. Replace the assumed 1 N.
3. **P5** Floating RX electrode with a load; extract `V2`, `P_load`; sweep the
   load; report max available power and two modulation states.
4. **P6** Convergence ladder at fixed geometry; require < 5 %.
5. Radiation/impedance boundary; then array sweep (1, 2, 4 patches).
