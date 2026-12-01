"""Parametric coupon mesh: polar-structured quarter cylinder with a real PZT ring.

Every material interface lands on a real node plane, so the mesh is conforming by
construction and every electrode is a genuine set of mesh nodes. That is the whole
point: the credibility gates forbid sub-element masks and penalty electrodes.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict

import numpy as np

from meshwrite import (TET_FACES, PRISM_TETS, hex_to_tets, prism_to_tets,
                       orient_tets, boundary_faces, write_mesh3)

PLATE, EPOXY, PZT = 1, 2, 3

LAB = {
    "top_out": 1,
    "bot_out": 3,
    "bot_patch": 4,
    "wall": 5,
    "sym_y0": 6,
    "sym_x0": 7,
    "pzt_side": 8,
    "elec_pzt1_outer": 41,
    "elec_pzt1_bonded": 42,
    "elec_pzt2_outer": 51,
    "elec_pzt2_bonded": 52,
}


@dataclass
class Coupon:
    R: float = 50e-3
    T: float = 6e-3
    r_pzt: float = 7e-3
    t_pzt: float = 0.4e-3
    t_ep: float = 30e-6
    pzt_sides: int = 1
    n_rad_in: int = 8
    n_rad_out: int = 34
    growth: float = 1.055
    n_theta: int = 48
    nz_plate: int = 8
    nz_pzt: int = 2
    nz_ep: int = 1
    thickness_tag: str = "6mm-assumed"

    def layers(self):
        """(name, z0, z1, nz, region, rmax) bottom to top."""
        out = []
        if self.pzt_sides == 2:
            out.append(("pzt2", -self.t_ep - self.t_pzt, -self.t_ep, self.nz_pzt, PZT, self.r_pzt))
            out.append(("epoxy2", -self.t_ep, 0.0, self.nz_ep, EPOXY, self.r_pzt))
        out.append(("plate", 0.0, self.T, self.nz_plate, PLATE, self.R))
        if self.pzt_sides >= 1:
            out.append(("epoxy1", self.T, self.T + self.t_ep, self.nz_ep, EPOXY, self.r_pzt))
            out.append(("pzt1", self.T + self.t_ep, self.T + self.t_ep + self.t_pzt,
                        self.nz_pzt, PZT, self.r_pzt))
        return out

    def stack_bounds(self):
        ls = self.layers()
        return ls[0][1], ls[-1][2]


def radial_nodes(c: Coupon):
    """Rings from the axis to R, with an exact ring at r_pzt.

    The outer band grows geometrically: the PZT neighbourhood stays fine while the
    rim, which mostly carries an outgoing wave, stays affordable.
    """
    inner = np.linspace(0.0, c.r_pzt, c.n_rad_in + 1)
    span = c.R - c.r_pzt
    n = c.n_rad_out
    if abs(c.growth - 1.0) < 1e-12:
        outer = c.r_pzt + (span / n) * np.arange(1, n + 1)
    else:
        q = c.growth
        h0 = span * (q - 1.0) / (q ** n - 1.0)
        outer = c.r_pzt + h0 * (q ** np.arange(1, n + 1) - 1.0) / (q - 1.0)
    outer[-1] = c.R
    r = np.concatenate([inner, outer])
    if abs(r[-1] - c.R) > 1e-15:
        r[-1] = c.R
    return r


def build(c: Coupon):
    r = radial_nodes(c)
    ir_pzt = int(np.argmin(np.abs(r - c.r_pzt)))
    if abs(r[ir_pzt] - c.r_pzt) > 1e-14:
        raise RuntimeError("r_pzt is not a real ring")

    nt = c.n_theta
    th = np.linspace(0.0, np.pi / 2, nt + 1)

    z_planes = []
    slices = []
    for name, z0, z1, nz, reg, rmax in c.layers():
        if z_planes and abs(z_planes[-1] - z0) < 1e-15:
            iz0 = len(z_planes) - 1
        else:
            iz0 = len(z_planes)
        for k in range(1, nz + 1):
            z_planes.append(z0 + (z1 - z0) * k / nz)
        slices.append((name, reg, rmax, iz0, len(z_planes) - 1))

    if len(set(round(z, 15) for z in z_planes)) != len(z_planes):
        raise RuntimeError("duplicate z planes")

    node_id = {}
    nodes = []
    for iz in range(len(z_planes)):
        for it in range(nt + 1):
            for ir in range(len(r)):
                if ir == 0 and it > 0:
                    node_id[(0, it, iz)] = node_id[(0, 0, iz)]
                    continue
                node_id[(ir, it, iz)] = len(nodes)
                nodes.append((r[ir] * np.cos(th[it]), r[ir] * np.sin(th[it]), z_planes[iz]))
    nodes = np.asarray(nodes, float)

    hexes, regions = [], []
    prisms, pregions = [], []
    for name, reg, rmax, iz0, iz1 in slices:
        ir_max = ir_pzt if rmax <= c.r_pzt + 1e-15 else len(r) - 1
        for iz in range(iz0, iz1):
            for it in range(nt):
                for ir in range(ir_max):
                    if ir == 0:
                        prisms.append([
                            node_id[(0, 0, iz)], node_id[(1, it, iz)], node_id[(1, it + 1, iz)],
                            node_id[(0, 0, iz + 1)], node_id[(1, it, iz + 1)],
                            node_id[(1, it + 1, iz + 1)],
                        ])
                        pregions.append(reg)
                        continue
                    hexes.append([
                        node_id[(ir, it, iz)], node_id[(ir + 1, it, iz)],
                        node_id[(ir + 1, it + 1, iz)], node_id[(ir, it + 1, iz)],
                        node_id[(ir, it, iz + 1)], node_id[(ir + 1, it, iz + 1)],
                        node_id[(ir + 1, it + 1, iz + 1)], node_id[(ir, it + 1, iz + 1)],
                    ])
                    regions.append(reg)
    hexes = np.asarray(hexes, np.int64).reshape(-1, 8)
    regions = np.asarray(regions, np.int64)
    prisms = np.asarray(prisms, np.int64).reshape(-1, 6)
    pregions = np.asarray(pregions, np.int64)

    tets = hex_to_tets(hexes)
    if len(prisms):
        tets = np.vstack([tets, prism_to_tets(prisms)])
        tet_regions = np.concatenate([np.repeat(regions, 6), np.repeat(pregions, 3)])
    else:
        tet_regions = np.repeat(regions, 6)
    tets, vol = orient_tets(nodes, tets)
    good = vol > 1e-20
    tets = tets[good]
    tet_regions = tet_regions[good]

    faces, _ = boundary_faces(tets)
    tri_labels = label_faces(c, nodes, faces)
    faces, tri_labels = add_electrode_faces(c, nodes, tets, faces, tri_labels)

    return {
        "nodes": nodes, "tets": tets, "tet_regions": tet_regions,
        "faces": faces, "tri_labels": tri_labels,
        "r": r, "ir_pzt": ir_pzt, "z_planes": np.asarray(z_planes),
        "params": c,
    }


def _electrode_planes(c: Coupon):
    """The PZT's own two faces. Electrodes sit on the PZT, not on the plate."""
    out = {}
    for name, z0, z1, nz, reg, rmax in c.layers():
        if reg != PZT:
            continue
        if name == "pzt1":
            out[round(z1, 12)] = LAB["elec_pzt1_outer"]
            out[round(z0, 12)] = LAB["elec_pzt1_bonded"]
        else:
            out[round(z0, 12)] = LAB["elec_pzt2_outer"]
            out[round(z1, 12)] = LAB["elec_pzt2_bonded"]
    return out


def label_faces(c: Coupon, nodes, faces):
    tri = nodes[faces]
    z = tri[:, :, 2]
    rad = np.hypot(tri[:, :, 0], tri[:, :, 1])
    x, y = tri[:, :, 0], tri[:, :, 1]
    z_bot, z_top = c.stack_bounds()
    elec = _electrode_planes(c)
    ztol = 1e-12

    horizontal = np.ptp(z, axis=1) < ztol
    zface = np.where(horizontal, z[:, 0], np.nan)
    in_patch = np.all(rad <= c.r_pzt + 1e-12, axis=1)
    on_wall = np.all(np.abs(rad - c.R) < 1e-12, axis=1)
    on_pzt_side = np.all(np.abs(rad - c.r_pzt) < 1e-12, axis=1)
    in_stack = np.all((z >= z_bot - ztol) & (z <= z_top + ztol), axis=1)

    labels = np.zeros(len(faces), np.int64)

    for zval, lab in elec.items():
        labels[horizontal & in_patch & (np.abs(zface - zval) < ztol)] = lab

    at_top = horizontal & (np.abs(zface - c.T) < ztol)
    at_bot = horizontal & (np.abs(zface) < ztol)
    labels[at_top & ~in_patch] = LAB["top_out"]
    labels[at_bot & ~in_patch] = LAB["bot_out"]
    labels[at_bot & in_patch] = LAB["bot_patch"]

    labels[on_wall & (labels == 0)] = LAB["wall"]
    labels[on_pzt_side & in_stack & (labels == 0)] = LAB["pzt_side"]
    labels[np.all(np.abs(y) < 1e-14, axis=1) & (labels == 0)] = LAB["sym_y0"]
    labels[np.all(np.abs(x) < 1e-14, axis=1) & (labels == 0)] = LAB["sym_x0"]

    leftover = labels == 0
    if leftover.any():
        zz = z[leftover][:, 0]
        rr = rad[leftover][:, 0]
        raise RuntimeError(
            f"{int(leftover.sum())} unlabelled faces, e.g. z={zz[:3]} r={rr[:3]} "
            f"h={np.ptp(z[leftover], axis=1)[:3]}")
    return labels


def add_electrode_faces(c: Coupon, nodes, tets, faces, tri_labels):
    """Emit interior electrode planes as explicit labelled triangles.

    An electrode plane is interior in the volume mesh, so it is not part of the
    automatic boundary set. FreeFEM accepts extra triangles duplicating a real tet
    face, which yields the exact equipotential node set with no penalty term and no
    sub-element mask. Planes already present as boundary faces are not duplicated.
    """
    existing = {tuple(sorted(f)) for f in faces}
    allf = tets[:, list(TET_FACES)].reshape(-1, 3)
    allf = np.unique(np.sort(allf, axis=1), axis=0)
    xyz = nodes[allf]
    rad = np.hypot(xyz[:, :, 0], xyz[:, :, 1])
    horiz = np.ptp(xyz[:, :, 2], axis=1) < 1e-15
    zf = np.where(horiz, xyz[:, 0, 2], np.nan)
    in_patch = np.all(rad <= c.r_pzt + 1e-12, axis=1)

    new_f, new_l = [], []
    for zval, lab in _electrode_planes(c).items():
        sel = horiz & in_patch & (np.abs(zf - zval) < 1e-15)
        if not sel.any():
            raise RuntimeError(f"electrode plane z={zval} has no faces")
        add = allf[sel]
        keep = np.array([tuple(sorted(f)) not in existing for f in add])
        new_f.append(add[keep])
        new_l.append(np.full(int(keep.sum()), lab, np.int64))
    return (np.vstack([faces] + new_f), np.concatenate([tri_labels] + new_l))


def analytic(c: Coupon):
    q = np.pi / 2
    a_plate = q * c.R ** 2 / 2
    a_pzt = q * c.r_pzt ** 2 / 2
    vol = a_plate * c.T + a_pzt * (c.t_ep + c.t_pzt) * c.pzt_sides
    return {"quarter_disc_area": a_plate, "pzt_disc_area": a_pzt,
            "sym_plane_area": c.R * c.T, "wall_area": q * c.R * c.T, "volume": vol}


def polygon_analytic(c: Coupon):
    """Exact area/volume of the *inscribed* polygon mesh, for an honest area check."""
    dth = np.pi / 2 / c.n_theta
    a_plate = (c.n_theta / 2.0) * np.sin(dth) * c.R ** 2
    a_pzt = (c.n_theta / 2.0) * np.sin(dth) * c.r_pzt ** 2
    vol = a_plate * c.T + a_pzt * (c.t_ep + c.t_pzt) * c.pzt_sides
    return {"quarter_disc_area": a_plate, "pzt_disc_area": a_pzt, "volume": vol}


def summarise(m, c: Coupon):
    nodes, tets = m["nodes"], m["tets"]
    p = nodes[tets]
    vol = float(np.abs(np.einsum("ij,ij->i", p[:, 1] - p[:, 0],
                                 np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]))).sum() / 6.0)
    tri = nodes[m["faces"]]
    af = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    areas = {int(l): float(af[m["tri_labels"] == l].sum())
             for l in np.unique(m["tri_labels"])}
    an = analytic(c)
    pa = polygon_analytic(c)
    return {
        "n_nodes": int(len(nodes)), "n_tets": int(len(tets)),
        "n_boundary_tris": int(len(m["faces"])),
        "volume": vol,
        "volume_analytic": an["volume"],
        "volume_rel_err": (vol - an["volume"]) / an["volume"],
        "volume_polygon_rel_err": (vol - pa["volume"]) / pa["volume"],
        "face_areas": areas,
        "labels": {k: v for k, v in LAB.items()},
        "analytic": an,
        "params": asdict(c),
    }


def save(m, path: str):
    write_mesh3(path, m["nodes"], m["faces"], m["tri_labels"], m["tets"], m["tet_regions"])


if __name__ == "__main__":
    import sys

    c = Coupon()
    for kv in sys.argv[1:]:
        k, v = kv.split("=")
        cur = getattr(c, k)
        setattr(c, k, v if isinstance(cur, str) else type(cur)(v))
    m = build(c)
    print(json.dumps(summarise(m, c), indent=2))
