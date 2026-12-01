#!/usr/bin/env python3
"""Single PZT-4 disc, 2D axisymmetric Q4, exact electrode voltages.

This is the component-validation case against FreeFEM's P1 single-PZT model.
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from axisym2d_dd import (
    C_pzt, e_matrix, eps_matrix, Params,
)


def build_mesh(R=7e-3, t=0.4e-3, nr=60, nz=8):
    rs = np.linspace(0.0, R, nr + 1)
    zs = np.linspace(0.0, t, nz + 1)
    nodes = np.array([(r, z) for z in zs for r in rs], dtype=float)
    elems = []
    for j in range(nz):
        for i in range(nr):
            n0 = j * (nr + 1) + i
            elems.append((n0, n0 + 1, n0 + nr + 2, n0 + nr + 1))
    return nodes, elems


def assemble(nodes, elems, f, q=500.0, tan_d=0.006):
    nnode = len(nodes)
    nu = 2 * nnode
    nphi = nnode
    C = C_pzt(1.0 + 1j / q)
    e = e_matrix()
    epsm = eps_matrix(1.0 - 1j * tan_d)
    Kuu = sp.lil_matrix((nu, nu), dtype=complex)
    M = sp.lil_matrix((nu, nu), dtype=complex)
    Kuphi = sp.lil_matrix((nu, nphi), dtype=complex)
    Kphiphi = sp.lil_matrix((nphi, nphi), dtype=complex)

    g = 1.0 / np.sqrt(3.0)
    gps = [(-g, -g), (g, -g), (g, g), (-g, g)]
    for (n0, n1, n2, n3) in elems:
        ids = [n0, n1, n2, n3]
        xy = nodes[ids]
        r_nodes, z_nodes = xy[:, 0], xy[:, 1]
        for gx, gy in gps:
            N = 0.25 * np.array([
                (1 - gx) * (1 - gy), (1 + gx) * (1 - gy),
                (1 + gx) * (1 + gy), (1 - gx) * (1 + gy),
            ])
            dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
            deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
            J = np.array([
                [dxi @ r_nodes, dxi @ z_nodes],
                [deta @ r_nodes, deta @ z_nodes],
            ])
            detJ = np.linalg.det(J)
            if detJ <= 0:
                continue
            grads = np.array([dxi, deta]).T @ np.linalg.inv(J)
            rq = N @ r_nodes
            if rq <= 0:
                continue
            fac = 2 * np.pi * rq * detJ

            Bu = np.zeros((4, 8), dtype=complex)
            for a in range(4):
                Bu[0, 2 * a] = grads[a, 0]
                Bu[1, 2 * a + 1] = grads[a, 1]
                Bu[2, 2 * a] = N[a] / rq
                Bu[3, 2 * a] = grads[a, 1]
                Bu[3, 2 * a + 1] = grads[a, 0]
            Nu = np.zeros((2, 8), dtype=complex)
            for a in range(4):
                Nu[0, 2 * a] = N[a]
                Nu[1, 2 * a + 1] = N[a]
            Bphi = np.zeros((2, 4), dtype=complex)
            for a in range(4):
                Bphi[0, a] = -grads[a, 0]
                Bphi[1, a] = -grads[a, 1]

            idx_u = []
            for i in ids:
                idx_u.extend([2 * i, 2 * i + 1])
            idx_u = np.array(idx_u)
            pids = np.array(ids)
            Kuu[np.ix_(idx_u, idx_u)] += fac * (Bu.T @ C @ Bu)
            M[np.ix_(idx_u, idx_u)] += fac * (7600.0 * Nu.T @ Nu)
            Kuphi[np.ix_(idx_u, pids)] -= fac * (Bu.T @ e.T @ Bphi)
            Kphiphi[np.ix_(pids, pids)] += fac * (Bphi.T @ epsm @ Bphi)
    return Kuu.tocsr(), M.tocsr(), Kuphi.tocsr(), Kphiphi.tocsr()


def solve(nodes, elems, f=5.28e6, q=500.0, tan_d=0.006):
    Kuu, M, Kuphi, Kphiphi = assemble(nodes, elems, f, q=q, tan_d=tan_d)
    nu = Kuu.shape[0]
    nphi = Kuphi.shape[1]
    w = 2 * np.pi * f

    # bottom phi=0, top phi=1; no load (free PZT)
    fixed = {}
    for i, (r, z) in enumerate(nodes):
        if abs(z) < 1e-14:
            fixed[i] = 0.0
        elif abs(z - 0.4e-3) < 1e-14:
            fixed[i] = 1.0
    fixed_ids = np.array(sorted(fixed), dtype=int)
    free_p = np.setdiff1d(np.arange(nphi), fixed_ids, assume_unique=True)
    phi_fixed = np.array([fixed[i] for i in fixed_ids], dtype=complex)

    axis_u = [2 * i for i, (r, _) in enumerate(nodes) if abs(r) < 1e-14]
    for i, (r, z) in enumerate(nodes):
        if abs(r) < 1e-14 and abs(z) < 1e-14:
            axis_u.append(2 * i + 1)
    axis_u = np.array(sorted(set(axis_u)), dtype=int)
    u_free = np.setdiff1d(np.arange(nu), axis_u, assume_unique=True)

    Auu = Kuu - w * w * M
    Kuphi_f = Kuphi[:, fixed_ids]
    Kphiphi_f = Kphiphi[:, fixed_ids]
    rhs_u = -(Kuphi_f @ phi_fixed)
    rhs_p = Kphiphi_f @ phi_fixed

    A = sp.bmat([
        [Auu[u_free, :][:, u_free], Kuphi[u_free, :][:, free_p]],
        [Kuphi[u_free, :][:, free_p].T, -Kphiphi[np.ix_(free_p, free_p)]],
    ], format="csc")
    rhs = np.concatenate([rhs_u[u_free], rhs_p[free_p]])
    sol = spla.spsolve(A, rhs)
    u = np.zeros(nu, dtype=complex)
    u[u_free] = sol[: len(u_free)]
    phi = np.zeros(nphi, dtype=complex)
    phi[fixed_ids] = phi_fixed
    phi[free_p] = sol[len(u_free):]

    return dict(
        f=f,
        max_ur=float(np.max(np.abs(u[0::2]))),
        max_uz=float(np.max(np.abs(u[1::2]))),
        max_phi=float(np.max(np.abs(phi))),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nr", type=int, default=60)
    ap.add_argument("--nz", type=int, default=8)
    ap.add_argument("--f", type=float, default=5.28e6)
    ap.add_argument("--q", type=float, default=500.0)
    ap.add_argument("--tand", type=float, default=0.006)
    args = ap.parse_args()
    nodes, elems = build_mesh(nr=args.nr, nz=args.nz)
    print(json.dumps(solve(nodes, elems, args.f, q=args.q, tan_d=args.tand), indent=2))
