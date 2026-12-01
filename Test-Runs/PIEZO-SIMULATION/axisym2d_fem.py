#!/usr/bin/env python3
"""Monolithic 2D axisymmetric piezoelectric Q4 FEM.

Single structured mesh through five layers. Mechanical displacement is shared;
phi1 and phi2 are separate nodal potentials in PZT-1 and PZT-2. Electrodes are
exact nodal Dirichlet constraints, including the internal PZT interfaces.

This avoids FreeFEM's boundary-only `on(...)` and cross-mesh interpolation.
"""

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

# ---------------------------------------------------------------------------
# Material data
# ---------------------------------------------------------------------------
R = 0.007
T_PZT = 0.4e-3
T_EP = 30e-6
T_MET = 3e-3
Z1 = 0.0
Z2 = T_PZT
Z3 = Z2 + T_EP
Z4 = Z3 + T_MET
Z5 = Z4 + T_EP
Z6 = Z5 + T_PZT

RHO_PZT = 7600.0
RHO_EP = 1100.0
RHO_MET = 7850.0

# PZT-4
c11, c12, c13, c33, c44 = 139e9, 77.8e9, 74.3e9, 115e9, 25.6e9
e31, e33, e15 = -5.2, 15.1, 12.7
eps11S, eps33S = 7.1e-9, 5.3e-9
Qp = 500.0
tanD = 0.006

# isotropic passive layers
def iso(E, nu):
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    return lam + 2 * mu, lam, mu

c11e, c12e, c44e = iso(6.875e9, 0.285)
c11m, c12m, c44m = iso(200e9, 0.3)


def C_pzt(loss=1.0):
    C = np.array([
        [c11, c13, c12, 0.0],
        [c13, c33, c13, 0.0],
        [c12, c13, c11, 0.0],
        [0.0, 0.0, 0.0, c44],
    ], dtype=complex)
    return C * loss


def C_iso(c11x, c12x, c44x, loss=1.0):
    C = np.array([
        [c11x, c12x, c12x, 0.0],
        [c12x, c11x, c12x, 0.0],
        [c12x, c12x, c11x, 0.0],
        [0.0, 0.0, 0.0, c44x],
    ], dtype=complex)
    return C * loss


def e_matrix():
    return np.array([
        [0.0, 0.0, 0.0, e15],
        [e31, e33, e31, 0.0],
    ], dtype=complex)


def eps_matrix(loss=1.0):
    return np.diag([eps11S, eps33S]).astype(complex) * loss


# ---------------------------------------------------------------------------
# Mesh
# ---------------------------------------------------------------------------
def build_mesh(nr=60, nz=(4, 1, 40, 1, 4)):
    zlayers = [Z1, Z2, Z3, Z4, Z5, Z6]
    zs = [Z1]
    for k, n in enumerate(nz):
        zs.extend(np.linspace(zlayers[k], zlayers[k + 1], n + 1)[1:])
    zs = np.array(zs)
    rs = np.linspace(0.0, R, nr + 1)
    nodes = []
    for z in zs:
        for r in rs:
            nodes.append((r, z))
    nodes = np.array(nodes)
    nz_tot = len(zs) - 1
    elems = []
    for j in range(nz_tot):
        for i in range(nr):
            n0 = j * (nr + 1) + i
            n1 = n0 + 1
            n2 = n0 + (nr + 1) + 1
            n3 = n0 + (nr + 1)
            elems.append((n0, n1, n2, n3, j))
    return nodes, elems, zs


def layer_id(z):
    if z <= Z2 + 1e-12:
        return 0
    if z <= Z3 + 1e-12:
        return 1
    if z <= Z4 + 1e-12:
        return 2
    if z <= Z5 + 1e-12:
        return 3
    return 4


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------
def assemble(nodes, elems, f, loss=True):
    nnode = len(nodes)
    nu = 2 * nnode
    # phi dofs for PZT-1 and PZT-2 nodes
    phi1_nodes = [i for i, (r, z) in enumerate(nodes) if z <= Z2 + 1e-12]
    phi2_nodes = [i for i, (r, z) in enumerate(nodes) if z >= Z4 - 1e-12]
    phi1 = {n: nu + k for k, n in enumerate(phi1_nodes)}
    phi2 = {n: nu + len(phi1_nodes) + k for k, n in enumerate(phi2_nodes)}
    nphi = len(phi1) + len(phi2)

    Kuu = sp.lil_matrix((nu, nu), dtype=complex)
    M = sp.lil_matrix((nu, nu), dtype=complex)
    Kuphi = sp.lil_matrix((nu, nphi), dtype=complex)
    Kphiphi = sp.lil_matrix((nphi, nphi), dtype=complex)

    w = 2 * np.pi * f
    lossP = (1.0 + 1j / Qp) if loss else 1.0
    lossD = (1.0 - 1j * tanD) if loss else 1.0
    lossE = (1.0 + 1j / 50.0) if loss else 1.0
    lossM = (1.0 + 1j / 500.0) if loss else 1.0

    g = 1.0 / np.sqrt(3.0)
    gps = [(-g, -g), (g, -g), (g, g), (-g, g)]

    for (n0, n1, n2, n3, jlayer) in elems:
        ids = [n0, n1, n2, n3]
        xy = nodes[ids]
        r_nodes = xy[:, 0]
        z_nodes = xy[:, 1]
        lid = layer_id(0.5 * (z_nodes.min() + z_nodes.max()))
        if lid == 0 or lid == 4:
            C = C_pzt(lossP)
            e = e_matrix()
            eps = eps_matrix(lossD)
            rho = RHO_PZT
        elif lid == 2:
            C = C_iso(c11m, c12m, c44m, lossM)
            e = None
            eps = None
            rho = RHO_MET
        else:
            C = C_iso(c11e, c12e, c44e, lossE)
            e = None
            eps = None
            rho = RHO_EP

        for gx, gy in gps:
            xi = np.array([gx, gy])
            N = 0.25 * np.array([
                (1 - gx) * (1 - gy),
                (1 + gx) * (1 - gy),
                (1 + gx) * (1 + gy),
                (1 - gx) * (1 + gy),
            ])
            dN_dxi = 0.25 * np.array([
                -(1 - gy), (1 - gy), (1 + gy), -(1 + gy)
            ])
            dN_deta = 0.25 * np.array([
                -(1 - gx), -(1 + gx), (1 + gx), (1 - gx)
            ])
            J = np.array([
                [dN_dxi @ r_nodes, dN_dxi @ z_nodes],
                [dN_deta @ r_nodes, dN_deta @ z_nodes],
            ])
            detJ = np.linalg.det(J)
            if detJ <= 0:
                continue
            invJ = np.linalg.inv(J)
            grads = np.array([dN_dxi, dN_deta]).T @ invJ  # (4,2): dN/dr, dN/dz
            rq = N @ r_nodes
            fac = 2 * np.pi * rq * detJ

            Bu = np.zeros((4, 8), dtype=complex)
            for a in range(4):
                dr = grads[a, 0]
                dz = grads[a, 1]
                Bu[0, 2 * a] = dr
                Bu[1, 2 * a + 1] = dz
                Bu[2, 2 * a] = N[a] / rq
                Bu[3, 2 * a] = dz
                Bu[3, 2 * a + 1] = dr

            Nu = np.zeros((2, 8), dtype=complex)
            for a in range(4):
                Nu[0, 2 * a] = N[a]
                Nu[1, 2 * a + 1] = N[a]

            idx_u = []
            for i in ids:
                idx_u.extend([2 * i, 2 * i + 1])
            idx_u = np.array(idx_u)
            Kuu[np.ix_(idx_u, idx_u)] += fac * (Bu.T @ C @ Bu)
            M[np.ix_(idx_u, idx_u)] += fac * (rho * Nu.T @ Nu)

            if lid == 0 or lid == 4:
                pids = [(phi1[n] - nu) if lid == 0 else (phi2[n] - nu) for n in ids]
                Bphi = np.zeros((2, 4), dtype=complex)
                for a in range(4):
                    Bphi[0, a] = -grads[a, 0]
                    Bphi[1, a] = -grads[a, 1]
                Kuphi[np.ix_(idx_u, pids)] += fac * (Bu.T @ e.T @ Bphi)
                Kphiphi[np.ix_(pids, pids)] += fac * (Bphi.T @ eps @ Bphi)

    return (Kuu.tocsr(), M.tocsr(), Kuphi.tocsr(), Kphiphi.tocsr(),
            phi1, phi2, phi1_nodes, phi2_nodes)


# ---------------------------------------------------------------------------
# Solve
# ---------------------------------------------------------------------------
def solve_case(f=5.28e6, nr=60, nz=(4, 1, 40, 1, 4), loss=True):
    nodes, elems, zs = build_mesh(nr=nr, nz=nz)
    Kuu, M, Kuphi, Kphiphi, phi1, phi2, p1n, p2n = assemble(nodes, elems, f, loss=loss)
    nu = Kuu.shape[0]
    nphi = Kuphi.shape[1]
    w = 2 * np.pi * f

    # exact electrode nodes
    def near(target, tol=1e-12):
        return [i for i, (r, zz) in enumerate(nodes) if abs(zz - target) < tol]

    fixed_phi = {}
    for n in near(0.0):
        fixed_phi[phi1[n]] = 0.0
    for n in near(Z2):
        fixed_phi[phi1[n]] = 1.0
    for n in near(Z4):
        fixed_phi[phi2[n]] = 0.0
    # PZT-2 top (Z6) left open

    # axis ur = 0
    axis_u = []
    for i, (r, z) in enumerate(nodes):
        if abs(r) < 1e-14:
            axis_u.append(2 * i)
    # remove axial rigid-body translation with one support at the axis bottom
    for i, (r, z) in enumerate(nodes):
        if abs(r) < 1e-14 and abs(z) < 1e-14:
            axis_u.append(2 * i + 1)

    all_phi = np.arange(nphi)
    fixed_p_global = np.array(sorted(fixed_phi.keys()), dtype=int)
    fixed_p = fixed_p_global - nu
    free_p = np.setdiff1d(all_phi, fixed_p, assume_unique=True)
    phi_vals = np.array([fixed_phi[i] for i in fixed_p_global], dtype=complex)

    u_free = np.setdiff1d(np.arange(nu), axis_u, assume_unique=True)
    u_fixed = np.array(axis_u, dtype=int)

    Auu = (Kuu - w**2 * M)
    A = sp.bmat([
        [Auu[np.ix_(u_free, u_free)], Kuphi[np.ix_(u_free, free_p)]],
        [Kuphi[np.ix_(u_free, free_p)].T, -Kphiphi[np.ix_(free_p, free_p)]],
    ], format="csc")

    rhs_u = -Kuphi[np.ix_(u_free, fixed_p)] @ phi_vals
    rhs_p = Kphiphi[np.ix_(free_p, fixed_p)] @ phi_vals
    rhs = np.concatenate([rhs_u, rhs_p])

    sol = spla.spsolve(A, rhs)
    u = np.zeros(nu, dtype=complex)
    u[u_free] = sol[:len(u_free)]
    phi = np.zeros(nphi, dtype=complex)
    phi[fixed_p] = phi_vals
    phi[free_p] = sol[len(u_free):]

    phi1_max = max(abs(phi[phi1[n] - nu]) for n in p1n)
    phi2_max = max(abs(phi[phi2[n] - nu]) for n in p2n)
    uz = u[1::2]
    ur = u[0::2]
    return dict(f=f, nr=nr, nz=nz, phi1=phi1_max, phi2=phi2_max,
                ur=np.max(np.abs(ur)), uz=np.max(np.abs(uz)),
                min_abs_phi2=np.min(np.abs([phi[phi2[n] - nu] for n in p2n])))


if __name__ == "__main__":
    for nr, nz in [(30, (2, 1, 20, 1, 2)),
                   (60, (4, 1, 40, 1, 4)),
                   (120, (8, 2, 80, 2, 8))]:
        r = solve_case(f=5.28e6, nr=nr, nz=nz, loss=True)
        print(r)
