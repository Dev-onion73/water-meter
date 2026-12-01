#!/usr/bin/env python3
"""Distributed (modal) active interface for the 2D axisymmetric PZT component.

This replaces the invalid *lumped* Robin interface (F = Fb - Z*v with one scalar
v) by a modal interface on a radial basis over the 7 mm disc:

    w(r)  = sum_i  v_i * phi_i(r)          interface normal displacement (plate frame)
    t_n(r)= sum_i  f_i * phi_i(r)          interface normal traction on the plate
    f     = fb - S v                       component relation

  phi_i(r) = P_{i-1}(2 (r/rp)^2 - 1)       Legendre in s = (r/rp)^2
                                          -> orthogonal under the disc area measure

`S` is the component dynamic stiffness matrix (N x N), `fb` the blocked traction
vector.  Both are extracted from a single-layer-stack axisym Q4 piezo model of
the PZT + epoxy only (the metal plate belongs to the 3D environment model).

Normal conventions (see INTERFACE-MODES.md):
  * w is the displacement along the OUTWARD normal of the 3D plate at that face.
  * t_n is the traction on the plate along the same outward normal.
  * t_n = t_blocked - S w, with S positive for a passive spring.
  * compatibility uz_component = -w on the plate bottom face and +w on the top.
  * the traction on the plate is +sigma_zz of the component at the interface in
    both cases (derived in INTERFACE-MODES.md).
"""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

import axisym2d_dd as base

# geometry of one side of the stack (identical for source and receiver)
T_PZT = 0.4e-3
T_EP = 30e-6
R_PZT = 7.0e-3
H = T_PZT + T_EP


def legendre_basis(nmax=4):
    """Area-orthonormal radial basis on the disc.

    psi_i(r) = a_i * P_{i-1}(2 (r/rp)^2 - 1),  a_i = sqrt(2i-1)
    so that  int_disc psi_i psi_j dA = pi rp^2 delta_ij.

    Modal coordinates are then
        v_i = (1/(pi rp^2)) int w psi_i dA          [m]
        F_i = int t_n psi_i dA                      [N]
    and w = sum_i v_i psi_i exactly.
    """

    def basis(i, r):
        s = 2.0 * (np.asarray(r) / R_PZT) ** 2 - 1.0
        a = np.sqrt(2.0 * i - 1.0)
        return a * np.polynomial.legendre.Legendre.basis(i - 1)(s)

    return [lambda r, i=i: basis(i, r) for i in range(1, nmax + 1)]


DISC_AREA = np.pi * R_PZT ** 2


class Component:
    """Axisym Q4 PZT + epoxy disc, interface on one face."""

    def __init__(self, f, mirror=False, nr=80, nz_pzt=8, nz_ep=2,
                 q_pzt=100.0, tan_d=0.006, q_ep=50.0):
        self.f = f
        self.mirror = mirror          # False: interface at z=H (source side)
        self.nr, self.nz_pzt, self.nz_ep = nr, nz_pzt, nz_ep
        self.q_pzt, self.tan_d, self.q_ep = q_pzt, tan_d, q_ep
        self._build()
        self._assemble()

    # ---------------------------------------------------------------- mesh
    def _build(self):
        zs = np.concatenate([np.linspace(0, T_PZT, self.nz_pzt + 1),
                             np.linspace(T_PZT, H, self.nz_ep + 1)[1:]])
        rs = np.linspace(0.0, R_PZT, self.nr + 1)
        nodes = np.array([(r, z) for z in zs for r in rs], dtype=float)
        elems = []
        for j in range(len(zs) - 1):
            for i in range(len(rs) - 1):
                n0 = j * len(rs) + i
                elems.append((n0, n0 + 1, n0 + len(rs) + 1, n0 + len(rs), j))
        self.nodes, self.elems, self.zs, self.rs = nodes, elems, zs, rs
        # material id per element: 0 = pzt, 1 = epoxy
        self.mid = np.array([0 if zs[j] < T_PZT - 1e-15 else 1
                             for j in range(len(zs) - 1)])

    # ------------------------------------------------------------ assembly
    def _assemble(self):
        nodes, elems = self.nodes, self.elems
        nnode = len(nodes)
        nu = 2 * nnode
        popt = base.Params(f=self.f, q_pzt=self.q_pzt, tan_d=self.tan_d,
                           q_ep=self.q_ep)
        # electrical dofs: only the PZT layer
        self.e0 = [i for i, (_, z) in enumerate(nodes) if abs(z) < 1e-15]
        self.e1 = [i for i, (_, z) in enumerate(nodes) if abs(z - T_PZT) < 1e-15]
        pzt_nodes = sorted(set(self.e0) | set(self.e1) |
                           {i for i, (_, z) in enumerate(nodes) if z < T_PZT - 1e-15})
        self.phi_id = {n: k for k, n in enumerate(pzt_nodes)}
        nphi = len(pzt_nodes)

        Kuu = sp.lil_matrix((nu, nu), dtype=complex)
        M = sp.lil_matrix((nu, nu), dtype=complex)
        Kuphi = sp.lil_matrix((nu, nphi), dtype=complex)
        Kphiphi = sp.lil_matrix((nphi, nphi), dtype=complex)

        g = 1.0 / np.sqrt(3.0)
        gps = [(-g, -g), (g, -g), (g, g), (-g, g)]
        for (n0, n1, n2, n3, jl) in elems:
            ids = [n0, n1, n2, n3]
            xy = nodes[ids]
            r_nodes, z_nodes = xy[:, 0], xy[:, 1]
            m = self.mid[jl]
            if m == 0:
                C = base.C_pzt(1.0 + 1j / self.q_pzt)
                e = base.e_matrix()
                epsm = base.eps_matrix(1.0 - 1j * self.tan_d)
                rho = popt.rho_pzt
            else:
                C = base.C_iso(popt.e_ep, popt.nu_ep, 1.0 + 1j / self.q_ep)
                e, epsm, rho = None, None, popt.rho_ep

            for gx, gy in gps:
                N = 0.25 * np.array([(1 - gx) * (1 - gy), (1 + gx) * (1 - gy),
                                     (1 + gx) * (1 + gy), (1 - gx) * (1 + gy)])
                dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
                deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
                J = np.array([[dxi @ r_nodes, dxi @ z_nodes],
                              [deta @ r_nodes, deta @ z_nodes]])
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
                idx_u = np.array([2 * i + d for i in ids for d in range(2)])
                Kuu[np.ix_(idx_u, idx_u)] += fac * (Bu.T @ C @ Bu)
                M[np.ix_(idx_u, idx_u)] += fac * (rho * Nu.T @ Nu)
                if m == 0:
                    pids = [self.phi_id[n] for n in ids]
                    Bphi = np.zeros((2, 4), dtype=complex)
                    for a in range(4):
                        Bphi[0, a] = -grads[a, 0]
                        Bphi[1, a] = -grads[a, 1]
                    Kuphi[np.ix_(idx_u, pids)] -= fac * (Bu.T @ e.T @ Bphi)
                    Kphiphi[np.ix_(pids, pids)] += fac * (Bphi.T @ epsm @ Bphi)
        self.Kuu = Kuu.tocsr()
        self.M = M.tocsr()
        self.Kuphi = Kuphi.tocsr()
        self.Kphiphi = Kphiphi.tocsr()

        # interface nodes and their outward-normal sign
        z_if = 0.0 if self.mirror else H
        self.iface = [i for i, (r, z) in enumerate(nodes)
                      if abs(z - z_if) < 1e-15 and r <= R_PZT + 1e-15]
        self.iface.sort(key=lambda i: nodes[i, 0])
        # w = +-uz ; source (interface at top): w = -uz_component
        self.uz_sign = 1.0 if self.mirror else -1.0
        self.axis_u = [2 * i for i, (r, _) in enumerate(nodes) if r < 1e-15]

    # --------------------------------------------------------------- solve
    def solve(self, iface_w=None, vt=0.0, bc="short", z_load=None,
              return_all=False):
        """Solve one component load case.

        iface_w : callable(r) or array of nodal values for w (None => clamped, w=0)
        bc      : 'short'  both electrodes 0 V
                  'drive'  electrode at z=0 -> 0 V, electrode at z=T_PZT -> vt
                  'load'   electrode at z=T_PZT -> 0 V (bottom), z=0 electrode
                           equipotential with a load z_load to ground
        Returns (f_interface, q_electrode, V_electrode).
        """
        nodes, w = self.nodes, 2 * np.pi * self.f
        nu = self.Kuu.shape[0]
        nphi = self.Kuphi.shape[1]
        e0 = [self.phi_id[n] for n in self.e0]
        e1 = [self.phi_id[n] for n in self.e1]

        fixed, master, slaves = {}, None, []
        if bc == "short":
            for d in e0 + e1:
                fixed[d] = 0.0
        elif bc == "drive":
            for d in e0:
                fixed[d] = 0.0
            for d in e1:
                fixed[d] = vt
        elif bc == "load":
            # electrode at z=T_PZT grounded, electrode at z=0 loaded
            for d in e1:
                fixed[d] = 0.0
            master = e0[0]
            slaves = e0[1:]
        else:
            raise ValueError(bc)

        fixed_ids = np.array(sorted(fixed), dtype=int)
        free_phi = [i for i in range(nphi)
                    if i not in set(fixed_ids) and (master is None or i != master)
                    and i not in set(slaves)]
        red = np.array(free_phi + ([master] if master is not None else []),
                       dtype=int)
        P = sp.lil_matrix((nphi, len(red)), dtype=complex)
        for k, d in enumerate(free_phi):
            P[d, k] = 1.0
        if master is not None:
            cm = free_phi and len(free_phi) or 0
            P[master, len(free_phi)] = 1.0
            for s in slaves:
                P[s, len(free_phi)] = 1.0
        P = P.tocsr()

        # mechanical essential dofs: axis ur, interface uz
        u_fix = set(self.axis_u)
        if iface_w is None:
            iface_uz = {2 * i + 1: 0.0 for i in self.iface}
        else:
            vals = iface_w(nodes[self.iface, 0]) if callable(iface_w) else iface_w
            iface_uz = {2 * i + 1: self.uz_sign * float(v)
                        for i, v in zip(self.iface, np.atleast_1d(vals))}
        u_fix |= set(iface_uz)
        u_fix = np.array(sorted(u_fix), dtype=int)
        u_free = np.setdiff1d(np.arange(nu), u_fix, assume_unique=True)

        phi_fixed = np.array([fixed[d] for d in fixed_ids], dtype=complex) \
            if len(fixed_ids) else np.zeros(0, dtype=complex)
        Kuphi_f = self.Kuphi[:, fixed_ids] if len(fixed_ids) else \
            sp.csr_matrix((nu, 0), dtype=complex)
        Kphiphi_f = self.Kphiphi[:, fixed_ids] if len(fixed_ids) else \
            sp.csr_matrix((nphi, 0), dtype=complex)

        Kuphi_r = self.Kuphi @ P
        Kphiphi_r = P.T @ self.Kphiphi @ P
        if master is not None and z_load is not None:
            Kphiphi_r = Kphiphi_r.tolil()
            Kphiphi_r[len(free_phi), len(free_phi)] += 1.0 / (1j * w * z_load)
            Kphiphi_r = Kphiphi_r.tocsr()

        Auu = self.Kuu - w * w * self.M
        rhs_u = -(Kuphi_f @ phi_fixed)
        # move prescribed mechanical dofs to the rhs
        if iface_uz:
            ids = np.array(sorted(iface_uz), dtype=int)
            vals = np.array([iface_uz[i] for i in ids], dtype=complex)
            rhs_u = rhs_u - Auu[:, ids] @ vals
        rhs_p = (P.T @ Kphiphi_f) @ phi_fixed

        A = sp.bmat([[Auu[u_free, :][:, u_free], Kuphi_r[u_free, :]],
                     [Kuphi_r[u_free, :].T, -Kphiphi_r]], format="csc")
        rhs = np.concatenate([rhs_u[u_free], rhs_p])
        sol = spla.spsolve(A, rhs)
        u = np.zeros(nu, dtype=complex)
        u[u_free] = sol[: len(u_free)]
        for d, v in iface_uz.items():
            u[d] = v
        phi = np.zeros(nphi, dtype=complex)
        phi[red] = sol[len(u_free):]
        for d, v in fixed.items():
            phi[d] = v

        res_u = Auu @ u + self.Kuphi @ phi
        f_if = res_u[[2 * i + 1 for i in self.iface]]
        v_el = phi[master] if master is not None else 0.0
        q_el = complex(-sum(res_u * 0))  # placeholder, replaced below
        # electrode charge from the potential residual
        res_phi = self.Kuphi.T @ u - self.Kphiphi @ phi
        el_ids = e0 if (master is not None) else (e1 if bc == "drive" else e0)
        q_el = -sum(res_phi[d] for d in el_ids)
        if return_all:
            return f_if, q_el, v_el, u, phi
        return f_if, q_el, v_el

    # ------------------------------------------------------------ modal ops
    def modal(self, basis, z_load=None, bc="short", vt=0.0):
        """Return (S, g, extra) for the N radial modes.

        S[i,j] = - integral of sigma_zz(r) phi_i(r) over the interface when the
                 interface normal displacement is phi_j(r).
        g[i]   = electrode voltage when the interface moves in mode i (passive
                 receiver with the given load).
        """
        N = len(basis)
        nodes, r = self.nodes, self.nodes[self.iface, 0]
        Phi = np.array([[b(rr) for rr in r] for b in basis])   # N x n_iface
        # area weights for the discrete projection: consistent nodal weights
        # (the P2 reaction f_d already equals integral N_d t dA, so summing
        #  phi_i(r_d) * f_d is the exact projection)
        S = np.zeros((N, N), dtype=complex)
        g = np.zeros(N, dtype=complex)
        for j in range(N):
            phi_j = basis[j]
            f_if, q, v = self.solve(iface_w=lambda rr, b=phi_j: b(rr),
                                    vt=vt, bc=bc, z_load=z_load)
            S[:, j] = -Phi @ f_if
            g[j] = v
        return S, g


def projection_matrix(component, basis):
    r = component.nodes[component.iface, 0]
    return np.array([[b(rr) for rr in r] for b in basis])


if __name__ == "__main__":
    import sys
    f = 4.70e6
    basis = legendre_basis(4)
    src = Component(f, mirror=False)
    S, g = src.modal(basis, bc="short")
    print("source short-circuit modal stiffness S (N/m):")
    print(np.array2string(S, precision=4))
    fb = None
    f_if, q, v = src.solve(iface_w=None, vt=1.0, bc="drive")
    Phi = projection_matrix(src, basis)
    fb = Phi @ f_if
    print("blocked modal force fb (N) at Vin=1 V:", np.array2string(fb, precision=4))
