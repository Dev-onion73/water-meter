#!/usr/bin/env python3
"""Write the documentation indexes, claims, numbers, and appendices."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
DOCS = ROOT / "docs"
RES = ROOT / ".results"


def write(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print("wrote", path.relative_to(ROOT))


CLAIMS = """# Claims — allowed and forbidden wording

This file is the paper's claim contract. A number can appear in the paper only if it appears here with a status and an evidence path.

## Primary claims

| ID | Claim | Allowed wording | Evidence |
|---|---|---|---|
| C1 | RF opacity | “At 865 MHz, 6 mm of 316L has a calculated bulk attenuation of about 3539 dB.” | `../.results/numbers/physics/rf-skin-depth.json` |
| C2 | Acoustic steel absorption | “The steel absorbs less than 0.2 dB at 10 kHz. The steel is not the acoustic barrier.” | `../.results/numbers/physics/acoustic-steel.json` |
| C3 | Surface feed | “The simulated feed impedance is about 100 + 7j Ω, with 0.52 dB mismatch.” | `../.results/numbers/antenna/antenna_plate600_quick_L133_h86.json` |
| C4 | Surface pattern | “The FDTD pattern gives 11.90 dBi peak and 5.94 dBi at the horizon. The 600 mm plate is only 1.73λ, so the infinite-plane null does not apply.” | `../.results/numbers/antenna/antenna_plate600_quick_L133_h80.json` |
| C9 | 240 mm coupon | “A 240 mm coupon with the same stack converged at 36.5 dB in the 9–11 kHz band.” | `../.results/numbers/acoustic/convergence.csv` |
| C13 | Tag energy | “The tag needs 268 mAh over 10 years. A CR2477 covers it.” | `../.results/numbers/energy/tag-budget.json` |
| C15 | Cold wake | “The cold-wake variant needs 168 seconds for a handshake and is not viable.” | `../docs/sections/11-energy-protocol-and-cold-wake.md` |
| C16 | Modal density | “The 600 mm plate has 185 flexural modes below 10 kHz, with 43 Hz spacing.” | `../.results/reports/limitations/piezo-convergence.md` |
| C17 | Mesh audit | “The lid mesh has 1.45 million cells and closes to 8e−12.” | `../.results/numbers/mesh/mesh_audit.json` |
| C18 | TRL | “The architecture is at TRL 2. It is not at TRL 3.” | `LIMITATIONS.md` |

## Secondary claims

| ID | Claim | Caveat | Evidence |
|---|---|---|---|
| C5 | Antenna efficiency | 99.9% is antenna-only; the matched pair is incomplete. | `../.results/reports/findings/loss.md` |
| C6 | Dielectric fill | One matched pair; 1.31 dB. | `../.results/numbers/antenna/antenna_plate600_quick_L133_er3_h80.json` |
| C7 | Metal reflector | Independent campaign; −0.04 dB, n=8. | `../.results/numbers/metal/metal-comparison.csv` |
| C8 | Pit penalty | −11.7 dB cavity average; point values spread. | `../.results/reports/findings/s2-answer-r1.md` |
| C10 | 240 wide band | IL stable; load-power gate fails. | `../.results/numbers/acoustic/convergence.csv` |
| C11 | 600 lid | Bounded ~37 dB; not converged. | `../.results/numbers/acoustic/600_n80_narrow_9_11.json` |
| C12 | Dry clamp | Stiff contact near perfect; compliant contact +1.4–1.6 dB; real contact unmeasured. | `../.results/numbers/acoustic/contact-600.csv` |

## Negative results

- The 600 mm plate is not mesh-converged.
- The cold-wake variant fails.
- The continuous air-gap model is not reliable.
- No bench measurement exists.

## Do not use

- 0.004 dB “mass law.”
- 35.5 dB as the 600 mm lid.
- 875 Wh or 304,000 mAh pit energy.
- 82.85% in-pit efficiency.
- 17.02% at z=0400.
- `measured_q.json` as a measurement.
- The air-gap 71.9 dB as a physical gap loss.
- The stale `04-height-sweep.png`.
- “Measured” for any FDTD result.
- “1.4 km range” as a measured result.
"""


NUMBERS = """# Numbers — the paper's single source of truth

All values are copied from the public top-level `.results` tree. A number with a caveat is not a headline.

## Physics

| quantity | value | status | source |
|---|---:|---|---|
| RF bulk attenuation, 6 mm 316L at 865 MHz | **3538.6 dB** | closed form | [rf-skin-depth.json](../.results/numbers/physics/rf-skin-depth.json) |
| skin depth | **14.7 µm** | closed form | same |
| steel acoustic absorption at 10 kHz | **<0.2 dB** | conservative bound | [acoustic-steel.json](../.results/numbers/physics/acoustic-steel.json) |
| old 0.004 dB claim | **not a mass law** | do not use | same |

## Antenna

| quantity | value | status | source |
|---|---:|---|---|
| feed impedance | **100 + 7j Ω** | simulated, mesh-stable | [h86](../.results/numbers/antenna/antenna_plate600_quick_L133_h86.json) |
| mismatch loss | **0.52 dB** | simulated | same |
| peak directivity | **11.90 dBi at 66°** | simulated | [h80](../.results/numbers/antenna/antenna_plate600_quick_L133_h80.json) |
| horizon gain | **5.94 dBi** | simulated | same |
| dielectric fill penalty | **1.31 dB** | one pair | [er3](../.results/numbers/antenna/antenna_plate600_quick_L133_er3_h80.json) |
| radiation efficiency | **~99.9%** | method; pair incomplete | [loss.md](../.results/reports/findings/loss.md) |
| metal-lid cross-check | **−0.04 dB, n=8** | independent campaign | [metal](../.results/numbers/metal/metal-comparison.csv) |

## Acoustic

| quantity | value | status | source |
|---|---:|---|---|
| 240 mm narrow, n=64 → n=80 | **36.529 → 36.577 dB** | **converged, PASS** | [convergence](../.results/numbers/acoustic/convergence.csv) |
| 240 mm wide, n=64 → n=80 | **35.254 → 35.283 dB** | IL stable; P gate FAIL | same |
| 600 mm narrow, n=64 → n=80 | **42.196 → 37.301 dB** | **not converged, FAIL** | same |
| 600 mm wide, n=64 → n=80 | **43.292 → 37.183 dB** | **not converged, FAIL** | same |
| 600 mm n=96 reference | **35.971 dB** | reference only; not rerun | [n96](../.results/numbers/acoustic/600_n96_reference.json) |
| dry contact, 240 mm, 30 µm/E=1 GPa | **+1.59 dB** | relative, n=64 | [contact-240](../.results/numbers/acoustic/contact-240.csv) |
| dry contact, 600 mm, 30 µm/E=1 GPa | **+1.39 dB** | relative, n=64 | [contact-600](../.results/numbers/acoustic/contact-600.csv) |

## Energy

| quantity | value | status | source |
|---|---:|---|---|
| tag energy, 10 years | **268 mAh** | arithmetic | [tag-budget](../.results/numbers/energy/tag-budget.json) |
| CR2477 | **1000 mAh** | datasheet class | same |
| pit drive, real | **0.007 Wh** | arithmetic | [pit-budget](../.results/numbers/energy/pit-budget.json) |
| pit drive, system upper | **0.3 Wh** | arithmetic, bad amplifier | same |
| legacy pit value | **304,000 mAh** | **wrong; do not use** | same |

## Negative results

| result | value | status |
|---|---:|---|
| cold wake handshake | **168 s** | negative |
| modes below 10 kHz | **185** | analytical |
| local mode spacing | **43 Hz** | analytical |
| bench measurements | **0** | limitation |
"""


LIMITATIONS = """# Limitations

This study has no bench measurement. Every acoustic and antenna number is simulated or calculated.

| limitation | effect |
|---|---|
| No bench S21 | The acoustic link is not experimentally validated. |
| No measured dry-clamp stiffness | The 1.4–1.6 dB contact penalty is a sensitivity, not a measured value. |
| 600 mm plate not converged | The 600 mm acoustic IL is a bounded estimate, not a converged result. |
| 6 mm tray floor assumed | The datasheet gives 6 mm for the frame edge, not the tray bottom. |
| KSP600 vs R2 fit unresolved | 600 mm opening vs 550 mm pit width. |
| No full KSP600 assembly | No frame/boss/tag/paver acoustic model. |
| No measured antenna | Pattern and efficiency are FDTD. |
| No range trial | 300–600 m is an estimate; 1.4 km is an upper bound. |
| No load or thermal test | The patent's measured-effect requirement is unmet. |
| TRL 2 | Not TRL 3. |

The paper must state these limits in the abstract or the limitations section. It must not hide them in a footnote.
"""


SUBMISSION = """# ICTIAIR 2027 submission

| item | detail |
|---|---|
| conference | **Second International Conference on Technological Innovation and AI Research** |
| dates | **24–26 February 2027** |
| mode | **Online** |
| submission | **13 December 2026** |
| notification | **20 January 2027** |
| camera-ready | **10 February 2027** |
| proceedings | **IET Conference Proceedings** |
| indexing | **Scopus**, **SJR Q4 (2025)** |
| template | **IET Word or LaTeX** |
| length | **4–6 pages**; up to 8 with fee |
| review | **Double-blind, three reviewers** |
| similarity | **Below 30%** |
| platform | **Microsoft CMT** |

## Checklist

- [ ] Use the official IET template.
- [ ] Remove names, affiliations, acknowledgments, and identifying self-citations.
- [ ] Write self-citations in the third person.
- [ ] Keep 4–6 pages.
- [ ] Check similarity below 30%.
- [ ] Cite Schaechtle 2026 in related work.
- [ ] Call every FDTD result “simulated.”
- [ ] State the 600 mm non-convergence.
- [ ] State that the dry clamp is unmeasured.
- [ ] File the Indian provisional before submission, if the patent route continues.
"""


RESULTS_INDEX = """# Results index — public evidence tree

The public evidence tree is [`.results/`](../.results/). It contains real files, not symlinks. GitHub renders every link.

## Numbers

- [Acoustic convergence](../.results/numbers/acoustic/convergence.csv)
- [240 mm results](../.results/numbers/acoustic/) and [600 mm results](../.results/numbers/acoustic/)
- [Dry-contact matrix, 240 mm](../.results/numbers/acoustic/contact-240.csv)
- [Dry-contact matrix, 600 mm](../.results/numbers/acoustic/contact-600.csv)
- [Antenna JSON](../.results/numbers/antenna/)
- [RF and acoustic physics](../.results/numbers/physics/)
- [Mesh audit](../.results/numbers/mesh/mesh_audit.json)
- [Metal-lid cross-check](../.results/numbers/metal/metal-comparison.csv)
- [Tag budget](../.results/numbers/energy/tag-budget.json)
- [Pit budget](../.results/numbers/energy/pit-budget.json)

## Reports

- [Metal-lid cross-check](../.results/reports/findings/metal-report.md)
- [S1 closure](../.results/reports/findings/s1-closure.md)
- [S2 pit answer](../.results/reports/findings/s2-answer-r1.md)
- [Convergence limitation](../.results/reports/limitations/piezo-convergence.md)
- [P4/P5 status](../.results/reports/limitations/piezo-p4p5-status.md)
- [Lid definition](../.results/reports/method/lid-definition.md)
- [b35 datasheet](../.results/reports/method/piezo-datasheet-35mm.md)

## Figures

- [System/lid figures](../.results/figures/)
- [Antenna pattern](../.results/figures/03-antenna-flush.png)
- [Height sweep, regenerated](../.results/figures/04-height-sweep.png)
- [Convergence](../.results/figures/06-convergence.png)
- [Contact sensitivity](../.results/figures/07-contact-sensitivity.png)

## Techstack

- [Acoustic model](../.results/techstack/acoustic/)
- [Antenna deck](../.results/techstack/antenna/)
- [Lid mesh](../.results/techstack/lid/)
- [Energy model](../.results/techstack/energy/)

## Survey

- [Literature](../.results/Survey/lit-survey/)
- [Prior art](../.results/Survey/prior-art/)

## Webviews

- [Webview index](../.results/webviews/index.html)
- [Complete system and signal flow](../.results/webviews/system-overview.html)
- [Lid assembly](../.results/webviews/lid-assembly.html)
- [Antenna](../.results/webviews/antenna.html)
- [Acoustic convergence](../.results/webviews/acoustic-convergence.html)
- [Contact](../.results/webviews/contact.html)
- [Energy](../.results/webviews/energy.html)
- [Prior art](../.results/webviews/prior-art.html)
- [Evidence map](../.results/webviews/evidence-map.html)
"""


WEBVIEWS = """# Webviews

The webviews are self-contained HTML files. They use inline CSS, JavaScript, and data. They do not use a CDN or a server.

Open them locally in a browser. In the GitHub UI, the links go to the HTML source. For a rendered view, open the file locally or publish `.results/webviews/` with a static host.

| page | contents |
|---|---|
| [Index](../.results/webviews/index.html) | landing page, status, links |
| [System overview](../.results/webviews/system-overview.html) | complete physical, signal, power, timing, loss, and evidence flow |
| [Lid assembly](../.results/webviews/lid-assembly.html) | KSP600 tray, frame, paver, tag, boss, piezo, dry contact |
| [Antenna](../.results/webviews/antenna.html) | feed, mismatch, elevation pattern, height sweep |
| [Acoustic convergence](../.results/webviews/acoustic-convergence.html) | 240 mm coupon vs 600 mm lid, 5% gate |
| [Contact](../.results/webviews/contact.html) | dry-contact sensitivity; air-model warning |
| [Energy](../.results/webviews/energy.html) | tag and pit budgets |
| [Prior art](../.results/webviews/prior-art.html) | Schaechtle and patent feature matrix |
| [Evidence map](../.results/webviews/evidence-map.html) | claim → number → file |
"""


APPENDIX_A = """# Appendix A — detailed numbers

## RF

```
delta = sqrt(2 / (omega * mu * sigma))
```

At 865 MHz, sigma = 1.35 MS/m, mu_r = 1:

- δ = **14.73 µm**
- 6 mm / δ = **407.4 skin depths**
- attenuation = **3538.6 dB**

This is a bulk calculation. It is not a seam measurement.

## Acoustic

- Steel absorption bound: **<0.2 dB**.
- Old 0.004 dB: a residual, not a mass law.
- Mass-law air-loaded 6 mm steel at 10 kHz: about **71 dB** for context.

## Antenna

- Feed: **100 + 7j Ω**, mismatch **0.52 dB**.
- Pattern: **11.90 dBi peak**, **5.94 dBi horizon**.
- Capped alternative: **7.21 dBi**. Do not mix with the raw pattern.
- Efficiency: **99.9%** method; pair incomplete.

## Acoustic gate

| dataset | band | ΔV2 | ΔP_load | ΔIL | gate |
|---|---|---:|---:|---:|---|
| 240 | narrow | −0.47% | +1.70% | +0.048 dB | PASS |
| 240 | wide | +2.42% | +11.83% | +0.029 dB | FAIL |
| 600 | narrow | +68.51% | +159.13% | −4.895 dB | FAIL |
| 600 | wide | +100.42% | +289.74% | −6.109 dB | FAIL |

## Contact

| dataset | case | ΔIL vs perfect |
|---|---|---:|
| 240 | 30 µm, E=1 GPa | +1.59 dB |
| 240 | 30 µm, E=100 GPa | −0.03 dB |
| 600 | 30 µm, E=1 GPa | +1.39 dB |
| 600 | 30 µm, E=100 GPa | −0.09 dB |

## Energy

- Tag: **268 mAh / 10 years**.
- Pit real drive: **0.007 Wh / 10 years**.
- Pit system upper: **0.3 Wh / 10 years**.
- Legacy 304,000 mAh: wrong.
"""


APPENDIX_B = """# Appendix B — glossary

| term | meaning |
|---|---|
| **316L** | Low-carbon austenitic stainless steel. Non-magnetic. |
| **KSP600** | Kent Solo Paver KSP600/600/80 recessed tray. |
| **b35** | 35 mm piezo buzzer: 35 mm brass base, 25 mm ceramic, 0.42 mm brass. |
| **insertion loss (IL)** | 10 x log10(P_in / P_load) for the acoustic link. |
| **band average** | Mean of the pointwise IL over a frequency band. |
| **mesh convergence** | The result stops changing when the mesh refines. |
| **5% gate** | Pass if mean V2 and mean P_load change by no more than 5% between n=64 and n=80. |
| **perfect bond** | Shared nodes at the brass/steel interface. Infinite contact stiffness. |
| **dry clamp** | Metal-to-metal contact with finite stiffness; no adhesive. |
| **contact layer** | Thin effective-medium layer used to model a finite contact stiffness. |
| **TRL 2** | Technology concept formulated. No experimental proof. |
| **TRL 3** | Analytical and experimental proof of concept. |
| **STE** | ASD-STE100 Simplified Technical English. |

## Symbols

| symbol | meaning |
|---|---|
| \(V_2\) | Receiver voltage. |
| \(P_{load}\) | Power delivered to the receiver load. |
| \(P_{in}\) | Input power at the transmitter. |
| \(Q\) | Mechanical quality factor. |
| \(E\) | Effective contact modulus. |
| \(t\) | Contact-layer thickness. |
| \(k=E/t\) | Contact stiffness per unit area. |
"""


APPENDIX_C = """# Appendix C — references

## Closest prior art

1. Schaechtle et al., “Low-Power Ultrasonic Communication Through Metallic Structures,” *Sensors* 26(23):7376, 2026. doi:10.3390/s26237376.
2. Schaechtle et al., “Advancements in Low-Power Ultrasonic-Based Wake-Up Through Metal,” *IEEE J. RFID* 9:956–966, 2025. doi:10.1109/JRFID.2025.3637587.
3. Schaechtle et al., IEEE RFID-TA 2023. doi:10.1109/RFID-TA58140.2023.10290503.

## Patents

- US5982297A — Welle / Aerospace, ultrasonic data communication.
- US10749241B2 — water-meter through-lid antenna.
- US10594409B2 — through-metal data link.
- US9455791B2 — acoustic data link.
- US11271324B2 — pit-cover passive repeater.
- US6617976B2 — pit-lid-mounted antenna.
- US20200098967 / US11302859B2 — zero-power piezo wake circuit.

## Other

- Rekhi et al., CRADLE, IEEE TCAS-I 2021.
- Kent Solo Paver KSP600/600/80 datasheet, rev 1.3.
- Project prior-art corpus: [`.results/Survey/prior-art/`](../../.results/Survey/prior-art/).

## Citation rule

Cite the primary document, not this report's summary. The prior-art corpus and the literature survey are separate.
"""


APPENDIX_D = """# Appendix D — file map

| path | contents |
|---|---|
| `docs/REPORT.md` | master end-to-end report |
| `docs/sections/` | one Markdown file per report section |
| `docs/CLAIMS.md` | allowed and forbidden wording |
| `docs/NUMBERS.md` | number table |
| `docs/LIMITATIONS.md` | limitations |
| `docs/SUBMISSION.md` | ICTIAIR 2027 checklist |
| `.results/numbers/` | raw paper numbers |
| `.results/figures/` | publication figures |
| `.results/webviews/` | offline interactive pages |
| `.results/reports/` | selected source reports |
| `.results/techstack/` | code that produced the numbers |
| `.results/Survey/` | cited literature and patents |
| `.dump/results-pre-paper/` | old symlink view, local only |
"""


RESULTS_README = """# `.results` — public paper evidence tree

This directory is the public evidence set for the ICTIAIR 2027 paper. It contains **real files**, not symlinks. Every Markdown link resolves in the GitHub UI.

## Start here

- [Documentation index](../docs/README.md)
- [Master report](../docs/REPORT.md)
- [Claims](../docs/CLAIMS.md)
- [Numbers](../docs/NUMBERS.md)
- [Limitations](../docs/LIMITATIONS.md)
- [Webviews](webviews/index.html)

## Contents

| tree | contents |
|---|---|
| `numbers/` | selected raw JSON/CSV; RF/acoustic physics; antenna; acoustic 240/600; contact; mesh; metal; energy |
| `figures/` | 7 publication figures |
| `reports/` | selected findings, limitations, method, history |
| `techstack/` | code that produced the numbers |
| `webviews/` | 9 offline interactive pages |
| `Survey/` | cited literature and patents |

## What to quote

- RF: **3538.6 dB** bulk, 407 skin depths.
- Steel absorption: **<0.2 dB**.
- 240 mm coupon: **36.5 dB narrow, converged**.
- 600 mm lid: **bounded ~37 dB, not converged**.
- Dry contact: **stiff near perfect; compliant +1.4–1.6 dB; real contact unmeasured**.
- Tag: **268 mAh/10 yr**; pit: **0.007 Wh real / 0.3 Wh upper**.

## Do not quote

- 0.004 dB mass law.
- 35.5 dB as the 600 mm lid.
- 875 Wh or 304,000 mAh pit energy.
- 82.85% or 17.02%.
- `measured_q.json`.
- The air-gap 71.9 dB as a physical gap loss.
- The stale 04 figure.

## Rules

1. The tree is public. Do not add `.dump` links.
2. Add only paper-relevant evidence.
3. Every number must appear in [docs/NUMBERS.md](../docs/NUMBERS.md).
4. Every claim must appear in [docs/CLAIMS.md](../docs/CLAIMS.md).
5. If an artefact is regenerated, update the matching JSON/CSV and the docs.
"""


HISTORY = """# Short project history

**2026-09-05:** Literature review starts. The question is a better LoRa antenna for a buried water-meter pit.

**2026-11-05:** Solver stack selected: MATLAB, openEMS, Palace, gprMax, FreeFEM.

**2026-11-06:** S1 closes. A1-diy / A1-real-tuned antenna is about +6.3 dB over the commercial whip.

**2026-11-09:** S2 answer. The R1 pit costs about −11.7 dB cavity-averaged. Antenna-coupled S11 in the pit is not obtained.

**2026-11-11:** Passive backscatter relay is rejected on prior art.

**2026-11-20:** Pivot 1. The lid is RF-opaque. The link moves to acoustic through the steel.

**2026-11-23:** Pivot 2. The lid is a KSP600 recessed tray, not a solid 6-inch plate. Pivot 3. The parts are 10 kHz benders, not MHz thickness-mode discs.

**2026-11-25:** 3D piezo sandbox. Mesh and elastic gates pass. Piezo convergence fails. The picket-fence diagnosis follows.

**2026-11-29–30:** Pivot 4. The tag is a surface cross-PHY bridge. The antenna-over-plate sweep begins. The LID-PALACE case is built but the Palace solve is blocked.

**2026-12-01:** Credible-set campaigns. 240 mm coupon converges in the narrow band. 600 mm lid does not. Dry-contact matrix added. Public `.results` and `docs` trees built.

The through-line is unchanged: the lid is a frequency-selective window, and the remaining uncertainty is measurement.
"""


def main() -> None:
    write(DOCS / "CLAIMS.md", CLAIMS)
    write(DOCS / "NUMBERS.md", NUMBERS)
    write(DOCS / "LIMITATIONS.md", LIMITATIONS)
    write(DOCS / "SUBMISSION.md", SUBMISSION)
    write(DOCS / "results-index.md", RESULTS_INDEX)
    write(DOCS / "webviews.md", WEBVIEWS)
    write(DOCS / "appendices/A-numbers.md", APPENDIX_A)
    write(DOCS / "appendices/B-glossary.md", APPENDIX_B)
    write(DOCS / "appendices/C-references.md", APPENDIX_C)
    write(DOCS / "appendices/D-file-map.md", APPENDIX_D)
    write(RES / "README.md", RESULTS_README)
    write(RES / "reports/history/history.md", HISTORY)


if __name__ == "__main__":
    main()
