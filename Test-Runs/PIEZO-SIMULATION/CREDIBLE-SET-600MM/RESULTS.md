# 600 mm b35 credible-set campaign

**Generated:** 2026-12-01T14:41:38

**Scope:** perfect-bond, coaxial through-thickness FEM. 600 × 600 × 6 mm 316L, b35 (35 mm brass / 25 mm ceramic), 30 Vpp, Q=30, Q_buzzer=500, 2200 Ω, clamped plate sides. Meshes n=64/80. Narrow band 9–11 kHz, 41 points; wide band 5–20 kHz, 31 points.

**Configuration and exclusions:** see `CONFIG.json`. This is not a dry-clamp model, not the tag/boss/paver assembly, not the KSP frame support, not a measured Q/d31, and not an S21 measurement.

## Verdict

**VALID SET; NOT MESH-CONVERGED IN EITHER BAND — bounded result only**

The valid-set gate means both meshes completed both bands, all geometry checks passed, and Re(Zin)>0 at every point. The convergence gate is the project's existing 5% test on mean |V2| and mean P_load between n=64 and n=80. A valid set is not the same thing as a converged result.

## narrow_9_11

| n | hex | nodes | points | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | IL spread dB | min ReZ Ω | wall s | peak RSS GB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 16424 | 21193 | 41 | 42.196 | 40.985 | 1.1419e-01 | 3.3842e-06 | 11.533 | 22.32 | 662.3 | 2.16 |
| 80 | 25704 | 32953 | 41 | 37.301 | 36.924 | 1.9242e-01 | 8.7697e-06 | 7.229 | 30.40 | 1340.5 | 3.84 |

| refinement | Δ mean point IL dB | Δ power-ratio IL dB | Δ mean V2 % | Δ mean P_load % | 5% gate |
|---|---:|---:|---:|---:|---|
| 64 → 80 | -4.895 | -4.061 | +68.51 | +159.13 | FAIL |

**Do not quote as converged.** Best available is n=80: mean point IL **37.301 dB**, power-ratio IL **36.924 dB**. The last refinement changes V2 +68.51% and P_load +159.13%, so this is a **bounded / not-converged** estimate.

## wide_5_20

| n | hex | nodes | points | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | IL spread dB | min ReZ Ω | wall s | peak RSS GB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 16424 | 21193 | 31 | 43.292 | 42.480 | 1.0784e-01 | 2.9980e-06 | 12.614 | 17.37 | 502.7 | 2.16 |
| 80 | 25704 | 32953 | 31 | 37.183 | 36.644 | 2.1613e-01 | 1.1685e-05 | 10.766 | 25.35 | 877.3 | 3.84 |

| refinement | Δ mean point IL dB | Δ power-ratio IL dB | Δ mean V2 % | Δ mean P_load % | 5% gate |
|---|---:|---:|---:|---:|---|
| 64 → 80 | -6.109 | -5.836 | +100.42 | +289.74 | FAIL |

**Do not quote as converged.** Best available is n=80: mean point IL **37.183 dB**, power-ratio IL **36.644 dB**. The last refinement changes V2 +100.42% and P_load +289.74%, so this is a **bounded / not-converged** estimate.

## Archived 9-point reference (9–11 kHz)

The new 41-point runs are sampled at the archived 9 frequencies (every fifth point). This is a like-for-like comparison against the old logs, not a new n=96 run.

| run | n | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W |
|---|---:|---:|---:|---:|---:|
| new | 64 | 42.644 | 41.231 | 1.0989e-01 | 3.1986e-06 |
| new | 80 | 37.150 | 36.763 | 1.9608e-01 | 9.1094e-06 |
| archived | 48 | 44.912 | 44.385 | 7.9973e-02 | 1.5438e-06 |
| archived | 64 | 42.644 | 41.231 | 1.0989e-01 | 3.1986e-06 |
| archived | 96 | 35.971 | 35.102 | 2.3171e-01 | 1.3392e-05 |

n=80(new) → n=96(archived): ΔIL **-1.180 dB**, Δ power-ratio IL **-1.660 dB**, ΔV2 **+18.17%**, ΔP_load **+47.01%**.

## Receiver-load sweep at n=64

Band: narrow_9_11, 5 points. Best load is by mean delivered power; IL is not the same objective as maximum power transfer.

| Z_load Ω | mean point IL dB | mean V2 V | mean P_load W | min ReZ Ω |
|---:|---:|---:|---:|---:|
| 50 | 56.929 | 3.2415e-03 | 1.2362e-07 | 22.33 |
| 200 | 50.938 | 1.2921e-02 | 4.9097e-07 | 22.34 |
| 500 | 47.099 | 3.1777e-02 | 1.1877e-06 | 22.35 |
| 1000 | 44.533 | 6.0349e-02 | 2.1419e-06 | 22.35 |
| 2200 | 42.827 | 1.0879e-01 | 3.1665e-06 | 22.33 |
| 4700 | 43.416 | 1.4840e-01 | 2.7618e-06 | 22.28 |
| 10000 | 45.764 | 1.6512e-01 | 1.6084e-06 | 22.24 |

Best mean delivered power: **2200 Ω**, P_load **3.1665e-06 W**.

## What this establishes

- A same-physics, two-mesh result set with explicit timing, memory, mesh and passivity checks.
- The band-averaged insertion loss and the mesh sensitivity are now separated from the earlier mixed 240/600 mm and 2/30 Vpp comparisons.
- The narrow-band pointwise values are not a substitute for the band average; the picket-fence/modal response is why the band is the observable.

## What it does not establish

- No dry-clamp contact model, preload, gap, roughness, or contact stiffness.
- No measured Q, d31, contact/bond properties, or bench S21.
- No KSP frame seating, tag/boss/paver path, air radiation, or full tray model.
- No claim that a coarser mesh is 'converged' merely because it is cheaper.

## Files

- `CONFIG.json` — configuration and acceptance rules
- `run_mesh.py` — reproducible runner
- `analyze.py` — this analysis
- `results/n{64,80}_{narrow_9_11,wide_5_20}.json` — full per-frequency results
- `results/summary_n{64,80}.json` — per-mesh summaries
- `logs/` — raw solver output, stderr and timing
- `convergence.csv` — machine-readable convergence table
