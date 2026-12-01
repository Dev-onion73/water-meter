"""tverify.py — prove the energy path is THROUGH the plate, not around it.

The mesh places TX on the bottom face and RX on the top face, but placement is
not the same as coupling: if the plate were flexing, TX energy could reach RX
laterally through plate bending even with the transducers coaxial.

Four checks, each of which would fail if the path were not through-thickness:

  1. RX responds at all with only the coaxial TX driven
     (and no other transmitter exists in the mesh).
  2. Monitor the plate: a through-thickness (quasi-static) path compresses the
     plate thickness uniformly in-phase. A lateral/bending path shows the two
     plate faces moving in ANTI-phase (thickness unchanged, curvature nonzero).
  3. Scale test: growing the plate while keeping the transducers fixed must not
     change the link if the path is local. A lateral path would change with
     plate size because the bending wave has more room.
  4. Thickness test: doubling the plate thickness must change the link if the
     path is through the thickness. A purely plate-bending path would be far
     more sensitive (stiffness goes as t^3) than a thickness-mode path.

Check 2 is the direct one. The rest are consistency tests.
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


def build(cand_key: str, n: int, L: float, T_mm: float, nz: int = 4):
    c = C.by_key(cand_key)
    hw, hc = c.plate_half_width(), c.ceramic_half_width()
    x = L / 2.0
    lid = tmesh.ThroughLid(
        L=L, T=T_mm * 1e-3, n=n, nz=nz, t_pzt=c.thickness(),
        t_brass=c.t_brass_mm * 1e-3, r_patch=hw, r_ceramic=hc,
        patch_specs=(("TX", x, x, tmesh.BOTTOM, hw),
                     ("RX", x, x, tmesh.TOP, hw)))
    return lid, tmesh.ThroughMesh(lid)


def plate_face_motion(mesh, r: dict, mask_radius_mm: float = 30.0) -> dict:
    """Compare uz on the plate's top and bottom faces on the transducer axis.

    A THROUGH-THICKNESS (compressional) path moves both faces in the SAME
    direction: the plate gets thinner and thicker, so uz_top and uz_bottom have
    the same sign.

    A LATERAL (bending) path moves them in OPPOSITE directions: the plate
    curves, so one face goes up while the other goes down and the thickness is
    unchanged.

    So the phase between the two faces is the discriminator, independent of
    amplitude.
    """
    u = r["u"]
    nodes = mesh.nodes
    cx = 0.5 * (nodes[:, 0].min() + nodes[:, 0].max())
    cy = 0.5 * (nodes[:, 1].min() + nodes[:, 1].max())
    near = (np.hypot(nodes[:, 0] - cx, nodes[:, 1] - cy)
            <= mask_radius_mm * 1e-3)

    kt, kb = mesh.k_plate_top, mesh.k_plate_bot
    nx = len(mesh.lid.ax_x.coords)
    ny = len(mesh.lid.ax_y.coords)

    def level_nodes(k):
        return np.array([mesh._index[(i, j, k)]
                         for j in range(ny) for i in range(nx)
                         if (i, j, k) in mesh._index], dtype=int)

    it = level_nodes(kt)
    ib = level_nodes(kb)
    it = it[near[it]]
    ib = ib[near[ib]]

    uz_t = complex(np.mean(u[3 * it + 2]))
    uz_b = complex(np.mean(u[3 * ib + 2]))

    # in-phase metric: cos of the angle between the two face motions
    if abs(uz_t) > 0 and abs(uz_b) > 0:
        cosphi = float((uz_t * np.conj(uz_b)).real / (abs(uz_t) * abs(uz_b)))
    else:
        cosphi = float("nan")

    return {"uz_top": abs(uz_t), "uz_bottom": abs(uz_b),
            "cos_phase": cosphi,
            "thickness_change": abs(uz_t - uz_b),
            "bending": abs(uz_t + uz_b)}


def main() -> None:
    key = sys.argv[1] if len(sys.argv) > 1 else "b35"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    f = float(sys.argv[3]) if len(sys.argv) > 3 else 10_000.0

    print(f"through-thickness verification · candidate {key} · n={n} · "
          f"f={f:.0f} Hz")
    print()

    # ---- 1. baseline: does RX respond with only the coaxial TX present?
    lid, mesh = build(key, n, 0.24, 6.0)
    bad = [c for c in mesh.check() if not c[1]]
    print("1. baseline mesh")
    print(f"   checks: {'all pass' if not bad else bad[0]}")
    print(f"   patches: {mesh.lid.names()}")
    prep = piezo3d.prepare(mesh, loss_plate=1 / 30, loss_pzt=1 / 500,
                           z_load=50.0, fix_sides="clamped")
    r = piezo3d.solve_prepared(prep, f=f, vin=1.0, z_load=50.0)
    print(f"   RX voltage at 1 V drive: {r['abs_v2']:.4e} V")
    print(f"   receivers reported     : {list(r['v2'])}")
    print(f"   -> {'RESPONDS' if r['abs_v2'] > 1e-9 else 'NO RESPONSE'}")
    base_v2 = r["abs_v2"]

    # ---- 2. the discriminator: are the two plate faces in phase?
    fm = plate_face_motion(mesh, r)
    print()
    print("2. plate face motion on the axis (the decisive test)")
    print(f"   |uz| top face   : {fm['uz_top']:.4e} m")
    print(f"   |uz| bottom face: {fm['uz_bottom']:.4e} m")
    print(f"   cos(phase)      : {fm['cos_phase']:+.3f}")
    print(f"   thickness change: {fm['thickness_change']:.4e} m")
    print(f"   bending (sum)   : {fm['bending']:.4e} m")
    if fm["cos_phase"] > 0.5:
        print("   -> IN PHASE: the plate compresses. THROUGH-THICKNESS path.")
    elif fm["cos_phase"] < -0.5:
        print("   -> ANTI-PHASE: the plate bends. LATERAL path.")
    else:
        print("   -> MIXED: neither purely thickness nor purely bending.")

    # ---- 3. plate-size scaling: local path must not care
    print()
    print("3. plate-size scaling (transducers fixed, plate grows)")
    print(f"   {'plate':>8} {'V2':>12} {'vs 240 mm':>11}")
    for L in (0.16, 0.24, 0.36):
        try:
            _l, m2 = build(key, n, L, 6.0)
            p2 = piezo3d.prepare(m2, loss_plate=1 / 30, loss_pzt=1 / 500,
                                 z_load=50.0, fix_sides="clamped")
            rr = piezo3d.solve_prepared(p2, f=f, vin=1.0, z_load=50.0)
            d = 20 * math.log10(rr["abs_v2"] / base_v2) if base_v2 > 0 else 0
            print(f"   {L*1e3:6.0f}mm {rr['abs_v2']:12.4e} {d:+10.1f} dB")
        except Exception as exc:
            print(f"   {L*1e3:6.0f}mm  failed: {type(exc).__name__}")

    # ---- 4. thickness scaling
    print()
    print("4. plate-thickness scaling")
    print(f"   {'T':>8} {'V2':>12} {'vs 6 mm':>11}")
    for T in (3.0, 6.0, 12.0):
        try:
            _l, m3 = build(key, n, 0.24, T)
            p3 = piezo3d.prepare(m3, loss_plate=1 / 30, loss_pzt=1 / 500,
                                 z_load=50.0, fix_sides="clamped")
            rr = piezo3d.solve_prepared(p3, f=f, vin=1.0, z_load=50.0)
            # compare at the SAME frequency: a through-thickness (quasi-static)
            # path should be nearly thickness independent at 10 kHz, because
            # 6 mm is 0.011 lambda
            d = 20 * math.log10(rr["abs_v2"] / base_v2) if base_v2 > 0 else 0
            print(f"   {T:6.1f}mm {rr['abs_v2']:12.4e} {d:+10.1f} dB")
        except Exception as exc:
            print(f"   {T:6.1f}mm  failed: {type(exc).__name__}")

    # ---- 5. the isolation test: shrink the plate to the transducer footprint.
    # If the link survives with almost no plate around it, the energy cannot be
    # travelling laterally, because there is nowhere to travel.
    print()
    print("5. isolation (shrink the plate until there is no room for a plate wave)")
    print(f"   transducer diameter {C.by_key(key).plate_dia_mm:.0f} mm")
    print(f"   {'plate':>8} {'plate/transducer':>17} {'V2':>12} {'vs 240 mm':>11}")
    for L in (0.036, 0.048, 0.060, 0.120, 0.240):
        try:
            _l, m5 = build(key, n, L, 6.0)
            p5 = piezo3d.prepare(m5, loss_plate=1 / 30, loss_pzt=1 / 500,
                                 z_load=50.0, fix_sides="clamped")
            rr = piezo3d.solve_prepared(p5, f=f, vin=1.0, z_load=50.0)
            d = 20 * math.log10(rr["abs_v2"] / base_v2) if base_v2 > 0 else 0
            ratio = L * 1e3 / C.by_key(key).plate_dia_mm
            print(f"   {L*1e3:6.0f}mm {ratio:16.2f}x {rr['abs_v2']:12.4e} "
                  f"{d:+10.1f} dB")
        except Exception as exc:
            print(f"   {L*1e3:6.0f}mm  failed: {type(exc).__name__} {exc}"[:70])

    print()
    print("   interpretation: a LATERAL (plate-wave) link needs many wavelengths")
    print("   of plate to propagate. Shrinking the plate to 1-2 transducer")
    print("   diameters should kill it. A THROUGH-THICKNESS link is local and")
    print("   largely unaffected.")


if __name__ == "__main__":
    main()
