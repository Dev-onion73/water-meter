# 11. Energy, protocol, and cold wake

[Main report](../REPORT.md) · [Documentation index](../README.md)

The tag energy budget is **268 mAh over 10 years** for one reading per hour at 14 dBm and 280 ms airtime. A CR2477 cell has about **1000 mAh**. A CR2032 cell has about **225 mAh** and fails at about 8 years. An AA Li-SOCl2 cell has about 2600 mAh.

The pit-side piezo drive is about **0.007 Wh over 10 years** for the real 1.05 mW drive. The 0.3 Wh system upper bound includes a badly matched linear amplifier. The legacy 875 Wh and 304,000 mAh values are wrong. They divided the tag radio energy by the piezo link loss.

The piezo carries signal only. The tag has its own battery.

The protocol uses a 10 kHz carrier. The b35 bandwidth is about **222 Hz** at Q=30. The narrow bandwidth limits the packet size and the ACK.

The cold-wake variant fails. A cold tag needs about **168 seconds** to accumulate enough energy for a handshake. The tag must have a battery and a low-power listening mode. The cold-wake concept is not viable as designed.

---
