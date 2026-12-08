# Documentation — water-meter lid telemetry

**Target:** ICTIAIR 2027 · **Status:** conference evidence set · **Date:** 2026-12-02

This is the public documentation tree for the sealed water-meter lid telemetry study.
It explains the whole work from the physical problem to the claim ledger.
It uses ASD-STE100 style: short sentences, active voice, simple terms.

> **Start here:** [Main report](REPORT.md) · [Claims](CLAIMS.md) · [Numbers](NUMBERS.md) · [Limitations](LIMITATIONS.md) · [Webviews](webviews.md)

## What the paper can claim

| level | claim |
|---|---|
| **Primary** | The 6 mm 316L lid is opaque to 865 MHz radio. The steel is not the acoustic barrier. A surface dipole is a credible simulated design. A 240 mm coupon converges at 36.5 dB in the narrow band. The tag energy fits a CR2477. Cold wake fails. The architecture is TRL 2. |
| **Secondary** | The 600 mm lid is a bounded ~37 dB estimate, not converged. The dry contact is about 1.4–1.6 dB worse when compliant. The antenna efficiency is a method result with an incomplete pair. |
| **Negative** | The 600 mm plate is not mesh-converged. The continuous air-gap model is not reliable. No bench measurement exists. |
| **Do not use** | 0.004 dB “mass law”, 35.5 dB as the 600 mm lid, 875 Wh pit energy, 82.85%, 17.02%, measured_q, the air-gap 71.9 dB as a physical result. |

## Contents

| # | section |
|---:|---|
| 1 | [Executive summary](sections/01-executive-summary.md) |
| 2 | [Problem and scope](sections/02-problem-and-scope.md) |
| 3 | [System architecture and signal flow](sections/03-system-architecture-and-signal-flow.md) |
| 4 | [RF physics: the lid is a Faraday cage](sections/04-rf-physics-the-lid-is-a-faraday-cage.md) |
| 5 | [Acoustic physics: steel is not the barrier](sections/05-acoustic-physics-steel-is-not-the-barrier.md) |
| 6 | [Lid geometry and assumptions](sections/06-lid-geometry-and-assumptions.md) |
| 7 | [Antenna design and simulation](sections/07-antenna-design-and-simulation.md) |
| 8 | [Acoustic model and the 240 mm coupon](sections/08-acoustic-model-and-the-240-mm-coupon.md) |
| 9 | [The 600 mm lid and the convergence failure](sections/09-the-600-mm-lid-and-the-convergence-failure.md) |
| 10 | [Dry-clamp contact study](sections/10-dry-clamp-contact-study.md) |
| 11 | [Energy, protocol, and cold wake](sections/11-energy-protocol-and-cold-wake.md) |
| 12 | [Prior art and novelty](sections/12-prior-art-and-novelty.md) |
| 13 | [Claim ledger](sections/13-claim-ledger.md) |
| 14 | [Limitations and TRL](sections/14-limitations-and-trl.md) |
| 15 | [Reproducibility and file map](sections/15-reproducibility-and-file-map.md) |
| 16 | [Conference submission](sections/16-conference-submission.md) |

## Evidence and webviews

- [Results index](results-index.md) — the public `.results` tree.
- [Webviews](webviews.md) — offline interactive pages.
- [Numbers](NUMBERS.md) — the paper's number table.
- [Claims](CLAIMS.md) — allowed and forbidden wording.
- [Limitations](LIMITATIONS.md) — what is not established.
- [Submission](SUBMISSION.md) — ICTIAIR 2027 requirements.
- [Conference fit](CONFERENCE-FIT.md) — venue comparison, fit scores, and recommendation.
- [Appendices](appendices/README.md) — numbers, glossary, references, file map.

## Warnings

- Every FDTD result is **simulated**. No antenna pattern is measured.
- The 600 mm acoustic absolute level is **not converged**.
- The dry-clamp contact is **not measured**.
- The 240 mm coupon is a coupon, not the KSP600 product lid.
- The 6 mm tray-floor thickness is an assumption.
