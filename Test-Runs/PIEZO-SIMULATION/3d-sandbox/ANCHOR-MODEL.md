# Anchor model — the 35 mm buzzer built as a real unimorph

**Date:** 2026-11-25
**Purpose:** one candidate, modelled with every derivable physical detail, so the
simulation can be *stated* to predict that part rather than only rank parts.

---

## 1. What changed today

The bender was previously a **homogeneous PZT-4 block**. A real 10 kHz buzzer is
a **brass/ceramic unimorph**: a 0.42 mm brass base plate with a ~0.69 mm ceramic
disc bonded on top. That difference affects stiffness, coupling, and — critically
— *where the electrodes are*.

### 1.1 Two material layers, with the interface as a real mesh plane

```
z = T + 0.42 mm + 0.69 mm   ceramic top      <- DRIVEN electrode
z = T + 0.42 mm             brass/ceramic    <- GROUND electrode (internal plane)
z = T                       plate top        <- bonded, grounded (the tray)
z = 0                       plate bottom
```

`hexmesh.py` now inserts a z level at the brass/ceramic boundary, so the
electrode that actually matters is an exact mesh plane — not a mask, not a
penalty. Regions: `PLATE=1`, `PZT=2`, `BRASS=3`.

Verified: the interface nodes are **shared** brass/PZT nodes (25/25 in both
sets), which is exactly the physical arrangement — one conductor, two materials.

### 1.2 Electrode wiring corrected on BOTH transducers

This was the substantive bug. A unimorph has two electrodes per transducer:

| transducer | ground | driven / floating |
|---|---|---|
| TX | brass/ceramic interface | ceramic top |
| RX | brass/ceramic interface | ceramic top (floating + load) |

Grounding only the TX side left the RX ceramic with **no field across it**, so
the pickup saw nothing:

```
before (RX interface floating):  V2 = 4.2e-18   <- numerically zero
after  (RX interface grounded):  V2 = 1.22e-04
```

### 1.3 Result

```
V2  = 1.2208e-04  (per 1 V drive, 50 ohm load)
Zin = 32.8 ohm
```

`Zin = 32.8 Ω` is physically sensible: a pure 8 nF capacitance at 10 kHz would
be **1989 Ω**, so the mechanical resonance dominates by ~60× — which is what a
bender behaves like at series resonance.

### 1.4 An honest negative result

Removing the brass entirely changes V2 by only **3.7 %** (1.2208e-04 vs
1.1774e-04). At 10 kHz the *plate* stiffness dominates the system; the bender's
internal composite stiffness is a second-order effect.

**This means the two-layer model was worth building for correctness, but it does
not move the number.** The earlier concern that "the block proxy overestimates
coupling" is largely about the `k` that went into the derived coupling, not about
the layer stiffness in the FEM.

## 2. Inputs, with provenance

| input | value | source |
|---|---|---|
| patch 35 mm, element ~25 mm | — | **datasheet** |
| resonance 10 ± 0.5 kHz | — | **datasheet** |
| capacitance 8 nF ± 30 % | — | **datasheet** |
| max drive 30 Vpp | — | **datasheet** |
| SPL 85 dB @ 10 cm | — | **datasheet** |
| brass 0.42 mm | — | **datasheet** |
| **ceramic thickness 0.69 mm** | derived `t = ε_r ε₀ A / C` | **derived, SPL-validated** |
| **k_eff = 0.155** | unimorph energy balance | **derived** |
| brass E = 100 GPa, ν = 0.34 | literature | typical cartridge brass |
| PZT-4 constants | APC 840 | datasheet |
| **Q** | 30 | **assumed — not derivable** |
| **sheet thickness** | 6 mm | **assumed** |

Cross-check that validates the geometry: predicted face displacement at 30 Vpp
is **0.148 µm**, versus **0.220 µm** implied by 85 dB at 10 cm. Ratio **0.67** —
same order, so the unimorph derivation is self-consistent.

## 3. What still stands between this and a real anchor

| gap | status | who closes it |
|---|---|---|
| Q | **assumed 30** | bench sweep (only route) |
| sheet thickness | **assumed 6 mm** | calipers |
| active 25 mm on 35 mm annulus | modelled as full 35 mm PZT | code, small effect |
| air radiation | not modelled | measured 0.07 dB — ignorable |
| support condition | clamped | measured 1.1 dB — bracket |
| in-plane convergence | n=60 only | needs RAM, not measurement |

## 4. Why Q still cannot be derived

Attempting Q from `C0 = 8 nF`, `Rm ≤ 100 Ω`, `f = 10 kHz` gives a contradiction:

| assumed Q | required Cm | implied k | verdict |
|---:|---:|---:|---|
| 30 | 5.31 nF | 0.81 | impossible |
| 50 | 3.18 nF | 0.63 | impossible |
| 500 | 0.32 nF | 0.20 | plausible |
| 1000 | 0.16 nF | 0.14 | plausible |

Q = 30 is incompatible with `Rm ≤ 100 Ω`; Q ≈ 1000 is required to satisfy both,
but Q = 1000 means a **10 Hz bandwidth**, absurd for a part specified as
10 ± 0.5 kHz.

**Conclusion:** "100 Ω MAX" is not the motional resistance. The datasheet is
under-determined for Q. If the real `Rm` is ~1 kΩ then Q ≈ 100 with k = 0.14 is
entirely physical — but that is an inference, not a measurement.

Q is dominated by **mounting and bond**, not by the materials, so no material
derivation can supply it.

## 5. What this model can now be said to do

**Defensible claim:**
> The model represents a 35 mm brass/ceramic unimorph on a 6 mm 316L plate,
> with derived geometry and coupling, validated against the manufacturer's own
> SPL figure to within a factor of 1.5. It predicts received voltage to within
> the uncertainty of Q, which is ±6 dB over the physically plausible range
> Q = 20–100.

**Not a defensible claim:**
> Absolute received power, insertion loss, or feasibility, until Q is measured.

## 6. Files

| file | role |
|---|---|
| `hexmesh.py` | two-layer bender, interface plane, `bender_iface_nodes()` |
| `piezo3d.py` | brass material, interface grounding both sides |
| `derive_q_k.py` | ceramic thickness and `k_eff`, with SPL cross-check |
| `one_point.py` | `--t-pzt-mm`, `--support`, `--patch-mm` |
