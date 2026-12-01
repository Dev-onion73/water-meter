"""grid1d.py — 1D axis construction with exact patch breakpoints.

Why this exists
---------------
A uniform grid forces the rule `patch half-width must divide 600/n`, which
coupled every candidate's physical size to the mesh resolution. That made the
real parts untestable: a 35 mm buzzer needed n>=240, which is unaffordable here.

Instead each axis is built as a set of intervals with breakpoints placed EXACTLY
at every patch edge and centre. The patch boundaries are therefore exact mesh
planes at any n, and n only controls how finely the intervals between
breakpoints are subdivided. Patch geometry no longer depends on resolution.

The cost is a non-uniform mesh: elements near a patch breakpoint can be much
smaller than elements in the plate interior. That is deliberate — resolution is
concentrated where the field varies (under the transducers) and relaxed where it
does not (the plate field between them). The convergence check must therefore
report the WORST aspect ratio as well as the refinement delta.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Axis:
    """Positions along one axis, with the element count between breakpoints."""

    coords: list[float]          # node positions, strictly increasing
    breaks: list[int]            # indices in `coords` that are patch planes

    @property
    def n_elem(self) -> int:
        return len(self.coords) - 1

    def spacings(self) -> list[float]:
        return [self.coords[i + 1] - self.coords[i]
                for i in range(self.n_elem)]

    @property
    def min_h(self) -> float:
        return min(self.spacings())

    @property
    def max_h(self) -> float:
        return max(self.spacings())

    @property
    def aspect(self) -> float:
        return self.max_h / self.min_h


def build_axis(length: float, breakpoints: list[float],
               n_target: int) -> Axis:
    """Axis of `length` with exact planes at `breakpoints`.

    `n_target` is the *nominal* number of elements across the whole axis. The
    intervals between breakpoints share those elements in proportion to their
    length, with a minimum of one element each, so a patch edge is never
    swallowed.
    """
    bp = sorted({round(v, 15) for v in breakpoints if 0.0 < v < length})
    pts = [0.0] + bp + [length]
    pts = sorted(set(pts))

    spans = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    total = sum(spans)

    # distribute n_target elements proportionally, at least 1 per span
    counts: list[int] = []
    for s in spans:
        c = max(1, int(round(n_target * s / total)))
        counts.append(c)

    # correct the total back toward n_target without dropping any span
    while sum(counts) > n_target and any(c > 1 for c in counts):
        i = max(range(len(counts)), key=lambda k: counts[k])
        counts[i] -= 1
    while sum(counts) < n_target:
        i = max(range(len(counts)), key=lambda k: spans[k] / counts[k])
        counts[i] += 1

    coords = [pts[0]]
    breaks = [0]
    for i, (s, c) in enumerate(zip(spans, counts)):
        a = pts[i]
        for k in range(1, c + 1):
            coords.append(a + s * k / c)
        breaks.append(len(coords) - 1)

    coords[-1] = length
    return Axis(coords=coords, breaks=breaks)


def axis_index(ax: Axis, value: float, tol: float = 1e-12) -> int:
    """Index of the node exactly at `value`; raises if not present."""
    for i, c in enumerate(ax.coords):
        if abs(c - value) <= tol:
            return i
    raise ValueError(f"{value} is not a node on this axis")


if __name__ == "__main__":
    # sanity: a 35 mm patch at x=150 on a 600 mm axis, n=60 nominal
    hw = 0.035 / 2
    bp = [150e-3 - hw, 150e-3 + hw, 450e-3 - hw, 450e-3 + hw]
    ax = build_axis(0.6, bp, 60)
    print(f"elements={ax.n_elem}  min_h={ax.min_h*1e3:.2f}mm "
          f"max_h={ax.max_h*1e3:.2f}mm  aspect={ax.aspect:.1f}")
    for v in bp:
        i = axis_index(ax, v)
        print(f"  breakpoint {v*1e3:.1f} mm -> node {i}")
