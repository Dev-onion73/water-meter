# Hybrid tag receiver — technical review

**Created:** 2026-11-30
**Corpus:** `hybrid-tag-rx-2026/`
**Question:** how have receivers for acoustic-through-metal tags actually been built, what
did they measure, and what does that force on our design?

---

## 1. The closest system: Schaechtle et al., *Sensors* 26(23):7376 (2026)

"Beep2Blue". Read this before designing anything else — it is the same architecture.

### 1.1 Their topology

```
  sensor tag INSIDE container                     OUTSIDE
  ┌──────────────────────┐                  ┌──────────────────┐
  │ MCU → 868 MHz or BLE │                  │ acoustic module  │
  │   ↓ acoustic module  │ ══ 1.6 mm ══►    │  → cellular/WWW  │
  └──────────────────────┘   corten steel   └──────────────────┘
```

Two **identical** modules, each with: radio transceiver, acoustic wake-up receiver, MCU,
analog front-end (T/R switch + charge amplifier). Bidirectional, half-duplex, with
wake-up for on-demand acquisition.

**This is E1–E4 and E6 of our decomposition, already built and measured.**

### 1.2 Measured performance

| Quantity | Value |
|---|---|
| Carrier | **1.212 MHz** (thickness extension mode) |
| Transducer | SMD10T2R111, 10 mm dia × 2 mm, Steiner & Martins |
| Wall | 1.6 mm corten steel, cut from a container wall |
| Bandwidth (FWHM) | **56 kHz** |
| Modulation | DPSK, 6 carrier periods/symbol |
| Data rate | **202 kbps**, BER 2.5 × 10⁻⁷ (1 error in 4 × 10⁶ bits) |
| Energy — transmit | **233 nJ/bit** (41.4 mW during 9.00 ms/packet) |
| Energy — receive | **342 nJ/bit** (56.6 mW during 9.68 ms/packet) |
| Receiver sensitivity | −44.4 dBm at BER 2 × 10⁻³ |
| Range (simulated) | ~205 mm, free-field, 26 dB link margin |
| Coupling | cyanoacrylate, pressed with foam pads during cure |

### 1.3 Their wake-up receiver (the E2 prior art)

From their earlier work [ref 3 in the paper]:

| Mode | Sensitivity | Rate |
|---|---|---|
| Frequency-based wake | **−87 dBm** at 1.35 m radial | — |
| ID-based wake (16-bit address, OOK on 18 kHz subcarrier) | −37 dBm | 1.1 kbps |
| **Standby energy** | **14.3 µW** | — |

Two resonance modes of one disc: 1.2 MHz thickness mode as carrier, 220 kHz radial mode
for broader coverage.

### 1.4 What this means for our design — three hard constraints

**(a) Carrier frequency.** They are at 1.2 MHz, we are at 10 kHz. Bandwidth is 56 kHz
versus our ~222 Hz (fs/Q). That is the difference between a 202 kbps link and a link that
needs a second to send 150 bits. **Our ACK and wake protocols are bandwidth-starved
because of the transducer choice, not because of the steel.**

**(b) Thickness matters, but less than we feared for RF.** Their wall is 1.6 mm; ours is
6 mm. Attenuation in steel is 5–30 dB/m at 1 MHz (their ref [25], Ono 2020), so 6 mm adds
0.03–0.18 dB by absorption — **negligible**. The 6 mm penalty is not absorption, it is
*aperture and mode structure*, exactly as our own FEM found (0.004 dB mass-law, with the
loss living in conversion and mismatch).

**(c) Lateral alignment.** Their thickness mode has a **9.4° beamwidth** and "requires
precise lateral alignment of the transducers on opposite sides of the metal plate within
a millimetre range." The radial mode at 220 kHz is broader (55°) and less
misalignment-sensitive but caps the data rate.

**This is the single most important mechanical finding.** Our design has TX under the tray
floor and RX on the tag, clamped by a Ø25 boss, with pavers and bedding between. If the
alignment tolerance is ±1 mm at 1.2 MHz, the tag must be mechanically located, not just
dropped in.

---

## 2. The hybrid tag: Stanford CRADLE (IEEE TCAS-I 2021)

### 2.1 What it is

A **passive** tag consisting of "a passive electrical network connecting an RF antenna to
an ultrasonic transducer."

Reader transmits CW RF **and** pulsed ultrasound simultaneously. The ultrasound modulates
the transducer capacitance → time-varying load on the antenna → the reradiated RF is
parametrically modulated → the acoustic time-of-flight is embedded in the RF return.

Result: **sub-decimeter localisation at up to 6 m**.

### 2.2 Why it is relevant and why it is not our system

| | CRADLE | Ours |
|---|---|---|
| Tag power | **zero** (passive) | battery |
| Acoustic direction | one-way (reader → tag) | bidirectional (data + ACK) |
| Acoustic purpose | localisation | **data** |
| Radio direction | backscatter to reader | active LoRa to gateway |
| Wall | free space | **6 mm steel** |

CRADLE proves the *idea* of a tag that couples an acoustic port to an RF port is
publishable and buildable. It does not disclose our tag.

**But it does narrow the obviousness argument**: "a hybrid RF/acoustic tag" is now a
disclosed class, so a claim must be specific about *acoustic data in + active LoRa out +
ACK*.

### 2.3 The transferable trick

Their modulation is **capacitance modulation of the piezo**. If our tag ever needs a
lower-energy ACK than driving the piezo actively, that is the mechanism — and it is
explicitly the thing Schaechtle 2026 says loses power ("backscatter… reducing harvested
power"). Two papers, opposite recommendations, same mechanism. Worth a bench test.

---

## 3. The wake-up circuit prior art

### US20200098967A1 / US11302859B2 / EP3627704B1 — "Zero-power wake-up sensing circuit"

The claims describe, in the applicant's own words:

> "a single piezo element that acts both as sensor and actuator; zero power consumption
> when pressure is not applied to the piezo actuator, i.e. no static or dynamic power
> except leakage current, whereby the wake-up circuit may continuously sense the piezo."

**That is our E2, described in a granted patent.** Different application (haptic feedback
in a phone), but the circuit concept — continuously sense a piezo at leakage current, fire
a wake signal — is disclosed.

US10804946B2 (Wang et al.) adds the RF analogue: transformer/filter for passive voltage
gain → pseudo-balun envelope detector → **comparator or other quantizer**. That is the
topology we arrived at from first principles (150 nA comparator at the piezo terminals).

### Verdict on E2

Not novel. Our contribution can only be *the number* — 0.45 µW measured on a 6 mm
water-meter lid — not the circuit.

---

## 4. Transducer mounting prior art (the mechanical risk)

| Patent | What it claims |
|---|---|
| US4286470A (expired) | Clamping element fitting the outer wall of a conduit, carrying transducers in channels |
| US4373401A (expired) | Transducer housing and mounting arrangement for clamp-on flowmeter |
| US20220163486A1 (pending) | "A clamp configured to mount the at least one transducer to a test object" — bands, conformable material |
| US20250155269A1 (pending) | Clamp-on transducer with at least two contact points |

The dried-coupled detachable literature (ScienceDirect 2024; IEEE 9593569) exists precisely
because bonded transducers are permanent. Our Ø25 boss clamp is in this design space.

**Active patents here are a real FTO risk for the mechanical design**, unlike the
architecture, which is mostly obvious-over-prior-art.

---

## 5. What the literature says about the environment

From Schaechtle 2026 §3.2 and their refs:

| Effect | Finding |
|---|---|
| Temperature | 6 mm stainless, 30 °C → 140 °C: **S21 varies < 1 dB at 1 MHz** |
| Mechanical disturbance | metallic rod impacts: noise rise **< 4 dB** at 1.2 MHz (vs much worse at low frequency) |
| Attenuation | 5–30 dB/m at 1 MHz in structural metals |
| Couplant | thin stiff adhesive (cyanoacrylate) beats epoxy; gel/glycerin/honey/petroleum jelly for temporary |

**Temperature is a non-issue** — good news for a buried lid with seasonal swing (our own
analysis said ~15 K → 0.1 dB). **Mechanical shock matters more** (a paver lid takes
traffic loads), and this is the one environmental study nobody has done for our case.

---

## 6. Gaps this corpus establishes

| Wanted | Found |
|---|---|
| Through-metal acoustic link, 1.6 mm | **Yes**, measured with energy/bit |
| Through-metal acoustic link, 6 mm | **No** — no paper at any frequency with energy data |
| Addressed wake-up through metal | **Yes**, 16-bit, but 1.6 mm |
| Acoustic in → radio out on one tag | **Yes** (Schaechtle 2026, 868 MHz) |
| Acoustic in → **LoRa** out | **No** |
| **Piezo ACK** back to source | **No** |
| Water-meter lid + pavers + 6 mm | **No** |
| Long-term wet / paver load / corrosion | **No** |

---

## 7. Reading list, in order

1. Schaechtle et al., *Sensors* 26(23):7376 (2026) — the system to beat. doi:10.3390/s26237376
2. Schaechtle et al., IEEE JRFID 9:956–966 (2025) — the wake-up receiver. doi:10.1109/JRFID.2025.3637587
3. Rekhi et al., IEEE TCAS-I 68(6):2555 (2021) — hybrid RF/acoustic tag. doi:10.1109/TCSI.2021.3064990
4. Oppermann & Renner, *Sensors* 23:3617 (2023) — acoustic backscatter, 150 nJ/bit
5. Yang et al., *Sensors* 15:31581 (2015) — the review
6. US20200098967A1 — zero-power piezo wake circuit
7. Ono, *Appl. Sci.* 10:2230 (2020) — ultrasonic attenuation in engineering materials (for the 6 mm absorption estimate)
