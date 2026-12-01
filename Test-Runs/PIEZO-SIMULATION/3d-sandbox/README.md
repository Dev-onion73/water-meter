# 3D piezo sandbox — isolation contract

**Created:** 2026-11-24
**Owner:** the sandbox agent only
**Isolated from:** `freefem-gate/`, `fullstack/`, `axisym2d_dd.py`, `iface_*.py`,
`.auto/PROGRESS.md`, `Test-Runs/PIEZO-SIMULATION/agent-dashboard/`.

This directory is a **sealed sandbox**. Another agent is working the same
physical problem in the parent directory with its own dashboard. Every rule
below exists to make the two runs incapable of corrupting each other.

## Hard rules

1. **Write only inside this directory.** Never modify, move or delete a file
   outside `3d-sandbox/`. No exceptions, including "small fixes".
2. **Read references by copying, never by importing live.** If a parent module
   is needed (e.g. `axisym2d_dd.py`), copy it into `ref/` under its pinned hash
   and import the copy. The parent copies are being edited concurrently.
3. **Never touch the parent `agent-dashboard/` or its `status.json`.**
   This sandbox has its own `status.json` and its own `dashboard.py`.
4. **Build meshes only with FreeFEM-native `buildlayers`.** `gmshload3` and the
   `gmsh` plugin do **not exist** in FreeFEM 4.15 as installed; verified
   2026-11-24. Do not attempt Gmsh import as a route.
5. **Do not run more than 2 solver processes at once**, and only via
   `./isolate.sh` so CPU affinity is confined to cores 8–11.
6. **Do not kill or signal any process you did not start.** Check
   `pgrep -af FreeFem` before launching; if a parent FreeFEM is running, that is
   the other agent — leave it alone.

## Directory layout

```
3d-sandbox/
├── README.md            this contract
├── isolate.sh           run a command with pinned CPU + locked cwd
├── status.py            structured progress reporting (dashboard reads this)
├── dashboard.py         rich TUI, polls status.json + live processes
├── status.json          live agent state
├── ref/                 pinned read-only copies of reference code
├── mesh/                3D mesh generators
├── physics/             assembly + solve
├── validation/          credibility gates
├── run/                 orchestration entry points
├── logs/                solver stdout/stderr
└── results/             CSV/JSON artefacts
```

## Reporting protocol

The agent MUST report through `status.py` so the dashboard stays truthful.

```bash
python3 status.py --phase "P1 mesh" --step 2 --total-steps 9 --progress 18 \
  --message "building quarter disc 40/64" \
  --log "nv=27311 nt=148680" \
  --gate "clamped 2D/3D within 5%" --gate-status pass
```

Fields the dashboard uses:

| Field | Meaning |
|---|---|
| `phase` | human-readable current activity |
| `step`, `total_steps` | progress bar position |
| `progress` | 0–100, authoritative |
| `steps[]` | per-step records with `started`/`finished` timestamps → honest ETA |
| `gates[]` | named credibility gates with `pending`/`pass`/`fail` + value |
| `logs[]` | append-only, timestamped, tailed in the TUI |
| `artifacts[]` | files produced, with size and mtime |

## CPU policy

`isolate.sh` wraps every solve:

```bash
./isolate.sh "cd mesh && FreeFem++ -nw disc3d.edp"
```

It runs `taskset -c 8-11` so the sandbox cannot starve the other agent, and it
refuses to start if more than 2 sandbox solvers are already live.

## What "credible" means here

Inherited from this project's own record of failures. A number is not a result
until all of these hold:

1. **Same BVP on both sides.** Any 2D↔3D comparison must use the same support
   and the same load. Never compare 2D free-free to 3D clamped.
2. **No sub-element masks.** No `r <= r0` boolean used as an integration domain
   when `r0` is smaller than a facet. That defect produced 3.13× the true
   spring area and a dead zone where the area was exactly 0.
   If a patch is needed, snap it to mesh entities or integrate the exact area.
3. **No volume-penalty electrodes.** Electrodes are equipotential Dirichlet sets
   on real mesh entities. A penalty band made the source drift
   1.0002 → 1.1155 → 1.1777 V.
4. **Defined source and load.** Floating-potential receiver with a declared
   load. Open circuit is not a result.
5. **Passivity and reciprocity.** `Re(Zin) > 0`, `S21 <= 0`, and forward/reverse
   transfer agreeing within a stated tolerance.
6. **Convergence ladder.** At least two meshes, and the reported change between
   them. Single-point results are provisional by definition.
7. **Declared scope.** Every number is tagged with geometry, thickness,
   frequency, support and load. A coupon number is never quoted as a tray number.
8. **12 elements per wavelength** at the highest frequency and slowest material,
   per the Wilt/RPI method, or a demonstration that a coarser mesh converged.
