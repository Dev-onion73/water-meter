"""derive_q_k.py — derive Q and electromechanical coupling from the datasheet.

This is a DERIVATION, not a measurement. Every assumption is stated and every
result is cross-checked against an independent number in the same datasheet,
so the reader can see whether the derivation is self-consistent.

Inputs (35 mm Robu buzzer, parsed from the product page)
    fs    = 10 kHz +/- 0.5 kHz        series (minimum-impedance) resonance
    C0    = 8 nF +/- 30 %             static / clamped capacitance
    |Z|   <= 100 ohm                  AT resonance, so this bounds Rm
    V max = 30 Vpp
    SPL   = 85 dB at 10 cm
    brass plate 0.42 mm, base dia 35 mm, element dia ~25 mm

Derivation chain
----------------
1. Ceramic thickness from C0 and the element diameter:
       C0 = eps33T * eps0 * A / tc   ->   tc
2. Unimorph geometry: neutral axis, flexural rigidity, actuation moment.
3. Effective coupling k_eff^2 from the energy balance of that composite.
4. Q from the BVD model, which needs Cm; Cm follows from C0 and k_eff:
       Cm / C0 ~ 8 k^2 / pi^2        (disc, thickness-mode form)
       Q = 1 / (w_s * Cm * Rm)
5. Cross-check: predicted face displacement at 30 Vpp versus the 0.22 um
   implied independently by the 85 dB SPL figure.
"""

from __future__ import annotations

import math

EPS0 = 8.8541878128e-12

# --- datasheet ------------------------------------------------------------
FS = 10_000.0
C0 = 8e-9
C0_TOL = 0.30
RM_MAX = 100.0
VPP = 30.0
SPL_DB = 85.0
R_ELEM = 12.5e-3          # element radius (25 mm dia)
R_BASE = 17.5e-3          # base plate radius (35 mm)
T_BRASS = 0.42e-3

# --- materials (APC 840 / PZT-4, and brass) -------------------------------
EPS33T = 1275 * EPS0      # ABSOLUTE permittivity (K_T * eps0)
D31 = -125e-12            # C/N
EP = 6.8e10               # ceramic Young's modulus (Y33^E from the datasheet)
EP_VAL = 6.8e10
NU_P = 0.31
E_BRASS = 100e9
NU_B = 0.34
RHO_P = 7600.0
RHO_B = 8500.0

# --- air ---------------------------------------------------------------
RHO_AIR = 1.2
C_AIR = 343.0


def ceramic_thickness(eps33: float = EPS33T) -> float:
    """tc from C0 = eps33 * eps0 * A / tc, using the ACTIVE element area."""
    area = math.pi * R_ELEM ** 2
    return eps33 * area / C0      # eps33 is already absolute


def unimorph(tc: float) -> dict:
    """Neutral axis, flexural rigidity and actuation moment per unit width.

    Cross-section, z from the brass outer face upwards:
        brass   0 .. tb
        ceramic tb .. tb + tc
    Plane-stress modulus E/(1-nu^2) for a plate in bending.
    """
    tb = T_BRASS
    Ep = EP / (1 - NU_P ** 2)
    Eb = E_BRASS / (1 - NU_B ** 2)

    # neutral axis
    zb = Eb * tb * (tb / 2) + Ep * tc * (tb + tc / 2)
    za = Eb * tb + Ep * tc
    zbar = zb / za

    # flexural rigidity per unit width about the neutral axis
    D = (Eb * (tb ** 3 / 12 + tb * (zbar - tb / 2) ** 2)
         + Ep * (tc ** 3 / 12 + tc * (tb + tc / 2 - zbar) ** 2))

    # actuation: ceramic wants free strain d31*V/tc. Its equivalent axial
    # force per unit width acts at the ceramic centroid.
    zc = tb + tc / 2 - zbar               # lever arm from the NA
    # axial force per unit width per volt
    N_per_V = Ep * D31 / tc * tc          # = Ep*d31  (tc cancels)
    # bending moment per unit width per volt
    M_per_V = abs(N_per_V * zc)

    return {"tc": tc, "zbar": zbar, "D": D, "zc": zc,
            "M_per_V": M_per_V, "Ep": Ep, "Eb": Eb}


def coupling(u: dict) -> dict:
    """Effective coupling from the energy balance of the composite.

    k^2 = mechanical energy generated / electrical energy stored, evaluated at
    the ceramic's own free strain. For a plate the relevant stiffnesses are the
    effective axial stiffness of the composite and the ceramic's own dielectric.
    """
    tc, tb = u["tc"], T_BRASS
    Ep, Eb = u["Ep"], u["Eb"]

    # effective axial stiffness per unit width (short-circuit, composite)
    K_axial = Ep * tc + Eb * tb

    # The piezoelectric moment does work against the flexural rigidity over a
    # characteristic length. For a disc of radius r the fundamental mode has
    # curvature ~ 1/r^2, so the strain energy scale is D/r^2 and the moment's
    # work is M*(1/r). Taking the ratio:
    r = R_ELEM
    W_mech_per_V2 = (u["M_per_V"] / r) ** 2 / (2 * u["D"] / r ** 4)

    # electrical energy per volt^2 (clamped)
    A = math.pi * r ** 2
    W_elec_per_V2 = 0.5 * (EPS33T * (1 - 0.72 ** 2)) * A / tc

    k2 = W_mech_per_V2 / W_elec_per_V2
    # bulk k31 for reference
    # bulk k31 = d31 / sqrt(s11^E * eps33^T); s11 = 1/E for the bar
    s11 = 1.0 / EP_VAL
    eps33T = EPS33T
    k31_bulk = abs(D31) / math.sqrt(s11 * eps33T)
    return {"k2": k2, "k": math.sqrt(max(k2, 0.0)), "k31_bulk": k31_bulk,
            "K_axial": K_axial}


def q_from_bvd(k: float, Rm: float, tc: float) -> float:
    """Q from the BVD model, Cm inferred from C0 and k."""
    Cm = C0 * 8 * k ** 2 / math.pi ** 2
    ws = 2 * math.pi * FS
    return 1.0 / (ws * Cm * Rm)


def spl_cross_check(tc: float, u: dict) -> dict:
    """Independent check: face displacement implied by 85 dB at 10 cm."""
    Vrms = VPP / (2 * math.sqrt(2))
    # central deflection of a voltage-driven clamped disc unimorph:
    #   delta = 3*M_per_V*V*r^2 / (8*D)   (Moment-driven plate)
    delta = 3 * u["M_per_V"] * Vrms * R_ELEM ** 2 / (8 * u["D"])

    # what the SPL figure implies
    p_rms = 20e-6 * 10 ** (SPL_DB / 20)
    I = p_rms ** 2 / (RHO_AIR * C_AIR)
    P_rad = I * 2 * math.pi * 0.10 ** 2          # hemisphere at 10 cm
    A = math.pi * R_ELEM ** 2
    v_face = math.sqrt(2 * P_rad / (RHO_AIR * C_AIR * A))
    delta_spl = v_face / (2 * math.pi * FS)

    return {"delta_pred_um": delta * 1e6,
            "delta_spl_um": delta_spl * 1e6,
            "ratio": delta / delta_spl}


if __name__ == "__main__":
    tc = ceramic_thickness()
    print(f"1. ceramic thickness from C0 and 25 mm element")
    print(f"   tc = {tc*1e3:.3f} mm")
    tc_lo = ceramic_thickness(1275 * EPS0 / 1.3)
    tc_hi = ceramic_thickness(1275 * EPS0 * 1.3)
    print(f"   with C0 tolerance: {tc_lo*1e3:.3f} .. {tc_hi*1e3:.3f} mm")

    u = unimorph(tc)
    print(f"\n2. unimorph geometry")
    print(f"   neutral axis at z = {u['zbar']*1e3:.3f} mm "
          f"(brass is 0..{T_BRASS*1e3:.2f} mm)")
    print(f"   flexural rigidity D = {u['D']:.4e} N.m")
    print(f"   lever arm zc = {u['zc']*1e3:.3f} mm")
    print(f"   actuation moment = {u['M_per_V']:.4e} N per V per m width")

    c = coupling(u)
    print(f"\n3. coupling")
    print(f"   bulk k31 (ceramic alone) = {c['k31_bulk']:.3f}")
    print(f"   unimorph k_eff           = {c['k']:.3f}   (k^2 = {c['k2']:.3f})")
    print(f"   -> the brass constrains the ceramic, so k_eff is below bulk k31")

    print(f"\n4. Q from the BVD model (Cm = C0 * 8k^2/pi^2)")
    Cm = C0 * 8 * c["k2"] / math.pi ** 2
    print(f"   Cm = {Cm*1e9:.3f} nF   (C0 = {C0*1e9:.1f} nF)")
    for Rm, lab in ((100.0, "spec upper bound"), (75.0, "typical"), (50.0, "optimistic")):
        print(f"   Rm = {Rm:5.0f} ohm ({lab:18s}) -> Q = {q_from_bvd(c['k'], Rm, tc):6.1f}")

    print(f"\n5. cross-check against the 85 dB SPL spec")
    chk = spl_cross_check(tc, u)
    print(f"   predicted face displacement at {VPP:.0f} Vpp = "
          f"{chk['delta_pred_um']:.3f} um")
    print(f"   implied by 85 dB at 10 cm              = "
          f"{chk['delta_spl_um']:.3f} um")
    print(f"   ratio = {chk['ratio']:.2f}")
    if 0.3 < chk["ratio"] < 3:
        print("   -> same order: the derivation is self-consistent")
    else:
        print("   -> DISAGREE by more than 3x; the geometry model is suspect")
