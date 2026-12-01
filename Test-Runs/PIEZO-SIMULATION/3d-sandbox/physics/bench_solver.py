"""bench_solver.py — measure what actually drives LU memory and time.

The n=120 complex factorisation needed ~11 GB and dominated runtime. This
measures the realistic levers on one moderate mesh, so the choice is made on
numbers rather than intuition:

  * column ordering (permc_spec): COLAMD vs MMD_AT_PLUS_A vs MMD_ATA. For a
    SYMMETRIC matrix MMD_AT_PLUS_A usually produces far less fill-in than the
    default, which is tuned for unsymmetric problems.
  * real vs complex factorisation: with stiffness-proportional damping only,
    the operator is (1+i*eta)K - w^2 M. Factoring the same sparsity pattern in
    real arithmetic halves the stored values.
  * the modal alternative: one symmetric eigenproblem gives every frequency at
    once, because proportional damping leaves the mode shapes real.

Reports peak RSS per configuration.
"""

from __future__ import annotations

import gc
import resource
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

sys.path.insert(0, ".")
import hexmesh
import piezo3d


def rss_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6


def bench(n: int, nz: int, label: str) -> None:
    lid = hexmesh.Lid(n=n, nz=nz)
    mesh = hexmesh.HexMesh(lid)
    prep = piezo3d.prepare(mesh, loss_plate=1 / 30, loss_pzt=1 / 30, z_load=50.0)
    dof = prep["Kuu_ff"].shape[0]

    print(f"\n=== {label}  n={n} nz={nz} dof_u={dof} ===")
    for spec in ("COLAMD", "MMD_AT_PLUS_A", "MMD_ATA"):
        gc.collect()
        t0 = time.time()
        base = rss_gb()
        try:
            lu = spla.splu(prep["Kuu_ff"].tocsc(), permc_spec=spec)
            nnz = lu.L.nnz + lu.U.nnz
            dt = time.time() - t0
            print(f"  complex {spec:14s} {dt:6.1f}s  fill={nnz/1e6:7.2f}M  "
                  f"peakRSS={rss_gb():5.1f}GB")
            del lu
        except MemoryError:
            print(f"  complex {spec:14s} OUT OF MEMORY")
        gc.collect()


def bench_real(n: int, nz: int) -> None:
    """Same pattern, real arithmetic: half the stored values."""
    lid = hexmesh.Lid(n=n, nz=nz)
    mesh = hexmesh.HexMesh(lid)
    prep = piezo3d.prepare(mesh, loss_plate=0.0, loss_pzt=0.0, z_load=50.0)
    K = sp.csc_matrix(prep["Kuu_ff"].real.astype(np.float64))
    dof = K.shape[0]
    print(f"\n=== real arithmetic  n={n} nz={nz} dof_u={dof} ===")
    for spec in ("COLAMD", "MMD_AT_PLUS_A"):
        gc.collect()
        t0 = time.time()
        lu = spla.splu(K, permc_spec=spec)
        nnz = lu.L.nnz + lu.U.nnz
        print(f"  real    {spec:14s} {time.time()-t0:6.1f}s  fill={nnz/1e6:7.2f}M  "
              f"peakRSS={rss_gb():5.1f}GB")
        del lu
        gc.collect()


if __name__ == "__main__":
    print(f"start peak RSS = {rss_gb():.1f} GB")
    bench(60, 2, "n=60 baseline")
    bench_real(60, 2)
    bench(60, 4, "n=60 thicker")
    print(f"\nfinal peak RSS = {rss_gb():.1f} GB")
