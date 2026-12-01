"""tmesh.py — through-thickness mesh: transducers on OPPOSITE faces, coaxial.

Why this exists separately from hexmesh.py
------------------------------------------
hexmesh.py builds every bender patch ABOVE the plate (z >= T). That models two
transducers on the SAME face, coupled by a lateral bending wave. The intended
device is different: the transmitter sits on the BOTTOM face and the receiver on
the TOP face, coaxially aligned, with 6 mm of steel between them.

The two are not the same problem:

    lateral (hexmesh)      both up-facing, 200-300 mm apart
                           lambda_bend = 74.6 mm at 10 kHz -> modal, interfering
    through (this module)  opposite faces, 0 mm lateral offset
                           lambda_long = 555 mm -> 6 mm is 0.011 lambda,
                           quasi-static, no modes to resolve

Stack, z increasing upward (per face):

        RX:  ceramic outer face   <- pickup electrode   (z = T + t_brass + t_pzt)
             brass                                      (z = T + t_brass)
        =====  316L plate, 6 mm  =====================  (0 .. T)
             brass                                      (z = -t_brass)
        TX:  ceramic outer face   <- driven electrode   (z = -(t_brass + t_pzt))

The steel plate is the shared ground conductor; each brass layer is bonded to
it. So each transducer is a unimorph with its brass/ceramic interface as the
return electrode and its ceramic outer face as the active one. That is exactly
the wiring piezo3d.prepare() already expects, so the solver is used UNCHANGED --
only the geometry and the node sets differ.

Electrode names
---------------
piezo3d calls `bender_top_nodes(name)` for the active electrode and
`bender_iface_nodes(name)` for the return. "top" here means the OUTER CERAMIC
FACE, which for a bottom-mounted transducer is the LOWEST node layer. The
methods below implement that meaning, so no solver change is needed.

Overlap rule
------------
Two patches may share an (x, y) footprint only if they are on OPPOSITE faces --
that is the whole point of a coaxial link. Same-face overlap is rejected.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from grid1d import build_axis, axis_index

PLATE = 1
PZT = 2
BRASS = 3
CONTACT = 4

BOTTOM = "bottom"
TOP = "top"


def grid_patches(prefix: str, n_side: int, pitch: float, centre: tuple,
                 face: str, half_width: float) -> tuple:
    """Square n_side x n_side array of patch specs, metres.

    Returns ((name, x, y, face, half_width), ...) ready for ThroughLid.
    """
    span = (n_side - 1) * pitch
    x0 = centre[0] - span / 2.0
    y0 = centre[1] - span / 2.0
    out = []
    k = 0
    for j in range(n_side):
        for i in range(n_side):
            out.append((f"{prefix}{k}", x0 + i * pitch, y0 + j * pitch,
                        face, half_width))
            k += 1
    return tuple(out)


@dataclass
class ThroughLid:
    """Plate with transducer patches on either face.

    L          plate side [m]
    T          plate thickness [m]
    t_pzt      ceramic thickness [m]
    t_brass    brass thickness [m]
    r_patch    patch half-width [m]; all patches share one size because the
               non-uniform axis needs a single breakpoint set per axis
    patches    ((name, x, y, face, half_width), ...) in metres
    """

    L: float = 0.24
    T: float = 6e-3
    t_pzt: float = 0.69e-3
    t_brass: float = 0.42e-3
    t_contact: float = 0.0       # optional contact layer between brass and steel.
                                 # Zero preserves the original perfect-bond mesh.
    r_patch: float = 0.0175      # brass base plate half-width
    r_ceramic: float = 0.0       # ceramic element half-width; 0 => same as brass.
                                 # A real buzzer has a smaller ceramic on a larger
                                 # brass plate (e.g. 25 mm on 35 mm), so modelling
                                 # PZT across the whole footprint overstates the
                                 # active area by (r_patch/r_ceramic)^2.
    patch_specs: tuple = ()
    n: int = 60
    nz: int = 4
    nzb: int = 1          # brass layers through thickness
    nzc: int = 1          # ceramic layers through thickness
    nz_contact: int = 1   # contact-layer elements through thickness
    thickness_tag: str = "6mm-assumed"
    material_tag: str = "pzt4-block-proxy"

    h: float = field(init=False)
    ax_x: object = field(init=False)
    ax_y: object = field(init=False)
    _patches: list = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if not self.patch_specs:
            raise ValueError("no patches: give at least one TX and one RX")
        for nm, x, y, face, hw in self.patch_specs:
            if face not in (TOP, BOTTOM):
                raise ValueError(f"patch {nm}: face must be 'top' or 'bottom'")
            if abs(hw - self.r_patch) > 1e-15:
                raise ValueError(
                    f"patch {nm}: half_width {hw} != r_patch {self.r_patch}. "
                    f"All patches must share one size (single breakpoint set).")

        if self.t_contact < 0.0:
            raise ValueError("t_contact must be >= 0")
        self.h = self.L / self.n
        if self.r_ceramic <= 0.0:
            self.r_ceramic = self.r_patch
        if self.r_ceramic > self.r_patch + 1e-15:
            raise ValueError(
                f"r_ceramic {self.r_ceramic} exceeds r_patch {self.r_patch}: "
                f"the ceramic element cannot be larger than its brass plate")

        bx, by = [], []
        for _nm, x, y, _f, _hw in self.patch_specs:
            # every radius that must be an exact mesh plane: brass edge and,
            # when smaller, the ceramic edge
            xs_r = {-self.r_patch, 0.0, self.r_patch}
            if self.r_ceramic < self.r_patch:
                xs_r |= {-self.r_ceramic, self.r_ceramic}
            for dx in xs_r:
                bx.append(x + dx)
                by.append(y + dx)

        for nm, x, y, _f, _hw in self.patch_specs:
            if x - self.r_patch < -1e-12 or x + self.r_patch > self.L + 1e-12:
                raise ValueError(f"patch {nm} runs off the plate in x")
            if y - self.r_patch < -1e-12 or y + self.r_patch > self.L + 1e-12:
                raise ValueError(f"patch {nm} runs off the plate in y")

        self.ax_x = build_axis(self.L, bx, self.n)
        self.ax_y = build_axis(self.L, by, self.n)

        self._patches = []
        for nm, x, y, face, _hw in self.patch_specs:
            i0 = axis_index(self.ax_x, x - self.r_patch)
            i1 = axis_index(self.ax_x, x + self.r_patch)
            j0 = axis_index(self.ax_y, y - self.r_patch)
            j1 = axis_index(self.ax_y, y + self.r_patch)
            ci0 = axis_index(self.ax_x, x - self.r_ceramic)
            ci1 = axis_index(self.ax_x, x + self.r_ceramic)
            cj0 = axis_index(self.ax_y, y - self.r_ceramic)
            cj1 = axis_index(self.ax_y, y + self.r_ceramic)
            self._patches.append((nm, i0, i1, j0, j1, face,
                                  ci0, ci1, cj0, cj1))

        # same-face footprints must not overlap; opposite faces may (coaxial)
        for a in range(len(self._patches)):
            for b in range(a + 1, len(self._patches)):
                pa, pb = self._patches[a], self._patches[b]
                if pa[5] != pb[5]:
                    continue
                ox = min(pa[2], pb[2]) - max(pa[1], pb[1])
                oy = min(pa[4], pb[4]) - max(pa[3], pb[3])
                if ox > 0 and oy > 0:
                    raise ValueError(
                        f"patches {pa[0]} and {pb[0]} overlap on the same "
                        f"({pa[5]}) face")

    # ------------------------------------------------------------------ info
    def names(self) -> list[str]:
        return [p[0] for p in self._patches]

    def face_of(self, name: str) -> str:
        for p in self._patches:
            if p[0] == name:
                return p[5]
        raise KeyError(name)

    def patch_list(self) -> list[tuple]:
        """(name, i0, i1, j0, j1, face) -- brass footprint, in grid indices."""
        return [p[:6] for p in self._patches]

    def ceramic_box(self, name: str) -> tuple:
        """(i0, i1, j0, j1) of the ceramic element inside a patch."""
        for p in self._patches:
            if p[0] == name:
                return p[6], p[7], p[8], p[9]
        raise KeyError(name)

    def patches(self) -> list[tuple]:
        """Compatibility alias: piezo3d.prepare() calls lid.patches() and only
        reads element 0 (the name), so the face column is harmless here."""
        return [p[:6] for p in self._patches]

    def summary(self) -> dict:
        return {
            "L": self.L, "T": self.T, "patch_side": 2 * self.r_patch,
            "t_pzt": self.t_pzt, "t_brass": self.t_brass,
            "t_contact": self.t_contact, "nz_contact": self.nz_contact,
            "n_bottom": sum(1 for p in self._patches if p[5] == BOTTOM),
            "n_top": sum(1 for p in self._patches if p[5] == TOP),
            "names": self.names(), "n": self.n, "nz": self.nz,
            "thickness_tag": self.thickness_tag,
            "material_tag": self.material_tag,
        }


class ThroughMesh:
    """Structured hex mesh with benders on both faces of the plate."""

    def __init__(self, lid: ThroughLid):
        self.lid = lid
        self.build()

    def build(self) -> None:
        lid = self.lid
        nz = lid.nz

        # ---- global z levels (plate always present; bender levels exist only
        # in columns covered by a patch on that face) -----------------------
        zs = list(np.linspace(0.0, lid.T, nz + 1))
        z_contact_lo = -lid.t_contact
        z_brass_lo = z_contact_lo - lid.t_brass
        z_cer_lo = z_brass_lo - lid.t_pzt
        z_contact_hi = lid.T + lid.t_contact
        z_brass_hi = z_contact_hi + lid.t_brass
        z_cer_hi = z_brass_hi + lid.t_pzt

        # bottom bender levels occupy indices 0.. below the plate, so build the
        # full ordered list first and remember the index of each landmark.
        lows = list(np.linspace(z_cer_lo, z_brass_lo, lid.nzc + 1))[:-1]
        lows += list(np.linspace(z_brass_lo, z_contact_lo, lid.nzb + 1))[:-1]
        if lid.t_contact > 0.0:
            lows += list(np.linspace(z_contact_lo, 0.0,
                                     lid.nz_contact + 1))[:-1]
        highs = []
        if lid.t_contact > 0.0:
            highs += list(np.linspace(lid.T, z_contact_hi,
                                      lid.nz_contact + 1))[1:]
        highs += list(np.linspace(z_contact_hi, z_brass_hi,
                                  lid.nzb + 1))[1:]
        highs += list(np.linspace(z_brass_hi, z_cer_hi, lid.nzc + 1))[1:]
        zs = lows + zs + highs

        self.z_levels = np.asarray(zs)
        self.nz_levels = len(zs)
        self.k_plate_bot = len(lows)              # index of z = 0
        self.k_plate_top = len(lows) + nz         # index of z = T
        self.k_cer_lo = 0                         # lowest ceramic face
        self.k_contact_lo = (self.k_plate_bot - lid.nz_contact
                             if lid.t_contact > 0.0 else self.k_plate_bot)
        self.k_contact_hi = (self.k_plate_top + lid.nz_contact
                             if lid.t_contact > 0.0 else self.k_plate_top)
        self.k_iface_lo = self.k_contact_lo - lid.nzb  # brass/ceramic, bottom
        self.k_iface_hi = self.k_contact_hi + lid.nzb  # brass/ceramic, top
        self.k_cer_hi = self.nz_levels - 1

        nx = len(lid.ax_x.coords)
        ny = len(lid.ax_y.coords)
        xs = np.asarray(lid.ax_x.coords)
        ys = np.asarray(lid.ax_y.coords)

        # Node masks per level.
        #
        # A real unimorph is a SMALL ceramic element sitting on a LARGER brass
        # plate, so the two layers do not share a footprint. Filling the annulus
        # out to the brass edge with ceramic-layer material would add a
        # spurious ring of 0.69 mm brass that does not exist (measured: brass
        # volume came out 1.80x the analytic value).
        #
        # So: brass levels span the full patch footprint, ceramic levels span
        # only the element, and the ceramic-level nodes outside the element are
        # simply absent.
        in_bot = np.zeros((ny, nx), bool)      # brass, bottom face
        in_top = np.zeros((ny, nx), bool)      # brass, top face
        in_bot_cer = np.zeros((ny, nx), bool)  # ceramic, bottom face
        in_top_cer = np.zeros((ny, nx), bool)  # ceramic, top face
        for nm, ilo, ihi, jlo, jhi, face in lid.patch_list():
            ci0, ci1, cj0, cj1 = lid.ceramic_box(nm)
            if face == BOTTOM:
                in_bot[jlo:jhi + 1, ilo:ihi + 1] = True
                in_bot_cer[cj0:cj1 + 1, ci0:ci1 + 1] = True
            else:
                in_top[jlo:jhi + 1, ilo:ihi + 1] = True
                in_top_cer[cj0:cj1 + 1, ci0:ci1 + 1] = True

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

        def level_mask(k: int):
            """None means 'everywhere on the plate'; else a boolean grid."""
            if self.k_plate_bot <= k <= self.k_plate_top:
                return None
            bottom = k < self.k_plate_bot
            on_ceramic = (k == self.k_cer_lo) if bottom else (k == self.k_cer_hi)
            if on_ceramic:
                return in_bot_cer if bottom else in_top_cer
            return in_bot if bottom else in_top

        for k in range(self.nz_levels):
            mask = level_mask(k)
            if mask is None:
                for j in range(ny):
                    for i in range(nx):
                        add(i, j, k)
            else:
                for j in range(ny):
                    for i in range(nx):
                        if mask[j, i]:
                            add(i, j, k)

        self.nodes = np.asarray(nodes, float)
        self._index = index
        self.in_bot = in_bot
        self.in_top = in_top

        def nid(i: int, j: int, k: int) -> int:
            return index[(i, j, k)]

        hexes: list[tuple[int, ...]] = []
        regions: list[int] = []

        def push(i: int, j: int, k: int, reg: int) -> None:
            hexes.append((nid(i, j, k), nid(i + 1, j, k),
                          nid(i + 1, j + 1, k), nid(i, j + 1, k),
                          nid(i, j, k + 1), nid(i + 1, j, k + 1),
                          nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)))
            regions.append(reg)

        # plate
        for k in range(self.k_plate_bot, self.k_plate_top):
            for j in range(ny - 1):
                for i in range(nx - 1):
                    push(i, j, k, PLATE)

        # benders, both faces.
        #
        # Two independent details live here:
        #
        # (1) MATERIAL ORDER IS MIRRORED between faces. On the TOP face brass is
        #     adjacent to the plate (low z) and ceramic is OUTBOARD (high z). On
        #     the BOTTOM face the sense reverses. A single `k < iface` test tags
        #     the bottom stack backwards -- measured as a KeyError on electrode
        #     node 0, because the ceramic never existed where the solver looked.
        #
        # (2) THE CERAMIC IS SMALLER THAN THE BRASS. A real buzzer has an
        #     element of smaller diameter centred on a larger brass plate (25 mm
        #     on 35 mm for the reference part). Only the ceramic layers inside
        #     `ceramic_box` are PZT; the brass layers span the full footprint,
        #     and the ceramic layer row also carries brass in the annulus out to
        #     the plate edge. Modelling PZT across the whole footprint instead
        #     overstates active area by (r_patch/r_ceramic)^2.
        for nm, ilo, ihi, jlo, jhi, face in lid.patch_list():
            ci0, ci1, cj0, cj1 = lid.ceramic_box(nm)
            if face == BOTTOM:
                k0, k1 = 0, self.k_plate_bot
            else:
                k0, k1 = self.k_plate_top, self.nz_levels - 1
            for k in range(k0, k1):
                if face == BOTTOM:
                    if k < self.k_iface_lo:
                        band = PZT
                    elif k < self.k_contact_lo:
                        band = BRASS
                    else:
                        band = CONTACT
                else:
                    if k < self.k_contact_hi:
                        band = CONTACT
                    elif k < self.k_iface_hi:
                        band = BRASS
                    else:
                        band = PZT
                if band == PZT:
                    # only the element exists in this band; the annulus out to
                    # the brass edge is free space, not material
                    for j in range(cj0, cj1):
                        for i in range(ci0, ci1):
                            push(i, j, k, PZT)
                else:
                    for j in range(jlo, jhi):
                        for i in range(ilo, ihi):
                            push(i, j, k, band)

        self.hexes = np.asarray(hexes, np.int64)
        self.regions = np.asarray(regions, np.int64)

    # ------------------------------------------------------------- node sets
    def _face_nodes(self, name: str, k: int) -> np.ndarray:
        """Nodes on level k inside the CERAMIC element footprint.

        Restricted to the element, not the brass plate, for two reasons:
          * potentials exist only on PZT nodes, and the brass annulus between
            the element and the plate edge carries none;
          * the brass/ceramic interface level physically exists only where the
            ceramic is bonded, so the annulus has no node there at all.

        Using the full brass footprint raised KeyError on the first annulus
        node -- that is what surfaced this.
        """
        lid = self.lid
        for nm in lid.names():
            if nm != name:
                continue
            ci0, ci1, cj0, cj1 = lid.ceramic_box(name)
            out = [self._index[(i, j, k)]
                   for j in range(cj0, cj1 + 1) for i in range(ci0, ci1 + 1)
                   if (i, j, k) in self._index]
            if not out:
                raise KeyError(
                    f"patch {name}: no nodes at level {k} inside the ceramic "
                    f"box -- is the element footprint on a mesh plane?")
            return np.asarray(sorted(out), np.int64)
        raise KeyError(name)

    def bender_top_nodes(self, name: str) -> np.ndarray:
        """The OUTER CERAMIC FACE of a patch -- the active electrode.

        For a bottom-mounted transducer this is the lowest node layer, not the
        highest. The name is kept because piezo3d.prepare() calls it for the
        active electrode regardless of which face the part is on.
        """
        k = self.k_cer_lo if self.lid.face_of(name) == BOTTOM else self.k_cer_hi
        return self._face_nodes(name, k)

    def bender_outer_nodes(self, name: str) -> np.ndarray:
        return self.bender_top_nodes(name)

    def bender_iface_nodes(self, name: str) -> np.ndarray:
        """The brass/ceramic interface -- the return electrode (grounded)."""
        k = (self.k_iface_lo if self.lid.face_of(name) == BOTTOM
             else self.k_iface_hi)
        return self._face_nodes(name, k)

    def plate_top_nodes(self) -> np.ndarray:
        return self._level_all(self.k_plate_top)

    def plate_bottom_nodes(self) -> np.ndarray:
        return self._level_all(self.k_plate_bot)

    def _level_all(self, k: int) -> np.ndarray:
        nx = len(self.lid.ax_x.coords)
        ny = len(self.lid.ax_y.coords)
        out = [self._index[(i, j, k)]
               for j in range(ny) for i in range(nx)
               if (i, j, k) in self._index]
        return np.asarray(sorted(out), np.int64)

    # --------------------------------------------------------------- checks
    def analytic(self) -> dict:
        """Expected volumes. Brass spans the patch; ceramic spans only the
        element, because a real unimorph has a smaller ceramic on a larger
        brass plate and the annulus between them is free space."""
        lid = self.lid
        a_plate = lid.L * lid.L
        a_brass = (2 * lid.r_patch) ** 2
        a_cer = (2 * lid.r_ceramic) ** 2
        n = len(lid.patch_list())
        return {
            "plate_area": a_plate, "patch_area": a_brass,
            "ceramic_area": a_cer, "n_patch": n,
            "volume": (a_plate * lid.T
                       + n * a_brass * lid.t_brass
                       + n * a_cer * lid.t_pzt
                       + n * a_brass * lid.t_contact),
        }

    def check(self) -> list[tuple[str, bool, str]]:
        lid = self.lid
        a = self.analytic()
        out: list[tuple[str, bool, str]] = []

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

        vp = float(np.sum(np.abs(vol_elem[self.regions == PLATE])))
        v_exp = a["plate_area"] * lid.T
        out.append(("plate volume", abs(vp - v_exp) / v_exp < 1e-9,
                    f"{vp:.6e} vs {v_exp:.6e}"))

        v_br = float(np.sum(np.abs(vol_elem[self.regions == BRASS])))
        v_br_exp = a["n_patch"] * a["patch_area"] * lid.t_brass
        out.append(("brass volume", abs(v_br - v_br_exp) / v_br_exp < 1e-9,
                    f"{v_br:.6e} vs {v_br_exp:.6e}"))

        v_pz = float(np.sum(np.abs(vol_elem[self.regions == PZT])))
        v_pz_exp = a["n_patch"] * a["ceramic_area"] * lid.t_pzt
        out.append(("ceramic volume", abs(v_pz - v_pz_exp) / v_pz_exp < 1e-9,
                    f"{v_pz:.6e} vs {v_pz_exp:.6e}"))

        if lid.t_contact > 0.0:
            v_ct = float(np.sum(np.abs(vol_elem[self.regions == CONTACT])))
            v_ct_exp = a["n_patch"] * a["patch_area"] * lid.t_contact
            out.append(("contact volume",
                        abs(v_ct - v_ct_exp) / v_ct_exp < 1e-9,
                        f"{v_ct:.6e} vs {v_ct_exp:.6e}"))

        # both faces must have at least one transducer
        faces = {p[5] for p in lid.patch_list()}
        out.append(("both faces populated", faces == {BOTTOM, TOP},
                    f"faces = {sorted(faces)}"))

        # coaxial: at least one top/bottom pair shares an (x,y) centre
        bot = [(p[1] + p[2], p[3] + p[4]) for p in lid.patch_list() if p[5] == BOTTOM]
        top = [(p[1] + p[2], p[3] + p[4]) for p in lid.patch_list() if p[5] == TOP]
        coaxial = any(b in top for b in bot)
        out.append(("coaxial pair present", coaxial,
                    f"{len(bot)} bottom, {len(top)} top"))

        # every node must belong to an element
        used = np.zeros(len(self.nodes), bool)
        used[self.hexes.ravel()] = True
        n_orphan = int((~used).sum())
        out.append(("no orphan nodes", n_orphan == 0, f"{n_orphan} orphans"))

        uniq = len(np.unique(self.nodes, axis=0))
        out.append(("nodes unique", uniq == len(self.nodes),
                    f"{uniq}/{len(self.nodes)}"))
        return out

    def summary_short(self) -> str:
        return (f"nv={len(self.nodes)} nhex={len(self.hexes)} "
                f"plate={int(np.sum(self.regions == PLATE))} "
                f"pzt={int(np.sum(self.regions == PZT))} "
                f"brass={int(np.sum(self.regions == BRASS))}")


if __name__ == "__main__":
    hw = 0.0175
    pats = (("TX0", 0.09, 0.09, BOTTOM, hw),
            ("RX0", 0.09, 0.09, TOP, hw),
            ("TX1", 0.15, 0.09, BOTTOM, hw),
            ("RX1", 0.15, 0.09, TOP, hw))
    lid = ThroughLid(L=0.24, n=48, patch_specs=pats)
    m = ThroughMesh(lid)
    print(m.summary_short())
    print(f"z levels: {m.nz_levels}  plate {m.k_plate_bot}..{m.k_plate_top}")
    for nm in lid.names():
        print(f"  {nm:4s} {lid.face_of(nm):6s} "
              f"outer={len(m.bender_top_nodes(nm)):3d} "
              f"iface={len(m.bender_iface_nodes(nm)):3d}")
    for nm, ok, d in m.check():
        print(f"  {'PASS' if ok else 'FAIL'}  {nm:26s} {d}")
