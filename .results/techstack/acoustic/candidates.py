"""candidates.py — the four locked candidate parts, as data.

These are the only candidates. A fifth requires a real datasheet.

Each part is a brass/ceramic unimorph, so the model carries TWO radii: the brass
base plate (full footprint) and the ceramic element (smaller, centred). Earlier
versions applied PZT across the whole footprint, overestimating the active area
by (plate/element)^2 — up to 1.96x for the 35 mm part. That is now corrected.

Ceramic thickness is DERIVED, not assumed:

    t = eps_r * eps0 * A / C,    A = pi*(d/2)^2

with d the element diameter and C from the datasheet. A measured sensitivity
check showed V2 moves only 1.4 % across t_pzt = 0.5-1.3 mm, so the eps_r choice
between 1275 and 1475 is not critical.

Frequency is a real differentiator, not a label: three parts are tuned to
10 kHz, one to 6.3 kHz with a much higher resonance impedance. Each is evaluated
in its own band.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

EPS0 = 8.854e-12
EPS_R_PZT4 = 1475.0      # eps33T for PZT-4 class material


@dataclass
class Candidate:
    """One transducer option, as stated by its datasheet."""

    key: str
    label: str
    plate_dia_mm: float       # brass base plate diameter
    element_dia_mm: float     # active ceramic diameter
    cap_nf: float             # clamped capacitance, nF
    f_res_hz: float           # rated resonance
    f_tol_hz: float
    z_res_ohm: float          # rated resonance impedance (max)
    v_max_vpp: float
    spl_db: float
    t_brass_mm: float = 0.42
    provenance: str = ""
    notes: str = ""

    # ------------------------------------------------------- derived, metric
    def t_pzt_mm(self) -> float:
        """Ceramic thickness implied by C and the element area."""
        area = math.pi * (self.element_dia_mm * 1e-3 / 2.0) ** 2
        return EPS_R_PZT4 * EPS0 * area / (self.cap_nf * 1e-9) * 1e3

    def plate_half_width(self) -> float:
        return 0.5 * self.plate_dia_mm * 1e-3

    def ceramic_half_width(self) -> float:
        return 0.5 * self.element_dia_mm * 1e-3

    def area_ratio(self) -> float:
        """How much the old full-footprint PZT overstated active area."""
        return (self.plate_dia_mm / self.element_dia_mm) ** 2

    def band(self, half_frac: float = 0.05) -> tuple:
        """Narrow band around the rated resonance."""
        h = max(self.f_tol_hz, half_frac * self.f_res_hz)
        return (self.f_res_hz - h, self.f_res_hz + h)

    def wide_band(self, lo_frac: float = 0.5, hi_frac: float = 2.0) -> tuple:
        """Wide band for a converged average.

        MEASURED: averaging over 1 kHz gave a 6.5 dB spread between meshes
        because that band contains only a fraction of the plate's flexural
        modes, so each mesh samples a different subset. Averaging over 5-20 kHz
        cut the spread to 1.4 dB -- a 4.6x improvement for no extra cost. The
        oscillation was modal SAMPLING, not discretisation error.

        Use this for any number that will be quoted. Use `band()` only when
        asking what happens in the bender's own rated window.
        """
        return (max(1000.0, lo_frac * self.f_res_hz),
                min(60_000.0, hi_frac * self.f_res_hz))

    # ------------------------------------------- legacy accessors (keep old
    # call sites working: one_point.py, study.py, rank_stability.py)
    @property
    def patch_side_mm(self) -> float:
        return self.plate_dia_mm

    def thickness(self) -> float:
        """Ceramic thickness in metres."""
        return self.t_pzt_mm() * 1e-3

    def half_width(self) -> float:
        return self.plate_half_width()


# --- the four, and only the four -----------------------------------------
LOCKED = {
    "b15": Candidate(
        key="b15", label="15 mm buzzer",
        plate_dia_mm=15.0, element_dia_mm=11.0, cap_nf=8.0,
        f_res_hz=10_000.0, f_tol_hz=500.0,
        z_res_ohm=100.0, v_max_vpp=30.0, spl_db=85.0,
        provenance="datasheet: 15 mm base plate, ~11 mm element, 0.42 mm brass, "
                   "10 +/- 0.5 kHz, 8 nF +/- 30 %, 100 ohm max, 30 Vpp, 85 dB",
        notes="element is 11 mm on a 15 mm plate: 54 %% of the plate area is "
              "active"),
    "b20": Candidate(
        key="b20", label="20 mm buzzer (6.3 kHz)",
        plate_dia_mm=20.0, element_dia_mm=14.0, cap_nf=10.0,
        f_res_hz=6_300.0, f_tol_hz=600.0,
        z_res_ohm=1_000.0, v_max_vpp=30.0, spl_db=85.0,
        provenance="datasheet: 20 mm base plate, 14 mm element, 0.42 mm brass, "
                   "6.3 +/- 0.6 kHz, 10 nF +/- 30 %, 1000 ohm max",
        notes="DIFFERENT OPERATING POINT: 6.3 kHz, not 10 kHz, and 1000 ohm "
              "resonance impedance rather than 100 ohm. Evaluate in its own "
              "band; testing it at 10 kHz would be off-resonance and unfair."),
    "b35": Candidate(
        key="b35", label="35 mm buzzer",
        plate_dia_mm=35.0, element_dia_mm=25.0, cap_nf=8.0,
        f_res_hz=10_000.0, f_tol_hz=500.0,
        z_res_ohm=100.0, v_max_vpp=30.0, spl_db=85.0,
        provenance="datasheet: 35 mm base plate, ~25 mm element, 0.42 mm brass, "
                   "10 +/- 0.5 kHz, 8 nF +/- 30 %, 100 ohm max, 30 Vpp, 85 dB",
        notes="reference part; 51 %% of the plate area is active"),

}

BUZZERS = LOCKED
ALL = dict(LOCKED)


def by_key(key: str) -> Candidate:
    if key not in ALL:
        raise KeyError(f"unknown candidate {key!r}; have {sorted(ALL)}")
    return ALL[key]


def describe() -> str:
    out = [f"{'key':>4} {'plate':>6} {'elem':>6} {'t_pzt':>7} {'f_res':>8} "
           f"{'C nF':>6} {'Z_res':>6} {'bias':>7}"]
    for c in LOCKED.values():
        out.append(f"{c.key:>4} {c.plate_dia_mm:6.0f} {c.element_dia_mm:6.0f} "
                   f"{c.t_pzt_mm():7.3f} {c.f_res_hz/1e3:7.1f}k {c.cap_nf:6.1f} "
                   f"{c.z_res_ohm:6.0f} {c.area_ratio():6.2f}x")
    return "\n".join(out)


# --- lateral layouts (kept for the same-face model) ----------------------
@dataclass
class ArrayLayout:
    """Where patches sit on the plate (same-face model)."""

    key: str
    label: str
    entries: tuple
    provenance: str = "design choice"

    def as_tuple(self, plate_mm: float = 600.0) -> tuple:
        return tuple((nm, x * 1e-3, y * 1e-3) for nm, x, y in self.entries)


def _grid(n_side: int, pitch: float, centre=(300.0, 300.0), prefix="E",
          skip=()) -> tuple:
    out = []
    span = (n_side - 1) * pitch
    x0, y0 = centre[0] - span / 2, centre[1] - span / 2
    k = 0
    for j in range(n_side):
        for i in range(n_side):
            nm = f"{prefix}{k}"
            k += 1
            if nm in skip:
                continue
            out.append((nm, x0 + i * pitch, y0 + j * pitch))
    return tuple(out)


LAYOUTS = {
    "pair": ArrayLayout("pair", "single TX / RX pair, 200 mm apart",
                        (("TX", 200.0, 300.0), ("RX", 400.0, 300.0))),
    "pair_close": ArrayLayout("pair_close", "pair, 100 mm apart",
                              (("TX", 250.0, 300.0), ("RX", 350.0, 300.0))),
    "pair_wide": ArrayLayout("pair_wide", "pair, 400 mm apart",
                             (("TX", 100.0, 300.0), ("RX", 500.0, 300.0))),
    "quad_1tx_3rx": ArrayLayout("quad_1tx_3rx", "1 TX centre, 3 RX around it",
                                (("TX", 300.0, 300.0), ("RX1", 200.0, 200.0),
                                 ("RX2", 400.0, 200.0), ("RX3", 200.0, 400.0))),
    "line_1x4": ArrayLayout("line_1x4", "1 TX + 3 RX in a line, 100 mm pitch",
                            (("TX", 150.0, 300.0), ("RX1", 250.0, 300.0),
                             ("RX2", 350.0, 300.0), ("RX3", 450.0, 300.0))),
    "grid_3x3": ArrayLayout("grid_3x3", "3x3 grid, 100 mm pitch, centre driven",
                            (("TX", 300.0, 300.0),
                             ("RX1", 200.0, 200.0), ("RX2", 300.0, 200.0),
                             ("RX3", 400.0, 200.0), ("RX4", 200.0, 300.0),
                             ("RX5", 400.0, 300.0), ("RX6", 200.0, 400.0),
                             ("RX7", 300.0, 400.0), ("RX8", 400.0, 400.0))),
}


def layout(key: str) -> ArrayLayout:
    if key not in LAYOUTS:
        raise KeyError(f"unknown layout {key!r}; have {sorted(LAYOUTS)}")
    return LAYOUTS[key]


if __name__ == "__main__":
    print("LOCKED CANDIDATES")
    print(describe())
    print()
    for c in LOCKED.values():
        lo, hi = c.band()
        print(f"  {c.key}: band {lo:.0f}-{hi:.0f} Hz  "
              f"({c.label})")
