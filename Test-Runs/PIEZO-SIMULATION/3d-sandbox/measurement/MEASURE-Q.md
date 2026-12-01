# Measuring Q — the bench procedure

**Goal:** replace the assumed `Q = 30` with a measured number, and confirm or
refute the derived `k_eff = 0.155`.
**Time:** ~30 minutes once the part is bonded.
**Equipment:** signal generator, 2-channel oscilloscope, one resistor.

---

## 1. Why this measurement and not another

Q is the last large unknown. It cannot come from the datasheet — the published
numbers are mutually inconsistent:

| assumed Q | requires Cm | implies k | verdict |
|---:|---:|---:|---|
| 30 | 5.31 nF | 0.73 | impossible, above bulk k31 = 0.31 |
| 100 | 1.59 nF | 0.40 | impossible |
| 300 | 0.53 nF | 0.23 | plausible |
| 1000 | 0.16 nF | 0.13 | plausible |

For the derived `k_eff = 0.155` to hold, `Cm/C0` must be **0.030**, so
`Cm = 0.24 nF`. Then `Rm = 1/(ωs·Q·Cm)`:

| Q | required Rm |
|---:|---:|
| 20 | 3.4 kΩ |
| 30 | 2.2 kΩ |
| 50 | 1.3 kΩ |
| 100 | 0.67 kΩ |

**All of these exceed the datasheet's "100 Ω MAX".** So that figure is not the
motional resistance — it is probably a DC or drive-impedance number. The sweep
settles it.

---

## 2. The circuit

```
   generator ──[ Rs ]──┬── DUT ── ground
                       │
                   scope CH2  (across the DUT)
   scope CH1 across the generator output
```

`Rs` should be comparable to the expected |Z|. Start with **1 kΩ**:

- if `V_dut` is tiny (DUT looks like a short), drop to 100 Ω
- if `V_dut ≈ V_gen` (DUT looks open), raise to 10 kΩ

**|Z| is then**

```
I    = (V_gen − V_dut) / Rs
|Z|  = V_dut / |I| = Rs · V_dut / |V_gen − V_dut|
```

Keep the drive small — **1 Vpp is plenty**. This is a linear measurement; there
is no reason to run at 30 Vpp and heat the part.

---

## 3. The bond — this is the part that matters

Q is dominated by **mounting**, not by the materials. A buzzer free in air and
the same buzzer bonded to a 6 mm plate have different Q, possibly by 3×.

So bond it the way it will be used:

1. 6 mm 316L coupon, the intended adhesive, intended bond thickness
2. full cure before measuring
3. note the cure schedule in the log

If you want to know *how much* the mount matters, measure twice: free in air,
then bonded. The difference is the number the model needs.

---

## 4. The sweep

Two features to find, and they are close together:

| | k = 0.10 | k = 0.155 | k = 0.20 | k = 0.31 |
|---|---:|---:|---:|---:|
| `fp − fs` | 61 Hz | **147 Hz** | 244 Hz | 576 Hz |
| step needed | 3 Hz | **7 Hz** | 12 Hz | 29 Hz |

**Use at least 20 points across the `fs`–`fp` gap.** For the expected k≈0.155
that means a **7 Hz step**, or ~54 points over 9.9–10.3 kHz.

A coarser sweep still gives Q (the `fs` dip is much wider than the gap), but
**will fail to resolve `fp`**, and `k` will come out wrong. That failure mode was
reproduced in the self-test.

### Recommended sweep

```
coarse:  8.5 – 11 kHz,  200 points     (find the dip, confirm no other modes)
fine:    9.7 – 10.4 kHz, 400 points    (Q and k)
```

`Q` is robust from the fine sweep. `k` needs the fine sweep to span `fp`.

---

## 5. Running the analysis

**The -3 dB bandwidth method does not work for these parts.** It assumes
`|Z|min = Rm`, and that fails when Rm is comparable to the C0 reactance:

| | measured | true |
|---|---:|---:|
| `|Z|` at fs | 1476 Ω | Rm = 2200 Ω |
| global `|Z|` min | 1289 Ω at 9930 Hz | fs = 10 kHz |
| `Im(Z)` at fs | −1094 Ω | should be 0 |

So bandwidth-based Q returned **15 for a true Q of 45** — a 3× error in the
parameter that matters most.

**Use a curve fit instead.** `fit_bvd.py` fits the full BVD model to |Z|(f),
seeded from `|Z|min`, `Xc0` and the `fp/fs` gap, in log space. It recovers known
parameters exactly:

| true Q | true Rm | fit Q | fit Rm | residual |
|---:|---:|---:|---:|---:|
| 20 | 1000 | 20.0 | 1000 | 2.0e-03 |
| 45 | 2200 | 45.0 | 2198 | 2.0e-03 |
| 30 | 3400 | 30.0 | 3397 | 2.0e-03 |
| 100 | 700 | 100.0 | 700 | 2.0e-03 |

Residual equals the injected 0.2 % noise, i.e. the fit is at the noise floor.

```bash
cd 3d-sandbox/measurement
python3 fit_bvd.py                    # self-test: must print PASS first
python3 bvd.py                        # bandwidth method, for cross-check only
python3 ingest.py --csv sweep.csv     # fit + re-run the anchor model
```

Input is two columns, frequency (Hz) and |Z| (Ω). A header is skipped
automatically.

Output:

```
fs (series, |Z| min)  :     9.989 kHz
fp (parallel, max)    :    10.136 kHz
Rm                    :      2237 ohm
bandwidth (-3 dB)     :     332.1 Hz
Q = fs / bandwidth    :      30.1
k^2 = (pi^2/8)(fp^2-fs^2)/fs^2 : 0.0240  (k = 0.155)
```

---

## 6. Feeding the result back

```bash
python3 one_point.py --n 60 --nz 4 --q <measured Q> \
                     --patch-mm 35 --t-pzt-mm 0.69 --band 9500 10500 9
```

Then re-run the anchor sweep with the measured Q in place of the assumption.

---

## 7. Traps this kit already handles

| trap | handling |
|---|---|
| `|Z|` minimum is not exactly motional `fs` | documented; C0 shunts the branch, offset ≈ k²/2 |
| naive `k² = (fp²−fs²)/fs²` | **wrong** — that ratio *is* `Cm/C0`. Code uses `k² = (π²/8)·Cm/C0` |
| bandwidth Q assumes `|Z|min = Rm` | **false here**; gave 15 for a true 45. Curve fit is primary |
| `fp` outside the sweep | self-test widens the sweep; analysis warns if `fp ≤ fs` |
| bandwidth narrower than the sweep step | warns with the actual ratio |
| impossible `k > 0.31` | warns that `Rm` or the detected peak is wrong |
| noise | self-test injects 0.2 % noise; Q recovers to 0.4 % |

The self-test **must pass** before trusting the output on real data. It currently
recovers Q to 0.1–0.4 % at Q = 20, 30, 50, 100.

---

## 8. What the measurement will and will not settle

**Will settle:**
- Q, to a few percent → collapses 9.3 dB of uncertainty to ~1 dB
- `Rm`, resolving whether "100 Ω MAX" is the motional resistance
- `k` directly from `fp/fs`, confirming or refuting the derived 0.155

**Will not settle:**
- sheet thickness — still needs calipers
- whether the coupon represents the real tray (support condition differs by ~1 dB)

After this one measurement, the model's remaining uncertainty is roughly
**±3 dB**, which is enough to state feasibility rather than rank candidates.
