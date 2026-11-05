#!/usr/bin/env python3
"""Independent STL audit for one case.

Parses each ASCII STL, verifies the surface is closed (every undirected edge in
exactly two triangles) and compares the enclosed volume against the component
manifest written by MATLAB. Deliberately independent of the MATLAB validation.
"""

import csv
import re
import sys
from collections import Counter
from pathlib import Path

FLOAT = r"[-+0-9.eE]+"
VERT = re.compile(rf"vertex\s+({FLOAT})\s+({FLOAT})\s+({FLOAT})")


def read_stl(path):
    points = []
    with open(path) as fh:
        for line in fh:
            m = VERT.match(line.strip())
            if m:
                points.append(tuple(float(x) for x in m.groups()))
    return [points[i:i + 3] for i in range(0, len(points), 3)]


def audit(triangles):
    edges = Counter()
    volume = 0.0
    for a, b, c in triangles:
        for p, q in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted((p, q)))] += 1
        volume += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        ) / 6.0
    bad_edges = sum(1 for n in edges.values() if n != 2)
    return volume, bad_edges, len(triangles)


def sanitize(component_id):
    return re.sub(r"^-+|-+$", "", re.sub(r"[^A-Za-z0-9]+", "-", component_id))


def main():
    if len(sys.argv) < 2:
        print("usage: check_stl.py <case-name>")
        return 2

    case = sys.argv[1]
    root = Path(__file__).resolve().parent.parent
    stl_dir = root / "results" / "stl" / case
    csv_path = root / "results" / "reports" / f"{case}-components.csv"

    if not stl_dir.is_dir():
        print(f"missing STL directory: {stl_dir}")
        return 1

    expected = {}
    with open(csv_path) as fh:
        for row in csv.DictReader(fh):
            if row["role"] == "void":
                continue
            expected[sanitize(row["id"])] = float(row["volume_m3"])

    failures = []
    worst = 0.0

    for path in sorted(stl_dir.glob("*.stl")):
        volume, bad_edges, ntri = audit(read_stl(path))

        if bad_edges:
            failures.append(f"{path.name}: {bad_edges} non-manifold edges")
            continue

        key = path.stem
        if key not in expected:
            failures.append(f"{path.name}: not in component manifest")
            continue

        want = expected[key]
        rel = abs(volume - want) / max(abs(want), 1e-300)
        worst = max(worst, rel)
        if rel > 1e-9:
            failures.append(f"{path.name}: volume {volume:.12g} vs {want:.12g}")

    print(f"{case}: {len(expected)} components, {len(list(stl_dir.glob('*.stl')))} STL files")
    print(f"  worst relative volume error: {worst:.3e}")

    if failures:
        for f in failures[:10]:
            print(f"  FAIL {f}")
        return 1

    print("  all STL surfaces closed and volumes match the manifest")
    return 0


if __name__ == "__main__":
    sys.exit(main())
