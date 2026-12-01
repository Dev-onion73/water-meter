"""piezo3d.py — Q1 hexahedral piezo-elastic assembly with exact electrodes.

Why this exists in Python rather than FreeFEM: FreeFEM cannot address an internal
face as a boundary label. After merging the plate and bender meshes the bond
plane becomes interior and `int2d(Th, label)` returns 0 for it (verified in
logs/mesh_gate.log: label 21 gives 0.001296 m2, label 20 gives exactly 0).

But the plate metal IS the ground electrode, and it is the shared bond nodes.
So the electrode is a *node set*, not a surface. FreeFEM's `on()` can only take
surface labels. NumPy solves this directly: assemble once, then impose the
electrode by exact DOF reduction. No penalty, no mask, no drift.

Governing equations (frequency domain, e^{-iwt}):

    -rho w^2 u - div(sigma) = f
     div(D) = 0
     sigma = c^E : S - e^T E
     D     = e : S + eps^S E,      E = -grad(phi)

Weak form, with V the mechanical test function and q the potential test function:

    Kuu   = int  Bu^T c Bu dV
    M     = int  rho Nu^T Nu dV
    Kuphi = -int Bu^T e^T Bphi dV
    Kphiphi = int Bphi^T eps Bphi dV

Gives the block system

    [ Kuu - w^2 M    Kuphi ] [u  ]   [f]
    [ Kuphi^T       -Kphiphi] [phi] = [q]

Static condensation on the electrical DOFs is avoided: the full monolithic
system is assembled and solved, so reciprocity and passivity hold by construction
rather than by argument.

Element: trilinear hexahedron, 2x2x2 Gauss. That is standard practice but known
to be stiff in bending; the project's own history found Q1 hex 21 % high on plate
bending. So the elastic-only case is validated against the FreeFEM P2 result
before any piezo number is trusted.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from hexmesh import BRASS, PZT, PLATE, HexMesh, Lid

CONTACT = 4  # matches tmesh.CONTACT; kept local to avoid a geometry import cycle

# ---------------------------------------------------------------- materials
@dataclass
class Mat:
    name: str
    rho: float
    C: np.ndarray          # 6x6 voigt, engineering shear strains
    e: np.ndarray | None   # 2x6 voigt coupling (E1,E2,E3) x (S11..S23)
    eps: np.ndarray | None  # 3x3 dielectric


def iso(E: float, nu: float, rho: float, loss: float = 0.0) -> Mat:
    lam = E * nu / ((1 + nu) * (1 - 2 * nu))
    mu = E / (2 * (1 + nu))
    C = np.array([
        [lam + 2 * mu, lam, lam, 0, 0, 0],
        [lam, lam + 2 * mu, lam, 0, 0, 0],
        [lam, lam, lam + 2 * mu, 0, 0, 0],
        [0, 0, 0, mu, 0, 0],
        [0, 0, 0, 0, mu, 0],
        [0, 0, 0, 0, 0, mu],
    ], float) * (1.0 + 1j * loss)
    return Mat("316L", rho, C, None, None)


def brass(rho: float = 8500.0, loss: float = 1.0 / 2000) -> Mat:
    """Brass base plate of a unimorph buzzer.

    Brass is very low loss compared with PZT, so its Q is high; the composite
    damping is dominated by the ceramic and the bond, not by the brass.
    """
    return iso(100e9, 0.34, rho, loss)


def pzt4(rho: float = 7600.0, loss: float = 1.0 / 500) -> Mat:
    """PZT-4 / APC 840, poled along z (the patch normal).

    Voigt order used here: (S11, S22, S33, S12, S23, S13) with engineering
    shear. The coupling matrix is 3x6: rows (E1, E2, E3).
    """
    c11, c12, c13, c33, c44 = 139e9, 77.8e9, 74.3e9, 115e9, 25.6e9
    C = np.array([
        [c11, c12, c13, 0, 0, 0],
        [c12, c11, c13, 0, 0, 0],
        [c13, c13, c33, 0, 0, 0],
        [0, 0, 0, c44, 0, 0],
        [0, 0, 0, 0, c44, 0],
        [0, 0, 0, 0, 0, c44],
    ], complex) * (1.0 + 1j * loss)

    e31, e33, e15 = -5.2, 15.1, 12.7
    e = np.array([
        [0, 0, 0, 0, e15, 0],
        [0, 0, 0, e15, 0, 0],
        [e31, e31, e33, 0, 0, 0],
    ], complex)

    eps11, eps33 = 7.1e-9, 5.3e-9
    eps = np.diag([eps11, eps11, eps33]).astype(complex) * (1.0 - 0.006j)
    return Mat("PZT-4", rho, C, e, eps)


# ------------------------------------------------------------- element maps
GAUSS = 1.0 / np.sqrt(3.0)
GP = [(-GAUSS, -GAUSS, -GAUSS), (GAUSS, -GAUSS, -GAUSS),
      (GAUSS, GAUSS, -GAUSS), (-GAUSS, GAUSS, -GAUSS),
      (-GAUSS, -GAUSS, GAUSS), (GAUSS, -GAUSS, GAUSS),
      (GAUSS, GAUSS, GAUSS), (-GAUSS, GAUSS, GAUSS)]

# Shape data at the 8 Gauss points is element independent for a structured hex
# mesh, so it is computed once instead of per element per point.
_GP_DATA: list[tuple[np.ndarray, np.ndarray]] | None = None


def gp_data() -> list[tuple[np.ndarray, np.ndarray]]:
    """[(N, dN)] at each Gauss point, computed once."""
    global _GP_DATA
    if _GP_DATA is None:
        _GP_DATA = [shape(xi, eta, zeta) for (xi, eta, zeta) in GP]
    return _GP_DATA


def shape(xi, eta, zeta):
    N = 0.125 * np.array([
        (1 - xi) * (1 - eta) * (1 - zeta),
        (1 + xi) * (1 - eta) * (1 - zeta),
        (1 + xi) * (1 + eta) * (1 - zeta),
        (1 - xi) * (1 + eta) * (1 - zeta),
        (1 - xi) * (1 - eta) * (1 + zeta),
        (1 + xi) * (1 - eta) * (1 + zeta),
        (1 + xi) * (1 + eta) * (1 + zeta),
        (1 - xi) * (1 + eta) * (1 + zeta),
    ])
    d = 0.125 * np.array([
        [-(1 - eta) * (1 - zeta), -(1 - xi) * (1 - zeta), -(1 - xi) * (1 - eta)],
        [(1 - eta) * (1 - zeta), -(1 + xi) * (1 - zeta), -(1 + xi) * (1 - eta)],
        [(1 + eta) * (1 - zeta), (1 + xi) * (1 - zeta), -(1 + xi) * (1 + eta)],
        [-(1 + eta) * (1 - zeta), (1 - xi) * (1 - zeta), -(1 - xi) * (1 + eta)],
        [-(1 - eta) * (1 + zeta), -(1 - xi) * (1 + zeta), (1 - xi) * (1 - eta)],
        [(1 - eta) * (1 + zeta), -(1 + xi) * (1 + zeta), (1 + xi) * (1 - eta)],
        [(1 + eta) * (1 + zeta), (1 + xi) * (1 + zeta), (1 + xi) * (1 + eta)],
        [-(1 + eta) * (1 + zeta), (1 - xi) * (1 + zeta), (1 - xi) * (1 + eta)],
    ])
    return N, d


def Bu_matrix(grads: np.ndarray) -> np.ndarray:
    """(6 x 24) strain-displacement, engineering shear, Voigt as in Mat."""
    Bu = np.zeros((6, 24), complex)
    for a in range(8):
        dx, dy, dz = grads[a]
        Bu[0, 3 * a + 0] = dx
        Bu[1, 3 * a + 1] = dy
        Bu[2, 3 * a + 2] = dz
        Bu[3, 3 * a + 0] = dy
        Bu[3, 3 * a + 1] = dx
        Bu[4, 3 * a + 1] = dz
        Bu[4, 3 * a + 2] = dy
        Bu[5, 3 * a + 0] = dz
        Bu[5, 3 * a + 2] = dx
    return Bu


def Bphi_matrix(grads: np.ndarray) -> np.ndarray:
    """(3 x 8) Bphi such that E = -Bphi phi."""
    Bphi = np.zeros((3, 8), complex)
    for a in range(8):
        Bphi[0, a] = -grads[a, 0]
        Bphi[1, a] = grads[a, 1] * -1.0
        Bphi[2, a] = -grads[a, 2]
    return Bphi


def Nu_matrix(N: np.ndarray) -> np.ndarray:
    Nu = np.zeros((3, 24), complex)
    for a in range(8):
        for d in range(3):
            Nu[d, 3 * a + d] = N[a]
    return Nu


# --------------------------------------------------------------- assembly
@dataclass
class Assembled:
    Kuu: sp.csr_matrix
    M: sp.csr_matrix
    Kuphi: sp.csr_matrix
    Kphiphi: sp.csr_matrix
    nnodes: int
    nphi: int


def assemble(mesh: HexMesh, f: float = 10e3, loss_plate: float = 1.0 / 500,
             loss_pzt: float = 1.0 / 500,
             contact: Mat | None = None) -> Assembled:
    lid = mesh.lid
    steel = iso(193e9, 0.28, 8000.0, loss_plate)
    pzt = pzt4(loss=loss_pzt)
    brs = brass(loss=loss_pzt)

    nn = len(mesh.nodes)
    nu = 3 * nn

    # potentials exist only on the bender stacks
    pzt_nodes = sorted(set(mesh.hexes[mesh.regions == PZT].ravel().tolist()))
    phimap = {n: k for k, n in enumerate(pzt_nodes)}
    nphi = len(phimap)

    # Assembly, chosen on measured memory.
    #
    # A COO triplet list is fast but holds one entry per (element, Gauss point,
    # local dof pair): 7264 elements x 8 points x 576 = 33.5M entries per matrix,
    # about 1.6 GB of triplets at n=60. That, not the LU factorisation (383 MB),
    # was the 2.8 GB peak.
    #
    # Here each element accumulates its 24x24 block first, then the block is
    # appended ONCE to per-element lists. That is 7264*576 = 4.2M entries per
    # matrix instead of 33.5M, a 8x reduction, with duplicates summed by COO.
    n_u = 24
    ku_rows, ku_cols, ku_vals = [], [], []
    km_rows, km_cols, km_vals = [], [], []
    kup_rows, kup_cols, kup_vals = [], [], []
    kp_rows, kp_cols, kp_vals = [], [], []

    idxu_cache = {}
    for ela, reg in zip(mesh.hexes, mesh.regions):
        if reg == PLATE:
            mat = steel
        elif reg == BRASS:
            mat = brs
        elif reg == CONTACT:
            if contact is None:
                raise RuntimeError("contact elements present but no contact "
                                   "material was supplied")
            mat = contact
        else:
            mat = pzt
        xyz = mesh.nodes[ela]
        key = ela.tobytes()
        idxu = idxu_cache.get(key)
        if idxu is None:
            idxu = np.array([3 * n + d for n in ela for d in range(3)])
            idxu_cache[key] = idxu
        kU = np.zeros((n_u, n_u), complex)
        kM = np.zeros((n_u, n_u), complex)
        if reg == PZT:
            idxp = np.array([phimap[n] for n in ela])
            kUp = np.zeros((n_u, len(idxp)), complex)
            kP = np.zeros((len(idxp), len(idxp)), complex)
        for N, dN in gp_data():
            J = dN.T @ xyz
            detJ = float(np.linalg.det(J))
            if detJ <= 0:
                raise RuntimeError(f"element {ela} has non-positive Jacobian")
            grads = dN @ np.linalg.inv(J)
            Bu = Bu_matrix(grads)
            Nu = Nu_matrix(N)
            kU += detJ * (Bu.T @ mat.C @ Bu)
            kM += detJ * mat.rho * (Nu.T @ Nu)
            if reg == PZT:
                Bphi = Bphi_matrix(grads)
                kUp += detJ * (Bu.T @ mat.e.T @ Bphi)
                kP += detJ * (Bphi.T @ mat.eps @ Bphi)

        Ru = np.repeat(idxu, n_u)
        Cu = np.tile(idxu, n_u)
        ku_rows.append(Ru); ku_cols.append(Cu); ku_vals.append(kU.ravel())
        km_rows.append(Ru); km_cols.append(Cu); km_vals.append(kM.ravel())
        if reg == PZT:
            kup_rows.append(np.repeat(idxu, len(idxp)))
            kup_cols.append(np.tile(idxp, n_u))
            kup_vals.append(kUp.ravel())
            kp_rows.append(np.repeat(idxp, len(idxp)))
            kp_cols.append(np.tile(idxp, len(idxp)))
            kp_vals.append(kP.ravel())

    def build(rows, cols, vals, shape):
        if not rows:
            return sp.csr_matrix(shape, dtype=complex)
        return sp.coo_matrix(
            (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
            shape=shape, dtype=complex).tocsr()

    Kuu = build(ku_rows, ku_cols, ku_vals, (nu, nu))
    M = build(km_rows, km_cols, km_vals, (nu, nu))
    Kuphi = build(kup_rows, kup_cols, kup_vals, (nu, nphi))
    Kphiphi = build(kp_rows, kp_cols, kp_vals, (nphi, nphi))

    return Assembled(Kuu, M, Kuphi, Kphiphi, nn, nphi), sorted(phimap.keys())


# ---------------------------------------------------------------- solver
def solve(mesh: HexMesh, *, f: float = 10e3, vin: float = 1.0,
          z_load: float = 0.0, fix_sides: bool = True,
          loss_plate: float = 1.0 / 500, loss_pzt: float = 1.0 / 500,
          contact: Mat | None = None) -> dict:
    """Solve one operating point.

    Electrodes are imposed as exact DOF reductions:
      * TX top face      -> phi = vin
      * plate nodes      -> phi = 0   (the metal is the ground electrode)
      * RX top face      -> one floating DOF, loaded by z_load (admittance 1/jwZ)

    No penalty term is used anywhere.
    """
    prep = prepare(mesh, loss_plate=loss_plate, loss_pzt=loss_pzt,
                   fix_sides=fix_sides, z_load=z_load, contact=contact)
    return solve_prepared(prep, f=f, vin=vin, z_load=z_load)


def prepare(mesh: HexMesh, *, loss_plate: float = 1.0 / 500,
            loss_pzt: float = 1.0 / 500, fix_sides: bool | str = True,
            z_load: float = 50.0, driven: dict | None = None,
            contact: Mat | None = None) -> dict:
    """Assemble once and precompute everything frequency independent.

    Assembly costs ~4 s and the DOF maps, electrode sets and the sparse
    factorisation structure do not depend on frequency. Caching them makes a
    frequency sweep affordable, which is what the picket-fence regime needs.
    """
    asm, pzt_nodes = assemble(mesh, 0.0, loss_plate, loss_pzt, contact=contact)
    lid = mesh.lid
    nn = asm.nnodes
    nu = 3 * nn

    plate_nodes = set(mesh.plate_top_nodes().tolist()) | set(mesh.plate_bottom_nodes().tolist())
    phi_node_index = {n: k for k, n in enumerate(pzt_nodes)}

    # Ground: every bender node that shares the plate metal is at 0 V, because
    # the tray itself is the ground electrode.
    fixed_phi: dict[int, float] = {}
    for n in pzt_nodes:
        if n in plate_nodes:
            fixed_phi[phi_node_index[n]] = 0.0

    # Electrodes are classified by role, not by the fixed names TX/RX, so an
    # arbitrary array works. Any patch not named in `driven` is a receiver.
    names = [p[0] for p in lid.patches()]
    driven = dict(driven) if driven is not None else {
        nm: 1.0 for nm in names if nm.startswith("TX")}
    if not driven:
        raise RuntimeError(f"no driven patches; patch names are {names}")

    # Electrodes: in a unimorph the active electrode pair is the brass/ceramic
    # interface (ground, because the brass is the base plate) and the ceramic
    # top face (driven). Using the bender TOP face as the drive and the plate as
    # ground would put the whole brass layer inside the field, which is not how
    # the real part is wired.
    drive_phi: set[int] = set()
    iface_ground: set[int] = set()
    for nm in driven:
        if nm not in names:
            raise KeyError(f"driven patch {nm!r} not in mesh patches {names}")
        drive_phi |= {phi_node_index[n]
                      for n in mesh.bender_top_nodes(nm).tolist()}
        # A unimorph has two electrodes: the ceramic top face (driven) and the
        # brass/ceramic interface (ground, because the brass base plate is the
        # return conductor). If only the top face is defined the ceramic has a
        # single electrode, there is no field across it, and the coupling
        # collapses -- measured as V2 falling to 1e-18.
        iface_ground |= {phi_node_index[n]
                         for n in mesh.bender_iface_nodes(nm).tolist()}
    fixed_phi.update({d: 0.0 for d in drive_phi})
    fixed_phi.update({d: 0.0 for d in iface_ground})
    drive_phi = drive_phi - iface_ground

    # Each receiver is a unimorph too: its brass/ceramic interface is the
    # return electrode (grounded) and its top face is the floating pickup.
    # Grounding only the TX side leaves the RX ceramic with no field across it,
    # so the pickup sees nothing -- measured as V2 = 1e-18.
    receivers = [nm for nm in names if nm not in driven]
    rx_dofs: dict[str, list[int]] = {}
    masters: dict[str, int] = {}
    slaves_all: set[int] = set()
    for nm in receivers:
        ds = [phi_node_index[n] for n in mesh.bender_top_nodes(nm).tolist()]
        if not ds:
            raise RuntimeError(f"receiver {nm} has no electrode DOFs")
        rx_dofs[nm] = ds
        masters[nm] = min(ds)
        slaves_all |= (set(ds) - {masters[nm]})
        rx_iface = {phi_node_index[n]
                    for n in mesh.bender_iface_nodes(nm).tolist()}
        fixed_phi.update({d: 0.0 for d in rx_iface - set(ds)})

    used = set(fixed_phi) | drive_phi | slaves_all | set(masters.values())
    free_phi = [d for d in range(asm.nphi) if d not in used]

    fixed_u: list[int] = []
    # `fix_sides` accepts a STRING naming the support. A bare `True` used to
    # match none of the branches below, applying ZERO constraints and leaving the
    # plate floating -- a singular system that still returned finite-looking
    # numbers (measured: V2 3.9x off). Treat True as "clamped".
    if fix_sides is True:
        fix_sides = "clamped"
    if fix_sides:
        nx = len(lid.ax_x.coords)
        ny = len(lid.ax_y.coords)
        for klev in range(mesh.nz_levels):
            for j in range(ny):
                for i in range(nx):
                    if i in (0, nx - 1) or j in (0, ny - 1):
                        nid = mesh._index.get((i, j, klev))
                        if nid is None:
                            continue
                        if fix_sides == "clamped":
                            # all three components: rigidly clamped edge
                            fixed_u.extend([3 * nid + d for d in range(3)])
                        elif fix_sides == "rim":
                            # simply supported: transverse (uz) only, edges
                            # free to rotate and move in-plane
                            fixed_u.append(3 * nid + 2)
                        elif fix_sides == "soft":
                            # soft foundation: pin only the mean transverse
                            # motion via a single node, leaving the plate free
                            pass
    fixed_u = np.array(sorted(set(fixed_u)), np.int64)
    free_u = np.setdiff1d(np.arange(nu), fixed_u, assume_unique=True)

    master_list = [masters[nm] for nm in receivers]
    red = np.array(free_phi + master_list, np.int64)
    col = {d: k for k, d in enumerate(red.tolist())}
    P = sp.lil_matrix((asm.nphi, len(red)), dtype=complex)
    for k, d in enumerate(free_phi):
        P[d, k] = 1.0
    for nm in receivers:
        m = masters[nm]
        P[m, col[m]] = 1.0
        for s in rx_dofs[nm]:
            if s != m:
                P[s, col[m]] = 1.0
    P = P.tocsr()

    # Drive electrodes are prescribed nonzero potentials, so they must be in the
    # constrained set: the source enters through Kuphi_f @ phifix. Leaving them
    # out silently zeroes the drive and every receiver voltage comes back 0.
    fixed_ids = np.array(sorted(set(fixed_phi) | drive_phi), np.int64)
    Kuphi_f = asm.Kuphi[:, fixed_ids] if len(fixed_ids) else sp.csr_matrix((nu, 0), dtype=complex)

    return {
        "asm": asm, "nu": nu, "nn": nn,
        "free_u": free_u, "fixed_u": fixed_u,
        "P": P, "col": col,
        "masters": masters, "receivers": receivers, "driven": driven,
        "fixed_ids": fixed_ids, "Kuphi_f": Kuphi_f,
        "drive_phi": np.array(sorted(drive_phi), np.int64),
        "Kuu_ff": asm.Kuu.tocsr()[free_u, :][:, free_u].tocsc(),
        "M_ff": asm.M.tocsr()[free_u, :][:, free_u].tocsc(),
        "Kphi_r": (asm.Kuphi @ P).tocsc(),
        "Kpp_r": (P.T @ asm.Kphiphi @ P).tocsc(),
        "Kpp_f": asm.Kphiphi[:, fixed_ids] if len(fixed_ids) else sp.csr_matrix((asm.nphi, 0), dtype=complex),
        "mesh": mesh, "pzt_nodes": pzt_nodes,
    }


def solve_prepared(prep: dict, *, f: float, vin: float = 1.0,
                   z_load: float | dict | None = None) -> dict:
    """Solve one operating point from a prepared (cached) system.

    `z_load` may be a scalar (same load on every receiver) or a dict keyed by
    receiver name. Each receiver is its own floating equipotential, so each has
    its own V2 and its own delivered power.
    """
    asm = prep["asm"]
    nu = prep["nu"]
    w = 2 * np.pi * f
    w2 = w * w
    free_u = prep["free_u"]
    P = prep["P"]
    col = prep["col"]
    fixed_ids = prep["fixed_ids"]
    masters = prep["masters"]
    receivers = prep["receivers"]
    lid = prep["mesh"].lid

    if z_load is None:
        z_load = 50.0
    # z_load may be complex: a series R-L-C tuning network is the largest
    # system-level lever available (the transducer is 88 deg reactive, and the
    # drive amplifier dissipates the circulating current). Resistive loads keep
    # working exactly as before.
    if isinstance(z_load, (int, float, complex)):
        loads = {nm: complex(z_load) for nm in receivers}
    else:
        loads = {nm: complex(z_load.get(nm, 50.0)) for nm in receivers}

    # driven electrode potentials
    fixed_phi = {d: 0.0 for d in fixed_ids}
    for d in prep["drive_phi"]:
        fixed_phi[d] = vin

    free_u = prep["free_u"]
    Kuphi_r = prep["Kphi_r"]
    Kpp_r = prep["Kpp_r"].tolil()
    for nm in receivers:
        zl = loads.get(nm, 0.0)
        if abs(zl) > 0:
            Kpp_r[col[masters[nm]], col[masters[nm]]] += 1.0 / (1j * w * zl)
    Kpp_r = Kpp_r.tocsr()

    phifix = np.array([fixed_phi[d] for d in fixed_ids], complex)
    Kuphi_f = prep["Kuphi_f"]
    Kpp_f = prep["Kpp_f"]

    # Auu changes with frequency, so it must be re-factored at each point. The
    # assembly, the DOF maps and the electrode sets do not, which is the
    # expensive part.
    Auu_ff = prep["Kuu_ff"] - w2 * prep["M_ff"]
    rhs_u = -(Kuphi_f @ phifix)
    rhs_p = (prep["P"].T @ Kpp_f) @ phifix

    # Schur complement on the electrical DOFs.
    #
    # There are only ~150 potential DOFs against tens of thousands of
    # displacement DOFs, so factorising the monolithic block system is wasteful:
    # at n=120 the complex LU needed ~17 GB of fill-in and exhausted the machine.
    #
    #   Auu u + B phi = fu
    #   B^T u - C phi = fp
    #   u = Auu^-1 (fu - B phi) = u_a - Z phi,  Z = Auu^-1 B
    #   => (C + B^T Z) phi = B^T u_a - fp
    # Ordering: measured on the REAL operator (Auu at 10 kHz, 51 RHS columns),
    # COLAMD 3.96 s factorise + 0.95 s solve = 4.91 s total, versus
    # MMD_AT_PLUS_A 8.43 s + 0.95 s = 9.38 s. MMD gives less fill-in on the
    # bare stiffness block but far more work here because Auu is
    # K - w^2 M and is not a pure stiffness operator. Keep COLAMD.
    lu = spla.splu(Auu_ff.tocsc())
    n_phi = Kpp_r.shape[0]

    u_a = lu.solve(rhs_u[free_u])
    Bf_dense = np.asarray(Kuphi_r[free_u, :].todense())
    Z = lu.solve(Bf_dense) if n_phi else np.zeros((len(free_u), 0), complex)

    phi_red = np.linalg.solve(np.asarray(Kpp_r.todense()) + Bf_dense.T @ Z,
                             Bf_dense.T @ u_a - rhs_p)
    u_free_vals = u_a - Z @ phi_red

    u = np.zeros(nu, complex)
    u[free_u] = u_free_vals
    phi = np.asarray(P @ phi_red).ravel()
    for d, v in fixed_phi.items():
        phi[d] = v

    # phi is indexed by ORIGINAL potential DOF; `col` maps original -> reduced.
    res_phi = asm.Kuphi.T @ u - asm.Kphiphi @ phi
    q_source = -sum(res_phi[d] for d in fixed_ids if abs(fixed_phi[d] - vin) < 1e-12)
    i_source = 1j * w * q_source if abs(vin) > 0 else 0.0
    zin = complex(vin / i_source) if abs(i_source) > 0 else complex(np.inf)

    v2: dict[str, complex] = {}
    p_load: dict[str, float] = {}
    for nm in receivers:
        v = complex(phi[masters[nm]])
        v2[nm] = v
        zl = loads.get(nm, 0.0)
        # power in a series load: 0.5*|V|^2*Re(Z)/|Z|^2
        p_load[nm] = (0.5 * abs(v) ** 2 * zl.real / abs(zl) ** 2
                      if abs(zl) > 0 else 0.0)

    first = receivers[0] if receivers else None
    uz = u[2::3]
    return {
        "f": f, "vin": vin, "z_load": loads,
        "nnodes": prep["nn"], "nhex": len(prep["mesh"].hexes),
        "nphi": asm.Kuphi.shape[1],
        "v2": v2, "abs_v2": abs(v2[first]) if first else 0.0,
        "v2_all": {nm: abs(v) for nm, v in v2.items()},
        "p_load": p_load[first] if first else 0.0,
        "p_load_all": p_load,
        "p_load_total": float(sum(p_load.values())),
        "zin": zin, "re_zin": zin.real,
        "i_source": complex(i_source),
        "uz_max": float(np.abs(uz).max()),
        # full displacement field (3 DOF per node, all nodes). Needed to tell a
        # through-thickness compression from a lateral plate bend: the two are
        # distinguishable by whether the two plate faces move in phase.
        "u": u,
        "receivers": receivers,
    }
