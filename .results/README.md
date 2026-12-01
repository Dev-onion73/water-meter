# `.results` — public paper evidence tree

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
