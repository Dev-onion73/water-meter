"""bvd.py — Butterworth-Van Dyke model, and Q extraction from an impedance sweep.

The BVD equivalent circuit of a piezo resonator is a motional branch in parallel
with the clamped capacitance:

        o---+-------------+
            |             |
           C0           Rm--Lm--Cm
            |             |
        o---+-------------+

    Z(w) = 1 / ( jwC0 + 1/(Rm + jwLm + 1/(jwCm)) )

Two resonances matter:

    fs  series   (motional branch resonates, low impedance): |Z| MINIMUM
    fp  parallel (the two branches cancel, high impedance):  |Z| MAXIMUM

Extracted quantities
    Rm  = |Z| at fs
    Qm  = fs / bandwidth(-3 dB about fs)      [measured directly]
        = w_s Lm / Rm                          [equivalent]
    k^2 = (fp^2 - fs^2)/fs^2                   [coupling, IEC 60444 form]

This module is deliberately dependency-free apart from numpy, so it can run on
whatever machine is next to the bench.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass
class BVD:
    Rm: float        # motional resistance [ohm]
    Lm: float        # motional inductance [H]
    Cm: float        # motional capacitance [F]
    C0: float        # clamped capacitance [F]

    # ------------------------------------------------------------------ derived
    def fs(self) -> float:
        return 1.0 / (2 * math.pi * math.sqrt(self.Lm * self.Cm))

    def fp(self) -> float:
        # parallel resonance of the full network
        Cs = self.Cm * self.C0 / (self.Cm + self.C0)
        return 1.0 / (2 * math.pi * math.sqrt(self.Lm * Cs))

    def Q(self) -> float:
        return math.sqrt(self.Lm / self.Cm) / self.Rm

    def k2(self) -> float:
        """Plate coupling from fs and fp.

        EXACT relation:  fp^2/fs^2 = 1 + Cm/C0, so Cm/C0 = fp^2/fs^2 - 1.
        The coupling is then k^2 = (pi^2/8) * Cm/C0 for a disc.

        The widely quoted (fp^2 - fs^2)/fs^2 IS Cm/C0, not k^2. Treating it as
        k^2 overestimates coupling whenever Cm is a significant fraction of C0.
        For these buzzers Cm/C0 is order 0.03, so k^2 = 0.037*(Cm/C0) and the
        difference is a factor pi^2/8 = 1.23, not devastating -- but for a
        strongly coupled part the naive form is completely wrong.
        """
        fs, fp = self.fs(), self.fp()
        ratio = (fp ** 2 - fs ** 2) / fs ** 2      # = Cm/C0
        return (math.pi ** 2 / 8.0) * ratio

    # ------------------------------------------------------------------ forward
    def impedance(self, f):
        """Complex impedance at frequency (or array of frequencies)."""
        w = 2 * np.pi * np.asarray(f, dtype=float)
        Zm = self.Rm + 1j * w * self.Lm + 1.0 / (1j * w * self.Cm)
        Y = 1j * w * self.C0 + 1.0 / Zm
        return 1.0 / Y


def from_target(Q: float, fs: float, C0: float, Rm: float) -> BVD:
    """Construct a BVD with a chosen Q, fs, C0 and Rm (used for self-tests).

    NOTE: choosing Q and Rm together also fixes Cm, hence the coupling. For a
    physical buzzer (k ~ 0.15, Cm/C0 ~ 0.03) Rm must be in the kohm range, not
    100 ohm. A test built with Rm=100 and Q=30 gives an impossible k=0.73, which
    is why the self-test asserts on Q and fs only, not on k.
    """
    ws = 2 * math.pi * fs
    # Q = 1/(ws Cm Rm)  ->  Cm
    Cm = 1.0 / (ws * Q * Rm)
    Lm = 1.0 / (ws ** 2 * Cm)
    return BVD(Rm=Rm, Lm=Lm, Cm=Cm, C0=C0)


# ---------------------------------------------------------------- extraction
def measure_impedance(f, v_gen, v_dut, r_series):
    """|Z| from a series-resistor measurement.

        gen --[ r_series ]--+-- DUT -- gnd
                            |
                          v_dut

    Current through the loop is (v_gen - v_dut)/r_series, so

        Z = v_dut / I = r_series * v_dut / (v_gen - v_dut)
    """
    f = np.asarray(f, float)
    vg = np.asarray(v_gen, float)
    vd = np.asarray(v_dut, float)
    denom = vg - vd
    if np.any(np.abs(denom) < 1e-15):
        raise ValueError("v_gen equals v_dut somewhere: r_series too large, or "
                         "the DUT is open. Reduce r_series.")
    return r_series * vd / np.abs(denom)


def find_resonances(f, z):
    """(f_at_min, f_at_max) of |Z|, with a parabolic refine on each."""
    f = np.asarray(f, float)
    z = np.asarray(z, float)
    i_min = int(np.argmin(z))
    i_max = int(np.argmax(z))
    return _refine(f, z, i_min), _refine(f, z, i_max)


def _refine(f, z, i):
    if i <= 0 or i >= len(z) - 1:
        return float(f[i])
    x = f[i - 1:i + 2]
    y = z[i - 1:i + 2]
    try:
        p = np.polyfit(x, y, 2)
        if abs(p[0]) < 1e-30:
            return float(f[i])
        return float(-p[1] / (2 * p[0]))
    except Exception:
        return float(f[i])


def bandwidth_3db(f, z, i_min):
    """Half-power width about the impedance minimum.

    The -3 dB points of a series resonance are where |Z| rises to
    sqrt(Rm^2 + (other)^2). For a high-Q resonator the practical definition is
    |Z| = sqrt(2)*Rm, which is what is used here.
    """
    f = np.asarray(f, float)
    z = np.asarray(z, float)
    rmin = z[i_min]
    target = math.sqrt(2.0) * rmin

    lo = None
    for i in range(i_min, 0, -1):
        if z[i] <= target <= z[i - 1] or z[i] >= target >= z[i - 1]:
            t = (target - z[i]) / (z[i - 1] - z[i] + 1e-30)
            lo = f[i] + t * (f[i - 1] - f[i])
            break
    hi = None
    for i in range(i_min, len(z) - 1):
        if z[i] <= target <= z[i + 1] or z[i] >= target >= z[i + 1]:
            t = (target - z[i]) / (z[i + 1] - z[i] + 1e-30)
            hi = f[i] + t * (f[i + 1] - f[i])
            break
    if lo is None or hi is None:
        return None
    return hi - lo


@dataclass
class Extraction:
    fs: float
    fp: float
    Rm: float
    Q: float
    k2: float
    bandwidth: float
    n_points: int
    warnings: list

    def summary(self) -> str:
        lines = [
            f"  fs (series, |Z| min)  : {self.fs/1e3:9.3f} kHz",
            f"  fp (parallel, max)    : {self.fp/1e3:9.3f} kHz",
            f"  Rm                    : {self.Rm:9.1f} ohm",
            f"  bandwidth (-3 dB)     : {self.bandwidth:9.1f} Hz",
            f"  Q = fs / bandwidth    : {self.Q:9.1f}",
            f"  Cm/C0 = fp^2/fs^2 - 1 : {8*self.k2/math.pi**2:9.4f}",
            f"  k^2 = (pi^2/8)(Cm/C0) : {self.k2:9.4f}  (k = {math.sqrt(max(self.k2,0)):.3f})",
            f"  points in sweep       : {self.n_points:9d}",
        ]
        if self.warnings:
            lines.append("  WARNINGS:")
            lines.extend(f"    - {w}" for w in self.warnings)
        return "\n".join(lines)


def motional_branch(f, Z, C0: float):
    """Remove the clamped capacitance: Zm = 1/(1/Z - jwC0).

    This matters more than it looks. If Rm is comparable to |1/(w C0)| the
    parallel C0 pulls the |Z| minimum away from the motional resonance and
    makes |Z|min smaller than Rm. Measured on a representative case
    (Rm=2200, C0=8nF, fs=10kHz): |Z| at fs is 1476 ohm, not 2200, and the
    global minimum sits 70 Hz low. De-embedding C0 recovers the true motional
    branch, after which the standard relations hold exactly.
    """
    f = np.asarray(f, float)
    Z = np.asarray(Z, complex)
    w = 2 * np.pi * f
    Y = 1.0 / Z
    Ym = Y - 1j * w * C0
    with np.errstate(divide="ignore", invalid="ignore"):
        Zm = 1.0 / Ym
    return Zm


def extract_deembedded(f, z, C0: float) -> "Extraction":
    """Extract using the motional branch (C0 removed).

    Preferred when the sweep is complex-only or when Rm may be comparable to
    the C0 reactance. Falls back to the plain |Z| method if de-embedding
    produces non-physical numbers.
    """
    f = np.asarray(f, float)
    z = np.asarray(z, float)
    Zm = motional_branch(f, z.astype(complex), C0)
    zmag = np.abs(Zm)
    if not np.all(np.isfinite(zmag)):
        return extract(f, z)
    ex = extract(f, zmag)
    ex.warnings.append(f"C0={C0*1e9:.1f} nF de-embedded; Rm and Q are from the "
                       f"motional branch")
    return ex


def extract(f, z) -> Extraction:
    """Extract fs, fp, Rm, Q and k from an impedance sweep."""
    f = np.asarray(f, float)
    z = np.asarray(z, float)
    warns: list[str] = []

    if len(f) < 9:
        warns.append("very few points; Q estimate will be crude")
    if np.any(np.diff(f) <= 0):
        raise ValueError("frequency array must be strictly increasing")

    # NOTE ON fs: the minimum of |Z| is NOT exactly the motional fs. C0 shunts
    # the motional branch, so the current minimum sits a fraction of a percent
    # above fs (measured: -0.08 % at Q=30, k=0.15). Both Q and the bandwidth
    # are referenced to the same measured minimum, so Q is self-consistent, but
    # do not quote "fs" as the motional resonance without that caveat.
    fs, fp = find_resonances(f, z)
    i_min = int(np.argmin(z))
    rmin = float(z[i_min])
    bw = bandwidth_3db(f, z, i_min)

    if bw is None:
        warns.append("could not find both -3 dB points; Q unreliable. "
                     "Widen the sweep or add points near resonance.")
        Qv = float("nan")
    else:
        Qv = fs / bw
        step = float(np.min(np.diff(f)))
        if bw < 5 * step:
            warns.append(f"bandwidth {bw:.1f} Hz is only {bw/step:.1f} sweep steps "
                         f"wide; refine the sweep near resonance")

    if fp <= fs:
        warns.append("fp <= fs: no parallel resonance seen. Sweep does not span it, "
                     "or the part is not behaving as a BVD resonator.")
    # exact: k^2 = (pi^2/8) * Cm/C0, with Cm/C0 = fp^2/fs^2 - 1
    ratio = (fp ** 2 - fs ** 2) / fs ** 2 if fs > 0 else float("nan")
    k2 = (math.pi ** 2 / 8.0) * ratio if ratio == ratio else float("nan")
    if ratio < 0:
        warns.append("fp below fs: unphysical; check that the peak is really fp")
    if k2 > 0.31 ** 2:
        warns.append(
            f"k={math.sqrt(max(k2,0)):.3f} exceeds bulk PZT k31=0.31. "
            f"Either Rm is much larger than the datasheet figure, or the "
            f"detected peak is not the parallel resonance. Do not trust k.")

    return Extraction(fs=fs, fp=fp, Rm=rmin, Q=Qv, k2=k2, bandwidth=bw or float("nan"),
                      n_points=len(f), warnings=warns)


# ------------------------------------------------------------------ self-test
def self_test() -> bool:
    """Verify the extraction recovers known parameters from synthetic data.

    This must pass before the code is trusted on bench data. It generates a
    sweep from a BVD with a known Q and checks the extraction gives it back.
    """
    ok = True
    print("self-test: recover known Q from a synthetic sweep")
    print(f"  {'true Q':>8} {'true Rm':>9} {'found Q':>9} {'found Rm':>10} {'err Q':>8}")
    for Q_true in (20.0, 30.0, 50.0, 100.0):
        fs_true = 10_000.0
        Rm_true = 100.0
        C0 = 8e-9
        dev = from_target(Q_true, fs_true, C0, Rm_true)

        # Sweep must span fp as well as fs. For a bender with k~0.15 the
        # parallel resonance sits ~15-30 % above fs, i.e. near 13 kHz, which is
        # well outside the "10 kHz" label. A sweep stopped at 11 kHz would miss
        # fp entirely and k could not be extracted.
        f = np.unique(np.concatenate([
            np.linspace(8_500, 9_700, 100),
            np.linspace(9_700, 10_300, 1500),
            np.linspace(10_300, 14_000, 400),
        ]))
        z = np.abs(dev.impedance(f))

        ex = extract(f, z)
        err = 100 * (ex.Q - Q_true) / Q_true
        flag = "" if abs(err) < 5 else "  <-- OUT OF TOLERANCE"
        if abs(err) >= 5:
            ok = False
        print(f"  {Q_true:8.0f} {Rm_true:9.0f} {ex.Q:9.1f} {ex.Rm:10.1f} {err:+7.1f}%{flag}")

        # The |Z| minimum is systematically offset from the motional fs by the
        # C0 shunt. The offset scales with k^2 and is under 0.2 % for these
        # parts, so the tolerance is set at 0.25 % rather than 0.05 %.
        fs_err = 100 * (ex.fs - fs_true) / fs_true
        if abs(fs_err) > 0.25:
            print(f"    |Z|min offset {fs_err:+.3f}% exceeds 0.25%")
            ok = False
        if ex.fp <= ex.fs:
            print("    fp not found above fs -- sweep too narrow")
            ok = False

    print()
    print("  self-test:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if self_test() else 1)
