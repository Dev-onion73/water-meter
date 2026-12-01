# P4/P5 status — piezo coupling implemented, convergence NOT yet credible

**Date:** 2026-11-25
**Status:** machinery works; **the result is not converged and must not be quoted.**

---

## 1. What now works

`physics/hexmesh.py` + `physics/piezo3d.py` + `physics/run_piezo_gate.py`.

| Gate | Status | Value |
|---|---|---|
| mesh: volume / areas | **PASS** | rel 2e-16 |
| mesh: patches disjoint | **PASS** | x 13–17, 43–47 |
| mesh: bond nodes shared | **PASS** | 25/25 both |
| mesh: nodes unique | **PASS** | 11263/11263 |
| mesh: **no orphan nodes** | **PASS** | 0 |
| piezo: passivity `Re(Zin)>0` | **PASS** | 3.493 Ω |
| piezo: finite V2 | **PASS** | 3.40e-07 |
| piezo: exact reciprocity | **PASS** | ‖F−Fᵀ‖/‖F‖ = 3.6e-17 |
| piezo: receiver is floating (V2 ∝ load) | **PASS** | see §3 |
| **piezo: convergence** | **FAIL** | **+48822 %** |

## 2. The physics is now real

At `n=60`, `f=10 kHz`, `Vin=1 V`, patch 40 mm square:

| z_load (Ω) | \|V2\| (V) | Re(Zin) (Ω) | P_load (W) |
|---:|---:|---:|---:|
| 50 | 3.397e-07 | 3.493 | 1.154e-15 |
| 200 | 1.308e-06 | 3.493 | 4.276e-15 |
| 1000 | 3.864e-06 | 3.493 | 7.465e-15 |

V2 scales ≈ linearly with load, which is correct for a **floating** electrode:
with no load the voltage is undetermined (the system is singular — verified), and
a finite load sets it. That is the same behaviour the 2D model had to fix, and it
now behaves correctly here.

Reciprocity is exact by construction: the monolithic coupled matrix
`[[Kuu, Kuphi], [Kuphiᵀ, −Kphiphi]]` is symmetric, and PySCIPY reports a relative
asymmetry of **3.6e-17**, i.e. float roundoff.

## 3. Two bugs found and fixed (both silent)

**3.1 7342 orphan nodes → singular matrix.**
The bender z-levels were created across the *whole* plate but elements existed
only inside the footprints. Those 7342 nodes had no element, so 22026 DOFs had
zero stiffness — an exact null space. Symptom: `V2 = nan`, `Re(Zin) = inf`
regardless of load. Fixed by creating bender levels only where a patch exists;
`hexmesh.HexMesh.check()` now has a permanent `no orphan nodes` gate.

**3.2 Wrong index for V2 → load-independent result.**
`phi[col[master]]` indexed the full-length potential array with a *reduced* index.
Symptom: V2 identical for every load (physically impossible). Fixed to
`phi[master]`.

Both were invisible in the pass/fail output — they only showed up because the
load sweep and the nan check were in the gate.

## 4. Assembly performance

| | before | after |
|---|---:|---:|
| assembly at n=60 | 41.5 s | **3.85 s** |
| full solve at n=60 | 45 s | **8.5 s** |
| peak RSS at n=60 | — | 2.8 GB |
| n=120 solve | OOM (>30 GB) | **89 s, 10.9 GB** |

Two changes: COO triplet accumulation instead of LIL element writes, and
Gauss-point shape data computed once instead of per element. Plus a **Schur
complement** on the electrical DOFs (only ~150 of them) instead of factorising
the full coupled system — this is what removed the n=120 OOM.

## 5. The open problem: convergence fails badly

```
V2(n=60)  = 3.397e-07
V2(n=120) = 1.662e-04      →  +48822 %
```

This is **not** noise. Two candidate causes, and they are not mutually exclusive:

### 5.1 The plate is massively multi-modal at 10 kHz

Analytic flexural modes of a 600 mm square 316L plate, `f_mn = (π/2)·√(D/ρh)·(m²+n²)/a²`:

| | value |
|---|---:|
| modes below 10 kHz | **185** |
| modes below 30 kHz | 527 |
| mean spacing near 10 kHz | **116 Hz** |

With `Q = 500` the half-power bandwidth is **20 Hz**, i.e. **5.8× narrower than
the mode spacing**. The response is a *picket fence* of sharp resonances: which
one you land on is decided by the mode frequencies, and the mode frequencies are
exactly what a coarse Q1 hex grid gets wrong.

### 5.2 Q1 hex overestimates bending stiffness

Trilinear hexes are known to be stiff in bending (the project's own history found
Q1 hex **21 % high** on a plate deflection). At `n=60`, `h = 10 mm` with `T = 6 mm`,
so `h/T = 1.67` — only 1.67 elements through the thickness is far too coarse to
represent flexure. A 21 % mode-frequency error is much larger than the 116 Hz
spacing, so every mesh effectively samples a **different** set of resonances.

At `n=60` the frequency response is smooth over 9900–10050 Hz (V2 falls
monotonically 5.49e-07 → 2.15e-07), so no resonance is nearby there. At `n=120`
a mode has moved onto 10 kHz, giving the 489× jump. That is consistent with
cause 5.2 driving cause 5.1.

## 6. What must be fixed before any number is quoted

1. **Through-thickness refinement first.** `h/T ≥ 4` (so `nz ≥ 4`) and preferably
   quadratic hexes (20-node) or a reduced-integration/assumed-strain formulation.
   Q1 with `nz=2` cannot represent plate bending and must not be used.
2. **Damping must be measured, not assumed.** Q = 500 was inherited from the
   steel bulk value. A bolted/stainless lid with a bonded bender is far lossier;
   Q = 20–50 is the plausible range. Lower Q widens the bandwidth to
   200–500 Hz, which smooths the picket fence — and is the honest modelling
   choice. **This alone may change the answer by 20 dB.**
3. **Radiation.** No air radiation is included. At 10 kHz the lid radiates from
   both faces; that is a real damping channel and should be added as an
   impedance boundary rather than left out.
4. **Frequency sweep, not a single point.** With 116 Hz mode spacing and a
   ±0.5 kHz part tolerance, a single frequency is meaningless. Report a
   band-averaged transfer over 9.5–10.5 kHz.
5. **Convergence on a band average**, not on one frequency. A point value at a
   picket-fence frequency will never converge; the band average can.

## 7. Interpretation, stated carefully

The machinery is sound: exact electrodes, exact reciprocity, passivity, a
floating receiver that behaves correctly, a conforming bond, and an assembly fast
enough to iterate. What is missing is **element quality in bending** and
**realistic damping**, and both of those currently dominate the answer.

So the honest headline is:

> P4/P5 is implemented and internally consistent, but the absolute transfer
> magnitude is **not yet a prediction**. The next step is not more frequencies —
> it is a bending-capable element and a measured Q.

## 8. Files

| File | Purpose |
|---|---|
| `physics/hexmesh.py` | structured hex mesh, grid-locked patch geometry, geometric gates |
| `physics/piezo3d.py` | Q1 hex piezo assembly, exact-electrode solve, Schur complement |
| `physics/run_piezo_gate.py` | load sweep, passivity, convergence gate |
| `physics/mesh_gate.edp` | independent FreeFEM mesh check (cross-validation) |
| `physics/solve_gate.edp` | independent FreeFEM elastic transfer (cross-validation) |
| `results/piezo_gate.json` | the numbers above |
| `logs/` | solver output |
