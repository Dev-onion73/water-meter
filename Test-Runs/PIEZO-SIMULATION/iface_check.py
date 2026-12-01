#!/usr/bin/env python3
"""Consistency checks + artifact export for the distributed PZT interface.

Checks
------
1. S is symmetric (a passive linear component has a symmetric complex stiffness).
2. Im(S) at the operating frequency is positive semi-definite (dissipative).
3. Modal self-consistency: for an arbitrary smooth interface motion w(r) the
   modal force recovered directly from the FE reaction equals -S v, where v is
   the exact modal decomposition of w. This validates the projection pair
   (v_i, f_i) used in the coupling.
4. DC check: the component interface stiffness -> 0 as f -> 0. That is the
   correct behaviour for a layer free on its far face (a rigid translation is a
   zero-energy mode), and it is why a "static spring" cross-check is NOT
   applicable to this component.

Artifacts
---------
results/iface_modal_S.csv        Re/Im of the N x N modal dynamic stiffness
results/iface_blocked_p.csv      blocked interface nodal force (r, Re, Im)
results/iface_modes.json         scalars and check results
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import iface_modes as im

RES = Path(__file__).resolve().parent / "results"
N = 4
F_OP = 4.70e6
VIN = 1.0


def main():
    basis = im.legendre_basis(N)

    # ---------------- 1/2: symmetry and dissipation -----------------------
    comp = im.Component(F_OP, mirror=False, nr=80, nz_pzt=8, nz_ep=2)
    S, _ = comp.modal(basis, bc="short")
    sym = float(np.max(np.abs(S - S.T)) / np.max(np.abs(S)))
    ev_im = np.linalg.eigvalsh(S.imag)
    print(f"1. S symmetry error (relative)  = {sym:.3e}")
    print(f"2. eig Im(S) at {F_OP/1e6:.2f} MHz     = {ev_im}")

    # ---------------- 3: modal self-consistency ---------------------------
    def w_fun(r):
        rho = np.asarray(r) / im.R_PZT
        return 1.0 - rho ** 2 + 0.3 * rho ** 4

    r_if = comp.nodes[comp.iface, 0]
    lg = np.polynomial.legendre.leggauss(8)
    v = np.zeros(N)
    for k, b in enumerate(basis):
        acc = 0.0
        for i in range(len(r_if) - 1):
            ra, rb = r_if[i], r_if[i + 1]
            jac = 0.5 * (rb - ra)
            for xi, wt in zip(*lg):
                r = 0.5 * (1 - xi) * ra + 0.5 * (1 + xi) * rb
                Nn = np.array([0.5 * (1 - xi), 0.5 * (1 + xi)])
                wk = Nn[0] * w_fun(ra) + Nn[1] * w_fun(rb)
                acc += b(r) * wk * (2 * np.pi * r * jac) * wt
        v[k] = acc / im.DISC_AREA
    f_if, _, _ = comp.solve(iface_w=w_fun, vt=0.0, bc="short")
    Phi = im.projection_matrix(comp, basis)
    f_direct = Phi @ f_if
    f_modal = -(S @ v)
    err = float(np.max(np.abs(f_direct - f_modal)) / np.max(np.abs(f_direct)))
    print(f"3. modal self-consistency |f_direct + S v| / |f| = {err:.3e}")

    # ---------------- 4: DC behaviour -------------------------------------
    comp0 = im.Component(1.0, mirror=False, nr=80, nz_pzt=8, nz_ep=2,
                         q_pzt=1e12, tan_d=0.0, q_ep=1e12)
    S0, _ = comp0.modal(basis, bc="short")
    print(f"4. max|S(f=1 Hz)| = {np.max(np.abs(S0)):.3e} N/m "
          f"(-> 0 expected for a free-backed layer)")

    # ---------------- blocked force + artifacts ---------------------------
    f_if_b, q_src, _ = comp.solve(iface_w=None, vt=VIN, bc="drive")
    fb = Phi @ f_if_b
    print("blocked modal force fb (N) =", np.array2string(fb, precision=4))
    print("total blocked force (N)    =", fb[0] * np.sqrt(2.0))
    print("S =", np.array2string(S, precision=4))

    np.savetxt(RES / "iface_blocked_p.csv",
               np.column_stack([r_if, f_if_b.real, f_if_b.imag]), delimiter=",",
               header="r,f_nodal_re,f_nodal_im  (N, full 2*pi ring)", comments="")
    np.savetxt(RES / "iface_modal_S.csv",
               np.column_stack([S.real.ravel(), S.imag.ravel()]), delimiter=",",
               header="S_re,S_im (row-major %dx%d)" % (N, N), comments="")
    out = dict(f=F_OP, Vin=VIN, N=N,
               S_symmetry_err=sym,
               eig_Im_S=[float(x) for x in ev_im],
               modal_self_consistency_err=err,
               DC_max_abs_S=float(np.max(np.abs(S0))),
               fb_re=[float(x.real) for x in fb],
               fb_im=[float(x.imag) for x in fb],
               F_blocked_total=[float((fb[0] * np.sqrt(2.0)).real),
                                float((fb[0] * np.sqrt(2.0)).imag)],
               q_source_1V=[float(q_src.real), float(q_src.imag)])
    (RES / "iface_modes.json").write_text(json.dumps(out, indent=2))
    print("wrote results/iface_modes.json, iface_modal_S.csv, iface_blocked_p.csv")


if __name__ == "__main__":
    main()
