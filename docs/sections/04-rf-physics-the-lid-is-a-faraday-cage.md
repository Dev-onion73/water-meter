# 4. RF physics: the lid is a Faraday cage

[Main report](../REPORT.md) · [Documentation index](../README.md)

At 865 MHz, the skin depth in 316L is about **14.7 µm**. The tray floor is 6 mm thick. The thickness is about **407 skin depths**.

The calculated bulk attenuation is:

\[
A = 8.686 \times \frac{t}{\delta} \approx 3539\ \text{dB}
\]

This is a closed-form bulk calculation. It assumes a continuous 316L sheet with conductivity about **1.35 MS/m** and relative permeability 1. It does not model seams, gaps, or the frame. It is not a measurement of a real lid.

The result is still robust. A radio inside the pit cannot close a link through a continuous 6 mm steel floor. The exact number is less important than the order of magnitude.

The RF result drives the architecture. The radio must live outside the lid. The only place with a practical RF path is the paving surface.

---
