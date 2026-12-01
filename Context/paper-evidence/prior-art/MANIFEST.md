# Corpus manifest — piezo through-metal link, 6-inch water-meter lid

**Created:** 2026-11-20
**Location:** `Context/Lit-review/.model/piezo-through-metal-lid-2026/`

## 0. Result in one line

The strict peer-reviewed/open-access corpus is **1 paper**: the 2025
Piezo-Antenna modeling paper (IEEE TAP; open OSTI accepted manuscript). The bulk
of the evidence is **17 patents**, **3 grey documents** (1 RPI thesis + 2 ORNL
reports), **2 commercial sources**, and **2 water-meter-adjacent through-lid
documents**. That is a finding, not a search failure: this field is patent- and
vendor-driven, and most accessible peer-reviewed papers were publisher-policy
exclusions (MDPI) or paywalled/blocked (IEEE, Elsevier, Hindawi/Wiley).

## 1. Screening rules

A source enters the **counted peer-reviewed corpus** only if:

1. peer-reviewed journal article or full peer-reviewed conference paper, not a
   preprint, abstract, slide deck or thesis;
2. open access via publisher or accepted author/institutional manuscript;
3. reputable publisher (IEEE, IET, Elsevier, Springer Nature, Wiley, IOP, AIP,
   URSI, Nature Portfolio, ACM);
4. not on Beall's archived list; checked against DOAJ/COPE/indexing signals;
5. no MDPI, Frontiers, Hindawi, SCIRP, WASET, IJERT, PIER or Bentham Open, by
   project publisher policy (not an accusation of predation);
6. access-blocked papers are logged, not counted and not called quality rejections.

**Patents are public prior art, not peer-reviewed. Commercial pages are prior art,
not peer-reviewed. Grey reports/theses are separate from the counted corpus.**
No legal conclusion is drawn.

## 2. Counted peer-reviewed corpus

**1 paper.** No 5-year age rule is applied in this corpus because the question is
patent/engineering prior art, not clinical or field-reliability evidence.

| File | Item | Venue/access | Why counted |
|---|---|---|---|
| `papers/Piezo-Antenna-EM-ultrasonic-2025.pdf` | “Piezo-Antenna: an Electromagnetic-Ultrasonic Data Transfer System” | IEEE Transactions on Antennas and Propagation, 2025; DOI 10.1109/TAP.2025.3630707; OSTI 3020957 open accepted manuscript | Peer-reviewed, reputable IEEE journal, full text open via OSTI, not a preprint |

The paper models a coupled antenna + piezo-barrier link and reports a
representative **100 kbps** experimental data rate; it notes attenuation grows
with wall thickness. It does **not** test 6-inch steel or a water-meter lid.

Excluded peer-reviewed context:

| Item | Venue | Why not counted |
|---|---|---|
| PZT-based through-metal energy/data (MDPI *Sensors* 2020) | MDPI | Project publisher-policy exclusion; PDF kept in `_rejected/` |
| Metal–liquid multi-layer through-metal power/data (MDPI *Sensors* 2023) | MDPI | Project publisher-policy exclusion; PDF kept in `_rejected/` |
| IEEE 9080311 — versatile through-metal-wall acoustic power/data | IEEE | IEEE page returned 202/0; no offline full text; metadata only |
| IEEE 6306028 — high-data-rate ultrasonic through-metal | IEEE | IEEE page returned 202/0; no offline full text; metadata only |
| IEEE 9957896 — detachable ultrasonic data through metal | IEEE | IEEE page returned 202/0; no offline full text; metadata only |
| ScienceDirect 2024 — portable dry-coupled through-metal power | Elsevier | Publisher 403; metadata only |
| Hindawi/Wiley 2019 — modeling framework | Hindawi/Wiley | Publisher policy exclusion and 403; metadata only |

## 3. Grey / normative material (not counted)

| File | Item | Why it matters |
|---|---|---|
| `00-normative-grey/RPI-thesis-acoustic-electric-channels.pdf` | RPI thesis on piezoelectric acoustic-electric channels | Mk-I/Mk-II data/power; mounting and channel modelling |
| `00-normative-grey/ORNL-2012-self-powered-through-wall.pdf` | ORNL self-powered through-wall data for nuclear environments | High-temperature piezo; energy harvesting; sealed metal |
| `00-normative-grey/ORNL-dry-cask-through-wall.pdf` | ORNL dry-cask through-wall monitoring | Nuclear metal barrier; power/data; no water meter |

No piezo-specific Indian standard was found. Water-meter standards are a separate
track (BIS IS 779/QCO; Legal Metrology), not part of this corpus.

## 4. Patents (public prior art; offline copies present)

| Patent | Title / assignee or inventor | Focus | Status |
|---|---|---|---|
| `US5982297A` | Ultrasonic data communication system — Welle / Aerospace Corp | Foundational transducer pair across solid medium; bidirectional data/power; embedded sensor/actuator | **Expired 2017-10-08** |
| `US6127942A` | Ultrasonic power sensory system — Aerospace Corp | Power through barrier | Verify |
| `US6999857B1` | Data communication/power transmission for sensing devices — US Navy | Through-barrier sensing | Verify |
| `US20070170815A1` | Acoustic data coupling system and method — Unkrich | Acoustic data coupling | Verify |
| `US20070171002A1` | Dual-path acoustic data coupling — Unkrich | Acoustic data coupling | Verify |
| `US20100027379A1` | Ultrasonic Through-Wall Communication (UTWC) — Saulnier | Through-wall data | Verify |
| `US8681587B2` | Acoustic-electric channel mounting — RPI | Transducer mounting/coupling | Verify |
| `US9054826B2` | Adaptive power/data through acoustic media — RPI | Power/data adaptation | Verify |
| `US20150049587A1` | Full-duplex through-wall communication/power with frequency tracking — RPI | Full-duplex/power | Verify |
| `US9455791B2` | Full-duplex ultrasonic through-wall communication | Piezo pair; Barker sequence | Verify |
| `US20140161169A1` | Link-adaptive OFDM ultrasonic physical layer | High-data-rate through metal | Verify |
| `US10594409B2` | Ultrasonic communication across curved metal surfaces | Radial piezo/horns/EMAT | Verify |
| `WO2012045122A2` | Device/method for data communication through metal | Through-metal data | Verify |
| `US20130032415A1` | Through-metal communication by piezoelectric tapping | Encoded tapping; robotic | Verify |
| `US8866648B2` | Through-metal communication system | Piezo tapping | Verify |
| `US7654148B2` | Ultrasound communication system for metal structures | Lamb-wave communication/diagnostics | Verify |
| `US10749241B2` | Through-lid communication radio for a water meter | **Adjacent**: antenna outside, bracket through a **hole in the lid** | Verify |

Each has an offline `.html` and `.pdf` in `patents/`. Key references have a
per-patent `.md` note; see `patents/INDEX.md`.

## 5. Commercial prior art (not peer-reviewed)

| File | Source | Claim |
|---|---|---|
| `commercial/TDK-ADL.html` | TDK Acoustic Data Link | Piezo/acoustic data + power through metal; RFID/NFC-compatible; development/commercial |
| `commercial/TDK-ADL-energy-identification.html` | TDK | Through-metal identification/energy transfer |
| `commercial/Varuni-through-metal.html` | Varuni Systems (Ahmedabad, India) | Up to **1 Mbps through steel**, no penetrator; power “unconfirmed” on the page |

No water-meter piezo through-lid product found.

## 6. Water-meter-adjacent prior art (not piezo)

| File/patent | What it discloses |
|---|---|
| `patents/US10749241B2` | Communication radio for a water meter: antenna housing outside the lid, bracket through a **hole** in the lid, electronics inside |
| `water-meter/Aclara-TTL-antenna.pdf` | Through-the-lid antenna; reuses metal lids with a drilled hole |
| `water-meter/Mueller-TTL-A-installation.pdf` | TTL-A through-the-lid antenna; requires a 1¾″–1⅞″ hole |

This is the commercial baseline the no-hole piezo route would replace.

## 7. Excluded / access-blocked

- **MDPI** *Sensors* 2020 and 2023: peer-reviewed but excluded by publisher
  policy. PDFs are kept in `_rejected/` as context, not counted.
- **IEEE** 9080311, 6306028, 9957896: publisher page returned 202/0; metadata
  only. Not quality rejections.
- **ScienceDirect** 2024, **Hindawi/Wiley** 2019: publisher 403; metadata only.
- **TDK brochure** PDF: 403; the two HTML pages are offline.
- No preprints were used as evidence. If any preprint was encountered, it is
  excluded by the no-preprint rule.

See `_rejected/REJECTED.md` and `metadata/blocked-sources.md`.

## 8. Search log

See `search-log.md`. Core queries: through-metal ultrasonic communication
piezoelectric; piezoelectric through-metal power/data patent;
piezoelectric through-metal water-meter lid; ultrasonic through-metal sealed
enclosure; acoustic through-metal telemetry water meter; patent searches for
ultrasonic through-wall, through-metal data, and water-meter through-lid.

## 9. Access log

See `access-log.md`. All 17 patent pages/PDFs returned 200. RPI/ORNL, the
Piezo-Antenna OSTI paper, Aclara, Mueller, TDK and Varuni HTML/PDFs are offline.
The blocked/paywalled sources are recorded rather than bypassed.

## 10. Negative findings

1. **No 6-inch steel through-metal paper or product** found. Most prior art says
   “metal wall” without a thickness; Welle’s bench demo is 9.25 in of **water**,
   not steel.
2. **No water-meter piezo through-lid product** found. The water-meter market uses
   a drilled hole + RF antenna.
3. **No outside-LoRa hybrid** found in the piezo corpus.
4. **No long-term wet/corrosion/paver data** found.
5. **No cost or PDR data** for a 6-inch lid.
6. **The counted corpus is one modeling/bench paper**; it does not test 6-inch
   steel, a water-meter lid, or field conditions.

## 11. Corpus policy

- Peer-reviewed OA only in the counted corpus.
- Patents/commercial/water-meter/grey kept separate.
- No preprints/abstracts/slides as evidence.
- No Beall’s-list venues.
- No MDPI/Frontiers/Hindawi/SCIRP/WASET/IJERT/PIER/Bentham by project policy.
- Simulation-only claims are labelled.
- Access failures are recorded, not hidden.
- No legal conclusion; patent status/FTO must be checked by counsel.
