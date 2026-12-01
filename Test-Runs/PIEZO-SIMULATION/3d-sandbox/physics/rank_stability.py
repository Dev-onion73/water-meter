"""rank_stability.py — does the candidate/layout RANKING survive refinement?

The absolute insertion loss is not mesh-converged (n=40/60/80 gave 63.9 / 58.3 /
55.8 dB). The question that actually decides whether this sandbox is usable for
a TRL-2 concept paper is different: do the RELATIVE comparisons hold?

If every candidate shifts by the same amount when the mesh is refined, the
ranking is robust even though the absolute number is not, and a design-space
conclusion can be drawn. If the shifts are different, the ranking is an artifact
of the mesh and nothing can be concluded.

Method: run the same candidates and layouts at two mesh densities and report
both the absolute shift and whether the ordering is preserved.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
import candidates as C
import hexmesh
import piezo3d

RESULTS = Path(__file__).resolve().parent.parent / "results"
BAND = (9500.0, 10500.0, 9)


def band_mean(n: int, layout: str, patch_mm: float, q: float = 30.0,
              t_pzt_mm: float = 0.69) -> dict:
    """Band-averaged IL for one configuration at one mesh density."""
    lay = C.layout(layout)
    # r_patch is a property of the Lid (all patches share one footprint size),
    # so it must be passed there rather than per entry.
    entries = []
    for name, x_mm, y_mm in lay.entries:
        entries.append((name, x_mm * 1e-3, y_mm * 1e-3))
    lid = hexmesh.Lid(n=n, nz=4, t_pzt=t_pzt_mm * 1e-3,
                      r_patch=patch_mm / 2000.0, array=tuple(entries))
    mesh = hexmesh.HexMesh(lid)
    bad = [c for c in mesh.check() if not c[1]]
    if bad:
        return {"ok": False, "error": bad[0][0], "layout": layout, "n": n}

    prep = piezo3d.prepare(mesh, loss_plate=1.0 / q, loss_pzt=1.0 / 500,
                           z_load=50.0, fix_sides="clamped")
    lo, hi, npts = BAND
    v2s, pls, pins = [], [], []
    for f in np.linspace(lo, hi, npts):
        r = piezo3d.solve_prepared(prep, f=float(f), vin=1.0, z_load=50.0)
        v2s.append(r["abs_v2"])
        pls.append(r["p_load_total"])
        pins.append(0.5 * abs(r["i_source"]))

    v2 = float(np.mean(v2s))
    pl = float(np.mean(pls))
    pin = float(np.mean(pins))
    il = 10 * math.log10(pin / pl) if pl > 0 and pin > 0 else float("inf")
    return {"ok": True, "n": n, "layout": layout, "patch_mm": patch_mm,
            "v2_mean": v2, "p_load_mean": pl, "il_mean": il,
            "nhex": len(mesh.hexes)}


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    out = []

    # --- candidates, same layout, two meshes
    print("=== candidates (pair layout, 35 mm-equivalent positions) ===")
    print(f"  {'key':>5} {'patch':>6} {'n=40 IL':>9} {'n=60 IL':>9} {'shift':>8}")
    cands = {}
    for key in ("b15", "b20", "b35"):
        c = C.ALL[key]
        patch = c.patch_side_mm
        tz = c.t_pzt_mm
        a = band_mean(40, "pair", patch, t_pzt_mm=tz)
        b = band_mean(60, "pair", patch, t_pzt_mm=tz)
        if not (a.get("ok") and b.get("ok")):
            print(f"  {key:>5}   FAILED {a.get('error') or b.get('error')}")
            continue
        shift = b["il_mean"] - a["il_mean"]
        cands[key] = (a, b, shift)
        out += [a, b]
        print(f"  {key:>5} {patch:6.0f} {a['il_mean']:9.1f} {b['il_mean']:9.1f} "
              f"{shift:+8.1f}")

    if len(cands) >= 2:
        order40 = [k for k, _ in sorted(cands.items(), key=lambda kv: kv[1][0]["il_mean"])]
        order60 = [k for k, _ in sorted(cands.items(), key=lambda kv: kv[1][1]["il_mean"])]
        shifts = [v[2] for v in cands.values()]
        print()
        print(f"  ranking at n=40 : {' < '.join(order40)}")
        print(f"  ranking at n=60 : {' < '.join(order60)}")
        print(f"  ORDER PRESERVED : {order40 == order60}")
        print(f"  shift spread    : {max(shifts)-min(shifts):.1f} dB "
              f"(0 = ranking perfectly robust)")

    # --- layouts at fixed 20 mm patch
    print()
    print("=== layouts (20 mm patches) ===")
    print(f"  {'layout':>14} {'n=40 IL':>9} {'n=60 IL':>9} {'shift':>8}")
    lays = {}
    for key in ("pair", "pair_close", "pair_wide", "line_1x4"):
        a = band_mean(40, key, 20.0)
        b = band_mean(60, key, 20.0)
        if not (a.get("ok") and b.get("ok")):
            print(f"  {key:>14}   FAILED {a.get('error') or b.get('error')}")
            continue
        shift = b["il_mean"] - a["il_mean"]
        lays[key] = (a, b, shift)
        out += [a, b]
        print(f"  {key:>14} {a['il_mean']:9.1f} {b['il_mean']:9.1f} {shift:+8.1f}")

    if len(lays) >= 2:
        o40 = [k for k, _ in sorted(lays.items(), key=lambda kv: kv[1][0]["il_mean"])]
        o60 = [k for k, _ in sorted(lays.items(), key=lambda kv: kv[1][1]["il_mean"])]
        shifts = [v[2] for v in lays.values()]
        print()
        print(f"  ranking at n=40 : {' < '.join(o40)}")
        print(f"  ranking at n=60 : {' < '.join(o60)}")
        print(f"  ORDER PRESERVED : {o40 == o60}")
        print(f"  shift spread    : {max(shifts)-min(shifts):.1f} dB")

    (RESULTS / "rank_stability.json").write_text(json.dumps(out, indent=2))
    print("\nwrote results/rank_stability.json")


if __name__ == "__main__":
    main()
