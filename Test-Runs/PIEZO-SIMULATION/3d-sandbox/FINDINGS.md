# 3D sandbox — findings

**Date:** 2026-11-25
**Scope:** 600×600×6 mm 316L lid plate, two bonded bender patches, 10 kHz.
**Status:** mesh + elastic transfer **credible**. Piezo coupling **not yet implemented**.

---

## 1. What was replaced, and why

The earlier attempt used a **polar (quarter-disc) mesh**. It died on
`3984 unlabelled faces at r=0`: the axis node is shared across all θ, so each
angular sector's prism side-faces triangulate differently and never cancel in
the boundary-face extraction. That is unsolvable by tuning — a polar sweep
through a single axis node is not a valid closed mesh.

**At 10 kHz this whole problem is avoidable.** The real lid is a 600 mm square,
not a disc. A Cartesian square mesh has no axis, so:

| | polar quarter-disc | square Cartesian |
|---|---|---|
| axis singularity | fatal | none |
| bender boundary | needs a ring of nodes | grid-snapped, exact |
| mesh size at 10 kHz | — | 4–20 k hex |
| complexity | high | low |

## 2. Mesh gate — PASS

`physics/mesh_gate.edp`, driven by `physics/run_mesh_gate.py`.

Plate 600×600×6 mm plus two 36×36×0.6 mm bender patches stacked on top. The
bender footprints are snapped to the plate grid, so the bond interface nodes are
**shared exactly** — conforming by construction, not by penalty.

| check | result |
|---|---|
| plate top area | rel **6.9e-13** |
| plate bottom area | rel **6.9e-13** |
| bender electrode area | rel **-3.5e-15** |
| total volume | rel **8.1e-12** |
| nodes on bonded plane (TX) | **49 / 49 exact** |
| merged nodes vs sum | 30799 < 30897 (98 shared) |

Config: `n=100`, `nb=6` → `nv=30799`, `nt=120864`.

## 3. Elastic transfer gate — PASS

`physics/solve_gate.edp`, driven by `physics/run_solve_gate.py`.

TX bender applies uniform transverse traction to its top face; RX bender reports
mean transverse displacement. Rayleigh stiffness damping, `eta = 1/Q`, Q = 500.
Plate sides fixed (bounded domain). `n=20`, `nb=2`, dof 25815.

| f (kHz) | uTX (m/N) | uRX (m/N) | ratio |
|---:|---:|---:|---:|
| 8.0 | 1.699e-09 | 1.768e-10 | 0.104 |
| 9.0 | 1.443e-09 | 1.358e-10 | 0.094 |
| 9.5 | 1.317e-09 | 9.951e-11 | 0.076 |
| **10.0** | **4.204e-09** | **2.388e-09** | **0.568** |
| 10.5 | 1.480e-09 | 4.243e-10 | 0.287 |
| 11.0 | 9.391e-10 | 3.144e-11 | 0.034 |
| 12.0 | 5.747e-10 | 3.884e-10 | 0.676 |

The peak is **exactly at 10 kHz**, and uRX rises **24×** from 9.5 to 10 kHz.
That is the expected resonant behaviour of a 10 kHz bender driving the plate,
and it is the first credible two-patch result from this sandbox.

Point-impedance reference, `8·sqrt(D·ρh)` = **3403 N·s/m** (frequency independent).

## 4. Estimated mechanical transfer (with caveats)

At 1 N blocked force, 10 kHz:

```
v_RX = 2πf·uRX = 1.50e-4 m/s
P_out = ½·Z·v² = 3.8e-5 W   (38 µW)
```

**Do not treat 38 µW as the deliverable yet.** Three reasons:

1. **Plate sides are clamped**, which is stiffer than the real lid resting on a
   KSP frame. Clamping raises Q and inflates the resonant response.
2. **No air radiation.** The real lid radiates from both faces; at 10 kHz that
   is a real loss (roughly 300 N·s/m against 3403, so a few percent per face).
3. **No piezo coupling yet.** The 1 N blocked force is assumed, not derived from
   30 Vpp on the actual part.

## 5. FreeFEM behaviours that cost time (do not re-learn)

| Trap | Correct form |
|---|---|
| `getARGV.idp` is **not installed** | write a `*_params.idp` file and `include` it |
| identifiers **reject underscores** | `uTX`, not `u_TX` |
| `^` is **integer XOR**, not power | `w2 = w*w` |
| complex arithmetic on a real matrix fails | declare a complex `fespace` and assemble there |
| real RHS into complex solve fails | copy element-wise into `complex[int]` |
| `mesh2` is not a type | `mesh` |
| `reffaceup` labels a whole face | separate `mesh3` per region, then `+` |
| `set(A, solver=GMRES)` stalls on 3D elasticity (rel res plateaus ~0.16) | use `sparsesolver` at this size; keep meshes small |
| direct UMFPACK on complex 3D exhausts memory quickly | complex system at dof 185 k OOM'd; dof 26 k fine |

## 6. What is next (to finish "piezo to piezo")

The mechanical path is proven. The remaining work is the actual transducer:

1. **Piezo material in the bender patches.** PZT-4 (or the real buzzer ceramic)
   with `e`, `epsS`, and the electrode faces already labelled 20/21 (TX) and
   30/31 (RX).
2. **Exact electrode Dirichlet sets.** Labels are real mesh faces, so
   `on(21, phi=...)` on the physical DOFs is valid — no penalty band.
3. **Drive at 30 Vpp** and extract `Zin` and the blocked force, replacing the
   assumed 1 N.
4. **Receiver load sweep** and `P_load`; report power into the load rather than
   displacement.
5. **Radiation.** Replace the clamped side condition with an absorbing/impedance
   boundary, or enlarge the plate and add a damping ring.
6. **Convergence ladder** — at least `n=20,30,40` at fixed `nb`.
7. **Array sweep** — 1, 2, 4 patches; independent drive; report power scaling and
   crosstalk.

## 7. Files

| File | Purpose |
|---|---|
| `physics/mesh_gate.edp` | square plate + 2 bonded patches, area/volume/bond checks |
| `physics/run_mesh_gate.py` | writes params, runs, enforces the gate |
| `physics/solve_gate.edp` | harmonic elastic two-patch transfer |
| `physics/run_solve_gate.py` | frequency sweep, gate |
| `results/mesh_gate.json` | mesh numbers |
| `results/solve_gate.json` | sweep numbers |
| `logs/` | solver stdout |
