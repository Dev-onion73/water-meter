"""tenergychain.py — system-level loss accounting, beyond the two elements.

The elements themselves impose ~15 dB of transducer conversion. Everything else
is system design. This module traces the energy from the electrical terminal to
the receiver load, so each remaining loss can be attributed rather than guessed.

Chain measured here
-------------------
  apparent (VA)  ->  real absorbed (W)  ->  mechanical work in the stack
                 ->  delivered to the plate  ->  reaching the RX footprint
                 ->  delivered to the load

The FEM gives us u and phi, so we can integrate strain energy per material
region. That answers a question arithmetic cannot: is the missing energy
(a) never converted from electrical, (b) converted but left behind in the
transmitter, or (c) launched into the plate but missed the receiver?

Each of those has a different remedy:

  (a) matching network / resonant drive      -> system design
  (b) backing layer / clamp / element choice -> element choice
  (c) aperture, array, plate geometry        -> layout
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
import candidates as C
import piezo3d
import tmesh

RESULTS = Path(__file__).resolve().parent.parent / "results"


def run(key: str = "b35", n: int = 48, f: float = 10_000.0,
        q: float = 30.0, z_load: float = 2200.0, plate_mm: float = 240.0,
        T_mm: float = 6.0) -> dict:
    c = C.by_key(key)
    hw, hc = c.plate_half_width(), c.ceramic_half_width()
    L = plate_mm * 1e-3
    x = L / 2.0
    lid = tmesh.ThroughLid(
        L=L, T=T_mm * 1e-3, n=n, nz=4, t_pzt=c.thickness(),
        t_brass=c.t_brass_mm * 1e-3, r_patch=hw, r_ceramic=hc,
        patch_specs=(("TX", x, x, tmesh.BOTTOM, hw),
                     ("RX", x, x, tmesh.TOP, hw)))
    mesh = tmesh.ThroughMesh(lid)
    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=z_load, fix_sides="clamped")
    r = piezo3d.solve_prepared(prep, f=f, vin=1.0, z_load=z_load)

    u = r["u"]
    nodes = mesh.nodes
    regs = mesh.regions
    hexes = mesh.hexes

    # strain energy per element, Re(u* K u) evaluated elementwise. The stiffness
    # is frequency independent for the elastic part, so this is the same matrix
    # used in the solve.
    energies = np.zeros(len(hexes))
    for e, (ela, reg) in enumerate(zip(hexes, regs)):
        if reg == tmesh.PLATE:
            mat = piezo3d.iso(193e9, 0.28, 8000.0, 1.0 / q)
        elif reg == tmesh.BRASS:
            mat = piezo3d.brass(loss=1.0 / 500)
        else:
            mat = piezo3d.pzt4(loss=1.0 / 500)
        idxu = np.array([3 * nd + d for nd in ela for d in range(3)])
        ue = u[idxu]
        K = np.zeros((24, 24), complex)
        xyz = nodes[ela]
        for N, dN in piezo3d.gp_data():
            J = dN.T @ xyz
            detJ = abs(float(np.linalg.det(J)))
            grads = dN @ np.linalg.inv(J)
            Bu = piezo3d.Bu_matrix(grads)
            K += detJ * (Bu.T @ mat.C @ Bu)
        energies[e] = float(np.real(np.conj(ue) @ K @ ue)) / 2.0

    # spatial split: within the transducer footprint vs out in the plate
    centres = nodes[hexes].mean(axis=1)
    cx = cy = L / 2.0
    in_tx = np.hypot(centres[:, 0] - cx, centres[:, 1] - cy) <= hc * 1.35
    plate = (regs == tmesh.PLATE)
    bender = (regs == tmesh.PZT) | (regs == tmesh.BRASS)

    e_total = energies.sum()
    out = {
        "key": key, "f": f, "n": n, "q": q, "z_load": z_load,
        "v2": float(r["abs_v2"]),
        "p_load": float(r["p_load_total"]),
        "p_in_apparent": float(0.5 * abs(r["i_source"])),
        "re_zin": float(r["re_zin"]),
        "abs_zin": float(abs(r["zin"])),
        "phase_deg": float(np.degrees(np.angle(r["zin"]))),
        "e_strain_total": float(e_total),
        "e_in_plate": float(energies[plate].sum()),
        "e_in_bender": float(energies[bender].sum()),
        "e_near_axis": float(energies[in_tx].sum()),
        "e_far_from_axis": float(energies[~in_tx].sum()),
        "frac_plate": float(energies[plate].sum() / e_total) if e_total else 0,
        "frac_bender": float(energies[bender].sum() / e_total) if e_total else 0,
        "frac_near": float(energies[in_tx].sum() / e_total) if e_total else 0,
    }

    # ------- system-level ratios -------------------------------------------------
    p_app = out["p_in_apparent"]
    p_real = p_app * abs(math.cos(math.radians(out["phase_deg"])))
    out["p_real"] = p_real
    out["loss_reactive_db"] = (10 * math.log10(p_app / p_real)
                               if p_real > 0 else float("inf"))
    out["loss_convert_db"] = (10 * math.log10(p_real / out["p_load"])
                              if out["p_load"] > 0 else float("inf"))
    out["loss_total_db"] = (10 * math.log10(p_app / out["p_load"])
                            if out["p_load"] > 0 else float("inf"))
    return out


def main() -> None:
    res = []
    for key in ("b35", "b15"):
        res.append(run(key))
    print("=" * 78)
    print(" SYSTEM-LEVEL ENERGY CHAIN")
    print("=" * 78)
    for r in res:
        print()
        print(f" candidate {r['key']}  f={r['f']:.0f} Hz  n={r['n']}  "
              f"Z_load={r['z_load']:.0f}")
        print(f"   apparent power    : {r['p_in_apparent']:.4e} VA")
        print(f"   real absorbed     : {r['p_real']:.4e} W   "
              f"(-{r['loss_reactive_db']:.1f} dB reactive)")
        print(f"   delivered to load : {r['p_load']:.4e} W   "
              f"(-{r['loss_convert_db']:.1f} dB conversion)")
        print(f"   total IL          : {r['loss_total_db']:.1f} dB")
        print()
        print(f"   strain energy split:")
        print(f"     in the bender   : {r['frac_bender']*100:5.1f} %")
        print(f"     in the plate    : {r['frac_plate']*100:5.1f} %")
        print(f"     within 1.35*r_e : {r['frac_near']*100:5.1f} %")
        print(f"     spread outside  : {100-r['frac_near']*100:5.1f} %")

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "tenergychain.json").write_text(json.dumps(res, indent=2))
    print()
    print("wrote results/tenergychain.json")


if __name__ == "__main__":
    main()
