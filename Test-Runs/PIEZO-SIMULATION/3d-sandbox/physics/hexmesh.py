"""hexmesh.py — structured hexahedral mesh for the lid plate with bonded patches.

The mesh is built so that the bender footprints share nodes with the plate top
surface exactly. That is what makes the bond conforming: no penalty term, no
interpolation, and no internal-face label needed (FreeFEM cannot address an
internal face after a mesh merge, and returns 0 for it).

Node numbering is deterministic: (iz, iy, ix) with ix fastest.

Layout, z increasing upward:

    z7  ┌───────┐            bender top      (electrode, free)
    z6  │ bender│  nzb layers (PZT)
    z5  ├───────┤            bond plane z = T  (interior; electrode = node set)
    z4  │       │
    z3  │ plate │  nz layers (316L)
    z2  │       │
    z1  └───────┘            plate bottom
    z0                      (ground reference, free surface)

Two patches (TX and RX) sit on the plate top. Everywhere else the top surface is
free.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from grid1d import Axis, axis_index, build_axis

PLATE = 1
PZT = 2
BRASS = 3


@dataclass
class Lid:
    """Geometry of the lid plate and its bonded bender patches.

    A patch is (name, x_centre, y_centre, half_width). The default is the
    single TX/RX pair; pass `array` to replace it with any number of patches,
    which is what the array studies need.
    """

    L: float = 0.6          # plate side [m]
    T: float = 6e-3         # plate thickness [m]
    t_pzt: float = 0.5e-3   # bender ceramic thickness [m]
    t_brass: float = 0.42e-3
    r_patch: float = 0.01   # patch half-width [m]: 20 mm square. Chosen so
                            # the SAME geometry is grid-valid at n=60,120,180,240
                            # (h=10,5,3.33,2.5 mm), which makes a genuine
                            # in-plane refinement ladder possible. Larger patches
                            # force n>=120 and are only affordable for screening.
    x_tx: float = 0.15
    x_rx: float = 0.45
    array: tuple | None = None   # ((name, x, y[, hw]), ...) overrides x_tx/x_rx
    n: int = 60             # plate divisions per side
    nz: int = 4             # plate layers through thickness. nz=2 is
                            # NOT adequate: measured +34.4% in V2 from
                            # nz=2->4 and only +5.3% from nz=4->6, so 4
                            # is the first usable value and 6 the safe one.
    nb: int = 0             # bender divisions per side (0 => follow the patch)
    nzc: int = 1            # ceramic layers through thickness (brass uses nzb)
    nzb: int = 1            # bender layers through thickness: 1 removes
                            # all interior potential DOFs, which are
                            # physically inert but multiply the Schur
                            # RHS count (163 -> 1) and the solve time 1.4x.
                            # V2 changes by 0.17% between nzb=1 and 2.
    thickness_tag: str = "6mm-assumed"
    material_tag: str = "pzt4-block-proxy"

    # derived
    h: float = field(init=False)
    kb: int = field(init=False)
    ab: float = field(init=False)
    i1: int = field(init=False)
    i2: int = field(init=False)
    j1: int = field(init=False)
    j2: int = field(init=False)
    _patches: list = field(init=False, repr=False)

    def __post_init__(self) -> None:
        """Snap every patch footprint to the grid WITHOUT changing its size.

        The patch half-width must be an exact integer multiple of the plate
        spacing at every refinement, otherwise the patch geometry changes with
        n and a convergence ladder measures two things at once. So n is chosen
        as a multiple of L/(2*r_patch) and every footprint is verified exact.
        """
        # Non-uniform axes: every patch edge becomes an EXACT mesh plane, so a
        # candidate's physical size is independent of the resolution. The old
        # uniform grid forced `r_patch` to divide L/n, which meant a 35 mm
        # buzzer needed n>=240 and could not be run at all.
        self.h = self.L / self.n          # nominal spacing, for reporting
        self.ab = self.r_patch
        self.kb = max(1, int(round(2 * self.r_patch / self.h)))

        if self.array is None:
            entries = [("TX", self.x_tx, self.L / 2),
                       ("RX", self.x_rx, self.L / 2)]
        else:
            entries = []
            for item in self.array:
                if len(item) == 3:
                    name, x, y = item
                    hw = self.r_patch
                elif len(item) == 4:
                    name, x, y, hw = item
                else:
                    raise ValueError(f"array entry must be (name,x,y) or "
                                     f"(name,x,y,half_width), got {item}")
                if abs(hw - self.r_patch) > 1e-15:
                    raise ValueError(
                        "all patches must share r_patch; per-patch sizes would "
                        "need separate breakpoint sets per axis")
                entries.append((name, x, y))

        # gather every patch edge and centre on each axis
        bx, by = [], []
        for _name, x, y in entries:
            for dx in (-self.r_patch, 0.0, self.r_patch):
                bx.append(x + dx)
            for dy in (-self.r_patch, 0.0, self.r_patch):
                by.append(y + dy)

        self.ax_x = build_axis(self.L, bx, self.n)
        self.ax_y = build_axis(self.L, by, self.n)

        self._patches = []
        for name, x, y in entries:
            if x - self.r_patch < -1e-12 or x + self.r_patch > self.L + 1e-12:
                raise ValueError(f"patch {name} runs off the plate in x")
            if y - self.r_patch < -1e-12 or y + self.r_patch > self.L + 1e-12:
                raise ValueError(f"patch {name} runs off the plate in y")
            i0 = axis_index(self.ax_x, x - self.r_patch)
            i1 = axis_index(self.ax_x, x + self.r_patch)
            j0 = axis_index(self.ax_y, y - self.r_patch)
            j1 = axis_index(self.ax_y, y + self.r_patch)
            self._patches.append((name, i0, i1, j0, j1))

        # keep TX/RX indices for the single-pair call sites
        names = [p[0] for p in self._patches]
        if "TX" in names:
            t = self._patches[names.index("TX")]
            self.i1, self.j1, self.j2 = t[1], t[3], t[4]
        else:
            self.i1 = self.j1 = self.j2 = 0
        self.i2 = (self._patches[names.index("RX")][1]
                   if "RX" in names else 0)

        # patches must not overlap
        for a in range(len(self._patches)):
            for b in range(a + 1, len(self._patches)):
                pa, pb = self._patches[a], self._patches[b]
                ox = min(pa[2], pb[2]) - max(pa[1], pb[1])
                oy = min(pa[4], pb[4]) - max(pa[3], pb[3])
                if ox > 0 and oy > 0:
                    raise ValueError(f"patches {pa[0]} and {pb[0]} overlap")

        if self.nb <= 0:
            self.nb = 2 * self.kb

    # ------------------------------------------------------------------ info
    def summary(self) -> dict:
        return {
            "L": self.L, "T": self.T, "t_pzt": self.t_pzt, "t_brass": self.t_brass,
            "patch_side": 2 * self.ab, "n_patches": len(self._patches),
            "names": [p[0] for p in self._patches],
            "plate_div": self.n, "bender_div": self.kb * 2,
            "thickness_tag": self.thickness_tag, "material_tag": self.material_tag,
        }

    def patches(self) -> list[tuple[str, int, int, int, int]]:
        """(name, i_lo, i_hi, j_lo, j_hi) in plate-grid indices."""
        return list(self._patches)

    def patch_centres(self) -> dict[str, tuple[float, float]]:
        return {p[0]: (0.5 * (p[1] + p[2]) * self.h, 0.5 * (p[3] + p[4]) * self.h)
                for p in self._patches}


class HexMesh:
    """Structured hexahedral mesh with per-element region tags."""

    def __init__(self, lid: Lid):
        self.lid = lid
        self.nodes = np.zeros((0, 3))
        self.hexes = np.zeros((0, 8), np.int64)
        self.regions = np.zeros(0, np.int64)
        self.build()

    # ------------------------------------------------------------------ build
    def build(self) -> None:
        lid = self.lid
        n, nz = lid.n, lid.nz
        h = lid.h

        # z levels: plate, then brass, then ceramic. The benders sit on z = T.
        #
        # A REAL buzzer is a unimorph: brass base plate with the ceramic bonded
        # on top. Modelling it as homogeneous PZT gets both the stiffness and
        # the coupling wrong (the composite is ~1.18x stiffer and the brass
        # shunts part of the field). The brass/ceramic plane is inserted as a
        # real z level, so the electrode that matters -- the one between them --
        # is an exact mesh plane.
        zs = list(np.linspace(0.0, lid.T, nz + 1))
        z_brass_top = lid.T + lid.t_brass
        z_bender_top = z_brass_top + lid.t_pzt
        zs += list(np.linspace(lid.T, z_brass_top, lid.nzb + 1))[1:]
        zs += list(np.linspace(z_brass_top, z_bender_top, lid.nzc + 1))[1:]

        # Node grid: (nx) x (ny) x (len(zs)). x and y come from the non-uniform
        # axes, so every patch edge is an exact plane regardless of n.
        nx = len(lid.ax_x.coords)
        ny = len(lid.ax_y.coords)
        nzall = len(zs)
        xs = np.asarray(lid.ax_x.coords)
        ys = np.asarray(lid.ax_y.coords)

        # Only the plate levels exist everywhere. Bender levels exist ONLY
        # inside the two footprints: creating them across the whole plate would
        # leave thousands of nodes with no element attached, and a node with no
        # stiffness is an exact null space of Kuu (verified: 7342 orphans gave
        # 22026 zero-stiffness DOFs and a singular system).
        in_patch = np.zeros((ny, nx), bool)
        for _name, ilo, ihi, jlo, jhi in lid.patches():
            in_patch[jlo:jhi + 1, ilo:ihi + 1] = True

        nodes: list[tuple[float, float, float]] = []
        index: dict[tuple[int, int, int], int] = {}

        def add(i: int, j: int, k: int) -> int:
            key = (i, j, k)
            got = index.get(key)
            if got is None:
                got = len(nodes)
                index[key] = got
                nodes.append((xs[i], ys[j], zs[k]))
            return got

        for k in range(nz + 1):
            for j in range(ny):
                for i in range(nx):
                    add(i, j, k)
        for k in range(nz + 1, nzall):
            for j in range(ny):
                for i in range(nx):
                    if in_patch[j, i]:
                        add(i, j, k)

        self.nodes = np.asarray(nodes, float)
        self.nz_levels = nzall
        self.z_levels = np.asarray(zs)
        self._index = index
        self.in_patch = in_patch

        def nid(i: int, j: int, k: int) -> int:
            return index[(i, j, k)]

        hexes: list[tuple[int, ...]] = []
        regions: list[int] = []

        bottom = 0
        top_plate = nz
        for k in range(nz):
            for j in range(ny - 1):
                for i in range(nx - 1):
                    hexes.append((nid(i, j, k), nid(i + 1, j, k),
                                  nid(i + 1, j + 1, k), nid(i, j + 1, k),
                                  nid(i, j, k + 1), nid(i + 1, j, k + 1),
                                  nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)))
                    regions.append(PLATE)

        k_brass_top = nz + lid.nzb     # index of the brass/ceramic plane

        # Bender elements: only inside each footprint, only above the plate.
        # Two material regions: brass from nz..k_brass_top, PZT above.
        for _name, ilo, ihi, jlo, jhi in lid.patches():
            for k in range(nz, nzall - 1):
                for j in range(jlo, jhi):
                    for i in range(ilo, ihi):
                        hexes.append((nid(i, j, k), nid(i + 1, j, k),
                                      nid(i + 1, j + 1, k), nid(i, j + 1, k),
                                      nid(i, j, k + 1), nid(i + 1, j, k + 1),
                                      nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)))
                        regions.append(BRASS if k < k_brass_top else PZT)

        self.hexes = np.asarray(hexes, np.int64)
        self.regions = np.asarray(regions, np.int64)
        self.bottom_level = bottom
        self.top_plate_level = top_plate
        self.top_level = nzall - 1
        self.iface_level = k_brass_top      # brass/ceramic plane
        self.plate_top_level_idx = top_plate

    # ------------------------------------------------------------- node sets
    def _grid_node(self, i: int, j: int, k: int) -> int:
        try:
            return self._index[(i, j, k)]
        except KeyError as exc:
            raise KeyError(f"node ({i},{j},{k}) does not exist in this mesh") from exc

    def plate_top_nodes(self) -> np.ndarray:
        return self._level_nodes(self.top_plate_level)

    def plate_bottom_nodes(self) -> np.ndarray:
        return self._level_nodes(self.bottom_level)

    def bender_top_nodes(self, key: str) -> np.ndarray:
        lid = self.lid
        for name, ilo, ihi, jlo, jhi in lid.patches():
            if name != key:
                continue
            out = [self._grid_node(i, j, self.top_level)
                   for j in range(jlo, jhi + 1) for i in range(ilo, ihi + 1)]
            return np.asarray(sorted(out), np.int64)
        raise KeyError(key)

    def bender_iface_nodes(self, key: str) -> np.ndarray:
        """Nodes on the brass/ceramic plane inside a patch footprint."""
        lid = self.lid
        for name, ilo, ihi, jlo, jhi in lid.patches():
            if name != key:
                continue
            out = [self._grid_node(i, j, self.iface_level)
                   for j in range(jlo, jhi + 1) for i in range(ilo, ihi + 1)]
            return np.asarray(sorted(out), np.int64)
        raise KeyError(key)

    def bender_bottom_nodes(self, key: str) -> np.ndarray:
        lid = self.lid
        for name, ilo, ihi, jlo, jhi in lid.patches():
            if name != key:
                continue
            out = [self._grid_node(i, j, self.top_plate_level)
                   for j in range(jlo, jhi + 1) for i in range(ilo, ihi + 1)]
            return np.asarray(sorted(out), np.int64)
        raise KeyError(key)

    def _level_nodes(self, k: int) -> np.ndarray:
        nx = len(self.lid.ax_x.coords)
        ny = len(self.lid.ax_y.coords)
        return np.arange(k * nx * ny, (k + 1) * nx * ny, dtype=np.int64)

    # --------------------------------------------------------------- checks
    def analytic(self) -> dict:
        lid = self.lid
        a_plate = lid.L * lid.L
        a_patch = (2 * lid.ab) ** 2
        n_patch = len(lid.patches())
        vol = (a_plate * lid.T
               + n_patch * a_patch * (lid.t_pzt + lid.t_brass))
        return {"plate_area": a_plate, "patch_area": a_patch,
                "n_patch": n_patch, "volume": vol}

    def check(self) -> list[tuple[str, bool, str]]:
        """Geometric self-checks. A mesh is not usable until all pass."""
        lid = self.lid
        a = self.analytic()
        out: list[tuple[str, bool, str]] = []

        # element volumes by the divergence theorem on each hex
        p = self.nodes[self.hexes]
        vol_elem = np.zeros(len(self.hexes))
        for a0, b0, c0 in ((0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6),
                           (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2),
                           (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)):
            v0, v1, v2 = p[:, a0], p[:, b0], p[:, c0]
            vol_elem += np.einsum("ij,ij->i", v0, np.cross(v1, v2)) / 6.0
        total = float(np.sum(np.abs(vol_elem)))
        rel = (total - a["volume"]) / a["volume"]
        out.append(("total volume", abs(rel) < 1e-9, f"rel {rel:.2e}"))

        vp = np.sum(np.abs(vol_elem[self.regions == PLATE]))
        vb = np.sum(np.abs(vol_elem[(self.regions == PZT)
                                    | (self.regions == BRASS)]))
        out.append(("plate volume",
                    abs(vp - a["plate_area"] * lid.T) / (a["plate_area"] * lid.T) < 1e-9,
                    f"{vp:.6e} vs {a['plate_area']*lid.T:.6e}"))
        # bender volume: every patch contributes the same footprint
        n_patch = len(lid.patches())
        v_expect = n_patch * a["patch_area"] * (lid.t_pzt + lid.t_brass)
        out.append(("bender volume",
                    abs(vb - v_expect) / v_expect < 1e-9,
                    f"{vb:.6e} vs {v_expect:.6e} ({n_patch} patches)"))

        # patches must not overlap (also checked at construction; re-checked here
        # because a mesh is not usable if this slips through)
        pats = lid.patches()
        overlap = False
        for i in range(len(pats)):
            for j in range(i + 1, len(pats)):
                pi, pj = pats[i], pats[j]
                ox = min(pi[2], pj[2]) - max(pi[1], pj[1])
                oy = min(pi[4], pj[4]) - max(pi[3], pj[3])
                if ox > 0 and oy > 0:
                    overlap = True
        out.append(("patches disjoint", not overlap,
                    f"{len(pats)} patches, {len(pats)*(len(pats)-1)//2} pairs"))

        # every bond interface must reuse plate top nodes exactly
        pt = set(self.plate_top_nodes().tolist())
        for name, *_ in pats:
            bb = set(self.bender_bottom_nodes(name).tolist())
            out.append((f"{name} bond nodes shared", bb <= pt,
                        f"{len(bb & pt)}/{len(bb)}"))

        # no duplicate nodes
        uniq = len(np.unique(self.nodes, axis=0))
        out.append(("nodes unique", uniq == len(self.nodes),
                    f"{uniq}/{len(self.nodes)}"))

        # every node must belong to at least one element. An orphan node has no
        # stiffness, which is an exact null space of Kuu and makes the coupled
        # system singular. This cost a full debugging cycle once.
        used = np.zeros(len(self.nodes), bool)
        used[self.hexes.ravel()] = True
        n_orphan = int((~used).sum())
        out.append(("no orphan nodes", n_orphan == 0, f"{n_orphan} orphans"))
        return out

    def summary_short(self) -> str:
        return (f"nv={len(self.nodes)} nhex={len(self.hexes)} "
                f"plate={int(np.sum(self.regions==PLATE))} "
                f"pzt={int(np.sum(self.regions==PZT))}")
