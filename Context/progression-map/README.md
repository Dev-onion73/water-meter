# Progression map — index

**Compiled:** 2026-11-30
**Purpose:** forensic reconstruction of the project from inception to the current
working tree, sourced from filesystem timestamps, git history, and dated documents.

---

## Read in this order

| file | contents |
|---|---|
| **`PROGRESSION.md`** | the main report: chronology, stage-by-stage, four pivots, current state, what to do |
| `PIVOTS.md` | the four architecture pivots, each with the quote that forced it |
| `TIMELINE.csv` | machine-readable chronology, 36 dated rows |
| `ARTEFACTS.md` | inventory: sizes, counts, where every number lives, what is missing |
| `evidence/` | raw extracted data backing every claim above |

---

## The short version

**Started (2026-09-05):** design a better LoRa antenna for a buried water-meter pit.

**Ended (2026-11-30):** build a surface-mounted tag that crosses a 6 mm steel lid
acoustically and transmits LoRa outward.

**Four pivots, all corrections of inherited assumptions:**

1. RF in the pit → acoustic through the lid *(the lid is a Faraday cage: −3539 dB)*
2. 6-inch solid plate → KSP600 recessed tray *(datasheet)*
3. MHz thickness mode → 10 kHz benders *(the parts exist at 10 kHz only)*
4. piezo link → hybrid tag *(the piezo carries signal, not power)*

**Where it stands:** the architecture is right and largely prior art; the machinery is
extensive and well-validated; **no bench measurement exists**; three structural blockers
remain (RF port, piezo convergence, measurement).

**Volumes:** 41 GB, 207 meshes, 1,215 result files, 239 documents, **3 git commits**,
and 12 GB untracked.

---

## Confidence in this report

| claim type | basis |
|---|---|
| dates | filesystem mtime + dated headers + git — **high** |
| stage boundaries | dated documents — **high** |
| pivot causation | direct quotes in `evidence/05-pivot-sources.txt` — **high** |
| current-state assessments | re-verified against artefacts on 2026-11-30 — **medium-high** |
| "what to do next" | judgement — **medium** |
