# R1-S2 + A1-diy — Palace mesh and verification

> **Layout update (2026-11-10):** this report lives in
> `Antenna-Modelling/results/S2-sample-run/reports/`. All result files are
> organized by type under `Antenna-Modelling/results/S2-sample-run/`; see
> `Antenna-Modelling/results/S2-sample-run/CONSOLIDATED-REPORT.md` for the exact map.


Case: R1 residential pit, intermediate soil **S2**, concrete scenario **std**,
**A1-diy** antenna inside the cavity. Palace Driven case at 865 MHz with a
SurfaceCurrent on the feed-gap sheet. **No solve has been run yet**; this folder
holds the mesh and its verification/visualisation.

## Antenna placement

The 10 mm A1-diy stack is centred on the **absolute cavity centre**:

| Item | Value |
|---|---|
| Cavity | 600 × 450 × 500 mm (x 0–0.6, y 0–0.45, z 0–0.5 m) |
| Antenna stack centre | **(300, 225, 250) mm** |
| Ground plane | z = **245 mm**, 300 × 250 mm |
| Patch | z = **255 mm**, 154.02 × 100 mm |
| Foam | 10 mm XPS, εr 1.05, σ 5.05e-5 S/m |
| Drive sheet | x = **327.72 mm**, y = 224.5–225.5 mm, z = 245–255 mm |

## Mesh

`../../models/r1_a1diy.msh` (151 MB, Gmsh 2.2) — this is the file Palace reads.

| Item | Value |
|---|---|
| Grid | 145 × 127 × 79 |
| Hex cells | 1,454,785 |
| Nodes | 1,495,040 |
| Boundary/surface quads | 102,109 |
| Tier | A: 15 mm structure, 30 mm soil, 5 / 2.5 mm antenna |
| Domain | x −0.750…1.350, y −0.750…1.200, z −0.450…0.950 m |
| Estimated peak RSS | ~4.4 GB |

Configs: `r1_a1diy_driven.json` (full loss), plus `_none`, `_low`, `_mid`,
`_full` for the loss ramp. `palace -dry-run r1_a1diy_driven.json` reports
“No errors detected”. The configs reference the mesh as `../../models/r1_a1diy.msh`.

## Independent verification (parsed from the `.msh`)

| Material | Mesh volume (m³) | Expected (m³) |
|---|---|---|
| S2 soil | 3.964500 | 3.964500 |
| Air | 1.363346 | 1.363346 |
| Concrete M25 | 0.390000 | 0.390000 |
| Cover M30 | 0.007306 | 0.007306 |
| Foam XPS | 0.000154 | 0.000154 |
| Unassigned opening | 0.007694 | 0.007694 |
| **Total** | **5.733000** | **5.733000** |

Cavity air + foam = **0.135000 m³**, exactly the R1 internal volume.

Surface tags in the mesh:

| Tag | Name | Extent |
|---|---|---|
| 100 | outer boundary (Absorbing) | full domain |
| 101 | antenna ground (PEC) | x 0.150–0.450, y 0.100–0.350, z 0.245 |
| 102 | antenna patch (PEC) | x 0.22299–0.37701, y 0.175–0.275, z 0.255 |
| 103 | drive sheet (SurfaceCurrent) | x 0.32772, y 0.2245–0.2255, z 0.245–0.255 |
| 104 | upward flux plane | z 0.750, full x–y domain |

## Visualisation

Open **`r1_a1diy_mesh_3d.html`** directly in a browser. It is self-contained.

The view is a half-domain cut at **y = 225.5 mm**, generated from the Palace
material tags. It shows the soil, concrete shell, cover, air cavity, foam, the
copper ground/patch and the red drive sheet, plus the domain box and z = 750 mm
flux plane. Layer toggles and **pit** / **antenna** focus views are included.

The 3D surfaces are coplanar-merged for display (48 rectangles); the actual mesh
is 1.45 M hexes. The two PNGs are per-cell material maps:

- `r1_a1diy_cut_y225.png` — x–z cut through the pit
- `r1_a1diy_top_z250.png` — x–y plan cut through the antenna
- `r1_a1diy_3d_screenshot.png` — headless render of the HTML

All outputs are local-only; open `r1_a1diy_mesh_3d.html` in this folder.

## Files

| File | Contents |
|---|---|
| `../../models/r1_a1diy.msh` | Palace mesh (151 MB, gitignored) |
| `r1_a1diy_grid.mat` | voxel grid, surfaces, scene |
| `r1_a1diy_driven*.json` | Palace configs for the loss ramp |
| `mesh-audit.txt` | voxel audit |
| `mesh.sha256` | mesh checksum |
| `r1_a1diy_mesh_3d.html` | interactive 3D cutaway |
| `r1_a1diy_cut_y225.png` | x–z cut |
| `r1_a1diy_top_z250.png` | x–y cut |
| `r1_a1diy_3d_screenshot.png` | 3D screenshot |

The generator code lives in
`Pit-Modelling/simulation_preparation/`:
`a1_diy_spec.m`, `insert_a1diy.m`, `voxelise_scene.m`,
`estimate_palace_case.m`, `export_palace_mesh.m`,
`export_palace_driven_config.m`, `build_palace_antenna_case.m`.

## Next step

Lossless Palace driven solve at 865 MHz (`r1_a1diy_driven_none.json`), then the
loss ramp. This is the first check that Palace reads the mesh and that the
SurfaceCurrent excites the patch.
