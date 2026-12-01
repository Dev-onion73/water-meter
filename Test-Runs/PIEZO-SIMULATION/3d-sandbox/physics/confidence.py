"""confidence.py — turn a number into a defensible claim with error bars.

The sandbox produces a bare insertion loss. That number alone cannot support a
feasibility statement, because three of its inputs are not measured. This module
attaches an explicit budget to every result and classifies what the result may
and may not be used for.

Nothing here invents precision. Where a term is unknown it is carried as a range
and the total is reported as a range.

Budget terms
------------
q          Mechanical Q of the bonded assembly. NOT measured. Measured by this
           model to move band-averaged IL by 8.3 dB across Q = 500..30. The
           datasheet's own "8 nF, <=100 ohm at 10 kHz" implies Q in roughly
           20..80 for this part class, so the swing is real, not academic.

nz         Elements through the plate. MEASURED: nz=2 is 2.2 dB wrong, nz=4->6
           is 0.4 dB. nz>=4 is required, so the residual is 0.4 dB.

inplane    In-plane mesh convergence. NOT measured (n=120 exceeded machine
           memory). Estimated +/-15 % in V2 = 1.2 dB.

unimorph   Real bender is a brass/ceramic unimorph, modelled as a homogeneous
           PZT-4 block. NOT measured. Literature: effective d31 of such a bender
           is typically 2-5x below bulk PZT, i.e. 6-14 dB LESS coupling. This
           term is ONE-SIDED: reality is very likely worse, not better.

thickness  Tray-bottom sheet thickness. NOT measured. Datasheet states only the
           6 mm visible frame/tray EDGE. If the sheet is 3 mm, every structural
           resonance doubles and the 10 kHz design point is void. This is not a
           dB term, it is a validity gate.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Budget:
    """Explicit error budget for one reported insertion loss."""

    il_nominal_db: float
    q_used: float
    q_span_db: float = 8.3          # measured: Q=500 -> 30
    nz_residual_db: float = 0.4     # measured: nz=4 -> 6
    inplane_db: float = 1.2         # estimated +/-15 % in V2
    unimorph_low_db: float = 6.0    # optimistic end of the 6-14 dB literature range
    unimorph_high_db: float = 14.0

    def optimistic(self) -> float:
        """Best physically admissible corner: favourable Q, no unimorph penalty."""
        return self.il_nominal_db - self.q_span_db / 2 - self.nz_residual_db / 2 \
            - self.inplane_db / 2

    def pessimistic(self) -> float:
        """Worst admissible corner: unfavourable Q, full unimorph penalty."""
        return self.il_nominal_db + self.q_span_db / 2 + self.nz_residual_db / 2 \
            + self.inplane_db / 2 + self.unimorph_high_db

    def span_db(self) -> float:
        return self.pessimistic() - self.optimistic()

    def received_power(self, drive_w: float) -> tuple[float, float, float]:
        """(nominal, best, worst) received power in watts."""
        def p(il):
            return drive_w * 10 ** (-il / 10)
        return (p(self.il_nominal_db), p(self.optimistic()), p(self.pessimistic()))

    def verdict(self, drive_w: float, need_burst_w: float = 21e-6,
                need_trickle_w: float = 3e-6) -> dict:
        """Classify the claim this result can support."""
        nom, best, worst = self.received_power(drive_w)

        def band(p):
            if p >= need_burst_w:
                return "powers the burst"
            if p >= need_trickle_w:
                return "trickle only"
            return "fails"

        bands = {band(x) for x in (best, nom, worst)}
        if len(bands) == 1:
            claim = {"powers the burst": "CREDIBLE PASS",
                     "trickle only": "CREDIBLE MARGINAL",
                     "fails": "CREDIBLE FAIL"}[bands.pop()]
        else:
            claim = "UNDECIDED"

        return {
            "drive_w": drive_w,
            "p_nominal_w": nom, "p_best_w": best, "p_worst_w": worst,
            "best_verdict": band(best), "nominal_verdict": band(nom),
            "worst_verdict": band(worst),
            "claim": claim,
        }

    def usable_for(self) -> list[str]:
        return [
            "ranking one candidate against another (same budget on both sides)",
            "ranking layouts by distance and element count",
            "identifying where the loss lives (transducer vs metal vs radiation)",
        ]

    def not_usable_for(self) -> list[str]:
        return [
            "declaring the link feasible or infeasible",
            "sizing the drive amplifier",
            "predicting received power in absolute terms",
            "any statement that depends on Q or on the real transducer coupling",
        ]

    def blocking_measurements(self) -> list[tuple[str, str, float]]:
        """(what to measure, how, dB it resolves)"""
        return [
            ("mechanical Q of one bonded bender on a steel coupon",
             "swept-sine impedance; Q = f_peak / bandwidth_3dB", self.q_span_db),
            ("the real bender's electromechanical data",
             "d31 or k31, ceramic diameter and thickness, brass thickness",
             self.unimorph_high_db),
            ("tray-bottom sheet thickness",
             "calipers on a real KSP600/600 unit", 0.0),
        ]


def report(il_nominal_db: float, q_used: float, drive_w: float = 4.5,
           label: str = "") -> str:
    b = Budget(il_nominal_db=il_nominal_db, q_used=q_used)
    lo, hi = b.optimistic(), b.pessimistic()
    v = b.verdict(drive_w)
    lines = [
        f"=== {label or 'result'} ===",
        f"  nominal insertion loss   : {il_nominal_db:.1f} dB  (Q={q_used:g})",
        f"  admissible range         : {lo:.1f} .. {hi:.1f} dB  "
        f"(span {b.span_db():.1f} dB)",
        f"  received power at {drive_w:g} W : "
        f"{v['p_nominal_w']*1e6:.2f} uW nominal  "
        f"({v['p_worst_w']*1e6:.2f} .. {v['p_best_w']*1e6:.2f} uW)",
        f"  best case  : {v['best_verdict']}",
        f"  nominal    : {v['nominal_verdict']}",
        f"  worst case : {v['worst_verdict']}",
        f"  CLAIM      : {v['claim']}",
        "",
        "  may be used for:",
    ]
    lines += [f"    - {x}" for x in b.usable_for()]
    lines += ["  may NOT be used for:"]
    lines += [f"    - {x}" for x in b.not_usable_for()]
    return "\n".join(lines)


if __name__ == "__main__":
    # the current baseline: n=60, nz=4, Q=30, 20 mm patches, 4.5 W drive
    print(report(70.3, 30.0, drive_w=4.5, label="baseline pair, Q=30"))
    print()
    print(report(70.3, 30.0, drive_w=4.5, label="same, if Q were the only unknown"))
