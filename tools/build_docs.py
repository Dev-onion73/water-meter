#!/usr/bin/env python3
"""Split the master report into the public documentation tree."""
from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
DOCS = ROOT / "docs"
REPORT = DOCS / "REPORT.md"


def slug(title: str) -> str:
    s = title.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def main() -> None:
    text = REPORT.read_text()
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip()
    sections = []
    current = None
    for line in lines[1:]:
        if line.startswith("## "):
            if current is not None:
                sections.append(current)
            current = {"title": line[3:].strip(), "body": []}
        elif current is not None:
            current["body"].append(line)
    if current is not None:
        sections.append(current)

    (DOCS / "sections").mkdir(parents=True, exist_ok=True)
    index_rows = []
    for i, sec in enumerate(sections, 1):
        title_clean = re.sub(r"^\d+\.\s*", "", sec["title"])
        name = f"{i:02d}-{slug(title_clean)}.md"
        body = "\n".join(sec["body"]).strip()
        content = (f"# {sec['title']}\n\n"
                   f"[Main report](../REPORT.md) · [Documentation index](../README.md)\n\n"
                   f"{body}\n")
        (DOCS / "sections" / name).write_text(content)
        index_rows.append({"n": i, "title": title_clean, "file": f"sections/{name}"})

    (DOCS / "sections.json").write_text(json.dumps(index_rows, indent=2))

    readme = f"""# Documentation — water-meter lid telemetry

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
"""
    for row in index_rows:
        readme += f"| {row['n']} | [{row['title']}]({row['file']}) |\n"
    readme += """
## Evidence and webviews

- [Results index](results-index.md) — the public `.results` tree.
- [Webviews](webviews.md) — offline interactive pages.
- [Numbers](NUMBERS.md) — the paper's number table.
- [Claims](CLAIMS.md) — allowed and forbidden wording.
- [Limitations](LIMITATIONS.md) — what is not established.
- [Submission](SUBMISSION.md) — ICTIAIR 2027 requirements.

## Warnings

- Every FDTD result is **simulated**. No antenna pattern is measured.
- The 600 mm acoustic absolute level is **not converged**.
- The dry-clamp contact is **not measured**.
- The 240 mm coupon is a coupon, not the KSP600 product lid.
- The 6 mm tray-floor thickness is an assumption.
"""
    (DOCS / "README.md").write_text(readme)
    print(f"split {len(sections)} sections")


if __name__ == "__main__":
    main()
