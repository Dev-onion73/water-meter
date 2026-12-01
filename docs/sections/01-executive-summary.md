# 1. Executive summary

[Main report](../REPORT.md) · [Documentation index](../README.md)

This report records the complete technical work on a cableless telemetry link for a sealed water-meter pit. The link uses a steel lid as a frequency-selective window. Radio at 865 MHz cannot cross the lid. Sound at 10 kHz can cross the steel, but the transducer and the contact dominate the loss.

The study has four main results.

1. The 6 mm 316L lid is effectively opaque to 865 MHz radio. The calculated bulk attenuation is about **3539 dB**. The skin depth is about **14.7 µm**.
2. The same steel absorbs less than **0.2 dB** at 10 kHz. The steel is not the acoustic barrier. The acoustic link loss comes from transducer conversion, mismatch, and contact.
3. A 240 mm coupon with the b35 stack is **mesh-converged** in the 9–11 kHz band. The band-average insertion loss is **36.53 dB** at n=64 and **36.58 dB** at n=80. The 5% gate passes.
4. The full 600 mm lid plate is **not mesh-converged**. The n=64 to n=80 change is **+68.5%** in mean V2 and **+159%** in mean load power. The acoustic insertion loss is therefore a **bounded estimate**, not a converged result.

The report also records a dry-contact study. A stiff contact is within **0.1 dB** of a perfect bond. A compliant 30 µm contact at 1 GPa costs about **1.4–1.6 dB**. A true air gap is not reliably modelled by the continuum layer. A bench test is necessary.

The report separates four claim classes:

- **primary** claims that the paper can defend;
- **secondary** claims that need a caveat;
- **negative** results that are legitimate contributions;
- **do-not-use** numbers that must not appear in the paper.

The architecture is at **TRL 2**. It is not at TRL 3, because no bench measurement exists.

---
