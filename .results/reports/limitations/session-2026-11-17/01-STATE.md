# State on disk — 2026-11-18 13:47 IST

Everything below was verified by direct inspection, not from memory.

---

## 1. Coarse mesh tree — COMPLETE

**Location:** `Test-Runs/Full-Pit-Run-433/coarse/`
**Size:** 47 GB
**Status:** finished 2026-11-18 04:08. Build log:
`coarse/full-build-coarse-detailed.log` → `COMPLETE built=720 skipped=0 failed=18`

| Pit | Meshes | Cells | Mesh size | Projected peak |
|---|---:|---:|---:|---:|
| R1 | 108 | 530 k – 544 k | 54.6 MB | 13.6 GB |
| R2-01 | 108 | 648 k | 67.2 MB | 16.2 GB |
| R2-04 | 108 | 663 k | 68.8 MB | 16.6 GB |
| A1 | 126 | 584 k | 59.6 MB | 14.6 GB |
| I1 | 270 | 728 k | 77.3 MB | 18.3 GB |
| **Total** | **720** | | | |

- **738 `.msh` files, 738 audits.**
- **720 PASS, 18 FAIL.** The 18 failures are exactly the known I1 `z1480`
  cases (patch overhangs the opening by 3.8 mm in x, 24.9 mm in y).
- **Zero unexpected audit failures.**
- Manifest: `coarse/MANIFEST-coarse.csv` (739 lines = header + 738).

Every audit records its own resolution:

```
Cells: 701052 (0.701 M)
Voxel resolution: cell 70.0 mm, soil_cell 140.0 mm
Unassigned: 0.000000 m3
```

### Resolution ladder (in force)

| Pit | `cell` | `soil_cell` |
|---|---:|---:|
| R1, R2-01, R2-04, A1 | 40 mm | 80 mm |
| I1 | 70 mm | 140 mm |

Antenna region unchanged everywhere: local cap **5 mm x/y, 2.5 mm z**.

---

## 2. Solve campaign — IN PROGRESS

**Location:** `Test-Runs/Full-Pit-Run-433/results/`
**Size:** 107 MB (Paraview dumps deleted after extraction)

| Metric | Value |
|---|---|
| Cases attempted | 27 |
| Valid (`status == OK`) | **22** |
| `FAIL_NOT_CONVERGED` | **5** |
| Palace processes alive | yes |

**Current case at time of writing:** `a1_c1_ext-c-d_pit-c-n_a1-433_z0400_tierC`

### Valid cases by pit

| Pit | Valid |
|---|---:|
| R1 | 12 |
| A1 | 10 |
| R2-01, R2-04, I1 | 0 (not yet reached) |

### The 5 non-converged cases

```
r1_c1_ext-c-d_pit-c-d_a1-433_z0200_tierC
r1_c1_ext-c-d_pit-c-n_a1-433_z0200_tierC
r1_c1_ext-c-d_pit-c-n_a1-433_z0300_tierC
r1_c1_ext-c-d_pit-c-w_a1-433_z0200_tierC
a1_c1_ext-c-d_pit-c-d_a1-433_z0000_tierC
```

All four R1 cases were run under the old `MaxSize=30` config. A1 z0000 also
failed under `MaxSize=30` despite being re-run. These will be retried by the
driver (attempt counter, `MAX_ATTEMPTS=2`).

**Note:** `a1_c1_ext-c-d_pit-c-d_a1-433_z0000` was reported OK in-session before
the convergence-status fix landed. It is now correctly `FAIL_NOT_CONVERGED`.
Its 28.20 % figure is *not* valid.

---

## 3. How to resume

```bash
cd /run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Full-Pit-Run-433

# check if running
pgrep -af 'palace-x86_64.bin'
pgrep -cf 'run-full-solve.sh'

# resume the sweep (idempotent; skips OK cases, retries failures)
nohup ./run-full-solve.sh > /tmp/solve.out 2>&1 &

# regenerate the aggregate CSV + report + figures
python3 source/summarize_full_pit_433.py

# physical + structural checks
python3 source/validate_full_pit_433.py
```

The driver:
- re-scans the mesh tree between passes (picks up newly built meshes);
- skips any mesh whose sibling audit is not `AUDIT: PASS`;
- skips cases already `status == OK`;
- retries failures up to `MAX_ATTEMPTS = 2` via `<run_dir>/.attempts`;
- **has no shutdown path anywhere.**

---

## 4. Disk

```
/dev/nvme1n1p5  613G  524G   58G  91%  /run/media/Monke/SN_data
```

| Item | Size |
|---|---:|
| Original meshes (`R1..I1`) | 89 GB |
| Coarse meshes (`coarse/`) | 47 GB |
| Results | 107 MB |

**58 GB free.** Results grow slowly (~2–3 MB per case after `paraview/`
deletion), so the full 720 cases add under 5 GB. The constraint is the two
mesh trees, both already on disk.

---

## 5. Machine

```
nproc : 12
RAM   : 30 GB total, ~19 GB available during solves
Palace: /home/Monke/opt/palace/bin/palace  (v0.18.1-415-ge085f9199)
BLAS  : LD_LIBRARY_PATH must include /home/Monke/opt/palace/lib
        and <repo>/.palace-lib
Octave: 11.3.0 at /usr/bin/octave
Python: numpy 2.5.3, matplotlib 3.11.2
```

Measured per-case cost: **~20–45 min**, peak memory **12.1–14.3 GB**.

At the observed rate the remaining ~698 cases is roughly **2–3 weeks** of wall
clock. The run is resumable, so it can be interrupted freely.
