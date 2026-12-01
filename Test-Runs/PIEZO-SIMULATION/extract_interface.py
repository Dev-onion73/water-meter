#!/usr/bin/env python3
"""Extract axisymmetric interface pressure from the 2D full-stack Q4 model."""

import json
import sys
import numpy as np

sys.path.insert(0, "Test-Runs/PIEZO-SIMULATION")
import axisym2d_dd as m


def metal_C(E=193e9, nu=0.28):
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    c11, c12, c44 = lam + 2 * mu, lam, mu
    return np.array([
        [c11, c12, c12, 0],
        [c12, c11, c12, 0],
        [c12, c12, c11, 0],
        [0, 0, 0, c44],
    ], dtype=complex)


def stress_points(p, nodes, elems, u, C):
    pts = []
    g = 1 / np.sqrt(3)
    gps = [(-g, -g), (g, -g), (g, g), (-g, g)]
    for ids in elems:
        n0, n1, n2, n3 = ids[:4]
        xy = nodes[[n0, n1, n2, n3]]
        rc, zc = xy[:, 0].mean(), xy[:, 1].mean()
        if m.material_id(rc, zc, p) != 2:
            continue
        r_nodes, z_nodes = xy[:, 0], xy[:, 1]
        idx = np.array([2 * n + d for n in (n0, n1, n2, n3) for d in range(2)])
        ue = u[idx]
        for gx, gy in gps:
            N = 0.25 * np.array([
                (1 - gx) * (1 - gy), (1 + gx) * (1 - gy),
                (1 + gx) * (1 + gy), (1 - gx) * (1 + gy),
            ])
            dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
            deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
            J = np.array([[dxi @ r_nodes, dxi @ z_nodes],
                          [deta @ r_nodes, deta @ z_nodes]])
            detJ = np.linalg.det(J)
            if detJ <= 0:
                continue
            grads = np.array([dxi, deta]).T @ np.linalg.inv(J)
            rq = N @ r_nodes
            Bu = np.zeros((4, 8), dtype=complex)
            for a in range(4):
                Bu[0, 2 * a] = grads[a, 0]
                Bu[1, 2 * a + 1] = grads[a, 1]
                Bu[2, 2 * a] = N[a] / rq
                Bu[3, 2 * a] = grads[a, 1]
                Bu[3, 2 * a + 1] = grads[a, 0]
            S = Bu @ ue
            T = C @ S
            pts.append((rq, N @ z_nodes, T[1]))
    return np.array(pts, dtype=complex)


def bin_pressure(pts, z_iface, rmax, nbins=24, tol=0.25e-3):
    mask = np.abs(pts[:, 1] - z_iface) <= tol
    sel = pts[mask]
    edges = np.linspace(0, rmax, nbins + 1)
    rmid, vals = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        q = sel[(sel[:, 0] >= a) & (sel[:, 0] < b)]
        if len(q):
            rmid.append(0.5 * (a + b))
            vals.append(q[:, 2].mean())
    return np.array(rmid), np.array(vals)


if __name__ == "__main__":
    p = m.Params(f=4.70e6, q_pzt=100.0, t_plate=3e-3)
    r = m.solve_case(p, 80, 40, 8, 2, 80, return_fields=True)
    nodes, elems, u = r["_nodes"], r["_elems"], r["_u"]
    C = metal_C()
    pts = stress_points(p, nodes, elems, u, C)
    z3 = p.t_pzt + p.t_ep
    z4 = z3 + p.t_plate
    rb, pb = bin_pressure(pts, z3, p.r_pzt)
    rt, pt = bin_pressure(pts, z4, p.r_pzt)
    print("bottom", len(rb), np.abs(pb).max() if len(pb) else None)
    print("top", len(rt), np.abs(pt).max() if len(pt) else None)
    np.savetxt("Test-Runs/PIEZO-SIMULATION/results/interface_bottom.csv",
               np.column_stack([rb, pb.real, pb.imag]), delimiter=",", header="r,p_re,p_im")
    np.savetxt("Test-Runs/PIEZO-SIMULATION/results/interface_top.csv",
               np.column_stack([rt, pt.real, pt.imag]), delimiter=",", header="r,p_re,p_im")
    print(json.dumps({"V2": abs(r["v2"]), "P_load": r["p_load"], "Zin": str(r["z_source"])}))
