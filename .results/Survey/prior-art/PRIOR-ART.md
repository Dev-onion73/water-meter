# Prior-art search — piezo through-metal link for a 6-inch water-meter lid

**Search date:** 2026-11-20
**Databases:** Google Patents, Espacenet/WIPO Patentscope, IEEE Xplore, ScienceDirect, Wiley, OSTI/ORNL, RPI repository, vendor pages, Aclara/Mueller.
**Not legal advice.** This is a technical prior-art screen, not an FTO or
patentability opinion.

## 1. Search queries

- through-metal ultrasonic communication piezoelectric transducer data link
- piezoelectric through-metal power and data transfer patent
- ultrasonic through-metal communication sealed enclosure
- acoustic through-metal telemetry water meter metal lid
- `site:patents.google.com through metal ultrasonic data communication piezoelectric`
- `site:patents.google.com "through-metal" acoustic data link`
- `US5982297 ultrasonic data communication system`
- `through-metal communication patent ultrasonic transducer`
- `piezoelectric through-metal water meter lid patent`
- `ultrasonic through metal lid utility meter data communication`
- `TDK Acoustic Data Link patent piezoelectric through metal`
- `Varuni through metal acoustic patent`
- `Piezo-Antenna electromagnetic ultrasonic data transfer`

Search log with result notes: `search-log.md`.

## 2. Patent landscape

| Patent / application | Title, assignee/inventor, priority | What it discloses | Status/relevance |
|---|---|---|---|
| **US5982297A** | “Ultrasonic data communication system,” Welle / Aerospace Corp, priority 1997-10-08 | First and second ultrasonic transducers across a solid/liquid coupling medium; bidirectional data and power; embedded sensor/actuator; fuel-tank example; claims cover a transducer pair, modems and processor across a solid medium | **Expired 2017-10-08.** Foundational prior art |
| **US6127942A** | “Ultrasonic power sensory system,” Aerospace | Power through an ultrasonic coupling medium | Verify; power prior art |
| **US6999857B1** | “Data communication and power transmission system for sensing devices,” US Navy | Data/power for sealed sensing devices | Verify |
| **US20070170815A1** | “Acoustic data coupling system and method,” Unkrich | Acoustic data coupling across a barrier | Verify |
| **US20070171002A1** | “Dual path acoustic data coupling system and method,” Unkrich | Acoustic data coupling | Verify |
| **US20100027379A1** | “Ultrasonic Through-Wall Communication (UTWC) system,” Saulnier | Through-wall ultrasonic communication | Verify |
| **US8681587B2** | “Method and apparatus for an acoustic-electric channel mounting,” RPI | Transducer mounting/coupling for through-wall channel | Verify |
| **US9054826B2** | “Adaptive system for efficient transmission of power and data through acoustic media,” RPI | Adaptive power/data | Verify |
| **US20150049587A1** | “Full-duplex ultrasonic through-wall communication and power delivery with frequency tracking,” RPI | Full-duplex, power, frequency tracking | Verify |
| **US9455791B2** | “Full-duplex ultrasonic through-wall communication and power delivery system…” | Piezo pair; Barker-sequence full-duplex | Verify |
| **US20140161169A1** | “Joint PAPR reduction and rate adaptive ultrasonic OFDM…” | Link-adaptive OFDM; high data rate through metal | Verify |
| **US10594409B2** | “System for ultrasonic communication across curved metal surfaces” | Radial-mode piezo, horns, EMAT; curved steel tube | Verify |
| **WO2012045122A2** | “Device and method for data communication through metal” | Ultrasonic data through metal substrate | Verify |
| **US20130032415A1** | “Through metal communication system” | Piezoelectric tapping; encoded messages; robotic element | Verify |
| **US8866648B2** | “Through metal communication system” | Piezo tapping | Verify |
| **US7654148B2** | “Ultrasound communication system for metal structure…” | Lamb-wave communication/diagnostics | Verify |
| **US10749241B2** | “Through-lid communication radio for a water meter and water meter assembly” | Antenna housing outside, bracket through a **hole in the lid**, electronics inside | **Adjacent, not piezo.** Water-meter through-lid baseline |

Offline copies: `patents/<number>.html` and `.pdf`; per-patent notes in `patents/`.
Statuses other than US5982297 are marked “verify” and must be checked in a legal
FTO search.

## 3. Commercial prior art (not peer-reviewed)

| Source | Claim | Relevance |
|---|---|---|
| **TDK Acoustic Data Link (ADL)** | Piezo transducers send data and power through metal; RFID/NFC-compatible; development/commercial | Strongest commercial through-metal prior art; no water-meter lid |
| **Varuni Systems** (Ahmedabad, India) | Up to **1 Mbps through steel**, no penetrator; piezo transducers each side; power “unconfirmed” on page | Closest commercial high-data-rate through-steel claim; thickness not stated; no water meter |
| **Aclara through-the-lid antenna** | Reuses metal lid with a drilled hole; RF antenna | Water-meter baseline; not piezo |
| **Mueller TTL-A** | Through-the-lid antenna; 1¾″–1⅞″ hole | Water-meter baseline; not piezo |

## 4. Feature matrix

Legend: ● disclosed, ○ not disclosed, ? unclear.

| Feature | Welle `US5982297` | UTWC `US20100027379` | Full-duplex `US9455791` | Curved `US10594409` | Tapping `US20130032415` | Water-meter `US10749241B2` | TDK ADL | Varuni | Our concept |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Piezo/acoustic through metal | ● | ● | ● | ● | ● | ○ | ● | ● | ● |
| Power + data | ● | ? | ● | ? | ○ | ○ | ● | ? | ● |
| Bidirectional/full-duplex | ● | ● | ● | ? | ○ | ○ | ? | ? | ● |
| 6-inch (152 mm) steel | ? | ? | ? | ? | ? | ○ | ? | ? | ● |
| Water-meter lid | ○ | ○ | ○ | ○ | ○ | ● | ○ | ○ | ● |
| No hole through lid | ● | ● | ● | ● | ● | ○ (hole) | ● | ● | ● |
| Outside LoRa relay | ○ | ○ | ○ | ○ | ○ | ? | ○ | ○ | ● |
| Transducer mount/seal | ● | ● | ● | ● | ? | ○ | ? | ? | ● |
| Commercial product | ○ | ○ | ○ | ○ | ○ | ● (antenna) | ● | ● | ○ |

No single reference discloses all features. The combination is still a
combination of known elements.

## 5. Closest-reference analysis

### US5982297A (Welle, expired 2017)

- Transducer pair across a solid or liquid medium; bidirectional data and power;
  embedded sensor/actuator; modems and processor.
- The broad teaching covers a generic piezo through-metal data/power link.
- It does **not** disclose a 6-inch steel water-meter lid, an outside LoRa relay,
  or a water-meter enclosure.
- Expired, but still prior art; cannot be ignored for novelty/obviousness.

### UTWC / full-duplex / OFDM / curved-wall patents

- Add through-wall data, full-duplex/Barker sequences, adaptive OFDM, curved
  surfaces, transducer mounting and dry/detachable coupling.
- They strengthen the prior art for any “through-metal data link” claim.
- None discloses a water-meter lid or outside LoRa relay.

### US10749241B2 / Aclara / Mueller

- Water-meter through-lid communication is already commercial, but it uses a
  **hole** and an RF antenna, not a piezo through-metal link.
- This is the closest **application** prior art: it shows the problem and the
  market’s current solution.
- A no-hole piezo link would be a different technical approach, not a new problem.

### TDK ADL / Varuni

- Commercial through-metal acoustic data/power is real.
- Neither is a water-meter lid; thickness and long-term wet-pit performance are
  not established.
- A product may need a licence/design-around, not just a novel combination.

## 6. Prior-art conclusion

1. **Generic piezo through-metal data/power is prior art** (Welle 1997; RPI/UTWC;
   full-duplex; OFDM; curved; TDK; Varuni).
2. **Water-meter through-lid communication is prior art**, but via a drilled hole
   and RF antenna (US10749241B2, Aclara, Mueller).
3. **No single reference combines** a no-hole piezo link, a 6-inch steel
   water-meter lid, and an outside LoRa relay.
4. That combination is a **combination of known elements**; obviousness risk is
   high. A narrow claim must focus on the 6-inch lid mount/seal, thick-wall
   channel equalisation, power/data protocol, outside LoRa packaging and
   water-meter integration.
5. **FTO:** US5982297 is expired; later RPI/UTWC/full-duplex/OFDM/curved patents
   and TDK/Varuni commercial positions require a counsel-led FTO search.

See `NOVELTY.md` for the assessment.
