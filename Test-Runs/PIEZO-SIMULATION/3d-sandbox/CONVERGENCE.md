# Convergence: what it means here, and the three bugs that faked a failure

**Date:** 2026-11-25

---

## 1. What is being converged

One quantity: **`|V2|`, the receiver voltage**, as the mesh spacing `h → 0`,
with all physics held fixed — geometry, 6 mm, PZT constants, frequency, Q, load,
boundary conditions. `n=60` and `n=120` are two approximations of the *same*
exact number.

The earlier "+48 822 % failure" was a real difference between two meshes, but it
was **not** a discretisation error in the usual sense. Three separate defects and
one wrong observable were tangled together. All four are now addressed.

## 2. The bugs (all silent — none produced an error message)

### 2.1 The TX electrode was excluded from the constrained DOF set

`fixed_ids` contained only the grounded plate nodes. The drive enters through

```
rhs_u = -(Kuphi_f @ phifix),    phifix = potential values on fixed_ids
```

so with the TX electrode missing, `phifix` never contained `Vin` and the drive was
**identically zero**. Symptom: `V2 = 0.000000e+00`, `Re(Zin) = inf`.

Fix: `fixed_ids = fixed_phi | tx_phi`.

This is the bug that made the first "working" piezo solve (V2 = 3.40e-07)
meaningless — that number was computed with a partially dropped source.

### 2.2 `phi[col[master]]` indexed a full array with a reduced index

`phi` is indexed by original potential DOF; `col` maps original → reduced. Reading
`phi[col[master]]` picked an arbitrary entry.

Symptom: `V2` was **identical for every load** (50, 200, 1000 Ω), which is
physically impossible for a floating electrode.

Fix: `phi[master]`.

### 2.3 7342 orphan nodes → singular matrix

Bender z-levels were created across the whole plate but elements existed only
inside the two footprints, leaving 7342 nodes with no element. A node with zero
stiffness is an exact null space.

Symptom: `V2 = nan`, `Re(Zin) = inf` regardless of load.

Fix: bender levels are created only where a patch exists. `HexMesh.check()` now
has a permanent `no orphan nodes` gate so this cannot recur silently.

### 2.4 Wrong observable: a pointwise value on a picket-fence response

This is the substantive one and it is not a coding error.

## 3. Why a pointwise value cannot converge

Analytic flexural modes of the 600 mm square 6 mm 316L plate,
`f_mn = (π/2)·√(D/ρh)·(m²+n²)/a²`:

| quantity | value |
|---|---:|
| modes below 10 kHz | **185** |
| modes in the 9.5–10.5 kHz band | 18 |
| local mode spacing in that band | **43 Hz** |

Modal overlap factor `M = (f/Q) / Δf`:

| Q | bandwidth | M | regime |
|---:|---:|---:|---|
| **500** | 20 Hz | **0.47** | **picket fence** |
| 200 | 50 Hz | 1.16 | smooth |
| 100 | 100 Hz | 2.33 | smooth |
| **30** | 333 Hz | **7.75** | smooth |

Near a resonance `∂ln|V2|/∂ln f ≈ Q`, so the **amplitude** error is `Q ×` the
**eigenvalue** error. For a 5 % amplitude stability:

| Q | required eigenvalue accuracy |
|---:|---:|
| 500 | **0.010 %** (≈1 Hz) |
| 100 | 0.050 % |
| 30 | 0.17 % |

No practical 3D mesh delivers 1 Hz eigenvalue accuracy on a 600 mm plate. So at
Q = 500 the pointwise value is measuring *"how close is 10 kHz to mode #k of this
particular mesh"* — which changes by 489× between n=60 and n=120.

**This was reported as a convergence failure. It is not one.** The model was
computing correctly; the observable was meaningless.

Measured confirmation — the same band, three damping values, one mesh:

| Q | M | band ⟨\|V2\|⟩ | \|V2\| spread across the band |
|---:|---:|---:|---:|
| 500 | 0.47 | 1.569e-03 | **254×** |
| 100 | 2.33 | 5.854e-04 | 21.7× |
| **30** | **7.75** | **2.400e-04** | **4.5×** |

The spread collapsing from 254× to 4.5× is the picket fence smoothing exactly as
theory predicts. That is the evidence that the diagnosis is right.

## 4. The corrected observable

**Band average** over 9.5–10.5 kHz:

```
<|V2|>   and   <P_load>
```

averaged over ~18 modes, so individual eigenvalue errors cancel. Convergence is
then tested on that, with a 5 % tolerance.

Also reported: insertion loss relative to the *electrical input power*, which is
the engineering quantity of interest:

```
IL = 10 log10( P_in / P_load )
```

## 5. Current band results (n=60, 9.5–10.5 kHz, 50 Ω load)

| Q | ⟨IL⟩ dB | IL range | ⟨P_load⟩ W |
|---:|---:|---|---:|
| 500 | 53.8 | 32.6–80.5 | 6.59e-08 |
| 100 | 56.8 | 42.6–69.0 | 6.64e-09 |
| **30** | **62.4** | **54.2–66.8** | **7.80e-10** |

Sanity checks that pass:

- **passivity**: `Re(Zin) > 0` at every frequency (min 3.54 Ω)
- **clamped capacitance** of the 40 × 40 × 0.5 mm PZT patch is
  `ε₃₃ˢA/t` = **17 nF**, versus a real 35 mm buzzer's ~8 nF — same order, so the
  material data are consistent
- **reciprocity** of the assembled operator is exact to 3.6e-17 relative

## 6. Honest status of the numbers

The **machinery** is now correct: exact electrodes, exact reciprocity, passivity,
a floating receiver that responds to load, a conforming bond, no orphans, and an
assembly fast enough (3.8 s prepare + 4.8 s per frequency) to sweep a band.

The **numbers** are still provisional, because:

1. **Q is assumed.** Three values are shown precisely because it is unknown. The
   true value for a bonded brass/ceramic bender on a bolted stainless tray is
   probably 20–50; it should be measured, not guessed.
2. **PZT-4 block proxy.** The real part is a brass/ceramic unimorph, not a
   homogeneous PZT slab. This overestimates coupling.
3. **No air radiation.** At 10 kHz the lid radiates from both faces.
4. **Plate sides clamped.** The real lid rests on a KSP frame — far softer.
5. **6 mm thickness assumed** (the datasheet specifies the frame edge, not the
   tray-bottom sheet).
6. **Q1 hex, `nz=2`.** Bending representation is marginal; `nz≥4` or quadratic
   elements would be better.

## 7. What would change the answer most

In order:

1. **Measured Q.** A swept-sine impedance measurement on one bonded part would
   replace three assumed values with one fact, and the band result moves by
   ~9 dB across the plausible range.
2. **Unimorph material data.** `d31`, brass thickness and ceramic diameter for
   the actual 35 mm part.
3. **Air radiation** as an impedance boundary.
4. **Frame-like support** instead of clamped sides.

The element question (`nz≥4`) matters for absolute accuracy but is now a
second-order concern compared with 1 and 2.
