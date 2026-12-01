#!/usr/bin/env python3
"""one_point.py — run exactly ONE configuration and write JSON.

Every solve gets its own process so that a memory blow-up exits with a code
instead of taking the session down. The address space is capped with RLIMIT_AS
before the solve starts, so SuperLU raises MemoryError rather than invoking the
OOM killer on something else.

Output is a single JSON object on stdout, preceded by a marker line so the
driver can find it even if the solver prints warnings.

Usage
    python3 one_point.py --n 60 --nz 2 --q 30 --f 10000
    python3 one_point.py --n 60 --nz 2 --q 30 --band 9500 10500 11
"""

from __future__ import annotations

import argparse
import json
import math
import resource
import sys
import traceback

import numpy as np


def cap_memory(gb: float) -> None:
    """Refuse to use more than `gb` of address space."""
    if gb <= 0:
        return
    limit = int(gb * 1024 ** 3)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--nz", type=int, default=4,
                    help="elements through the plate. nz=2 is measured "
                         "+34.4%% wrong in V2; 4 is the first usable value and "
                         "4->6 moves only 5.3%%")
    ap.add_argument("--nzb", type=int, default=1)
    ap.add_argument("--nb", type=int, default=0)
    ap.add_argument("--q", type=float, default=30.0,
                    help="measured Q of the ASSEMBLED part; applied to the plate, "
                         "which dominates (see --q-buzzer)")
    ap.add_argument("--q-buzzer", type=float, default=500.0,
                    help="Q of the PZT/brass itself. The plate loss dominates the "
                         "response (10 dB difference measured), so --q sets the "
                         "plate and this stays at the material value unless you "
                         "have a reason to change it")
    ap.add_argument("--z-load", type=float, default=50.0)
    ap.add_argument("--vin", type=float, default=1.0)
    ap.add_argument("--f", type=float, default=10e3)
    ap.add_argument("--band", type=float, nargs=3, metavar=("LO", "HI", "NPTS"),
                    default=None)
    ap.add_argument("--mem-gb", type=float, default=9.0)
    ap.add_argument("--tag", default="")
    ap.add_argument("--layout", default="pair")
    ap.add_argument("--patch-mm", type=float, default=None)
    ap.add_argument("--support", default="clamped",
                    choices=["clamped", "free", "rim"])
    ap.add_argument("--t-pzt-mm", type=float, default=None,
                    help="ceramic thickness; can be derived from datasheet C and element diameter")
    ap.add_argument("--candidate", default=None)
    args = ap.parse_args()

    cap_memory(args.mem_gb)

    import hexmesh
    import piezo3d

    out: dict = {
        "tag": args.tag, "n": args.n, "nz": args.nz, "nzb": args.nzb,
        "q": args.q, "z_load": args.z_load, "vin": args.vin,
        "mem_cap_gb": args.mem_gb,
    }
    try:
        import candidates as C
        lay = C.layout(args.layout)
        array = lay.as_tuple()
        r_patch = 0.01
        if args.patch_mm:
            r_patch = 0.5 * args.patch_mm * 1e-3
        elif args.candidate:
            r_patch = C.by_key(args.candidate).half_width()
        t_pzt = 0.5e-3
        if args.t_pzt_mm:
            t_pzt = args.t_pzt_mm * 1e-3
        elif args.candidate:
            t_pzt = C.by_key(args.candidate).thickness()
        lid = hexmesh.Lid(n=args.n, nz=args.nz, nzb=args.nzb, nb=args.nb,
                          array=array, r_patch=r_patch, t_pzt=t_pzt)
        mesh = hexmesh.HexMesh(lid)
        checks = mesh.check()
        out["mesh_checks"] = [{"name": c[0], "pass": bool(c[1]), "detail": c[2]}
                              for c in checks]
        out["mesh_ok"] = all(c[1] for c in checks)
        out["dof_u"] = 3 * len(mesh.nodes)
        out["nhex"] = len(mesh.hexes)
        out["patch_mm"] = 2 * lid.ab * 1e3
        out["t_pzt_mm"] = lid.t_pzt * 1e3
        out["layout"] = args.layout
        out["candidate"] = args.candidate
        out["patch_names"] = [p[0] for p in lid.patches()]
        out["h_over_T"] = lid.h / lid.T
        out["thickness_tag"] = lid.thickness_tag
        out["material_tag"] = lid.material_tag

        # The plate loss dominates: putting Q=30 in the plate only reproduces
        # the "both" result to 0.1 dB, whereas putting it in the buzzer only is
        # 10 dB optimistic. So a measured assembled Q belongs on the plate.
        loss_plate = 1.0 / args.q
        loss_buzz = 1.0 / args.q_buzzer
        prep = piezo3d.prepare(mesh, loss_plate=loss_plate, loss_pzt=loss_buzz,
                               z_load=args.z_load, fix_sides=args.support)

        if args.band is None:
            freqs = [args.f]
        else:
            lo, hi, npts = args.band
            freqs = list(np.linspace(lo, hi, int(npts)))

        rows = []
        for f in freqs:
            r = piezo3d.solve_prepared(prep, f=float(f), vin=args.vin,
                                       z_load=args.z_load)
            pin = 0.5 * args.vin * abs(r["i_source"])
            il = (10 * math.log10(pin / r["p_load"])
                  if r["p_load"] > 0 and pin > 0 else float("inf"))
            rows.append({
                "f": float(f), "abs_v2": r["abs_v2"], "re_zin": r["re_zin"],
                "p_load": r["p_load"], "p_in": pin, "il_db": il,
                "v2_all": r.get("v2_all", {}),
                "p_load_all": r.get("p_load_all", {}),
                "p_load_total": r.get("p_load_total", r["p_load"]),
            })
        out["rows"] = rows

        v2 = np.array([x["abs_v2"] for x in rows])
        pl = np.array([x["p_load"] for x in rows])
        il = np.array([x["il_db"] for x in rows if np.isfinite(x["il_db"])])
        out["v2_mean"] = float(v2.mean())
        out["v2_min"] = float(v2.min())
        out["v2_max"] = float(v2.max())
        out["p_load_mean"] = float(pl.mean())
        ptt = np.array([x.get("p_load_total", x["p_load"]) for x in rows])
        out["p_load_total_mean"] = float(ptt.mean())
        out["receivers"] = [k for k in rows[0].get("v2_all", {})]
        out["il_mean"] = float(il.mean()) if len(il) else None
        out["il_min"] = float(il.min()) if len(il) else None
        out["il_max"] = float(il.max()) if len(il) else None
        out["re_zin_min"] = float(min(x["re_zin"] for x in rows))
        out["ok"] = True
    except MemoryError:
        out["ok"] = False
        out["error"] = "MemoryError (address-space cap hit)"
    except Exception as exc:
        out["ok"] = False
        out["error"] = f"{type(exc).__name__}: {exc}"
        out["traceback"] = traceback.format_exc()[-1200:]

    out["peak_rss_gb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    print("RESULT_JSON")
    print(json.dumps(out, default=str))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
