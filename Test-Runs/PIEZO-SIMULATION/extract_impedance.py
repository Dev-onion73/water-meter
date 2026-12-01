#!/usr/bin/env python3
"""Blocked force and mechanical impedance of the 2D full stack at the metal interface."""

import sys, json
sys.path.insert(0, "Test-Runs/PIEZO-SIMULATION")
import axisym2d_dd as m

p = m.Params(f=4.70e6, q_pzt=100.0, t_plate=3e-3)
z3 = p.t_pzt + p.t_ep

blocked = m.solve_case(p, 80, 40, 8, 2, 80,
                       interface_z=z3, interface_v=0.0)
p0 = m.Params(f=4.70e6, q_pzt=100.0, t_plate=3e-3, vin=0.0)
free = m.solve_case(p0, 80, 40, 8, 2, 80,
                    interface_z=z3, interface_v=1.0)

Z = free["F_interface"] / 1.0
area = 3.141592653589793 * p.r_pzt**2
print(json.dumps({
    "blocked_F": str(blocked["F_interface"]),
    "blocked_p_avg": str(blocked["F_interface"] / area),
    "Zmech": str(Z),
    "area": area,
    "n_iface": blocked["n_interface"],
}, indent=2))
