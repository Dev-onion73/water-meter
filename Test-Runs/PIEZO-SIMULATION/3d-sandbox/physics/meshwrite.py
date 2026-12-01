"""Structured hex mesh generation and FreeFEM medit mesh3 I/O.

FreeFEM's readmesh3 wants: every listed boundary triangle to be an actual face of
a tetrahedron, and positively oriented tets. Boundary faces are therefore
derived from the tet list (faces appearing exactly once) rather than hand
triangulated, and orientation is fixed by the signed volume.
"""

from __future__ import annotations

import numpy as np

HEX_TETS = ((0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6), (0, 5, 1, 6))

PRISM_TETS = ((0, 1, 2, 5), (0, 1, 4, 5), (0, 3, 4, 5))

TET_FACES = ((0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3))


def hex_to_tets(hexes):
    hexes = np.asarray(hexes, np.int64)
    out = np.empty((hexes.shape[0] * 6, 4), np.int64)
    for k, t in enumerate(HEX_TETS):
        out[k::6] = hexes[:, list(t)]
    return out


def prism_to_tets(prisms):
    prisms = np.asarray(prisms, np.int64)
    out = np.empty((prisms.shape[0] * 3, 4), np.int64)
    for k, t in enumerate(PRISM_TETS):
        out[k::3] = prisms[:, list(t)]
    return out


def orient_tets(nodes, tets):
    p = nodes[tets]
    v = np.einsum("ij,ij->i", p[:, 1] - p[:, 0],
                  np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 0])) / 6.0
    flip = v < 0
    tets = tets.copy()
    second = tets[flip, 1].copy()
    tets[flip, 1] = tets[flip, 2]
    tets[flip, 2] = second
    return tets, np.abs(v)


def boundary_faces(tets):
    """Faces appearing exactly once, oriented outward from their owning tet."""
    owner = np.repeat(np.arange(tets.shape[0]), 4)
    faces = tets[:, list(TET_FACES)].reshape(-1, 3)
    key = np.sort(faces, axis=1)
    order = np.lexsort((key[:, 2], key[:, 1], key[:, 0]))
    key_s = key[order]
    same = np.all(key_s[1:] == key_s[:-1], axis=1)
    keep = np.ones(faces.shape[0], bool)
    dup = np.nonzero(same)[0]
    keep[dup] = False
    keep[dup + 1] = False
    return faces[order][keep], owner[order][keep]


def write_mesh3(path, nodes, tris, tri_labels, tets, tet_regions):
    nodes = np.asarray(nodes, float)
    tets = np.asarray(tets, np.int64)
    with open(path, "w") as f:
        f.write("MeshVersionFormatted 1\nDimension\n3\n")
        f.write(f"Vertices\n{nodes.shape[0]}\n")
        for n in nodes:
            f.write(f"{n[0]:.17g} {n[1]:.17g} {n[2]:.17g} 0\n")
        f.write(f"Tetrahedra\n{tets.shape[0]}\n")
        for t, r in zip(tets, tet_regions):
            f.write(f"{t[0] + 1} {t[1] + 1} {t[2] + 1} {t[3] + 1} {r}\n")
        f.write(f"Triangles\n{len(tris)}\n")
        for t, l in zip(tris, tri_labels):
            f.write(f"{t[0] + 1} {t[1] + 1} {t[2] + 1} {l}\n")
        f.write("End\n")


def write_mesh2(path, nodes, tris, tri_labels, edges, edge_labels):
    nodes = np.asarray(nodes, float)
    with open(path, "w") as f:
        f.write("MeshVersionFormatted 1\nDimension\n2\n")
        f.write(f"Vertices\n{nodes.shape[0]}\n")
        for n in nodes:
            f.write(f"{n[0]:.17g} {n[1]:.17g} 0\n")
        f.write(f"Triangles\n{len(tris)}\n")
        for t, l in zip(tris, tri_labels):
            f.write(f"{t[0] + 1} {t[1] + 1} {t[2] + 1} {l}\n")
        f.write(f"Edges\n{len(edges)}\n")
        for e, l in zip(edges, edge_labels):
            f.write(f"{e[0] + 1} {e[1] + 1} {l}\n")
        f.write("End\n")
