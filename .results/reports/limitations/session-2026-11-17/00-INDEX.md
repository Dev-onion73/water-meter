# Session context — 2026-11-17/18

**Session directory:** `Context/.session/2026-11-17-full-pit-433-solve/`
**Project state at session start:** 738 Tier-C meshes built (720 PASS, 18 I1 `z1480` excluded); no solves for the Full-Pit-Run-433 mesh set.
**Project state at session end:** 720 coarse meshes built and audited; 27 solves attempted, 22 valid; solve sweep running and resumable.

---

## Read this first

If you are starting a new session, read in this order:

1. `01-STATE.md` — what exists on disk right now, exact counts and paths.
2. `02-WORK-LOG.md` — what was done and in what order.
3. `03-FINDINGS.md` — **the corrections**, including errors made in this
   session that must not be repeated.
4. `04-OPEN-QUESTIONS.md` — what is unresolved.
5. `05-ARTIFACTS.md` — every file created or modified.

---

## The three things that matter most

**(1) The prior S8 "82.85 % in-pit efficiency" is invalid.** Its config assigned
vacuum (εr 1, σ 0) to the soil and all three concrete volumes. Verified against
the mesh's own `$PhysicalNames`. It is a vacuum-box result and must not be
quoted. See `03-FINDINGS.md` §1.

**(2) The prior 865 MHz position sweep is non-converged.** All 7 cases of
`S5-position-sweep` exhausted `MaxIts=1000` with residuals 1.0e-3 … 9.7e-2.
The widely quoted 17.02 % at z=0400 is one of them. Same for
`S7-433-rescaled/pit` (6.69 %). See `03-FINDINGS.md` §2.

**(3) `MaxSize` must stay at 50 in the solver config.** Setting it to 30 (a
memory optimisation) causes GMRES to stall at ~10 % residual on hard
geometries. Measured peak memory is 13.0 GB either way. See
`03-FINDINGS.md` §4.

---

## Corrections this session produced — read before trusting any number

Several analyses in this session were wrong and were corrected in-flight. They
are recorded in `03-FINDINGS.md` §6 so a future session does not repeat them:

- a 865 MHz pit penalty applied to a 433 MHz question;
- free-space range figures inflated ~50× by ignoring ground-reflection path loss;
- a beamwidth-compression model that violated power conservation;
- percentage points read as dB;
- a claim that R1's opening is an open hole (it is sealed by a 75 mm cover);
- an "A1 flux anomaly" that was partly a non-converged case.

The underlying Palace measurements are sound. The derivations from them have a
poor record and should be re-checked independently.

---

## Directory contents

| File | Purpose |
|---|---|
| `00-INDEX.md` | This file |
| `01-STATE.md` | On-disk state, exact counts, paths, how to resume |
| `02-WORK-LOG.md` | Chronological record of the session |
| `03-FINDINGS.md` | Verified findings, corrections, and invalid prior results |
| `04-OPEN-QUESTIONS.md` | Unresolved technical questions and next steps |
| `05-ARTIFACTS.md` | Every file created/modified, with purpose |
