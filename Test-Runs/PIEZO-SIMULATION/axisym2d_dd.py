#!/usr/bin/env python3
"""2D axisymmetric Q4 piezo stack with exact electrodes and a receiver load.

Geometry:
  PZT-1 / epoxy / 316L plate / epoxy / PZT-2.
  PZT and epoxy radius 7 mm; 316L plate radius 25 mm; air outside the PZT stack.

Electrical:
  PZT-1 bottom = 0 V, PZT-1 top = Vin.
  PZT-2 bottom = 0 V, PZT-2 top = one equipotential V2.
  V2 is loaded by Z_load (50 ohm default).

This is deliberately a finite plate, not a 7 mm cylinder. The outer metal edge
is free; PML/radiation is a separate refinement.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


@dataclass
class Params:
    r_pzt: float = 7.0e-3
    r_plate: float = 25.0e-3
    t_pzt: float = 0.4e-3
    t_ep: float = 30.0e-6
    t_plate: float = 3.0e-3
    vin: float = 1.0
    z_load: float = 50.0
    f: float = 5.28e6
    rho_pzt: float = 7600.0
    rho_ep: float = 1100.0
    rho_plate: float = 8000.0
    rho_air: float = 1.2
    e_ep: float = 4.0e9
    nu_ep: float = 0.35
    e_plate: float = 193.0e9
    nu_plate: float = 0.28
    e_air: float = 1.0e6
    nu_air: float = 0.30
    q_pzt: float = 500.0
    tan_d: float = 0.006
    q_ep: float = 50.0
    q_plate: float = 500.0
    q_air: float = 50.0
    z_rad: float = 44.4e6  # steel rho*c; dashpot at the outer plate edge
    reverse: bool = False


# PZT-4 / Navy I
C11, C12, C13, C33, C44 = 139e9, 77.8e9, 74.3e9, 115e9, 25.6e9
E31, E33, E15 = -5.2, 15.1, 12.7
EPS11S, EPS33S = 7.1e-9, 5.3e-9


def iso(E: float, nu: float) -> tuple[float, float, float]:
    lam = E * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    mu = E / (2.0 * (1.0 + nu))
    return lam + 2.0 * mu, lam, mu


def C_pzt(loss: complex) -> np.ndarray:
    return np.array(
        [
            [C11, C13, C12, 0.0],
            [C13, C33, C13, 0.0],
            [C12, C13, C11, 0.0],
            [0.0, 0.0, 0.0, C44],
        ],
        dtype=complex,
    ) * loss


def C_iso(E: float, nu: float, loss: complex) -> np.ndarray:
    c11, c12, c44 = iso(E, nu)
    return np.array(
        [
            [c11, c12, c12, 0.0],
            [c12, c11, c12, 0.0],
            [c12, c12, c11, 0.0],
            [0.0, 0.0, 0.0, c44],
        ],
        dtype=complex,
    ) * loss


def e_matrix() -> np.ndarray:
    return np.array(
        [
            [0.0, 0.0, 0.0, E15],
            [E31, E33, E31, 0.0],
        ],
        dtype=complex,
    )


def eps_matrix(loss: complex) -> np.ndarray:
    return np.diag([EPS11S, EPS33S]).astype(complex) * loss


def build_mesh(p: Params, nr_fine: int = 60, nr_coarse: int = 20,
               nz_pzt: int = 4, nz_ep: int = 2, nz_plate: int = 40):
    z0 = 0.0
    z1 = p.t_pzt
    z2 = z1 + p.t_ep
    z3 = z2 + p.t_plate
    z4 = z3 + p.t_ep
    z5 = z4 + p.t_pzt

    zs = [z0]
    for a, b, n in (
        (z0, z1, nz_pzt),
        (z1, z2, nz_ep),
        (z2, z3, nz_plate),
        (z3, z4, nz_ep),
        (z4, z5, nz_pzt),
    ):
        zs.extend(np.linspace(a, b, n + 1)[1:])
    zs = np.array(zs)

    rs = np.concatenate(
        [
            np.linspace(0.0, p.r_pzt, nr_fine + 1),
            np.linspace(p.r_pzt, p.r_plate, nr_coarse + 1)[1:],
        ]
    )

    nodes = np.array([(r, z) for z in zs for r in rs], dtype=float)
    elems = []
    for j in range(len(zs) - 1):
        for i in range(len(rs) - 1):
            n0 = j * len(rs) + i
            elems.append((n0, n0 + 1, n0 + len(rs) + 1, n0 + len(rs), j))
    return nodes, elems, zs, rs


def material_id(r: float, z: float, p: Params) -> int:
    """0 PZT1, 1 epoxy1, 2 plate, 3 epoxy2, 4 PZT2, 5 air."""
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


def material_data(mid: int, p: Params):
    if mid == 0 or mid == 4:
        return (C_pzt(1.0 + 1j / p.q_pzt), e_matrix(),
                eps_matrix(1.0 - 1j * p.tan_d), p.rho_pzt)
    if mid == 1 or mid == 3:
        return C_iso(p.e_ep, p.nu_ep, 1.0 + 1j / p.q_ep), None, None, p.rho_ep
    if mid == 2:
        return C_iso(p.e_plate, p.nu_plate, 1.0 + 1j / p.q_plate), None, None, p.rho_plate
    return C_iso(p.e_air, p.nu_air, 1.0 + 1j / p.q_air), None, None, p.rho_air


def assemble(p: Params, nodes, elems):
    nnode = len(nodes)
    nu = 2 * nnode
    eps = 1e-12

    p1_nodes = [i for i, (r, z) in enumerate(nodes)
                if r <= p.r_pzt + eps and z <= p.t_pzt + eps]
    p2_nodes = [i for i, (r, z) in enumerate(nodes)
                if r <= p.r_pzt + eps
                and z >= p.t_pzt + 2 * p.t_ep + p.t_plate - eps]
    phi1 = {n: k for k, n in enumerate(p1_nodes)}
    phi2 = {n: len(p1_nodes) + k for k, n in enumerate(p2_nodes)}
    nphi = len(phi1) + len(phi2)

    Kuu = sp.lil_matrix((nu, nu), dtype=complex)
    M = sp.lil_matrix((nu, nu), dtype=complex)
    Kuphi = sp.lil_matrix((nu, nphi), dtype=complex)
    Kphiphi = sp.lil_matrix((nphi, nphi), dtype=complex)

    g = 1.0 / np.sqrt(3.0)
    gps = [(-g, -g), (g, -g), (g, g), (-g, g)]

    for (n0, n1, n2, n3, _jl) in elems:
        ids = [n0, n1, n2, n3]
        xy = nodes[ids]
        r_nodes = xy[:, 0]
        z_nodes = xy[:, 1]
        rc = 0.25 * r_nodes.sum()
        zc = 0.25 * z_nodes.sum()
        mid = material_id(rc, zc, p)
        C, e, epsm, rho = material_data(mid, p)

        for gx, gy in gps:
            N = 0.25 * np.array([
                (1 - gx) * (1 - gy),
                (1 + gx) * (1 - gy),
                (1 + gx) * (1 + gy),
                (1 - gx) * (1 + gy),
            ])
            dN_dxi = 0.25 * np.array([-(1 - gy), (1 - gy), (1 + gy), -(1 + gy)])
            dN_deta = 0.25 * np.array([-(1 - gx), -(1 + gx), (1 + gx), (1 - gx)])
            J = np.array([
                [dN_dxi @ r_nodes, dN_dxi @ z_nodes],
                [dN_deta @ r_nodes, dN_deta @ z_nodes],
            ])
            detJ = np.linalg.det(J)
            if detJ <= 0:
                continue
            invJ = np.linalg.inv(J)
            grads = np.array([dN_dxi, dN_deta]).T @ invJ
            rq = N @ r_nodes
            if rq <= 0:
                continue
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

            if mid in (0, 4):
                pids = [(phi1[n]) if mid == 0 else (phi2[n]) for n in ids]
                Bphi = np.zeros((2, 4), dtype=complex)
                for a in range(4):
                    Bphi[0, a] = -grads[a, 0]
                    Bphi[1, a] = -grads[a, 1]
                Kuphi[np.ix_(idx_u, pids)] -= fac * (Bu.T @ e.T @ Bphi)
                Kphiphi[np.ix_(pids, pids)] += fac * (Bphi.T @ epsm @ Bphi)

    return (Kuu.tocsr(), M.tocsr(), Kuphi.tocsr(), Kphiphi.tocsr(),
            phi1, phi2, p1_nodes, p2_nodes)


def add_radial_dashpot(p: Params, nodes, elems, Kuu, f: float):
    """Approximate radiation into an infinite plate at r = r_plate.

    A local dashpot traction t = -Z v is added on the metal outer edge.
    This is not a full PML, but it removes the strongest edge reflections.
    """
    if f <= 0 or p.z_rad <= 0:
        return Kuu
    w = 2 * np.pi * f
    eps = 1e-12
    z3 = p.t_pzt + p.t_ep
    z4 = z3 + p.t_plate
    Kuu = Kuu.tolil()
    for (n0, n1, n2, n3, _jl) in elems:
        for a, b in ((n0, n1), (n1, n2), (n2, n3), (n3, n0)):
            ra, za = nodes[a]
            rb, zb = nodes[b]
            if abs(ra - p.r_plate) > eps or abs(rb - p.r_plate) > eps:
                continue
            if not (z3 - eps <= za <= z4 + eps and z3 - eps <= zb <= z4 + eps):
                continue
            # 2-point Gauss on the edge
            length = abs(zb - za)
            for xi, wt in ((-1 / np.sqrt(3), 1.0), (1 / np.sqrt(3), 1.0)):
                N = np.array([0.5 * (1 - xi), 0.5 * (1 + xi)])
                fac = 2 * np.pi * p.r_plate * (length / 2.0) * wt
                idx = [2 * a, 2 * a + 1, 2 * b, 2 * b + 1]
                for i in range(2):
                    for j in range(2):
                        Kuu[idx[2 * i], idx[2 * j]] += 1j * w * p.z_rad * fac * N[i] * N[j]
                        Kuu[idx[2 * i + 1], idx[2 * j + 1]] += 1j * w * p.z_rad * fac * N[i] * N[j]
    return Kuu.tocsr()


def electrical_constraints(p: Params, nodes, phi1, phi2, p1_nodes, p2_nodes):
    eps = 1e-12
    z2 = p.t_pzt
    z5 = p.t_pzt + 2 * p.t_ep + p.t_plate
    z6 = z5 + p.t_pzt

    fixed = {}
    if not p.reverse:
        # PZT-1 source, PZT-2 receiver.
        for n in p1_nodes:
            _, z = nodes[n]
            if abs(z) < eps:
                fixed[phi1[n]] = 0.0
            elif abs(z - z2) < eps:
                fixed[phi1[n]] = p.vin
        for n in p2_nodes:
            _, z = nodes[n]
            if abs(z - z5) < eps:
                fixed[phi2[n]] = 0.0
        top = [n for n in p2_nodes if abs(nodes[n, 1] - z6) < eps]
        master = phi2[min(top, key=lambda n: nodes[n, 0])]
        slaves = sorted({phi2[n] for n in top} - {master})
    else:
        # PZT-2 source, PZT-1 receiver.
        for n in p2_nodes:
            _, z = nodes[n]
            if abs(z - z5) < eps:
                fixed[phi2[n]] = 0.0
            elif abs(z - z6) < eps:
                fixed[phi2[n]] = p.vin
        for n in p1_nodes:
            _, z = nodes[n]
            if abs(z) < eps:
                fixed[phi1[n]] = 0.0
        top = [n for n in p1_nodes if abs(nodes[n, 1] - z2) < eps]
        master = phi1[min(top, key=lambda n: nodes[n, 0])]
        slaves = sorted({phi1[n] for n in top} - {master})

    if not top:
        raise RuntimeError("no receiver top-electrode nodes found")
    return fixed, master, slaves


def reduce_potentials(Kuphi, Kphiphi, nphi, fixed, master, slaves):
    fixed_ids = np.array(sorted(fixed.keys()), dtype=int)
    fixed_set = set(fixed_ids.tolist())
    slave_set = set(slaves)
    free = np.array(
        [i for i in range(nphi)
         if i not in fixed_set and i not in slave_set and i != master],
        dtype=int,
    )
    red_ids = np.concatenate([free, [master]])
    col = {d: k for k, d in enumerate(red_ids.tolist())}

    P = sp.lil_matrix((nphi, len(red_ids)), dtype=complex)
    for k, d in enumerate(free):
        P[d, k] = 1.0
    P[master, col[master]] = 1.0
    for s in slaves:
        P[s, col[master]] = 1.0
    P = P.tocsr()

    Kuphi_r = Kuphi @ P
    Kphiphi_r = P.T @ Kphiphi @ P
    return Kuphi_r, Kphiphi_r, P, fixed_ids, free, master, col


def solve_case(p: Params, nr_fine=60, nr_coarse=20, nz_pzt=4, nz_ep=2, nz_plate=40,
               return_fields=False, interface_z=None, interface_v=0.0):
    nodes, elems, zs, rs = build_mesh(p, nr_fine, nr_coarse, nz_pzt, nz_ep, nz_plate)
    Kuu, M, Kuphi, Kphiphi, phi1, phi2, p1n, p2n = assemble(p, nodes, elems)
    Kuu = add_radial_dashpot(p, nodes, elems, Kuu, p.f)
    nphi = Kuphi.shape[1]
    nu = Kuu.shape[0]
    w = 2 * np.pi * p.f

    fixed, master, slaves = electrical_constraints(p, nodes, phi1, phi2, p1n, p2n)
    Kuphi_r, Kphiphi_r, P, fixed_ids, free, master, cmap = reduce_potentials(
        Kuphi, Kphiphi, nphi, fixed, master, slaves
    )
    mcol = cmap[master]

    if p.z_load > 0:
        Kphiphi_r = Kphiphi_r.tolil()
        if abs(w) > 0:
            y_load = 1.0 / (1j * w * p.z_load)
        else:
            y_load = 1.0 / p.z_load
        Kphiphi_r[mcol, mcol] += y_load
        Kphiphi_r = Kphiphi_r.tocsr()

    axis_u = [2 * i for i, (r, _) in enumerate(nodes) if abs(r) < 1e-14]
    for i, (r, z) in enumerate(nodes):
        if abs(r) < 1e-14 and abs(z) < 1e-14:
            axis_u.append(2 * i + 1)

    iface_nodes = []
    if interface_z is not None:
        iface_nodes = [i for i, (r, z) in enumerate(nodes)
                       if r <= p.r_pzt + 1e-12 and abs(z - interface_z) < 1e-12]
    iface_u = [2 * i + 1 for i in iface_nodes]

    u_fixed = np.array(sorted(set(axis_u + iface_u)), dtype=int)
    u_free = np.setdiff1d(np.arange(nu), u_fixed, assume_unique=True)

    Auu = Kuu - (w * w) * M
    phi_fixed_vals = np.array([fixed[i] for i in fixed_ids], dtype=complex) if len(fixed_ids) else np.zeros(0, dtype=complex)

    Kuphi_f = Kuphi[:, fixed_ids] if len(fixed_ids) else sp.csr_matrix((nu, 0), dtype=complex)
    Kphiphi_f = Kphiphi[:, fixed_ids] if len(fixed_ids) else sp.csr_matrix((nphi, 0), dtype=complex)
    rhs_u = -(Kuphi_f @ phi_fixed_vals)
    if iface_u and abs(interface_v) > 0:
        rhs_u = rhs_u - Auu[:, iface_u] @ np.full(len(iface_u), interface_v, dtype=complex)
    rhs_p = (P.T @ Kphiphi_f) @ phi_fixed_vals

    A = sp.bmat([
        [Auu[u_free, :][:, u_free], Kuphi_r[u_free, :]],
        [Kuphi_r[u_free, :].T, -Kphiphi_r],
    ], format="csc")
    rhs = np.concatenate([rhs_u[u_free], rhs_p])

    try:
        sol = spla.spsolve(A, rhs)
    except Exception as exc:
        raise RuntimeError(f"solve failed: {exc}") from exc

    u = np.zeros(nu, dtype=complex)
    u[u_free] = sol[: len(u_free)]
    phi_red = sol[len(u_free):]
    phi = np.asarray(P @ phi_red).ravel()
    for d, v in fixed.items():
        phi[d] = v

    # Reaction charge at the source electrode. The sign convention is chosen so
    # that a capacitive source has positive imaginary current and positive input
    # power.
    res_phi = Kuphi.T @ u - Kphiphi @ phi
    source_q = -sum(res_phi[d] for d in fixed_ids
                    if abs(fixed[d] - p.vin) < 1e-12)
    i_source = 1j * w * source_q
    v2 = phi[master]
    i_load = v2 / p.z_load if p.z_load > 0 else 0.0
    p_load = 0.5 * abs(v2) ** 2 / p.z_load if p.z_load > 0 else 0.0

    ur = u[0::2]
    uz = u[1::2]
    res_u = Auu @ u + Kuphi @ phi
    f_interface = complex(sum(res_u[2 * i + 1] for i in iface_nodes)) if iface_nodes else 0j
    result = dict(
        f=p.f,
        nr_fine=nr_fine, nr_coarse=nr_coarse,
        nz=(nz_pzt, nz_ep, nz_plate),
        nnode=len(nodes), nphi=nphi,
        phi1=float(np.max(np.abs(phi[list(phi1.values())]))),
        phi2=float(abs(v2)),
        v2=complex(v2),
        i_source=complex(i_source),
        z_source=complex(p.vin / i_source) if abs(i_source) > 0 else None,
        i_load=complex(i_load),
        p_load=float(p_load),
        ur=float(np.max(np.abs(ur))),
        uz=float(np.max(np.abs(uz))),
        source_q=complex(source_q),
        F_interface=f_interface,
        n_interface=len(iface_nodes),
    )
    if return_fields:
        result["_u"] = u
        result["_phi"] = phi
        result["_nodes"] = nodes
        result["_elems"] = elems
        result["_phi1"] = phi1
        result["_phi2"] = phi2
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--f", type=float, default=5.28e6)
    ap.add_argument("--zload", type=float, default=50.0)
    ap.add_argument("--nr-fine", type=int, default=60)
    ap.add_argument("--nr-coarse", type=int, default=20)
    ap.add_argument("--nz-pzt", type=int, default=4)
    ap.add_argument("--nz-ep", type=int, default=2)
    ap.add_argument("--nz-plate", type=int, default=40)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Params(f=args.f, z_load=args.zload)
    r = solve_case(p, args.nr_fine, args.nr_coarse,
                   args.nz_pzt, args.nz_ep, args.nz_plate)
    print(json.dumps(r, indent=2, default=str))


if __name__ == "__main__":
    main()
