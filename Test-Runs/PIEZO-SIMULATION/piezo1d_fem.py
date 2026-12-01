#!/usr/bin/env python3
"""1D piezoelectric FEM benchmark for the PZT-4 / 3 mm metal stack.

Unknowns: mechanical displacement u at every node; electric potential phi at
PZT nodes only. The two PZT layers are separate electrical ports; passive
layers have no phi unknowns. A 2-port admittance matrix is extracted by two
linear solves per frequency, then a 50 ohm source/load is applied.

This is still 1D: no radial modes, edges, tray, paver, or array.
"""

import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

EPS0 = 8.8541878128e-12
RHO_PZT = 7600.0
CE_PZT = 6.8e10
KT = 1275.0
K33 = 0.72
D33 = 290e-12
TAN_D = 0.006
QM = 500.0
E_PZT = D33 * CE_PZT
EPS_T = KT * EPS0
EPS_S = EPS_T * (1.0 - K33**2)
T_PZT = 0.4e-3
R_PZT = 0.007
AREA = np.pi * R_PZT**2

# Elastic layers: c = rho * v^2
EPOXY = dict(name="epoxy", rho=1100.0, c=1100.0 * 2500.0**2, t=30e-6, e=0.0, eps=0.0)
STEEL = dict(name="steel", rho=7850.0, c=7850.0 * 5900.0**2, t=3e-3, e=0.0, eps=0.0)
ALUMINIUM = dict(name="aluminium", rho=2700.0, c=2700.0 * 6300.0**2, t=3e-3, e=0.0, eps=0.0)


def build_mesh(layers, n_per_layer):
    """Return nodes, elements, and PZT phi maps.

    n_per_layer: dict layer name -> number of elements. PZT names are
    'pzt1' and 'pzt2'; only PZT elements receive phi DOFs.
    """
    nodes = [0.0]
    elements = []  # (node0, node1, material, pzt_id)
    pzt_layers = {}  # pzt_id -> list of node ids
    x = 0.0
    for layer in layers:
        n = n_per_layer[layer["name"]]
        node_start = len(nodes) - 1
        for i in range(n):
            x += layer["t"] / n
            nodes.append(x)
            elements.append((len(nodes) - 2, len(nodes) - 1, layer, layer.get("pzt_id")))
        if layer.get("pzt_id"):
            pzt_layers[layer["pzt_id"]] = list(range(node_start, len(nodes)))
    return np.array(nodes), elements, pzt_layers


def assemble(nodes, elements, pzt_layers, f):
    n_u = len(nodes)
    n_phi = sum(len(v) for v in pzt_layers.values())
    phi_index = {}
    k = 0
    for pid in ("pzt1", "pzt2"):
        if pid in pzt_layers:
            for nid in pzt_layers[pid]:
                phi_index[(pid, nid)] = k
                k += 1

    Kuu = np.zeros((n_u, n_u), dtype=complex)
    M = np.zeros((n_u, n_u), dtype=complex)
    Kuphi = np.zeros((n_u, n_phi), dtype=complex)
    Kphiphi = np.zeros((n_phi, n_phi), dtype=complex)

    omega = 2.0 * np.pi * f
    for n0, n1, mat, pid in elements:
        L = nodes[n1] - nodes[n0]
        if L <= 0:
            raise ValueError("bad element length")
        ke = mat["c"] * AREA / L * np.array([[1.0, -1.0], [-1.0, 1.0]])
        me = mat["rho"] * AREA * L / 6.0 * np.array([[2.0, 1.0], [1.0, 2.0]])
        idx = [n0, n1]
        Kuu[np.ix_(idx, idx)] += ke
        M[np.ix_(idx, idx)] += me
        if pid:
            pidx = [phi_index[(pid, n0)], phi_index[(pid, n1)]]
            kup = mat["e"] * AREA / L * np.array([[1.0, -1.0], [-1.0, 1.0]])
            kpp = mat["eps"] * AREA / L * np.array([[1.0, -1.0], [-1.0, 1.0]])
            Kuphi[np.ix_(idx, pidx)] += kup
            Kphiphi[np.ix_(pidx, pidx)] += kpp

    # complex loss
    Kuu = Kuu * (1.0 + 1j / QM)  # simple mechanical loss
    Kphiphi = Kphiphi * (1.0 - 1j * TAN_D)
    return Kuu, M, Kuphi, Kphiphi, phi_index, pzt_layers


def solve_ports(nodes, elements, pzt_layers, f):
    """Return Y (2x2) at frequency f, with port voltages on the left electrodes."""
    Kuu, M, Kuphi, Kphiphi, phi_index, pzt_layers = assemble(nodes, elements, pzt_layers, f)
    omega = 2.0 * np.pi * f
    n_u = Kuu.shape[0]
    n_phi = Kuphi.shape[1]

    # Electrode nodes: first and last node of each PZT layer. Right electrode = 0.
    electrode = {}
    for pid in ("pzt1", "pzt2"):
        ids = pzt_layers[pid]
        electrode[pid] = (ids[0], ids[-1])
    fixed = {
        phi_index[("pzt1", electrode["pzt1"][0])]: None,
        phi_index[("pzt1", electrode["pzt1"][1])]: 0.0,
        phi_index[("pzt2", electrode["pzt2"][0])]: None,
        phi_index[("pzt2", electrode["pzt2"][1])]: 0.0,
    }
    fixed_idx = list(fixed.keys())
    free_idx = [i for i in range(n_phi) if i not in fixed]
    fixed_map = {i: k for k, i in enumerate(fixed_idx)}

    Y = np.zeros((2, 2), dtype=complex)
    for case, (v1, v2) in enumerate(((1.0, 0.0), (0.0, 1.0))):
        phi_p = np.zeros(len(fixed_idx), dtype=complex)
        phi_p[fixed_map[phi_index[("pzt1", electrode["pzt1"][0])]]] = v1
        phi_p[fixed_map[phi_index[("pzt2", electrode["pzt2"][0])]]] = v2
        # right electrodes are 0

        A = np.zeros((n_u + len(free_idx), n_u + len(free_idx)), dtype=complex)
        rhs = np.zeros(n_u + len(free_idx), dtype=complex)
        A[:n_u, :n_u] = Kuu - omega**2 * M
        if free_idx:
            A[:n_u, n_u:] = Kuphi[:, free_idx]
            A[n_u:, :n_u] = Kuphi[:, free_idx].T
            A[n_u:, n_u:] = -Kphiphi[np.ix_(free_idx, free_idx)]
            rhs[:n_u] = -Kuphi[:, fixed_idx] @ phi_p
            rhs[n_u:] = Kphiphi[np.ix_(free_idx, fixed_idx)] @ phi_p
        else:
            rhs[:n_u] = -Kuphi[:, fixed_idx] @ phi_p

        sol = np.linalg.solve(A, rhs)
        u = sol[:n_u]
        phi = np.zeros(n_phi, dtype=complex)
        for k, i in enumerate(fixed_idx):
            phi[i] = phi_p[k]
        for k, i in enumerate(free_idx):
            phi[i] = sol[n_u + k]

        # Charge on the driven electrode with the conventional sign.
        Q = Kphiphi @ phi - Kuphi.T @ u
        q1 = Q[phi_index[("pzt1", electrode["pzt1"][0])]]
        q2 = Q[phi_index[("pzt2", electrode["pzt2"][0])]]
        Y[0, case] = 1j * omega * q1
        Y[1, case] = 1j * omega * q2
    return Y


def circuit_s21(Y, rs=50.0, rl=50.0):
    # V1 + Rs I1 = Vs; V2 + Rl I2 = 0; I = Y V
    A = np.array([
        [1.0 + rs * Y[0, 0], rs * Y[0, 1]],
        [rl * Y[1, 0], 1.0 + rl * Y[1, 1]],
    ], dtype=complex)
    b = np.array([1.0, 0.0], dtype=complex)
    V = np.linalg.solve(A, b)
    I1 = Y[0, 0] * V[0] + Y[0, 1] * V[1]
    s21 = 2.0 * V[1]  # matched source/load: S21 = 2 V2/Vs
    zin = V[0] / I1 if abs(I1) > 0 else np.nan
    return s21, zin


def make_layers(metal):
    pzt1 = dict(name="pzt1", rho=RHO_PZT, c=CE_PZT, t=T_PZT, e=E_PZT, eps=EPS_S, pzt_id="pzt1")
    pzt2 = dict(name="pzt2", rho=RHO_PZT, c=CE_PZT, t=T_PZT, e=E_PZT, eps=EPS_S, pzt_id="pzt2")
    return [pzt1, EPOXY, metal, EPOXY, pzt2]


def sweep(metal, fmin=4.5e6, fmax=6.0e6, n=801, mesh=None):
    layers = make_layers(metal)
    if mesh is None:
        mesh = {"pzt1": 4, "pzt2": 4, "epoxy": 2, metal["name"]: 40}
    nodes, elements, pzt_layers = build_mesh(layers, mesh)
    freqs = np.linspace(fmin, fmax, n)
    s21 = np.empty(n, dtype=complex)
    zin = np.empty(n, dtype=complex)
    for i, f in enumerate(freqs):
        Y = solve_ports(nodes, elements, pzt_layers, f)
        s21[i], zin[i] = circuit_s21(Y)
    return freqs, s21, zin


def metrics(freqs, s21_db):
    i = int(np.argmax(s21_db))
    peak = s21_db[i]
    target = peak - 3.0
    left = i
    while left > 0 and s21_db[left] > target:
        left -= 1
    right = i
    while right < len(s21_db) - 1 and s21_db[right] > target:
        right += 1
    f_lo = freqs[left]
    f_hi = freqs[right]
    if left > 0:
        f_lo = np.interp(target, [s21_db[left], s21_db[left + 1]], [freqs[left], freqs[left + 1]])
    if right < len(s21_db) - 1:
        f_hi = np.interp(target, [s21_db[right], s21_db[right - 1]], [freqs[right], freqs[right - 1]])
    return dict(peak_f=freqs[i], peak_db=peak, f_lo=f_lo, f_hi=f_hi,
                bw=f_hi - f_lo, q=freqs[i] / max(f_hi - f_lo, 1e-9))


def main():
    outdir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for metal in (STEEL, ALUMINIUM):
        freqs, s21, zin = sweep(metal)
        db = 20.0 * np.log10(np.maximum(np.abs(s21), 1e-300))
        m = metrics(freqs, db)
        print(f"{metal['name']}: peak={m['peak_f']/1e6:.4f} MHz, "
              f"peak S21={m['peak_db']:.2f} dB, BW={m['bw']/1e3:.1f} kHz, Q={m['q']:.1f}, "
              f"minReZ={zin.real.min():.2f}, maxReZ={zin.real.max():.2f}")
        path = os.path.join(outdir, f"fem1d_{metal['name']}.csv")
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["freq_hz", "s21_db", "zin_real", "zin_imag"])
            for f, s, z in zip(freqs, db, zin):
                w.writerow([f"{f:.6e}", f"{s:.8f}", f"{z.real:.8f}", f"{z.imag:.8f}"])
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.plot(freqs / 1e6, db, lw=1.6)
        ax.axvline(5.28, color="0.5", ls="--", lw=1, label="paper 5.28 MHz")
        ax.set_xlabel("frequency (MHz)")
        ax.set_ylabel("S21 (dB)")
        ax.set_title(f"1D FEM PZT-4 / 3 mm {metal['name']} / PZT-4")
        ax.grid(True, alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"fem1d_{metal['name']}.png"), dpi=160)
        plt.close(fig)
        rows.append((metal["name"], m, zin))

    with open(os.path.join(outdir, "fem1d_summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["metal", "peak_f_hz", "peak_s21_db", "f_lo_hz", "f_hi_hz", "bw_hz", "q", "min_re_zin", "max_re_zin"])
        for name, m, z in rows:
            w.writerow([name, f"{m['peak_f']:.6e}", f"{m['peak_db']:.6f}",
                        f"{m['f_lo']:.6e}", f"{m['f_hi']:.6e}", f"{m['bw']:.6e}",
                        f"{m['q']:.6f}", f"{z.real.min():.6f}", f"{z.real.max():.6f}"])


if __name__ == "__main__":
    main()
