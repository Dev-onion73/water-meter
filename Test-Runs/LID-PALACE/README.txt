KSP 600x600 lid -- Palace case
================================

grid      115 x 115 x 110 = 1454750 cells
extent    x -520..520  y -520..520  z -30..253 mm
frequency 0.865 GHz
loss      full
skin depth 14.7 um at 0.865 GHz
Rs         50.295 mOhm/sq (316L, impedance boundary)

materials
  air          eps_r   1.00  sigma        0 S/m
  bedding      eps_r   6.00  sigma    0.035 S/m
  paver        eps_r   5.00  sigma    0.015 S/m
  tag          eps_r   3.00  sigma    0.005 S/m
  steel        eps_r   1.00  sigma        0 S/m
  piezo        eps_r   6.50  sigma    0.001 S/m
  boss         eps_r   1.00  sigma        0 S/m

surfaces
  tag 201  dipole_arm_xp    pec             axis z
  tag 202  dipole_arm_xn    pec             axis z
  tag 203  dipole_drive     surfacecurrent  axis y
