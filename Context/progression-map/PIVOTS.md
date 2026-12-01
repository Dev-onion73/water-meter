# The four pivots — what forced each one

**Source:** quotes extracted from the project's own documents on 2026-11-30.
Each pivot is a *correction of an inherited assumption*, not a new invention.

---

## Pivot 1 — RF in the pit → acoustic through the lid (2026-11-20)

**Before:** a LoRa antenna inside a buried pit, penetrating soil and concrete.
**After:** the radio moves *outside*; the lid is crossed acoustically.

**Forced by:** the lid being a Faraday cage.

> `Context/hybrid-tag-system/CONTEXT.md` §1:
> *"The tag is not powered by the piezo. Repeatedly corrected. The piezo carries signal
> only; the tag has its own battery. The lid is a passive reflector — explicitly not an
> active counterpoise or ground plane."*

> `Test-Runs/PIEZO-SIMULATION/PLAN.md`:
> *"Recommendation: do not use Palace/openEMS for the acoustic side. They solve Maxwell,
> not the elastodynamic/piezoelectric problem."*

**Quantitatively:** at 865 MHz the skin depth in 316L is 14.7 µm, so 6 mm is 407 skin
depths ≈ **−3539 dB**. No RF link crosses a solid steel lid. The acoustic path at 10 kHz
through the same steel is **0.004 dB**. That asymmetry is the entire architecture.

**Cost:** the S1/S2 antenna work (29 GB, the largest single investment) became
non-load-bearing for the product, though it remained valid as a study.

---

## Pivot 2 — "6-inch steel plate" → KSP600 recessed tray (2026-11-23)

**Before:** a 152 mm / 6-inch solid steel lid; earlier still, a "1020 × 550 mm, 6 mm
mild-steel plate."
**After:** a Kent Solo Paver KSP600/600/80 stainless recessed tray, 6 mm, 80 mm deep,
filled with 20 mm bedding and 60 mm pavers.

**Forced by:** reading the actual datasheet.

> `Test-Runs/PIEZO-SIMULATION/LID-DEFINITION.md`:
> *"It is **not** a 152 mm (6-inch) solid steel plate. It is **not** a flat 6 mm steel
> plate with pavers sitting on top. It is a **stainless-steel tray inside a
> stainless-steel frame**, with the tray recessed and filled with pavers and bedding."*

> Same file, §"what it is": *"Supersedes: the earlier R2 '1020 × 550 mm, 6 mm mild-steel
> plate' assumption in `Context/Pit/Pit-modelling.md`."*

**Consequences:** the acoustic path is not metal-only — it includes bedding and pavers
for the centre tray. It also introduced the paver-depth constraint (60 mm paver + 20 mm
bedding = 80 mm tray) which later fixes the antenna height.

**Note:** the 6 mm tray-bottom thickness is *still* an assumption. The datasheet gives
the **frame edge** as 6 mm, not the tray floor. `LID-DEFINITION.md` flags this explicitly
as an open item.

---

## Pivot 3 — thickness mode (MHz) → 10 kHz benders (2026-11-23)

**Before:** modelling at 4.70 MHz and 1.85 MHz.
**After:** 10 kHz, the resonance of the actually purchasable parts.

**Forced by:** the parts exist at 10 kHz and nowhere else.

> `Test-Runs/PIEZO-SIMULATION/3D-STATUS.md` / `PLAN.md` case A:
> Robu 15 / 27 / 35 mm buzzers — 0.42 mm brass, 8 nF, 30 Vpp, 10 ± 0.5 kHz.

> `Test-Runs/PIEZO-SIMULATION/6MM-RANKING.md`:
> *"35/50 mm buzzers — **not ranked**: bending mode, not thickness mode."*

**The reasoning captured in `DESIGN-AND-PROGRESS.md` §1.2:**
a thickness-mode disc at 10 kHz would need **213 mm of ceramic** — absurd. So at 10 kHz
the disc must operate in bending, and the earlier MHz models were describing a device
that could not be bought.

**Consequence, not yet fully absorbed:** 10 kHz gives a flexural wavelength of 75 mm in
6 mm steel, and a bender Q of 30–45 gives a usable bandwidth of only ~222 Hz. That
bandwidth cap is the origin of every protocol constraint in the project (50 ms ACK,
0.5 s wake header, ~150-bit ceiling).

---

## Pivot 4 — piezo link → hybrid tag (2026-11-30)

**Before:** the piezo link as the communication channel.
**After:** the piezo as the *inbound* channel only; the tag originates a LoRa packet
outward. The tag is a cross-PHY bridge, not a relay of the piezo signal.

**Forced by:** the piezo cannot carry the radio burst, and the tag needs its own supply.

> `Context/hybrid-tag-system/CONTEXT.md` §5, mistake 4:
> *"Dividing tag radio energy by piezo IL and calling it pit consumption. Assumed the
> piezo relays the 25 mW burst. It carries data; the tag has its own battery. Off by
> 2,800×."*

> `Test-Runs/PIEZO-SIMULATION/3d-sandbox/physics/tsystem.py` docstring:
> *"The lid is a Faraday cage, so the radio must live OUTSIDE it… The acoustic link
> carries SIGNAL only."*

**Consequence:** the tag acquires a battery budget (207–551 mAh/10 yr by spreading
factor), a wake-up problem (which failed: 168 s to accumulate a handshake), and a
LoRa range problem (300–600 m real, 770 km free-space ceiling).

---

## Why this framing matters

All four pivots corrected an assumption rather than adding a capability:

| pivot | the assumption that was wrong | how long it had been wrong |
|---|---|---|
| 1 | the antenna could work from inside the pit | S1 → 11-20 (2 weeks) |
| 2 | the lid was a solid plate | start → 11-23 |
| 3 | the transducer operated at MHz | 11-20 → 11-23 |
| 4 | the piezo carried the data burst | 11-20 → 11-30 |

Two of the four were errors of **geometry**, not physics — and both were fixable by
reading a datasheet. That is a process observation worth carrying forward: the project's
largest corrections have come from verifying what the object physically is, not from
better simulation.
