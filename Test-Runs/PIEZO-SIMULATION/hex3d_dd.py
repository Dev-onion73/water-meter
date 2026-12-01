#!/usr/bin/env python3
"""Quarter-symmetry 3D hexahedral piezo stack.

Geometry: PZT-1 / epoxy / 316L plate / epoxy / PZT-2, quarter sector
theta in [0, pi/2]. PZT and epoxy radius 7 mm; plate radius 25 mm; air outside
the PZT stack.

Electrical: source on PZT-1; receiver on PZT-2 with one equipotential and a
50 ohm load. The quarter-symmetry model is compared against the 2D axisymmetric
model at the 4.70 MHz coupled mode.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from axisym2d_dd import Params


# PZT-4 / Navy I
C11, C12, C13, C33, C44 = 139e9, 77.8e9, 74.3e9, 115e9, 25.6e9
E31, E33, E15 = -5.2, 15.1, 12.7
EPS11S, EPS33S = 7.1e-9, 5.3e-9


def iso3(E, nu):
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    return np.array([
        [lam + 2 * mu, lam, lam, 0, 0, 0],
        [lam, lam + 2 * mu, lam, 0, 0, 0],
        [lam, lam, lam + 2 * mu, 0, 0, 0],
        [0, 0, 0, mu, 0, 0],
        [0, 0, 0, 0, mu, 0],
        [0, 0, 0, 0, 0, mu],
    ], dtype=complex)


def C_pzt3(loss):
    C = np.zeros((6, 6), dtype=complex)
    C[0, 0] = C[1, 1] = C11
    C[2, 2] = C33
    C[0, 1] = C[1, 0] = C12
    C[0, 2] = C[2, 0] = C13
    C[1, 2] = C[2, 1] = C13
    C[3, 3] = 0.5 * (C11 - C12)
    C[4, 4] = C44
    C[5, 5] = C44
    return C * loss


def e_pzt3():
    e = np.zeros((3, 6), dtype=complex)
    # order: xx, yy, zz, xy, yz, zx; poling along z
    e[0, 5] = E15
    e[1, 4] = E15
    e[2, 0] = E31
    e[2, 1] = E31
    e[2, 2] = E33
    return e


def material3(mid, p: Params):
    if mid in (0, 4):
        return C_pzt3(1 + 1j / p.q_pzt), e_pzt3(), np.diag([EPS11S, EPS11S, EPS33S]).astype(complex) * (1 - 1j * p.tan_d), p.rho_pzt
    if mid in (1, 3):
        return iso3(p.e_ep, p.nu_ep) * (1 + 1j / p.q_ep), None, None, p.rho_ep
    if mid == 2:
        return iso3(p.e_plate, p.nu_plate) * (1 + 1j / p.q_plate), None, None, p.rho_plate
    return iso3(p.e_air, p.nu_air) * (1 + 1j / p.q_air), None, None, p.rho_air


def build_mesh(p: Params, nr_fine=20, nr_coarse=6, ntheta=4,
               nz_pzt=4, nz_ep=2, nz_plate=20, r_min=0.05e-3):
    z0 = 0.0
    z1 = p.t_pzt
    z2 = z1 + p.t_ep
    z3 = z2 + p.t_plate
    z4 = z3 + p.t_ep
    z5 = z4 + p.t_pzt
    zs = [z0]
    for a, b, n in ((z0, z1, nz_pzt), (z1, z2, nz_ep),
                    (z2, z3, nz_plate), (z3, z4, nz_ep), (z4, z5, nz_pzt)):
        zs.extend(np.linspace(a, b, n + 1)[1:])
    zs = np.array(zs)
    rs = np.concatenate([
        np.linspace(r_min, p.r_pzt, nr_fine + 1),
        np.linspace(p.r_pzt, p.r_plate, nr_coarse + 1)[1:],
    ])
    ths = np.linspace(0.0, np.pi / 2, ntheta + 1)
    nz, nth, nr = len(zs), len(ths), len(rs)
    nodes = []
    for z in zs:
        for th in ths:
            for r in rs:
                nodes.append((r * np.cos(th), r * np.sin(th), z))
    nodes = np.array(nodes)

    def idx(k, j, i):
        return (k * nth + j) * nr + i

    elems = []
    for k in range(nz - 1):
        for j in range(nth - 1):
            for i in range(nr - 1):
                n0 = idx(k, j, i)
                n1 = idx(k, j, i + 1)
                n2 = idx(k, j + 1, i + 1)
                n3 = idx(k, j + 1, i)
                n4 = idx(k + 1, j, i)
                n5 = idx(k + 1, j, i + 1)
                n6 = idx(k + 1, j + 1, i + 1)
                n7 = idx(k + 1, j + 1, i)
                elems.append((n0, n1, n2, n3, n4, n5, n6, n7))
    return nodes, elems, zs, rs, ths


def material_id3(x, y, z, p: Params):
    r = np.hypot(x, y)
    eps = 1e-12
    if z <= p.t_pzt + eps:
        return 0 if r <= p.r_pzt + eps else 5
    if z <= p.t_pzt + p.t_ep + eps:
        return 1 if r <= p.r_pzt + eps else 5
    if z <= p.t_pzt + p.t_ep + p.t_plate + eps:
        return 2
    if z <= p.t_pzt + 2 * p.t_ep + p.t_plate + eps:
        return 3 if r <= p.r_pzt + eps else 5
    return 4 if r <= p.r_pzt + eps else 5


def assemble(p: Params, nodes, elems):
    nnode = len(nodes)
    nu = 3 * nnode
    nphi1 = sum(1 for x, y, z in nodes if np.hypot(x, y) <= p.r_pzt + 1e-12 and z <= p.t_pzt + 1e-12)
    nphi2 = sum(1 for x, y, z in nodes if np.hypot(x, y) <= p.r_pzt + 1e-12 and z >= p.t_pzt + 2 * p.t_ep + p.t_plate - 1e-12)
    p1 = {}
    p2 = {}
    for i, (x, y, z) in enumerate(nodes):
        r = np.hypot(x, y)
        if r <= p.r_pzt + 1e-12 and z <= p.t_pzt + 1e-12:
            p1[i] = len(p1)
        elif r <= p.r_pzt + 1e-12 and z >= p.t_pzt + 2 * p.t_ep + p.t_plate - 1e-12:
            p2[i] = nphi1 + len(p2)
    nphi = nphi1 + nphi2

    Kuu = sp.lil_matrix((nu, nu), dtype=complex)
    M = sp.lil_matrix((nu, nu), dtype=complex)
    Kuphi = sp.lil_matrix((nu, nphi), dtype=complex)
    Kphiphi = sp.lil_matrix((nphi, nphi), dtype=complex)

    gp = 1.0 / np.sqrt(3.0)
    gps = [(a, b, c) for a in (-gp, gp) for b in (-gp, gp) for c in (-gp, gp)]
    signs = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
                      [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], dtype=float)

    for ids in elems:
        xy = nodes[list(ids)]
        xc, yc, zc = xy.mean(axis=0)
        mid = material_id3(xc, yc, zc, p)
        C, e, epsm, rho = material3(mid, p)
        for gx, gy, gz in gps:
            N = np.empty(8)
            dN = np.empty((8, 3))
            for a, (sx, sy, sz) in enumerate(signs):
                N[a] = 0.125 * (1 + sx * gx) * (1 + sy * gy) * (1 + sz * gz)
                dN[a, 0] = 0.125 * sx * (1 + sy * gy) * (1 + sz * gz)
                dN[a, 1] = 0.125 * sy * (1 + sx * gx) * (1 + sz * gz)
                dN[a, 2] = 0.125 * sz * (1 + sx * gx) * (1 + sy * gy)
            J = dN.T @ xy
            detJ = np.linalg.det(J)
            if detJ <= 0:
                continue
            grads = dN @ np.linalg.inv(J)  # (8,3)
            fac = detJ

            Bu = np.zeros((6, 24), dtype=complex)
            for a in range(8):
                dx, dy, dz = grads[a]
                Bu[0, 3 * a] = dx
                Bu[1, 3 * a + 1] = dy
                Bu[2, 3 * a + 2] = dz
                Bu[3, 3 * a] = dy
                Bu[3, 3 * a + 1] = dx
                Bu[4, 3 * a + 1] = dz
                Bu[4, 3 * a + 2] = dy
                Bu[5, 3 * a] = dz
                Bu[5, 3 * a + 2] = dx
            Nu = np.zeros((3, 24), dtype=complex)
            for a in range(8):
                Nu[0, 3 * a] = N[a]
                Nu[1, 3 * a + 1] = N[a]
                Nu[2, 3 * a + 2] = N[a]
            idx_u = np.array([3 * n + d for n in ids for d in range(3)])
            Kuu[np.ix_(idx_u, idx_u)] += fac * (Bu.T @ C @ Bu)
            M[np.ix_(idx_u, idx_u)] += fac * (rho * Nu.T @ Nu)

            if mid in (0, 4):
                pids = np.array([p1[n] if mid == 0 else p2[n] for n in ids])
                Bphi = np.zeros((3, 8), dtype=complex)
                for a in range(8):
                    Bphi[:, a] = -grads[a]
                Kuphi[np.ix_(idx_u, pids)] -= fac * (Bu.T @ e.T @ Bphi)
                Kphiphi[np.ix_(pids, pids)] += fac * (Bphi.T @ epsm @ Bphi)
    return (Kuu.tocsr(), M.tocsr(), Kuphi.tocsr(), Kphiphi.tocsr(),
            p1, p2, nphi1, nphi2)


def solve_case(p: Params, nr_fine=20, nr_coarse=6, ntheta=4,
               nz_pzt=4, nz_ep=2, nz_plate=20, r_min=0.05e-3):
    nodes, elems, zs, rs, ths = build_mesh(p, nr_fine, nr_coarse, ntheta,
                                          nz_pzt, nz_ep, nz_plate, r_min)
    Kuu, M, Kuphi, Kphiphi, p1, p2, nphi1, nphi2 = assemble(p, nodes, elems)
    nu = Kuu.shape[0]
    nphi = Kuphi.shape[1]
    w = 2 * np.pi * p.f

    fixed = {}
    z2 = p.t_pzt
    z5 = p.t_pzt + 2 * p.t_ep + p.t_plate
    z6 = z5 + p.t_pzt
    for n, d in p1.items():
        z = nodes[n, 2]
        if abs(z) < 1e-12:
            fixed[d] = 0.0
        elif abs(z - z2) < 1e-12:
            fixed[d] = p.vin
    for n, d in p2.items():
        z = nodes[n, 2]
        if abs(z - z5) < 1e-12:
            fixed[d] = 0.0
    top = [n for n in p2 if abs(nodes[n, 2] - z6) < 1e-12]
    master = p2[min(top, key=lambda n: np.hypot(nodes[n, 0], nodes[n, 1]))]
    slaves = sorted({p2[n] for n in top} - {master})

    fixed_ids = np.array(sorted(fixed), dtype=int)
    fixed_set = set(fixed_ids.tolist())
    free = np.array([i for i in range(nphi) if i not in fixed_set and i not in set(slaves) and i != master], dtype=int)
    red_ids = np.concatenate([free, [master]])
    col = {d: k for k, d in enumerate(red_ids.tolist())}
    P = sp.lil_matrix((nphi, len(red_ids)), dtype=complex)
    for k, d in enumerate(free):
        P[d, k] = 1
    P[master, col[master]] = 1
    for s in slaves:
        P[s, col[master]] = 1
    P = P.tocsr()

    Kuphi_r = Kuphi @ P
    Kphiphi_r = P.T @ Kphiphi @ P
    mcol = col[master]
    if p.z_load > 0:
        y = 1 / (1j * w * p.z_load) if abs(w) > 0 else 1 / p.z_load
        Kphiphi_r = Kphiphi_r.tolil()
        Kphiphi_r[mcol, mcol] += y
        Kphiphi_r = Kphiphi_r.tocsr()

    # Quarter-symmetry and axis constraints.
    u_fixed = []
    for i, (x, y, z) in enumerate(nodes):
        if abs(x) < 1e-12:      # theta = pi/2 plane
            u_fixed.append(3 * i)
        if abs(y) < 1e-12:      # theta = 0 plane
            u_fixed.append(3 * i + 1)
        if np.hypot(x, y) < 1e-12:  # axis
            u_fixed.extend([3 * i, 3 * i + 1])
    # one axial support near the inner radius, bottom face
    bottom = [i for i, (x, y, z) in enumerate(nodes)
              if abs(z) < 1e-12 and np.hypot(x, y) <= r_min + 1e-12]
    if bottom:
        u_fixed.append(3 * min(bottom, key=lambda i: np.hypot(nodes[i, 0], nodes[i, 1])) + 2)
    u_fixed = np.array(sorted(set(u_fixed)), dtype=int)
    u_free = np.setdiff1d(np.arange(nu), u_fixed, assume_unique=True)

    Auu = Kuu - w * w * M
    Kuphi_f = Kuphi[:, fixed_ids]
    Kphiphi_f = Kphiphi[:, fixed_ids]
    phi_fixed = np.array([fixed[i] for i in fixed_ids], dtype=complex)
    rhs_u = -(Kuphi_f @ phi_fixed)
    rhs_p = (P.T @ Kphiphi_f) @ phi_fixed
    A = sp.bmat([
        [Auu[u_free, :][:, u_free], Kuphi_r[u_free, :]],
        [Kuphi_r[u_free, :].T, -Kphiphi_r],
    ], format="csc")
    rhs = np.concatenate([rhs_u[u_free], rhs_p])
    sol = spla.spsolve(A, rhs)

    u = np.zeros(nu, dtype=complex)
    u[u_free] = sol[: len(u_free)]
    phi = np.asarray(P @ sol[len(u_free):]).ravel()
    for d, v in fixed.items():
        phi[d] = v

    res_phi = Kuphi.T @ u - Kphiphi @ phi
    source_q = -sum(res_phi[d] for d in fixed_ids if abs(fixed[d] - p.vin) < 1e-12)
    i_source = 1j * w * source_q
    v2 = phi[master]
    return dict(
        f=p.f, nr_fine=nr_fine, nr_coarse=nr_coarse, ntheta=ntheta,
        nnode=len(nodes), nphi=nphi,
        V2=float(abs(v2)), phase=float(np.angle(v2)),
        ReZ=float((p.vin / i_source).real),
        Pload=float(0.5 * abs(v2) ** 2 / p.z_load),
        max_u=float(np.max(np.abs(u))),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--f", type=float, default=4.70e6)
    ap.add_argument("--nr-fine", type=int, default=20)
    ap.add_argument("--nr-coarse", type=int, default=6)
    ap.add_argument("--ntheta", type=int, default=4)
    ap.add_argument("--nz-pzt", type=int, default=4)
    ap.add_argument("--nz-ep", type=int, default=2)
    ap.add_argument("--nz-plate", type=int, default=20)
    ap.add_argument("--r-min", type=float, default=0.05e-3)
    args = ap.parse_args()
    p = Params(f=args.f, q_pzt=100.0)
    print(json.dumps(solve_case(p, args.nr_fine, args.nr_coarse, args.ntheta,
                                args.nz_pzt, args.nz_ep, args.nz_plate,
                                args.r_min), indent=2))
