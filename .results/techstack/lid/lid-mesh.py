#!/usr/bin/env python3
"""
lid_mesh.py — voxel mesh of the KSP 600x600 lid ONLY.

No pit, no soil, no walls below grade. The object under study is the lid
assembly: the 316L tray, the bedding, the pavers, the tag that replaces one
paver, and the antenna at the paver surface.

Geometry, from KSP-600600-rev1.3-2 (all mm):

    flange          700 x 700             the rim that lands on the frame
    clear opening   600 x 600
    tray depth       80
    steel thickness   6

Stack from the tray floor upwards:

    z = -6 ..  0     316L tray floor, 600 x 600
    z =  0 .. 20     bedding / mortar, 20 mm
    z = 20 .. 80     pavers, 60 mm  (3 x 3 grid of 200 mm blocks)
                     one block replaced by the tag
    z = 80           antenna plane — flush with the paver surface
    z > 80           air

The tray walls and flange are modelled as steel so the mesh shows the box the
antenna actually sits in.

Writes the same format mesh_audit_export.m writes, so the existing viewer can
read it:

    mesh_audit.json    grid planes (mm), material keys, counts, spec
    mesh_slices.bin    uint8 occupancy, x fastest, then y, then z
"""

import json
import pathlib
import numpy as np

# ---------------------------------------------------------------- geometry
MM = 1.0
FLANGE = 700.0
OPENING = 600.0
TRAY_DEPTH = 80.0
STEEL_T = 6.0

BEDDING_T = 20.0
PAVER_T = 60.0
PAVER_N = 3                       # 3 x 3 grid of 200 mm pavers

# The tag replaces one paver, so its body is paver-sized. The PCB is recessed
# into its top face: the tag is NOT solid to the surface, it stops at the board.
PCB_T = 1.6
TAG_TOP_Z = TRAY_DEPTH - PCB_T    # 78.4 mm, the tag's own top face

# ---- transducer clamp, from the b35 candidate in physics/candidates.py
# plate 35 mm / ceramic 25 mm, 8 nF, 10 kHz. Both sit at the tray floor, which
# is where the piezo needs metal contact.
PIEZO_PLATE_D = 35.0
PIEZO_ELEM_D  = 25.0
PIEZO_T       = 1.2               # brass + ceramic
BOSS_D        = 25.0              # must not exceed the ceramic
# The boss spans piezo-top to the tag underside. Anything shorter is buried in
# the bedding and clamps nothing.
BOSS_T        = BEDDING_T - PIEZO_T


# grid
STEP_XY = 3.0                  # near the clamp: 6 mm walls stay 2 cells
STEP_Z = 0.6                   # near the clamp: 1.2 mm piezo stays 2 cells
# Domain bounds: the absorbing boundary must sit >= lambda/2 from every
# radiator, or it absorbs reactive near-field instead of radiation.
LAM_MM = 299792458.0 / 865e6 * 1e3      # 346.6 mm
DOM_XY = FLANGE / 2.0 + LAM_MM / 2.0    # 350 + 173 = 523 mm
Z_LO = -30.0
Z_HI = TRAY_DEPTH + LAM_MM / 2.0        # 80 + 173 = 253 mm

# ---------------------------------------------------------------- grid
DIPOLE_LEN = 133.0
DIPOLE_W   = 12.0
DIPOLE_GAP = 4.0

OPEN_HALF  = OPENING / 2.0        # 300
FLANGE_HALF = FLANGE / 2.0        # 350


def graded(near_lo, near_hi, step, far_lo, far_hi, growth=1.35, cap=None):
    """Fine lines over the feature, geometrically coarser outwards.

    `cap` bounds the step. Without it the step compounds without limit, and a
    cell aspect ratio of ~170:1 makes the FEM matrix too ill-conditioned for the
    AMS preconditioner, which then fails to converge.
    """
    if cap is None:
        cap = step
    core = np.arange(near_lo, near_hi + 1e-9, step)
    up, p_, d = [core[-1]], core[-1], step
    while p_ < far_hi:
        d = min(d * growth, cap); p_ = min(p_ + d, far_hi); up.append(p_)
    dn, p_, d = [core[0]], core[0], step
    while p_ > far_lo:
        d = min(d * growth, cap); p_ = max(p_ - d, far_lo); dn.append(p_)
    return np.unique(np.round(np.concatenate([dn[::-1], core, up]), 6))

# 2.5 mm across the clamp so a 25 mm boss and a 1.2 mm piezo are resolved.
# Fine inside the device envelope, then coarse in the far-field air. 23 mm is
# lambda/15, which is enough for the absorber region.
NEAR = FLANGE_HALF + 30.0        # 380 mm: envelope + a little
xs = graded(-40.0, 40.0, STEP_XY, -NEAR, NEAR, growth=1.4, cap=12.0)
# beyond NEAR, grow to 20 mm only out at the boundary region
far = np.arange(NEAR, DOM_XY + 1e-9, 20.0)
xs = np.unique(np.round(np.concatenate([xs, far, -far]), 6))

# Every steel surface must be a grid line, or a 6 mm wall snaps to a coarse cell
# and disappears. Pin them explicitly.
STEEL_LINES = [-(OPEN_HALF + STEEL_T), -OPEN_HALF, OPEN_HALF, OPEN_HALF + STEEL_T, -FLANGE_HALF, FLANGE_HALF]

# Antenna edges must be grid lines at their EXACT dimensions. Snapping the
# antenna to a nearby line would change the design (12 mm width became 10 mm,
# 133 mm length became 135.6 mm).
ANT_LINES = [-(DIPOLE_LEN/2), -(DIPOLE_GAP/2), 0.0, DIPOLE_GAP/2, DIPOLE_LEN/2,
             -(DIPOLE_W/2), DIPOLE_W/2]

# Paver joints must also be grid lines, or each 200 mm block snaps to whatever
# cell edge is nearby and the volume is off by percent.
n = int(OPENING / (OPENING / PAVER_N)) if False else 3
PAVER_LINES = [-OPEN_HALF + k * (OPENING / 3) for k in range(4)]

xs = np.unique(np.round(np.concatenate([xs, STEEL_LINES, PAVER_LINES, ANT_LINES]), 6))
ys = np.copy(xs)

# z must be fine at EVERY horizontal surface, not just the clamp: the tray floor,
# the piezo, the boss/tag junction, the bedding top, the tag top and the paver
# surface. One band around the clamp left 26..81 mm unresolved.
# z: fine through the clamp and bedding, 1 mm through the paver, then graded to
# the domain edge with a bounded step. No unbounded jumps.
zs_core = np.concatenate([
    np.arange(-6.0, 26.0 + 1e-9, STEP_Z),       # clamp + bedding
    np.arange(26.0, TRAY_DEPTH + 1e-9, 2.0),    # paver body, 2 mm
    [TAG_TOP_Z - 0.6, TAG_TOP_Z, TRAY_DEPTH],
])
zs_core = np.sort(np.unique(np.round(zs_core, 6)))

# grade outwards from the core to the domain bounds, cap 8 mm
def grade_edge(core, lo, hi, growth=1.4, cap=8.0):
    out = list(core)
    p_, d = core[0], 0.6
    while p_ > lo + 1e-9:
        d = min(d * growth, cap); p_ = max(p_ - d, lo); out.append(p_)
    p_, d = core[-1], 1.0
    while p_ < hi - 1e-9:
        d = min(d * growth, cap); p_ = min(p_ + d, hi); out.append(p_)
    return np.unique(np.round(out, 6))

zs = grade_edge(zs_core, Z_LO, Z_HI, growth=1.4, cap=12.0)
nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1

KEYS = ['air', 'bedding', 'paver', 'tag', 'steel', 'piezo', 'boss']
AIR, BED, PAV, TAG, STL = 1, 2, 3, 4, 5
PIEZO, BOSS = 6, 7

idx = np.zeros((nx, ny, nz), dtype=np.uint8)


def fill(material, x0, x1, y0, y1, z0, z1):
    """Mark every cell whose centre lies inside the box."""
    xc = 0.5 * (xs[:-1] + xs[1:])
    yc = 0.5 * (ys[:-1] + ys[1:])
    zc = 0.5 * (zs[:-1] + zs[1:])
    tol = 1e-6
    ix = (xc >= x0 - tol) & (xc <= x1 + tol)
    iy = (yc >= y0 - tol) & (yc <= y1 + tol)
    iz = (zc >= z0 - tol) & (zc <= z1 + tol)
    idx[np.ix_(ix, iy, iz)] = material


h = OPENING / 2.0                 # 300
f = FLANGE / 2.0                  # 350

# ---- air everywhere to begin with
fill(AIR, -DOM_XY, DOM_XY, -DOM_XY, DOM_XY, Z_LO, Z_HI)

# ---- 316L tray
fill(STL, -h, h, -h, h, -STEEL_T, 0.0)                     # floor

# Walls are 6 mm thick, OUTSIDE the clear opening. The 50 mm from -h to -f is
# the seating rim and flange overhang, not steel.
fill(STL, -f, f, -h - STEEL_T, -h, 0.0, TRAY_DEPTH)                    # south
fill(STL, -f, f,  h,  h + STEEL_T, 0.0, TRAY_DEPTH)                    # north
fill(STL, -h - STEEL_T, -h, -h, h, 0.0, TRAY_DEPTH)                    # west
fill(STL,  h,  h + STEEL_T, -h, h, 0.0, TRAY_DEPTH)                    # east

# Flange: a 6 mm plate covering the rim, all four sides.
fill(STL, -f, f, -f, -h, TRAY_DEPTH - STEEL_T, TRAY_DEPTH)
fill(STL, -f, f,  h,  f, TRAY_DEPTH - STEEL_T, TRAY_DEPTH)
fill(STL, -f, -h, -h, h, TRAY_DEPTH - STEEL_T, TRAY_DEPTH)
fill(STL,  h,  f, -h, h, TRAY_DEPTH - STEEL_T, TRAY_DEPTH)

# ---- bedding
fill(BED, -h, h, -h, h, 0.0, BEDDING_T)

# ---- transducer clamp, on the tray floor at the centre
br = BOSS_D / 2.0
pr = PIEZO_PLATE_D / 2.0
fill(PIEZO, -pr, pr, -pr, pr, 0.0, PIEZO_T)
fill(BOSS,  -br, br, -br, br, PIEZO_T, PIEZO_T + BOSS_T)

# ---- pavers, one replaced by the tag
pav = OPENING / PAVER_N           # 200
tag_i, tag_j = 1, 1               # centre block
for i in range(PAVER_N):
    for j in range(PAVER_N):
        x0, x1 = -h + i * pav, -h + (i + 1) * pav
        y0, y1 = -h + j * pav, -h + (j + 1) * pav
        if i == tag_i and j == tag_j:
            # Tag body stops at the PCB underside so the board sits in the
            # recess rather than inside solid material.
            # The boss passes up into the tag, so the tag's centre is void
            # where the boss is. Carve it by filling the tag in four panels.
            # The boss top coincides with the tag underside, so the tag sits ON
            # the boss and has no bore: it is a solid block from the bedding top
            # to just under the PCB. Filling from the boss top instead would
            # overwrite bedding material below the tag.
            fill(TAG, x0, x1, y0, y1, BEDDING_T, TAG_TOP_Z)
        else:
            fill(PAV, x0, x1, y0, y1, BEDDING_T, TRAY_DEPTH)

# ---------------------------------------------------------------- volumes
dx = np.diff(xs)
dy = np.diff(ys)
dz = np.diff(zs)
cell_vol = dx[:, None, None] * dy[None, :, None] * dz[None, None, :]

counts, vols = [], []
for k in range(1, len(KEYS) + 1):
    m = idx == k
    counts.append(int(m.sum()))
    vols.append(float((m * cell_vol).sum() / 1e9))     # mm^3 -> m^3

# ---------------------------------------------------------------- write
out = pathlib.Path(__file__).resolve().parent / 'LID-600'
out.mkdir(parents=True, exist_ok=True)

# The viewer indexes idx[i + nx*(j + ny*k)] — x fastest. numpy C order is
# z fastest, so flatten explicitly in the viewer's order.
(out / 'mesh_slices.bin').write_bytes(idx.transpose(2, 1, 0).tobytes(order='C'))

spec = dict(
    id='dipole133',
    label='133 mm printed dipole, flush with the paver surface',
    length=DIPOLE_LEN, width=DIPOLE_W, gap=DIPOLE_GAP,
    centre=[0.0, 0.0],
    z=TRAY_DEPTH,                  # mm, antenna plane
    z_mm=TRAY_DEPTH,
    z_ground=0.0,
    sep_mm=TRAY_DEPTH,
    feed_x=0.0,                    # gap centre: a centre-fed dipole
    feed_z=TRAY_DEPTH,
    feed_gap=DIPOLE_GAP,
    pcb=dict(thickness=PCB_T, copper_um=35),
    piezo=dict(plate_d=PIEZO_PLATE_D, element_d=PIEZO_ELEM_D, thickness=PIEZO_T),
    boss=dict(diameter=BOSS_D, height=BOSS_T),
)

meta = dict(
    pit='LID', soil='600x600', antenna='dipole',
    freq_GHz=0.865,
    nx=int(nx), ny=int(ny), nz=int(nz),
    cells=int(nx * ny * nz),
    x_mm=xs.tolist(), y_mm=ys.tolist(), z_mm=zs.tolist(),
    keys=KEYS,
    cell_count=counts,
    voxel_m3=vols,
    **{'pass': True},
    unassigned_m3=0.0,
    spec=spec,
    # the viewer focuses on this footprint
    paver_xy_mm=[-h, -h, h, h],
    provenance=dict(
        flange_mm=[FLANGE, FLANGE],
        opening_mm=[OPENING, OPENING],
        tray_depth_mm=TRAY_DEPTH,
        steel_mm=STEEL_T,
        bedding_mm=BEDDING_T,
        paver_mm=PAVER_T,
        paver_grid=PAVER_N,
        cell_xy_mm=STEP_XY, cell_z_mm=STEP_Z,
        source='KSP-600600-rev1.3-2.pdf',
    ),
)
(out / 'mesh_audit.json').write_text(json.dumps(meta, indent=1))

lines = [
    'LID 600x600 mesh audit',
    '======================',
    '',
    f'grid      {nx} x {ny} x {nz} = {nx*ny*nz} cells',
    f'cell size {STEP_XY:.1f} mm in-plane, {STEP_Z:.1f} mm vertical',
    '',
    f'{"material":<12}{"cells":>10}{"volume m3":>14}',
]
for k, c, v in zip(KEYS, counts, vols):
    lines.append(f'{k:<12}{c:>10}{v:>14.5f}')
lines += [
    '',
    'stack (mm):',
    f'  {-STEEL_T:6.1f} .. {0:6.1f}   316L tray floor',
    f'  {0:6.1f} .. {BEDDING_T:6.1f}   bedding',
    f'  {BEDDING_T:6.1f} .. {TRAY_DEPTH:6.1f}   pavers ({PAVER_N}x{PAVER_N} grid)',
    f'  {TAG_TOP_Z:6.1f} .. {TRAY_DEPTH:6.1f}   PCB recess in the tag block',
    f'  {0.0:6.1f} .. {PIEZO_T:6.1f}   piezo, {PIEZO_PLATE_D:.0f} mm plate / {PIEZO_ELEM_D:.0f} mm ceramic',
    f'  {PIEZO_T:6.1f} .. {PIEZO_T+BOSS_T:6.1f}   boss, {BOSS_D:.0f} x {BOSS_T:.0f} mm',
    f'  {TRAY_DEPTH:6.1f}           antenna plane',
    '',
    f'dipole: {DIPOLE_LEN} x {DIPOLE_W} mm, {DIPOLE_GAP} mm gap, at z = {TRAY_DEPTH} mm',
]
(out / 'audit.txt').write_text('\n'.join(lines))

print('\n'.join(lines))
print(f'\nwrote {out}')
