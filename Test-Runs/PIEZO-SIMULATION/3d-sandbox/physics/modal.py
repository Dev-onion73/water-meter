"""modal.py — whole-band response from ONE symmetric eigenproblem.

Why this is the right solver here
---------------------------------
The damping used throughout is proportional (Rayleigh, stiffness-proportional):

    A(w) = (1 + i*eta) K - w^2 M

With proportional damping the mode shapes are REAL and frequency independent, so

    u(w) = sum_r  phi_r (phi_r^T f) / ( (1+i*eta) k_r - w^2 m_r )

Once the eigenpairs (lambda_r, phi_r) are known, the response at ANY frequency
is a sum over modes. One eigendecomposition replaces a factorisation per
frequency.

Cost comparison for a band sweep of P points:

    direct   : P complex factorisations     (P * ~2.4 s at n=60, 15M fill each)
    modal    : 1 symmetric eigendecomposition + P cheap sums

The eigenvalue problem is also much cheaper than a factorisation: it is real
symmetric, it only needs the lowest Nmodes, and `eigsh` with shift-invert
reuses ONE real factorisation for all requested modes.

Scope and limits
----------------
Valid only for proportional damping. If the model later gets radiation
impedance (frequency dependent, non-proportional) this must revert to the
per-frequency direct solve, or use a complex modal method.
"""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

import piezo3d as P


def prepare_modal(mesh, *, loss: float = 1.0 / 30, z_load: float = 50.0,
                  nmode: int = 60, fix_sides: bool = True) -> dict:
    """Assemble and compute the lowest `nmode` real modes of the dry structure."""
    prep = P.prepare(mesh, loss_plate=0.0, loss_pzt=0.0,
                     fix_sides=fix_sides, z_load=z_load)
    K = sp.csc_matrix(prep["Kuu_ff"].real.astype(np.float64))
    M = sp.csc_matrix(prep["M_ff"].real.astype(np.float64))
    n = K.shape[0]
    k = min(nmode, n - 2)
    vals, vecs = spla.eigsh(K, k=k, M=M, sigma=0.0, which="LM")
    order = np.argsort(vals)
    vals = vals[order]
    vecs = vecs[:, order]
    prep.update({
        "modal_vals": vals,          # lambda_r = w_r^2
        "modal_vecs": vecs,          # columns phi_r, M-normalised
        "nmode": len(vals),
        "loss": loss,
        "modal": True,
    })
    return prep


def solve_modal(prep: dict, *, f: float, vin: float = 1.0,
                z_load: float = 50.0) -> dict:
    """Frequency response by modal superposition."""
    w = 2 * np.pi * f
    eta = prep["loss"]
    vals = prep["modal_vals"]
    vecs = prep["modal_vecs"]

    # forced response of the mechanical block
    asm = prep["asm"]
    fixed_ids = prep["fixed_ids"]
    fixed_phi = {d: 0.0 for d in fixed_ids}
    for d in prep["tx_phi"]:
        fixed_phi[d] = vin
    phifix = np.array([fixed_phi[d] for d in fixed_ids], complex)
    rhs_u = -(prep["Kuphi_f"] @ phifix)[prep["free_u"]]

    # modal projection of the load
    q = vecs.T @ rhs_u                      # (nmode,)
    denom = (1.0 + 1j * eta) * vals - w * w
    coef = q / denom
    u_free = vecs @ coef

    return _finish(prep, f, vin, z_load, u_free)


def _finish(prep: dict, f: float, vin: float, z_load: float,
            u_free: np.ndarray) -> dict:
    """Shared post-processing: potentials, V2, Zin, P_load."""
    asm = prep["asm"]
    nu = prep["nu"]
    w = 2 * np.pi * f
    free_u = prep["free_u"]
    Pmat = prep["P"]
    master = prep["master"]
    col = prep["col"]
    fixed_ids = prep["fixed_ids"]

    fixed_phi = {d: 0.0 for d in fixed_ids}
    for d in prep["tx_phi"]:
        fixed_phi[d] = vin

    u = np.zeros(nu, complex)
    u[free_u] = u_free

    # potentials from the second block row:  B^T u - C phi = fp
    Kuphi_r = prep["Kphi_r"]
    Kpp_r = prep["Kpp_r"].tolil()
    if z_load > 0:
        Kpp_r[col[master], col[master]] += 1.0 / (1j * w * z_load)
    phifix = np.array([fixed_phi[d] for d in fixed_ids], complex)
    B_f = Kuphi_r[free_u, :]
    rhs_p = (Pmat.T @ prep["Kpp_f"]) @ phifix
    phi_red = np.linalg.solve(
        np.asarray(Kpp_r.todense()),
        np.asarray(B_f.T @ u_free).ravel() - rhs_p)
    phi = np.asarray(Pmat @ phi_red).ravel()
    for d, v in fixed_phi.items():
        phi[d] = v

    v2 = complex(phi[master])
    res_phi = asm.Kuphi.T @ u - asm.Kphiphi @ phi
    q_src = -sum(res_phi[d] for d in fixed_ids
                 if abs(fixed_phi[d] - vin) < 1e-12)
    i_src = 1j * w * q_src if abs(vin) > 0 else 0.0
    zin = complex(vin / i_src) if abs(i_src) > 0 else complex(np.inf)
    p_load = 0.5 * abs(v2) ** 2 / z_load if z_load > 0 else 0.0
    return {
        "f": f, "vin": vin, "z_load": z_load,
        "v2": v2, "abs_v2": abs(v2),
        "zin": zin, "re_zin": zin.real, "p_load": p_load,
        "i_source": complex(i_src),
        "uz_max": float(np.abs(u[2::3]).max()),
        "nmode": prep.get("nmode"),
    }
