#!/usr/bin/env python3
"""3D quarter-cylinder elastic coupon, no PZT volume.

This is the environment component for the 2D-PZT + 3D-global architecture.
A uniform pressure is applied on a circular top patch. The model is validated
against a 2D axisymmetric elastic model with the same clamp and pressure patch.
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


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
    ], dtype=float)


def build_mesh(R, T, nr=20, ntheta=32, nz=20, r_min=0.05e-3):
    rs = np.linspace(r_min, R, nr + 1)
    ths = np.linspace(0, np.pi / 2, ntheta + 1)
    zs = np.linspace(0, T, nz + 1)
    nodes = []
    for z in zs:
        for th in ths:
            for r in rs:
                nodes.append((r * np.cos(th), r * np.sin(th), z))
    nodes = np.array(nodes)
    nth, nr = len(ths), len(rs)

    def idx(k, j, i):
        return (k * nth + j) * nr + i

    elems = []
    for k in range(nz):
        for j in range(nth - 1):
            for i in range(nr - 1):
                elems.append((
                    idx(k, j, i), idx(k, j, i + 1),
                    idx(k, j + 1, i + 1), idx(k, j + 1, i),
                    idx(k + 1, j, i), idx(k + 1, j, i + 1),
                    idx(k + 1, j + 1, i + 1), idx(k + 1, j + 1, i),
                ))
    return nodes, elems, zs, rs, ths


def assemble(nodes, elems, C):
    nnode = len(nodes)
    nu = 3 * nnode
    K = sp.lil_matrix((nu, nu), dtype=float)
    signs = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
                      [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
    g = 1 / np.sqrt(3)
    gps = [(a, b, c) for a in (-g, g) for b in (-g, g) for c in (-g, g)]
    for ids in elems:
        xy = nodes[list(ids)]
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
            grads = dN @ np.linalg.inv(J)
            B = np.zeros((6, 24))
            for a in range(8):
                dx, dy, dz = grads[a]
                B[0, 3 * a] = dx
                B[1, 3 * a + 1] = dy
                B[2, 3 * a + 2] = dz
                B[3, 3 * a] = dy
                B[3, 3 * a + 1] = dx
                B[4, 3 * a + 1] = dz
                B[4, 3 * a + 2] = dy
                B[5, 3 * a] = dz
                B[5, 3 * a + 2] = dx
            idx = np.array([3 * n + d for n in ids for d in range(3)])
            K[np.ix_(idx, idx)] += detJ * (B.T @ C @ B)
    return K.tocsr()


def pressure_load(nodes, elems, zmax, rpatch, p0):
    nnode = len(nodes)
    F = np.zeros(3 * nnode)
    # top face of each element: local nodes 4,5,6,7
    signs2 = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
    g = 1 / np.sqrt(3)
    gps = [(a, b) for a in (-g, g) for b in (-g, g)]
    for ids in elems:
        face = [ids[4], ids[5], ids[6], ids[7]]
        fxy = nodes[face]
        if np.max(np.abs(fxy[:, 2] - zmax)) > 1e-12:
            continue
        rc = np.mean(np.hypot(fxy[:, 0], fxy[:, 1]))
        if rc > rpatch + 0.01:
            continue
        for gx, gy in gps:
            N = 0.25 * np.array([
                (1 - gx) * (1 - gy), (1 + gx) * (1 - gy),
                (1 + gx) * (1 + gy), (1 - gx) * (1 + gy),
            ])
            dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
            deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
            J = np.array([
                [dxi @ fxy[:, 0], dxi @ fxy[:, 1]],
                [deta @ fxy[:, 0], deta @ fxy[:, 1]],
            ])
            detJ = abs(np.linalg.det(J))
            rq = np.hypot(N @ fxy[:, 0], N @ fxy[:, 1])
            if rq > rpatch:
                continue
            for a, n in enumerate(face):
                F[3 * n + 2] += p0 * N[a] * detJ
    return F


def solve(R=25e-3, T=6e-3, rpatch=7e-3, p0=1e3,
          nr=20, ntheta=32, nz=20, E=193e9, nu=0.28):
    nodes, elems, zs, rs, ths = build_mesh(R, T, nr, ntheta, nz)
    C = iso3(E, nu)
    K = assemble(nodes, elems, C)
    F = pressure_load(nodes, elems, T, rpatch, p0)

    fixed = []
    for i, (x, y, z) in enumerate(nodes):
        if abs(z) < 1e-12:          # clamped bottom
            fixed.append(3 * i + 2)
        if abs(x) < 1e-12:          # symmetry plane
            fixed.append(3 * i)
        if abs(y) < 1e-12:
            fixed.append(3 * i + 1)
        if np.hypot(x, y) < 1e-12:  # axis
            fixed.extend([3 * i, 3 * i + 1])
    fixed = np.array(sorted(set(fixed)), dtype=int)
    free = np.setdiff1d(np.arange(3 * len(nodes)), fixed, assume_unique=True)
    u = np.zeros(3 * len(nodes))
    u[free] = spla.spsolve(K[free, :][:, free], F[free])

    top = [i for i, (x, y, z) in enumerate(nodes)
           if abs(z - T) < 1e-12 and np.hypot(x, y) <= rpatch]
    top_center = min(top, key=lambda i: np.hypot(nodes[i, 0], nodes[i, 1]))
    return dict(
        nnode=len(nodes), ntheta=ntheta, nr=nr, nz=nz,
        max_uz=float(np.max(np.abs(u[2::3]))),
        center_uz=float(u[3 * top_center + 2]),
        total_force=float(F[2::3].sum()),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nr", type=int, default=20)
    ap.add_argument("--ntheta", type=int, default=32)
    ap.add_argument("--nz", type=int, default=20)
    ap.add_argument("--p", type=float, default=1e3)
    args = ap.parse_args()
    print(json.dumps(solve(nr=args.nr, ntheta=args.ntheta, nz=args.nz, p0=args.p), indent=2))
