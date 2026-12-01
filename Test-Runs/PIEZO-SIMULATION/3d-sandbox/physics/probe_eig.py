"""probe_eig.py — how accurate is the Q1 hex eigenvalue, and why does that
destroy pointwise convergence?

Two measurements:

1. Eigenvalue convergence of a plain plate as the through-thickness refinement
   changes. Q1 trilinear hexes are known to shear-lock in bending; this shows
   it directly on this code.

2. Amplification of an eigenvalue error into an amplitude error near resonance.
   For a single dominant mode the response near f_n is

       |u| ~ F / (m w_n^2 * | -2 d + i/Q |),     d = (f - f_n)/f_n

   so  d ln|u| / dd = Q  at the half-power point. An eigenvalue error d produces
   a relative amplitude error of about Q*d, i.e. Q times worse than the
   eigenvalue error itself.
"""

from __future__ import annotations

import math
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

sys.path.insert(0, ".")
import piezo3d as P

L, T = 0.6, 0.006
E, NU, RHO = 193e9, 0.28, 8000.0


def plain_plate(n: int, nz: int):
    """Simple supported-ish square plate, no benders: plain hex grid."""
    xs = np.linspace(0, L, n + 1)
    zs = np.linspace(0, T, nz + 1)
    nx = n + 1
    nzall = nz + 1
    nodes = [(x, y, z) for z in zs for y in xs for x in xs]
    nodes = np.asarray(nodes, float)

    def nid(i, j, k):
        return (k * nx + j) * nx + i

    hexes = []
    for k in range(nz):
        for j in range(n):
            for i in range(n):
                hexes.append((nid(i, j, k), nid(i + 1, j, k),
                              nid(i + 1, j + 1, k), nid(i, j + 1, k),
                              nid(i, j, k + 1), nid(i + 1, j, k + 1),
                              nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)))
    return nodes, np.asarray(hexes, np.int64), nx, nzall


def build(n: int, nz: int):
    nodes, hexes, nx, nzall = plain_plate(n, nz)
    nu = 3 * len(nodes)
    mat = P.iso(E, NU, RHO)
    rows, cols, vals = [], [], []
    mrows, mcols, mvals = [], [], []
    for ela in hexes:
        xyz = nodes[ela]
        idxu = np.array([3 * n_ + d for n_ in ela for d in range(3)])
        R = np.repeat(idxu, len(idxu))
        C = np.tile(idxu, len(idxu))
        for N, dN in P.gp_data():
            J = dN.T @ xyz
            detJ = float(np.linalg.det(J))
            grads = dN @ np.linalg.inv(J)
            Bu = P.Bu_matrix(grads)
            Nu = P.Nu_matrix(N)
            rows.append(R)
            cols.append(C)
            vals.append((detJ * (Bu.T @ mat.C @ Bu)).real.ravel())
            mrows.append(R)
            mcols.append(C)
            mvals.append((detJ * mat.rho * (Nu.T @ Nu)).real.ravel())
    K = sp.coo_matrix((np.concatenate(vals),
                       (np.concatenate(rows), np.concatenate(cols))),
                      shape=(nu, nu)).tocsr()
    M = sp.coo_matrix((np.concatenate(mvals),
                       (np.concatenate(mrows), np.concatenate(mcols))),
                      shape=(nu, nu)).tocsr()

    # simple support: uz = 0 on all four edges (immovable), plus minimal
    # in-plane restraint to kill rigid-body modes
    fixed = []
    for k in range(nzall):
        for j in range(nx):
            for i in range(nx):
                if i in (0, n) or j in (0, n):
                    fixed.append(3 * (k * nx * nx + j * nx + i) + 2)
    for k in range(nzall):
        for j in range(nx):
            fixed.append(3 * (k * nx * nx + j * nx + 0) + 0)
        for i in range(nx):
            fixed.append(3 * (k * nx * nx + 0 * nx + i) + 1)
    fixed = np.array(sorted(set(fixed)), np.int64)
    free = np.setdiff1d(np.arange(nu), fixed)
    return K[free, :][:, free].tocsc(), M[free, :][:, free].tocsc()


def f1(n: int, nz: int) -> float:
    K, M = build(n, nz)
    val = spla.eigsh(K, k=1, M=M, sigma=1.0, which="LM")[0]
    return math.sqrt(abs(val[0])) / (2 * math.pi)


def analytic_f1() -> float:
    D = E * T ** 3 / (12 * (1 - NU ** 2))
    return (math.pi / 2) * math.sqrt(D / (RHO * T)) * (1 / L ** 2 + 1 / L ** 2)


if __name__ == "__main__":
    ref = analytic_f1()
    print(f"analytic f11 (SSSS, thin plate) = {ref:.2f} Hz\n")
    print(f"{'n':>4} {'nz':>3} {'h/T':>6} {'dof':>8} {'f1 (Hz)':>10} {'err %':>8}")
    base = None
    for nz in (1, 2, 4, 8):
        n = 40
        t0 = time.time()
        try:
            v = f1(n, nz)
        except Exception as exc:
            print(f"{n:4d} {nz:3d}  failed: {type(exc).__name__}")
            continue
        err = 100 * (v - ref) / ref
        if base is None:
            base = v
        print(f"{n:4d} {nz:3d} {L/n/T:6.2f} {3*(n+1)**2*(nz+1):8d} "
              f"{v:10.2f} {err:+8.1f}   ({time.time()-t0:.1f}s)")

    print("\n=== amplification: eigenvalue error -> amplitude error ===")
    print("   relative amplitude error ~ Q * relative eigenvalue error")
    print(f"   {'Q':>5} {'bw(Hz)':>8} {'need eig err for 5% amp':>26}")
    for Q in (500, 200, 50, 20):
        need = 0.05 / Q
        print(f"   {Q:5d} {10000/Q:8.0f} {100*need:24.3f} %")
    print("\n   local mode spacing in the 9.5-10.5 kHz band = 43 Hz")
    print("   => a pointwise value needs eigenfrequencies accurate to a few Hz")
