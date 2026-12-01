# Search log — hybrid tag receiver architecture and hardware

**Date:** 2026-11-30
**Databases:** Google Patents, Google Scholar via web, IEEE Xplore, ScienceDirect, MDPI,
Semantic Scholar, Fraunhofer publica, Stanford lab pages, vendor pages.

| Query | Main result |
|---|---|
| piezoelectric wake-up receiver zero standby nanopower comparator acoustic wake sensor tag patent | US20200098967A1 / EP3627704A1 zero-power piezo wake; US10804946B2 low-power WuRx; ScAlN piezoMEMS zero-power receiver array |
| ultrasonic through-metal wake-up receiver piezo transducer battery powered tag bidirectional ACK | IEEE 10290503 (Schaechtle RFID-TA 2023); IEEE 10659673 (2 MHz WuRx, −50 dBm after 1 m steel bar); ScienceDirect dry-coupled UPT 2024; MDPI Sensors 20:3304 and 23:4697 |
| LoRa water meter lid tag architecture piezo receiver antenna flush paving 865 MHz patent 2025 | US20250334438A1 (retrofit remote IoT antenna for water meter); LoRa smart water meter papers (ACM, IEEE 10580093); Kamstrup LoRaWAN; Semtech water metering |
| "wake-up" ultrasonic "through metal" receiver 1.6 mm barrier low-power acoustic wake-up Fraunhofer 2023 | IEEE 10290503 + Fraunhofer publica; Oppermann & Renner acoustic backscatter |
| "Ultrasonic Wake-Up Receiver" ultra-low power piezo crystal 2 MHz steel bar -50 dBm 2024 | IEEE 10659673; Rekhi & Arbabian JSSC 2019 precharged transducers |
| patent acoustic wake-up receiver through metal barrier piezoelectric sensor zero standby power consumption wake signal | US20200098967A1, US11302859B2, EP3627704B1; Fraunhofer record |
| Schaechtle "Low-Power Ultrasonic Communication Through Metallic Structures" Sensors 2026 | **MDPI Sensors 26(23):7376 full text**; Preprints 202608.1105 |
| hybrid acoustic ultrasonic plus LoRa wireless tag relay through metal enclosure sensor node two physical layers | **Stanford CRADLE** (RF+acoustic passive tags); TUHH ACPS piezoelectric backscatter; TDK ADL; MDPI Sensors 15:29870 review; Glasgow thesis hybrid RF-WPT + U-WPT |
| patent ultrasonic through metal transducer mount clamp coupling pressure metal wall dry coupled receiver tag sealed enclosure | US4286470A clamp-on transducer; US4373401A; US20220163486A1; US20250155269A1; IEEE 9593569 detachable dry-coupled |

**Searches that returned nothing usable:** attempts to reach IEEE Xplore documents
10290503, 10659673 and 11269793 all returned **504 upstream timeout**. Fraunhofer publica
served an **Anubis JavaScript proof-of-work wall** instead of content. Neither was
bypassed.

**What the search established that was not previously in the corpus:**

1. The acoustic **wake-up receiver through metal** is measured prior art — 15 µW (2023),
   14.3 µW (2025), 16-bit addressed, through 1.6 mm steel.
2. A **complete acoustic-to-radio relay tag** exists — Schaechtle 2026, 868 MHz out,
   233/342 nJ/bit, 202 kbps.
3. A **hybrid RF/acoustic tag** exists — CRADLE 2021, passive, RF backscatter.
4. A **zero-power piezo wake circuit** is granted — US20200098967 / US11302859B2.
5. **No piezo ACK path** and **no 6 mm measurement** were found anywhere.
6. The literature's carrier is **1.2 MHz**, not 10 kHz — a 900× bandwidth difference.

**Negative findings:** no water-meter acoustic tag; no acoustic-in/LoRa-out/ACK-back;
no addressed wake through 6 mm; no paver-flush antenna with measured pattern; no
long-term wet/corrosion/paver data.
