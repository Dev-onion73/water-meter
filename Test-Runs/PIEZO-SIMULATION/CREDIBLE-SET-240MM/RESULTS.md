# 240 mm b35 diagnostic campaign

Same b35 stack as the 600 mm campaign; only the plate side length and mesh change. This is a coupon, not the KSP600 lid.

**Contact:** perfect bonded brass/steel. **Support:** clamped plate sides. **Drive:** 30 Vpp. **Q:** 30. **Load:** 2200 Ω. **Air radiation:** not modelled.

## narrow_9_11

| n | hex | nodes | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | spread dB | min ReZ Ω |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 16656 | 21465 | 36.529 | 31.966 | 2.8041e-01 | 2.7664e-05 | 22.131 | 19.26 |
| 80 | 26016 | 33305 | 36.577 | 31.909 | 2.7908e-01 | 2.8135e-05 | 21.843 | 18.90 |

n=64 → n=80: ΔIL **+0.048 dB**, ΔV2 **-0.47%**, ΔP_load **+1.70%** → **PASS**

## wide_5_20

| n | hex | nodes | mean point IL dB | power-ratio IL dB | mean V2 V | mean P_load W | spread dB | min ReZ Ω |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 16656 | 21465 | 35.254 | 32.677 | 3.1022e-01 | 2.9436e-05 | 21.827 | 14.96 |
| 80 | 26016 | 33305 | 35.283 | 32.215 | 3.1772e-01 | 3.2918e-05 | 21.840 | 15.29 |

n=64 → n=80: ΔIL **+0.029 dB**, ΔV2 **+2.42%**, ΔP_load **+11.83%** → **FAIL**

## Verdict

**240 mm coupon: partial convergence.** At least one band passes the 5% gate; the other does not. Treat the result as a diagnostic, not a product claim.

### What this establishes

- A same-physics 240 mm coupon with the same b35 stack and bands.
- A direct check of whether the 600 mm failure is plate-size-specific.
- A bounded/coupon result only; not the KSP lid, not the dry clamp, not a measurement.
