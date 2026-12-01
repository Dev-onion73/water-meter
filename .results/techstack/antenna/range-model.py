#!/usr/bin/env python3
"""
range_model.py — why FSPL gives 900 km and what the real range is.

FSPL is d^-2 forever: no horizon, no ground reflection, no clutter. It is valid
only in the far field of both antennas AND above the ground-reflection breakpoint.
For a tag on a lid at ~0.1 m and a gateway mast, neither holds over kilometres.

This file computes three things and shows which one binds.
"""

import math

C0 = 299792458.0
F0 = 865e6
LAM = C0 / F0

PTX_DBM = 14.0
G_TAG_DBI = 7.3
G_GW_DBI = 2.0
SENS_DBM = -137.0
MARGIN_DB = 10.0

# The KSP spec has the antenna flush with the paving surface (the tag replaces
# a paver). Nothing is above it, so there is no aperture loss. What matters for
# the link is height above GRADE, which is ~0.
H_TAG = 0.02          # m, antenna just above grade (surface-mounted)
H_GW = 3.0            # m, gateway mast


def fspl_db(d):
    return 20 * math.log10(d) + 20 * math.log10(F0) - 147.55


def two_ray_db(d, h1=H_TAG, h2=H_GW):
    """Two-ray ground reflection, valid beyond the breakpoint.

    P_r/P_t = (h1*h2)^2 / d^4, so path loss grows as d^-4, i.e. 40 dB/decade
    instead of 20. This is the correct model for a ground-level link and it is
    what stops the range running away.
    """
    return 40 * math.log10(d) - 20 * math.log10(h1 * h2)


def breakpoint():
    """Distance where the two-ray model takes over from FSPL."""
    return 4 * H_TAG * H_GW / LAM


def horizon_km(h1=H_TAG, h2=H_GW):
    """Radio horizon, 4/3 Earth radius: d = 3.57(sqrt(h1)+sqrt(h2)) km."""
    return 3.57 * (math.sqrt(h1) + math.sqrt(h2))


def range_from(model, budget_db):
    lo, hi = 0.5, 1e7
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if model(mid) < budget_db:
            lo = mid
        else:
            hi = mid
    return lo


def main():
    budget = PTX_DBM + G_TAG_DBI + G_GW_DBI - SENS_DBM - MARGIN_DB
    bp = breakpoint()

    print('=' * 70)
    print('LINK BUDGET AND WHY THE 900 km FIGURE IS AN ARTEFACT')
    print('=' * 70)
    print(f'  budget = {PTX_DBM:.0f} + {G_TAG_DBI:.1f} + {G_GW_DBI:.1f} '
          f'- ({SENS_DBM:.0f}) - {MARGIN_DB:.0f} = {budget:.1f} dB')
    print(f'  lambda {LAM*1000:.0f} mm, tag height {H_TAG*100:.0f} cm, '
          f'gateway {H_GW:.0f} m')
    print()
    print(f'  two-ray breakpoint = 4*h1*h2/lambda = {bp/1000:.2f} km')
    print('  inside that, FSPL; beyond it the ground term takes over')
    print()

    d_fspl = range_from(fspl_db, budget)
    d_2ray = range_from(two_ray_db, budget)
    d_horiz = horizon_km()

    print('  model                         range')
    print('  ' + '-' * 46)
    print(f'  free-space (FSPL), d^-2     {d_fspl/1000:10.0f} km   <- the broken figure')
    print(f'  two-ray ground,   d^-4      {d_2ray/1000:10.2f} km   <- physically bounded')
    print(f'  radio horizon (4/3 Earth)   {d_horiz:10.1f} km   <- hard ceiling')
    print()
    print(f'  BINDING CONSTRAINT: {min(d_2ray/1000, d_horiz):.1f} km')
    print()

    print('  sanity: a 900 km FSPL link would need line of sight over')
    print('  the Earth\'s curvature. At these heights the horizon is')
    print(f'  {d_horiz:.1f} km, so the antenna is below the horizon long before.')
    print()

    # what the aperture costs, for context
    print('=' * 70)
    print('WHAT THIS STILL DOES NOT INCLUDE')
    print('=' * 70)
    print('  - clutter: buildings, vehicles, vegetation, rain')
    print('  - the tag body itself shadowing the antenna')
    print()
    print('  NOT included because it does not apply: there is no aperture')
    print('  loss. The KSP spec puts the antenna flush with the paving')
    print('  surface, so nothing is above it. The 80 mm below is the tray')
    print('  floor, which acts as the reflector rather than a blockage.')
    print()
    print('  The limit at surface height is ground reflection, not aperture:')
    print('  the reflected ray cancels the direct ray at grazing incidence.')


if __name__ == '__main__':
    main()
