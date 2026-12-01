# Runtime and memory — what was measured, and what actually helped

**Date:** 2026-11-25

Every number below was measured on this machine (12 cores, 30 GB). Two of my
first attempts made things *worse*, and those are recorded too so they are not
retried.

---

## Summary

| | before | after | factor |
|---|---:|---:|---:|
| n=60 prepare | 3.85 s | **2.15 s** | 1.8× |
| n=60 solve | 5.00 s | **4.02 s** | 1.24× |
| n=60 peak RSS | 2.80 GB | **0.86 GB** | **3.3×** |
| n=120 solve | 78.7 s | **52.6 s** | 1.5× |
| n=120 peak RSS | 10.90 GB | **4.71 GB** | **2.3×** |

Runtime is now: 2 s to prepare a mesh, ~4 s per frequency point at n=60, ~53 s
at n=120. A 21-point band sweep at n=60 is about 90 s.

## 1. What actually fixed the memory: assembly, not the solver

The 2.8 GB peak at n=60 was **not** the LU. Measured breakdown:

| stage | peak RSS |
|---|---:|
| after mesh | 0.1 GB |
| after prepare (assembly) | **2.8 GB** |
| LU fill-in at n=60 | only 0.38 GB (24.0M entries) |

Root cause: the assembly built a **COO triplet list per (element × Gauss point ×
local dof pair)**:

```
7264 elements × 8 Gauss points × 24×24 = 33.5M triplets per matrix ≈ 1.6 GB
```

while the final matrix has only **1.95M** unique entries. 17× waste.

Fix: accumulate each element's 24×24 block *first*, then append that block once.
Now there are `7264 × 576 = 4.2M` entries instead of 33.5M — an **8× reduction** —
with duplicates summed by COO at the end. Numerically identical: V2 reproduced
1.706673e-04 exactly.

## 2. What fixed n=120 solve time: `nzb = 1`

`nzb` is the number of elements through the bender thickness. With `nzb = 2`
there are interior potential nodes in the PZT stack. They are **physically
inert** (they sit between two equipotential electrodes) but they are genuine
unknowns, so they enter the Schur RHS as extra columns:

| n | nzb | P columns | solve | V2 |
|---:|---:|---:|---:|---:|
| 120 | 2 | 163 | 77.99 s | 6.87571e-04 |
| 120 | **1** | **1** | **54.20 s** | 6.88735e-04 |

**1.4× faster for a 0.17 % change in V2.** `nzb = 1` is now the default.

Note the DOF partition is genuinely correct — I checked it explicitly. The
unaccounted potentials are interior PZT nodes, not a bookkeeping bug:

```
nphi 486 = grounded 162 + TX 81 + RX 81 + interior free 162
```

## 3. Two "optimisations" that were wrong — do not retry

### 3.1 `MMD_AT_PLUS_A` ordering — slower

Measured on the *bare stiffness block* this looked like a win:

```
complex COLAMD          4.0 s   fill 24.00M
complex MMD_AT_PLUS_A   2.4 s   fill 15.14M   <- 37% less fill
```

But the operator actually factorised is `Auu = K − ω²M`, not `K`. On the real
operator, including the 51-column multi-RHS solve:

```
COLAMD          3.96 s factorise + 0.95 s solve =  4.91 s
MMD_AT_PLUS_A   8.43 s factorise + 0.95 s solve =  9.38 s   <- 1.9× SLOWER
```

Reverted. Lesson: benchmark the matrix you actually factorise, and include the
solve.

### 3.2 Modal superposition — impractical here

The idea was sound: proportional damping leaves real mode shapes, so one
eigendecomposition gives every frequency. Implemented in `modal.py`.

It fails because of mode count. A 600 mm plate has **185 flexural modes below
10 kHz**, and the modal sum needs modes *above* the drive frequency:

```
120 modes computed → highest 8.8 kHz
V2 from 80 modes = 9.59e-08  vs  direct 1.71e-04   (0.06×)
```

The truncated tail dominates. Converged modal analysis would need several
hundred modes above 10 kHz, which costs more than the direct solves it replaces.
`modal.py` is kept as a documented dead end.

## 4. What is still expensive, and why it is acceptable

At n=120 the LU fill is **176M entries = 2.82 GB**, and factorising takes 56 s.
That is inherent to a 3D complex solve of 128 k DOF — it is not waste.

Practical guidance:

| use | mesh | cost |
|---|---|---|
| exploratory sweeps, Q sensitivity, band averages | **n=60** | ~4 s/point, 0.9 GB |
| final convergence check | n=120 | ~53 s/point, 4.7 GB |
| avoid | n≥180 | LU fill exceeds available RAM |

The convergence work should be done at n=60 and confirmed once at n=120, not
swept at n=120.

## 5. Files

| File | Role |
|---|---|
| `physics/piezo3d.py` | assembly + Schur solve; the two real optimisations live here |
| `physics/bench_solver.py` | the ordering benchmark that produced §3.1 |
| `physics/modal.py` | modal solver, documented as not viable here |
| `physics/hexmesh.py` | `nzb` default changed to 1 |
