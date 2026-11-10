# S2 sample run — R1-S2 + A1-diy

Local-only result bundle for the Palace driven study of A1-diy inside R1 at
865 MHz. No artifacts are published.

## Headline

- **Tier C** converged: 424 GMRES iterations, 12.4 GB peak.
- **Tier B** converged: 597 GMRES iterations, 19.0 GB peak.
- **Tier A** produced no field: OOM on this 30 GB machine.
- Above-lid field is stable between C and B to **≤ 0.28 dB**.
- Cavity-normalised roof loss is bracketed at **10.25–11.21 dB**; it is not
  mesh-converged at 0.5 dB.
- A1-diy penetrates R1; the above-lid field is the robust result.

The authoritative narrative is
`Context/S2-r1-a1diy-run/CONSOLIDATED-REPORT.md`.

## Layout

| Folder | Contents |
|---|---|
| `reports/` | Markdown reports, mesh audits, verification, local-only policy |
| `plots/` | PNG figures: field slices, probe plots, 3D screenshots |
| `web-viewer/` | Self-contained interactive HTML field views |
| `data/tierA`, `tierB`, `tierC` | Probe, slice and comparison CSVs; voxel grids |
| `configs/tierA`, `tierB`, `tierC` | Palace input and resolved JSON configs |
| `logs/tierA`, `tierB`, `tierC` | Palace run logs and `/usr/bin/time -v` |
| `meshes/` | Palace `.msh` files (large, local, gitignored) |

## Key files

- `web-viewer/tierC_E_3d.html` — Tier C 3D field.
- `web-viewer/tierB_E_3d.html` — Tier B 3D field.
- `web-viewer/tierA_mesh_3d.html` — Tier A mesh (not a field result).
- `plots/tierB_E_slice_y225.png` — Tier B x–z cut.
- `plots/tierB_E_slice_z700.png` — Tier B above-lid cut at z = 716.7 mm.
- `plots/probe_E_vs_height_tierB.png` — Tier B probe/penetration plot.
- `plots/probe_compare_CB.png` — Tier C vs Tier B comparison.
- `reports/TierB-comparison.md` — converged Tier B comparison.
- `reports/REPORT-tierC.md` — Tier C run report.
- `reports/RESULT-tierC.md` — Tier C result summary.

The large disks are `meshes/` (~326 MB) and the slice/3D-point CSVs under
`data/`; they stay local and are gitignored.
