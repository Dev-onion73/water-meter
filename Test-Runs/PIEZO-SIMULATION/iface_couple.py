#!/usr/bin/env python3
"""Distributed active interface: modal coupling of the 2D PZT components to the
metal plate, and validation against the monolithic 2D axisymmetric full stack.

Interface model (see iface_modes.py for the component side):

    w(r)   = sum_i v_i phi_i(r)        plate outward-normal displacement
    t_n(r) = sum_i f_i phi_i(r)        traction on the plate, same normal
    f      = fb - S v                  component relation

Plate side: for each traction mode phi_j on face k we solve the plate with that
traction (all other faces free) and project the resulting normal displacement on
the modes of both faces, giving the interface compliance C.

Coupling:   (I + C S) v = C fb
"""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

import axisym2d_dd as base
import iface_modes as im


# --------------------------------------------------------------------------
# axisymmetric elastic plate (metal), same Q4 assembler as the component
# --------------------------------------------------------------------------
class Plate2D:
    def __init__(self, f, R=25e-3, T=3e-3, nr_fine=80, nr_coarse=40,
                 nz=80, q=500.0, e=193e9, nu=0.28, rho=8000.0, z_rad=44.4e6):
        self.f, self.R, self.T, self.rp = f, R, T, im.R_PZT
        self.nr_fine, self.nr_coarse, self.nz, self.q = nr_fine, nr_coarse, nz, q
        self.e, self.nu, self.rho = e, nu, rho
        self.z_rad = z_rad
        self._build()
        self._assemble()

    def _build(self):
        rs = np.concatenate([np.linspace(0, self.rp, self.nr_fine + 1),
                             np.linspace(self.rp, self.R, self.nr_coarse + 1)[1:]])
        zs = np.linspace(0, self.T, self.nz + 1)
        nodes = np.array([(r, z) for z in zs for r in rs], dtype=float)
        elems = []
        nrs = len(rs)
        for j in range(len(zs) - 1):
            for i in range(nrs - 1):
                n0 = j * nrs + i
                elems.append((n0, n0 + 1, n0 + nrs + 1, n0 + nrs))
        self.nodes, self.elems, self.rs = nodes, elems, rs
        self.ibot = [i for i, (r, z) in enumerate(nodes)
                     if abs(z) < 1e-15 and r <= self.rp + 1e-15]
        self.itop = [i for i, (r, z) in enumerate(nodes)
                     if abs(z - self.T) < 1e-15 and r <= self.rp + 1e-15]
        self.ibot.sort(key=lambda i: nodes[i, 0])
        self.itop.sort(key=lambda i: nodes[i, 0])
        self.axis = [2 * i for i, (r, _) in enumerate(nodes) if r < 1e-15]

    def _assemble(self):
        nodes, elems = self.nodes, self.elems
        nu = 2 * len(nodes)
        C = base.C_iso(self.e, self.nu, 1.0 + 1j / self.q)
        Kuu = sp.lil_matrix((nu, nu), dtype=complex)
        M = sp.lil_matrix((nu, nu), dtype=complex)
        g = 1.0 / np.sqrt(3.0)
        for (n0, n1, n2, n3) in elems:
            ids = [n0, n1, n2, n3]
            xy = nodes[ids]
            rn, zn = xy[:, 0], xy[:, 1]
            for gx, gy in ((-g, -g), (g, -g), (g, g), (-g, g)):
                N = 0.25 * np.array([(1 - gx) * (1 - gy), (1 + gx) * (1 - gy),
                                     (1 + gx) * (1 + gy), (1 - gx) * (1 + gy)])
                dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
                deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
                J = np.array([[dxi @ rn, dxi @ zn], [deta @ rn, deta @ zn]])
                detJ = np.linalg.det(J)
                if detJ <= 0:
                    continue
                gr = np.array([dxi, deta]).T @ np.linalg.inv(J)
                rq = N @ rn
                fac = 2 * np.pi * rq * detJ
                Bu = np.zeros((4, 8))
                for a in range(4):
                    Bu[0, 2 * a] = gr[a, 0]
                    Bu[1, 2 * a + 1] = gr[a, 1]
                    Bu[2, 2 * a] = N[a] / rq
                    Bu[3, 2 * a] = gr[a, 1]
                    Bu[3, 2 * a + 1] = gr[a, 0]
                Nu = np.zeros((2, 8))
                for a in range(4):
                    Nu[0, 2 * a] = N[a]
                    Nu[1, 2 * a + 1] = N[a]
                idx = np.array([2 * i + d for i in ids for d in range(2)])
                Kuu[np.ix_(idx, idx)] += fac * (Bu.T @ C @ Bu)
                M[np.ix_(idx, idx)] += fac * (self.rho * Nu.T @ Nu)
        Kuu = Kuu.tocsr()
        if self.z_rad > 0:
            # dashpot on the outer edge, same approximation as axisym2d_dd
            w = 2 * np.pi * self.f
            Kuu = Kuu.tolil()
            lg = np.polynomial.legendre.leggauss(3)
            for (n0, n1, n2, n3) in elems:
                for a, b in ((n0, n1), (n1, n2), (n2, n3), (n3, n0)):
                    ra, rb = nodes[a, 0], nodes[b, 0]
                    if abs(ra - self.R) > 1e-12 or abs(rb - self.R) > 1e-12:
                        continue
                    ln = abs(nodes[b, 1] - nodes[a, 1])
                    for xi, wt in zip(*lg):
                        N = np.array([0.5 * (1 - xi), 0.5 * (1 + xi)])
                        fac = 2 * np.pi * self.R * (ln / 2.0) * wt
                        for i in range(2):
                            for j in range(2):
                                Kuu[2 * (a if i == 0 else b), 2 * (a if j == 0 else b)] += \
                                    1j * w * self.z_rad * fac * N[i] * N[j]
            Kuu = Kuu.tocsr()
        self.K = (Kuu - (2 * np.pi * self.f) ** 2 * M).tocsr()
        self.fixed = np.array(sorted(self.axis), dtype=int)
        self.free = np.setdiff1d(np.arange(nu), self.fixed, assume_unique=True)
        self._lu = None

    def _solve(self, rhs_full):
        if self._lu is None:
            self._lu = spla.splu(self.K[self.free, :][:, self.free].tocsc())
        u = np.zeros(self.K.shape[0], dtype=complex)
        u[self.free] = self._lu.solve(rhs_full[self.free])
        return u

    # interface compliance on a radial basis
    def compliance(self, basis):
        N = len(basis)
        nodes = self.nodes
        rb = nodes[self.ibot, 0]
        rt = nodes[self.itop, 0]
        gx = 1.0 / np.sqrt(3.0)
        # consistent load vectors: for traction t along the outward normal,
        #   bottom face (n = -z): rhs_z = -int t v_z
        #   top face    (n = +z): rhs_z = +int t v_z
        # build by assembling int1d with the 4-point Gauss rule along r
        # (edge elements are the radial segments of the bottom/top lines)
        edges_b = [(self.ibot[i], self.ibot[i + 1])
                   for i in range(len(self.ibot) - 1)]
        edges_t = [(self.itop[i], self.itop[i + 1])
                   for i in range(len(self.itop) - 1)]

        def load(b, faces):
            rhs = np.zeros(self.K.shape[0], dtype=complex)
            for i in range(1, 9):
                xi, wt = np.polynomial.legendre.leggauss(8)[0][i - 1], \
                         np.polynomial.legendre.leggauss(8)[1][i - 1]
                for (na, nb) in faces:
                    ra, rb_ = nodes[na, 0], nodes[nb, 0]
                    r = 0.5 * (1 - xi) * ra + 0.5 * (1 + xi) * rb_
                    jac = 0.5 * (rb_ - ra)
                    N = np.array([0.5 * (1 - xi), 0.5 * (1 + xi)])
                    val = (b(r) / im.DISC_AREA) * N * (2 * np.pi * r * jac) * wt
                    sgn = -1.0 if faces is edges_b else 1.0
                    rhs[2 * na + 1] += sgn * val[0]
                    rhs[2 * nb + 1] += sgn * val[1]
            return rhs

        Phi_b = np.array([[b(rr) for rr in rb] for b in basis])
        Phi_t = np.array([[b(rr) for rr in rt] for b in basis])

        def project(u, face_nodes, Phi):
            # int u_z * phi_i dA over the face, then apply the outward-normal sign
            sgn = -1.0 if face_nodes is self.ibot else 1.0
            out = np.zeros(len(basis), dtype=complex)
            lg = np.polynomial.legendre.leggauss(8)
            for i in range(1, 9):
                xi, wt = lg[0][i - 1], lg[1][i - 1]
                for (na, nb) in (edges_b if face_nodes is self.ibot else edges_t):
                    ra, rb_ = nodes[na, 0], nodes[nb, 0]
                    r = 0.5 * (1 - xi) * ra + 0.5 * (1 + xi) * rb_
                    jac = 0.5 * (rb_ - ra)
                    N = np.array([0.5 * (1 - xi), 0.5 * (1 + xi)])
                    uz = N[0] * u[2 * na + 1] + N[1] * u[2 * nb + 1]
                    w = sgn * uz
                    for k, b in enumerate(basis):
                        out[k] += b(r) * w * (2 * np.pi * r * jac) * wt
            out /= im.DISC_AREA
            return out

        C = np.zeros((2 * N, 2 * N), dtype=complex)
        dofs = [("b", 0), ("t", N)]
        for k, (face, edges, fn, Phi) in enumerate((
                ("b", edges_b, self.ibot, Phi_b), ("t", edges_t, self.itop, Phi_t))):
            for j in range(N):
                rhs = load(basis[j], edges)
                u = self._solve(rhs)
                C[0:N, k * N + j] = project(u, self.ibot, Phi_b)
                C[N:2 * N, k * N + j] = project(u, self.itop, Phi_t)
        return C


# --------------------------------------------------------------------------
def couple(f=4.70e6, N=4, t_plate=3e-3, nr_fine=80, nr_coarse=40, nz=80,
           q_pzt=500.0, tan_d=0.006, q_ep=50.0, q_plate=500.0, z_load=50.0,
           verbose=True):
    basis = im.legendre_basis(N)

    src = im.Component(f, mirror=False, nr=80, nz_pzt=8, nz_ep=2,
                       q_pzt=q_pzt, tan_d=tan_d, q_ep=q_ep)
    rx = im.Component(f, mirror=True, nr=80, nz_pzt=8, nz_ep=2,
                      q_pzt=q_pzt, tan_d=tan_d, q_ep=q_ep)

    S_src, _ = src.modal(basis, bc="short")
    f_if, q_src, _ = src.solve(iface_w=None, vt=1.0, bc="drive")
    Phi_s = im.projection_matrix(src, basis)
    fb = Phi_s @ f_if

    S_rx, g_rx = rx.modal(basis, bc="load", z_load=z_load)

    plate = Plate2D(f, T=t_plate, nr_fine=nr_fine, nr_coarse=nr_coarse, nz=nz,
                    q=q_plate)
    C = plate.compliance(basis)

    S = np.zeros((2 * N, 2 * N), dtype=complex)
    S[0:N, 0:N] = S_src
    S[N:2 * N, N:2 * N] = S_rx
    b = np.zeros(2 * N, dtype=complex)
    b[0:N] = fb

    A = np.eye(2 * N) + C @ S
    v = np.linalg.solve(A, C @ b)
    v_b, v_t = v[0:N], v[N:2 * N]
    V2 = g_rx @ v_t

    # electrode charge / input impedance of the source for power bookkeeping
    return dict(v_b=v_b, v_t=v_t, V2=V2, S_src=S_src, S_rx=S_rx, fb=fb,
                C=C, basis=basis,
                q_src=q_src, g_rx=g_rx)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=4)
    ap.add_argument("--tplate", type=float, default=3e-3)
    ap.add_argument("--f", type=float, default=4.70e6)
    args = ap.parse_args()
    r = couple(f=args.f, N=args.N, t_plate=args.tplate)
    np.set_printoptions(precision=5, suppress=False, linewidth=200)
    print("v_b =", r["v_b"])
    print("v_t =", r["v_t"])
    print("V2 (substructured) =", abs(r["V2"]), r["V2"])


if __name__ == "__main__":
    main()
