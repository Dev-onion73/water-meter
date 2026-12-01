#!/usr/bin/env python3
"""tpoint.py — ONE single-element through-thickness configuration, as JSON.

The through-thickness counterpart of one_point.py. Geometry is a single coaxial
pair: one transducer on the bottom face, one on the top face, 6 mm of steel
between them, aligned on the same (x, y).

Isolation: runs in its own process with a capped address space, so a memory
blow-up exits with a code instead of taking the session down.

Output is one JSON object on stdout, preceded by a RESULT_JSON marker line.

Usage
    python3 tpoint.py --candidate b35 --n 48 --band 5000 20000 9
    python3 tpoint.py --patch-mm 35 --t-pzt-mm 0.69 --n 48 --f 10000
    python3 tpoint.py --list
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import resource
import sys
import time
import traceback

import numpy as np


def cap_memory(gb: float) -> None:
    if gb <= 0:
        return
    limit = int(gb * 1024 ** 3)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=None,
                    help="key from candidates.py (b15, b20, b35); overrides "
                         "--patch-mm/--t-pzt-mm")
    ap.add_argument("--list", action="store_true", help="list candidates and exit")
    ap.add_argument("--patch-mm", type=float, default=35.0,
                    help="brass base plate diameter [mm]")
    ap.add_argument("--cer-mm", type=float, default=None,
                    help="active ceramic element diameter [mm]; default = plate. "
                         "The model now represents a smaller ceramic on a larger "
                         "brass plate, so pass the datasheet element diameter")
    ap.add_argument("--t-pzt-mm", type=float, default=0.69)
    ap.add_argument("--t-brass-mm", type=float, default=0.42)
    ap.add_argument("--plate-mm", type=float, default=240.0,
                    help="plate side [mm]. Should exceed the patch by enough that "
                         "the clamped edge does not dominate the local field")
    ap.add_argument("--plate-t-mm", type=float, default=6.0)
    ap.add_argument("--t-contact-um", type=float, default=0.0,
                    help="contact-layer thickness between brass and steel; "
                         "0 preserves the perfect-bond mesh")
    ap.add_argument("--contact-e-gpa", type=float, default=1.0,
                    help="effective contact-layer modulus [GPa]")
    ap.add_argument("--contact-nu", type=float, default=0.30)
    ap.add_argument("--contact-rho", type=float, default=8000.0)
    ap.add_argument("--contact-loss", type=float, default=0.02)
    ap.add_argument("--n", type=int, default=48,
                    help="48 is the working default. The through-thickness "
                         "response is NOT mesh-converged (n=36..80 spans 1.4 dB "
                         "on the wide band, 6.5 dB on a narrow one)")
    ap.add_argument("--nz", type=int, default=4)
    ap.add_argument("--q", type=float, default=30.0,
                    help="Q of the ASSEMBLED plate; measured to dominate the "
                         "response (see --q-buzzer)")
    ap.add_argument("--q-buzzer", type=float, default=500.0)
    ap.add_argument("--z-load", type=float, default=2200.0,
                    help="receiver load. MEASURED OPTIMUM for b35 is 2200 ohm "
                         "against |Z| = 2429 ohm; the old 50 ohm default threw "
                         "away 13.1 dB. Optimum varies with candidate, so sweep "
                         "it before quoting an absolute number")
    ap.add_argument("--vin", type=float, default=1.0)
    ap.add_argument("--f", type=float, default=10e3)
    ap.add_argument("--band", type=float, nargs=3, metavar=("LO", "HI", "NPTS"),
                    default=None)
    ap.add_argument("--wide", type=int, default=0, metavar="NPTS",
                    help="band-average over the candidate's WIDE band (measured "
                         "4.6x tighter across meshes than a 1 kHz window). Use "
                         "this for any number you intend to quote")
    ap.add_argument("--support", default="clamped",
                    choices=["clamped", "rim", "free"])
    ap.add_argument("--mem-gb", type=float, default=9.0)
    ap.add_argument("--tag", default="")
    ap.add_argument("--progress-file", default=None,
                    help="optional JSONL path; one line is appended after each frequency")
    args = ap.parse_args()

    import candidates as C
    if args.list:
        for k, c in sorted(C.BUZZERS.items()):
            print(f"  {k:5s}  plate {c.plate_dia_mm:4.0f} mm  "
                  f"elem {c.element_dia_mm:4.0f} mm  "
                  f"t_pzt {c.t_pzt_mm():.3f} mm  "
                  f"f {c.f_res_hz/1e3:.1f} kHz  {c.label}")
        return 0

    cap_memory(args.mem_gb)

    import piezo3d
    import tmesh

    patch_mm = args.patch_mm
    cer_mm = args.cer_mm if args.cer_mm else args.patch_mm
    t_pzt_mm = args.t_pzt_mm
    if args.candidate:
        c = C.by_key(args.candidate)
        patch_mm = c.plate_dia_mm
        cer_mm = c.element_dia_mm
        t_pzt_mm = c.t_pzt_mm()          # derived from C and element area

    hw = patch_mm / 2000.0
    hc = cer_mm / 2000.0
    plate = args.plate_mm * 1e-3
    if 2 * hw > plate:
        print(json.dumps({"ok": False,
                          "error": f"patch {patch_mm} mm does not fit on a "
                                   f"{args.plate_mm} mm plate"}))
        return 2

    specs = (("TX", plate / 2.0, plate / 2.0, tmesh.BOTTOM, hw),
             ("RX", plate / 2.0, plate / 2.0, tmesh.TOP, hw))
    t_contact = args.t_contact_um * 1e-6
    contact_mat = (piezo3d.iso(args.contact_e_gpa * 1e9, args.contact_nu,
                               args.contact_rho, args.contact_loss)
                   if t_contact > 0.0 else None)
    lid = tmesh.ThroughLid(L=plate, T=args.plate_t_mm * 1e-3, n=args.n,
                           nz=args.nz, t_pzt=t_pzt_mm * 1e-3,
                           t_brass=args.t_brass_mm * 1e-3, r_patch=hw,
                           r_ceramic=hc, t_contact=t_contact,
                           patch_specs=specs)
    mesh = tmesh.ThroughMesh(lid)

    checks = mesh.check()
    ok_mesh = all(c[1] for c in checks)
    base = {
        "tag": args.tag, "candidate": args.candidate,
        "n": args.n, "nz": args.nz, "q": args.q,
        "patch_mm": patch_mm, "cer_mm": cer_mm, "t_pzt_mm": t_pzt_mm,
        "area_ratio": (patch_mm / cer_mm) ** 2,
        "t_brass_mm": args.t_brass_mm, "plate_mm": args.plate_mm,
        "plate_t_mm": args.plate_t_mm,
        "contact": ("perfect-bond" if t_contact <= 0.0 else "layer"),
        "t_contact_um": args.t_contact_um,
        "contact_e_gpa": args.contact_e_gpa,
        "contact_nu": args.contact_nu,
        "contact_rho": args.contact_rho,
        "contact_loss": args.contact_loss,
        "z_load": args.z_load, "vin": args.vin, "support": args.support,
        "nhex": len(mesh.hexes), "nv": len(mesh.nodes),
        "dof_u": 3 * len(mesh.nodes),
        "thickness_tag": lid.thickness_tag,
        "material_tag": lid.material_tag,
        "geometry": "coaxial through-thickness",
        "mesh_checks": [{"name": n, "pass": bool(p), "detail": d}
                        for n, p, d in checks],
        "mesh_ok": ok_mesh,
    }
    if not ok_mesh:
        print(json.dumps({**base, "ok": False,
                          "error": "mesh checks failed"}))
        return 2

    prep = piezo3d.prepare(mesh, loss_plate=1.0 / args.q,
                           loss_pzt=1.0 / args.q_buzzer,
                           z_load=args.z_load,
                           fix_sides=args.support,
                           contact=contact_mat)

    if args.band:
        lo, hi, npts = args.band
        freqs = np.linspace(lo, hi, int(npts))
    elif args.wide:
        c = C.by_key(args.candidate) if args.candidate else None
        if c is None:
            lo, hi = 5000.0, 20000.0
        else:
            lo, hi = c.wide_band()
        freqs = np.linspace(lo, hi, args.wide)
    else:
        freqs = np.array([args.f])

    progress_path = pathlib.Path(args.progress_file) if args.progress_file else None
    if progress_path:
        progress_path.parent.mkdir(parents=True, exist_ok=True)
        progress_path.write_text("")
        with progress_path.open("a") as pf:
            pf.write(json.dumps({
                "event": "start", "tag": args.tag, "n": args.n,
                "plate_mm": args.plate_mm, "z_load": args.z_load,
                "points": len(freqs), "started_unix": time.time(),
            }) + "\n")

    rows = []
    for i, f in enumerate(freqs):
        r = piezo3d.solve_prepared(prep, f=float(f), vin=args.vin,
                                   z_load=args.z_load)
        p_in = 0.5 * args.vin * abs(r["i_source"])
        pl = r["p_load_total"]
        row = {
            "f": float(f),
            "abs_v2": float(r["abs_v2"]),
            "p_load": float(pl),
            "p_in": float(p_in),
            "il_db": (10 * math.log10(p_in / pl)
                      if pl > 0 and p_in > 0 else float("inf")),
            "re_zin": float(r["re_zin"]),
            "abs_zin": float(abs(r["zin"])),
            "phase_deg": float(np.degrees(np.angle(r["zin"]))),
        }
        rows.append(row)
        if progress_path:
            with progress_path.open("a") as pf:
                pf.write(json.dumps({
                    "event": "point", "i": i + 1, "points": len(freqs),
                    "f": float(f), "il_db": row["il_db"],
                    "abs_v2": row["abs_v2"], "p_load": row["p_load"],
                    "re_zin": row["re_zin"], "elapsed_unix": time.time(),
                }) + "\n")

    v2 = np.array([x["abs_v2"] for x in rows])
    pl = np.array([x["p_load"] for x in rows])
    ils = np.array([x["il_db"] for x in rows if np.isfinite(x["il_db"])])

    out = {
        **base, "ok": True,
        "rows": rows,
        "v2_mean": float(v2.mean()),
        "v2_min": float(v2.min()), "v2_max": float(v2.max()),
        "p_load_mean": float(pl.mean()),
        "il_mean": float(ils.mean()) if len(ils) else float("inf"),
        "il_min": float(ils.min()) if len(ils) else float("inf"),
        "il_max": float(ils.max()) if len(ils) else float("inf"),
        "re_zin_min": float(min(x["re_zin"] for x in rows)),
        "abs_zin_mean": float(np.mean([x["abs_zin"] for x in rows])),
        "phase_deg_mean": float(np.mean([x["phase_deg"] for x in rows])),
    }
    print("RESULT_JSON")
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except MemoryError:
        print(json.dumps({"ok": False, "error": "MemoryError (cap hit)"}))
        sys.exit(3)
    except Exception:
        print(json.dumps({"ok": False, "error": traceback.format_exc()[-1500:]}))
        sys.exit(4)
