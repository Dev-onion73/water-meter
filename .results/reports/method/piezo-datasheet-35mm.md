# Datasheet 35 mm buzzer — what it resolves, and what it does not

**Source:** Robu "Piezo Buzzer 35mm", parsed from the product page.

```
Manufacturer      Generic
Voltage Rating    30 VAC
Frequency         10 +/- 0.5 kHz
Base Plate Dia.   35 mm
Element Dia.      ~25 mm
Plate Thickness   0.42 mm
Plate material    Brass
Impedance         100 R MAX
Capacitance       8000 pF +/- 30%  (static)
SPL               85 dB
Input Voltage     30 Vp-p max
Weight            0.001 kg
```

---

## 1. Thickness is now DERIVED, not guessed

The capacitance and element diameter together give the ceramic thickness:

```
C = eps_r * eps_0 * A / t          A = pi * (12.5 mm)^2 = 4.909e-4 m^2
  -> t = eps_r * eps_0 * A / C
```

| eps_r (grade) | t | basis |
|---:|---:|---|
| 850 | 0.46 mm | PZT-5H, heavily clamped |
| **1275** | **0.69 mm** | **PZT-4 / APC 840** |
| 1800 | 0.98 mm | typical soft PZT |
| 2400 | 1.30 mm | high-permittivity |

**So t_pzt ≈ 0.7–1.3 mm, not the 0.5 mm previously assumed.** The old value was
about 2× too thin.

### And it turns out not to matter much

| t_pzt | V2 | IL |
|---:|---:|---:|
| 0.5 mm | 3.054e-04 | 57.9 dB |
| 0.7 mm | 3.089e-04 | 56.5 dB |
| 1.0 mm | 3.095e-04 | 55.0 dB |
| 1.3 mm | 3.050e-04 | 54.1 dB |

**V2 varies by 1.4 %** across the whole plausible range, and IL by 3.8 dB in the
*favourable* direction. So this particular assumption was never the problem.
That is a useful negative result: one of the four uncertainties is effectively
retired.

## 2. The element is 25 mm on a 35 mm plate

Worth modelling properly rather than as a 35 mm square of active material.

- The **active ceramic is ~25 mm diameter**.
- The 35 mm brass plate is a **passive** annulus around it.
- A real bender therefore has an inactive ring that stiffens the edge and adds
  mass without adding coupling.

The model presently applies PZT-4 over the whole footprint. That
**overestimates coupling**, because part of what it treats as active is brass.
This makes the current numbers optimistic, consistent with the earlier note that
the block proxy is one-sided.

## 3. The SPL figure gives an independent sanity check

85 dB at 10 cm:

```
p_rms  = 0.356 Pa
I      = 3.07e-4 W/m^2
P_rad  = I * 2*pi*d^2 = 19.3 uW        (hemisphere assumption)
v_face = sqrt(2*P_rad/(rho*c*A)) = 0.0138 m/s
u_face = v/w = 0.22 um  at 10 kHz
```

**0.22 µm face displacement at full drive.** That is a physically plausible
number for a buzzer — it confirms the datasheet is self-consistent and that the
part really is a bending device, not a thickness resonator.

Important caveat: 85 dB SPL is an **air-radiation** number. Air is 108,000×
lower impedance than steel, so this tells us about the drive amplitude, **not**
about coupling into a plate. It does not bound the through-lid link.

## 4. What remains unresolved

| input | status after this datasheet |
|---|---|
| patch size 35 mm | **datasheet** ✓ |
| element 25 mm active | **datasheet** — but not yet modelled separately |
| capacitance 8 nF | **datasheet** ✓ |
| ceramic thickness | **derived** 0.7–1.3 mm; sensitivity **1.4 %** — retired |
| drive 30 Vpp | **datasheet** ✓ |
| **impedance ≤100 Ω "MAX"** | upper bound only; real part may be far lower |
| **PZT grade / d31** | **not stated** — still a bulk PZT-4 proxy |
| **mechanical Q** | **not stated** — still assumed 30 |
| **sheet thickness** | **not stated** — still assumed 6 mm |

## 5. Can Q be extracted from this datasheet?

Partially, and this is worth doing.

`|Z| ≤ 100 Ω MAX` at resonance, with `C0 = 8 nF`. At 10 kHz the clamped
capacitance alone presents 1989 Ω, so the motional branch dominates by ~20×.
But "MAX" means the true motional resistance `Rm` is **≤ 100 Ω**, possibly much
less.

For a Butterworth–Van Dyke model:

```
Q = (1/Rm) * sqrt(Lm/Cm),   Lm*Cm fixed by fs = 1/(2*pi*sqrt(Lm*Cm))
```

Two unknowns (`Rm`, `Q`) and one inequality. **Q is not determined** — but a
bound is: lower `Rm` at the same resonant frequency means higher Q. A typical
8 nF / 10 kHz brass bender sits at Q ≈ 20–80, which is exactly the range already
sampled.

**Conclusion: the datasheet cannot settle Q.** It must be measured.

## 6. Net effect on the model

| change | effect |
|---|---|
| ceramic thickness 0.5 → 0.7–1.0 mm | **1.4 % in V2** — negligible |
| active 25 mm vs 35 mm footprint | **not yet modelled**, would make results *worse* |
| drive 30 Vpp confirmed | already used |
| everything else | unchanged |

**The error budget is essentially unimproved by this datasheet.** The large terms
— Q (12.5 dB) and the real unimorph coupling (6–14 dB) — are exactly the ones it
does not address.

One genuinely useful thing it did: it **retired** the thickness assumption, and
it gave an independent physical check (0.22 µm face motion) that the datasheet is
self-consistent.
