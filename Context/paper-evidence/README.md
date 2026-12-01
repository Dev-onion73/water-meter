# paper-evidence — the tracked evidence base for the ICTIAIR 2027 submission

**Created:** 2026-11-30
**Purpose:** consolidate every file the conference paper's numbers depend on into one
small, *tracked* location, so that the paper is reproducible from a clone and the
30 GB of archive in `.dump` can be genuinely disposable.

Everything here is a **copy**. The originals remain in place (or will be moved to
`.dump`); nothing in this directory is a moving target.

---

## Why this directory exists

On 2026-11-30 the repository was 41 GB with 3 commits and 12 GB untracked. The paper's
evidence was scattered across **four untracked directories** and two gitignored ones:

| source | tracked? | problem |
|---|---|---|
| `Context/hybrid-tag-system/` | **no** | the paper's primary numbers |
| `Test-Runs/PIEZO-SIMULATION/` | **no** | convergence + energy findings |
| `Context/Lit-review/.model/` | **no** | the citations |
| `Context/.dump/05-S2-results/` | **gitignored** | the −11.7 dB figure |
| `/tmp/p600_n*.log` | **no** | this session's convergence runs — volatile |

Consolidating first means the archive can be pruned without losing the paper.

---

## Contents — 50 files, ~900 KB

### `antenna/` — 13 JSON files
The openEMS results the paper's Section 4 is built on.

| file | what it gives |
|---|---|
| `antenna_free_L133_h80.json` | lossy free-space run (12.3 % raw, eff_raw reference) |
| `antenna_free_quick_L133_h86.json` | matched pair, lossless — 5.0950e-26 W |
| `antenna_plate600_quick_L133_h80.json` | **elevation pattern, air gap** — 91 points, +5.94 dBi horizon |
| `antenna_plate600_quick_L133_er3_h80.json` | **elevation pattern, εr 3** — 91 points, +5.41 dBi horizon |
| `antenna_plate600_quick_L133_h{60,86,110,140,173}.json` | height sweep |
| `antenna_plate600_quick_L11{2,6}_h86.json`, `L12{0,6}_h86.json` | length sweep / impedance |

**Efficiency is not stored in these files** — the lossless/lossy *pair* gives the ratio.
Free space 99.92 %, plate 99.45 %. The individual runs read 12.3 % / 176 % because
`P_rad/P_acc` is broken in this openEMS build; only the ratio is meaningful.
See `../PAPER-EVIDENCE-MAP.md`.

### `mesh/` — 2 files
`mesh_audit.json` (grid planes, per-material volumes, PASS) and `audit.txt`.
1,454,750 cells, 3 × 3 mm in-plane / 0.6 mm vertical. Volume closure 8e-12.

### `piezo/` — 9 JSON + 5 log files
| file | what it gives |
|---|---|
| `tstudy_single.json` | b15/b20/b35 candidates — **but `plate_mm: 240`, and `vin: 1.0` = 2 Vpp, not 30 Vpp** |
| `tstudy_single_summary.json` | the same, summarised |
| `tenergychain.json` | **the loss decomposition** — 20.4 dB reactive, 22.3 dB conversion, 0.004 dB steel |
| `band_gate.json` | the band-averaged gate (passivity pass, convergence fail) |
| `thickness_study.json` | nz = 2/4/6 |
| `tarray.json` | array layouts |
| `ack_reverse.json` | ACK detectability, 1–20 Vpp, reciprocity 1.000000 |
| `ack_env.json` | TX current open vs short — 0.07 % depth (largely capacitive) |
| `measured_q.json` | **WARNING — this is a synthetic self-test case (Q = 45, Rm = 2200), NOT a measurement** |
| `p600_n48b.log`, `p600_n64.log`, `p600_n96.log` | **this session's convergence runs**, 9 points, 9–11 kHz — rescued from `/tmp` |
| `final_er1.log`, `final_er3.log` | the εr 1 / εr 3 antenna pair runs |

### `context/` — 4 files
| file | what it gives |
|---|---|
| `S2-answer-R1.md` | **the −11.7 dB pit penalty** (cavity-averaged), −18.1 dB at the antenna |
| `METAL-REPORT.md` | **the reflector cross-check** — η_rad Δ −0.04 dB, metal vs concrete, n = 8 |
| `EFFICIENCY-REPORT.md` | **11.36 % in-pit vs 90.97 % free space** (Palace, 9.04 dB penalty) |
| `S1-closure.md` | **dielectric placement** — solid FR4 11.2 % vs air-gap 93.4 % |

### `prior-art/` — 6 files
The corpus documents that define the paper's positioning.
`hybrid-tag-rx-2026/{README,MANIFEST,NOVELTY,REVIEW,search-log}.md` and
`piezo-through-metal-lid-2026/{README,NOVELTY}.md`.
**Schaechtle et al., *Sensors* 26(23):7376 (2026) is the mandatory citation.**

### `session/` — 6 files
The 2026-11-17 handover: the vacuum-material bug, the non-converged sweep, the
"do not quote 82.85 %" instruction. Supports the paper's limitations section.

### `figures/` — 5 PNG
`01-lid-clamp-section`, `02-lid-iso`, `03-antenna-flush`, `04-height-sweep`, `05-loss`.

**⚠ `04-height-sweep.png` is stale** — generated at 12:24 from `credible.json`, which
applies the free-space λ ceiling formula. It predates the measured FDTD pattern
(+5.94 dBi horizon). Regenerate from `antenna/antenna_plate600_quick_L133_h80.json`
before using it, or Figure 4 will contradict Table 2.

---

## The numbers, with their caveats

Every figure the paper quotes, and its status:

| number | value | source | caveat |
|---|---|---|---|
| RF crossing 6 mm 316L | −3539 dB | closed form | 407 skin depths at 865 MHz |
| acoustic crossing 6 mm | 0.004 dB | mass law | t/λ = 0.010 at 10 kHz |
| antenna efficiency, free | 99.92 % | `antenna/` pair | needs both files |
| antenna efficiency, plate | 99.45 % | `antenna/` pair | plate is PEC — measures antenna loss only |
| peak directivity | 11.90 dBi @ 66° | `plate600_..._h80.json` | measured pattern |
| horizon gain | +5.94 dBi | same | **not a null** — opposes image theory |
| dielectric penalty | 1.30 dB | `h80` vs `er3_h80` | εr 3 fill; refutes ~10 dB plane-wave estimate |
| feed impedance | 100 + 7.4j Ω | `..._h86.json` | mesh-stable |
| mismatch loss | 0.52 dB | same | |
| piezo IL, wide band | 35.5 dB | `tstudy_single.json` | **240 mm plate, 2 Vpp** |
| piezo IL, 9.5–10.5 kHz | 30.9 dB | same | same caveats |
| steel's share of piezo loss | 0.004 dB | `tenergychain.json` | the steel is not the barrier |
| convergence failure | +190 % at n=96 | `p600_n*.log` | 9 points on a 185-mode band |
| tag budget, 10 yr | 207–551 mAh | derived | by SF; currents are datasheet-typical |

---

## Rules for using this directory

1. **Never cite `measured_q.json` as a measurement.** It is a synthetic self-test.
2. **Never quote a piezo number without its plate size and drive.** The archive mixes
   240 mm and 600 mm (15 dB apart) and `vin 1.0` vs 30 Vpp (15× apart).
3. **Efficiency needs the pair.** `efficiency` inside a single JSON is meaningless
   in this openEMS build.
4. **`04-height-sweep.png` must be regenerated** from the FDTD JSON.
5. If you add a file here, add a row to this README.
