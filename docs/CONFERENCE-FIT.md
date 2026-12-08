# Conference fit report — water-meter lid telemetry

**Document ID:** WM-CONF-2026-12  
**Date:** 2026-12-08  
**Status:** decision report  
**Current documentation target:** ICTIAIR 2027  
**Scope:** seven candidate venues  
**Method:** official conference pages checked on 8 December 2026. Fit scores are author judgment, not official metrics.

> This report tests one question: where can the existing simulation, architecture, and negative-results work produce the strongest credible paper at an acceptable cost? It does not replace the claim ledger. Every number must still follow [CLAIMS.md](CLAIMS.md) and [NUMBERS.md](NUMBERS.md).

## 1. Decision summary

| Venue | Deadline | Author fee (indicative) | Mode | Publisher / indexing | Technical fit /75 | Practical fit /25 | Total /100 | Verdict |
|---|---:|---:|---|---|---:|---:|---:|---|
| **IEEE I2MTC 2027** | 18 Dec 2026 | ~USD 800 (TBA) | On-site, China | IEEE Xplore; IMS flagship | 72 | 9 | **81** | Best fit; highest cost |
| **IEEE TENSYMP 2027** | 7 Jan 2027 | USD 200 student | On-site, Sri Lanka | IEEE Xplore; R10 Symposium | 60 | 17 | **77** | Best reputable compromise |
| **EM³I 2027** | Closed | USD 80–108 SAARC student | Hybrid, India | IEEE Xplore; new conference | 63 | 14 | **77** | Best topical fit; closed |
| **IEEE ESCI 2027** | 15 Dec 2026 | ₹5,000 / USD 100 | Hybrid, India | IEEE Xplore; 9th edition | 48 | 24 | **72** | Best under USD 100 (India) |
| **IEEE WIE-RISE 2027** | 15 Dec 2026 | ₹5,000 / USD 220 | Hybrid, India | IEEE Xplore; 1st edition | 44 | 23 | **67** | Cheap backup |
| **ICTIAIR 2027** | 13 Dec 2026 | USD 180 / USD 360 | Online | IET Proceedings; Scopus Q4 series | 39 | 21 | **60** | Safest logistics; weakest venue |
| **CSNT 2027** | Closed | ₹4,000 / USD 100 | On-site, India | IEEE technical co-sponsor; Xplore conditional | 33 | 15 | **48** | Drop |

The scores separate technical fit from practical fit. A venue can be a good scientific home and a bad purchase. I2MTC is the clearest example: it is the best place for the convergence result, and it is the least affordable.

EM³I is scored as if a late slot were available. Its official page says the 30 September 2026 deadline is final and has no extensions. Treat it as unavailable unless the chairs confirm otherwise in writing.

**Bottom line.**

- **Best technical fit:** IEEE I2MTC 2027. The convergence gate is a measurement-methodology result. I2MTC reviewers will understand it. The cost is about USD 1,500 or more, including travel, and the paper has no bench measurement.
- **Best reputable compromise:** IEEE TENSYMP 2027. It gives 30 days, a stronger IEEE R10 brand, and a double-blind review. The fee is USD 200 for a student. Travel to Sri Lanka is the main cost.
- **Best under USD 100:** IEEE ESCI 2027 for an Indian author. The fee is ₹5,000–6,500 (about USD 56–73). A foreign IEEE student pays exactly USD 100. It has an IoT and automation track and an IEEE Xplore submission.
- **Best explicit Scopus claim:** ICTIAIR 2027. It is online, it has a preferential fee of USD 180, and it states Scopus and SJR Q4. The Q4 belongs to the IET Conference Proceedings series, not to the conference or the paper. It has the weakest technical fit among the credible open venues.
- **Best topical fit if a late slot exists:** EM³I 2027. It is a measurement conference with an acoustic and ultrasonic scope. The official page says the 30 September 2026 deadline is final and has no extensions. A late slot is unlikely. Do not plan around it without written confirmation.
- **Drop:** CSNT 2027. Submissions closed on 20 November 2026. Its IEEE Xplore inclusion is conditional.

**The recommendation depends on two facts that are not yet confirmed.**

| Fact | Why it matters |
|---|---|
| Country of affiliation | The ESCI, WIE-RISE, EM³I, and CSNT Indian rates are much lower than the foreign rates. ICTIAIR gives a 50% discount only to authors from lower-middle-income economies. |
| Student status and IEEE membership | The lowest fees require a student ID and, in most cases, IEEE membership. The difference is often USD 50–100. |

Until these two facts are known, no single venue is the correct answer. Section 7 gives the decision tree.

## 2. What the paper is

The paper is a simulation and architecture study. It is not a measured-link paper. Its value is that it closes some questions and shows where other questions remain open.

The paper has four main results:

1. **RF opacity.** At 865 MHz, 6 mm of 316L steel has a calculated bulk attenuation of about 3539 dB. The skin depth is about 14.7 µm. The lid is effectively opaque to radio. This result is closed-form and robust.
2. **Acoustic transparency of steel.** At 10 kHz, the steel absorbs less than 0.2 dB. The steel is not the acoustic barrier. The loss comes from transducer conversion, mismatch, and contact.
3. **240 mm coupon convergence.** The 240 mm coupon with the b35 stack converges in the 9–11 kHz band. The band-average insertion loss is 36.529 dB at n=64 and 36.577 dB at n=80. The 5% gate passes.
4. **600 mm lid non-convergence.** The full 600 mm plate does not converge. The n=64 to n=80 change is +68.5% in mean V2 and +159% in mean load power. The absolute insertion loss is a bounded estimate, not a converged result.

The paper also has a dry-contact sensitivity study, an energy budget, and a negative cold-wake result. The architecture is at TRL 2. There is no bench measurement.

### 2.1 Assets

| Asset | Why it matters |
|---|---|
| Clear problem | A sealed steel pit is a real constraint. A hole breaches the seal and can trigger legal-metrology re-verification. |
| Cross-PHY architecture | The tag receives sound and transmits radio. The signal flow is easy to explain and easy to draw. |
| Closed-form RF result | The 3539 dB result is simple, defensible, and decisive. It justifies the architecture. |
| Convergence gate | The 240 mm pass and the 600 mm fail are a genuine methodological contribution. |
| Contact sensitivity | The 1.4–1.6 dB dry-clamp penalty is a useful design result, with a clear caveat. |
| Energy budget | The 268 mAh over 10 years is a concrete, checkable result. |
| Claim ledger | The paper already separates primary, secondary, negative, and forbidden claims. This is rare and strong. |

### 2.2 Liabilities

| Liability | Effect on review |
|---|---|
| No bench S21 | The acoustic link is not experimentally validated. This is the largest risk at every venue. |
| 600 mm not converged | The absolute 600 mm insertion loss cannot be a headline number. |
| Dry clamp not measured | The contact penalty is a simulation sensitivity, not a measured value. |
| TRL 2 | The work is a feasibility study, not a prototype. |
| No full product model | The 600 mm plate is not the full tray, frame, tag, and paver assembly. |
| Antenna pair incomplete | The 99.9% efficiency is an antenna-only result. |
| No range trial | The 300–600 m range is an estimate. The 1.4 km value is an upper bound. |

### 2.3 What reviewers will value

| Reviewer community | What it will value | What it will attack |
|---|---|---|
| Measurement and instrumentation | The convergence gate, the contact sensitivity, the uncertainty language | No measured S21; the 600 mm result is not converged |
| Communications and IoT | The cross-PHY architecture, the energy budget, the negative cold-wake result | No prototype; TRL 2; no range trial |
| General engineering | The clear problem and the honest negative result | Incremental; simulation only; weak novelty |
| AI and computing | The system integration and the energy result | No AI contribution; not a computing paper |

The paper must choose one reviewer community and write for it. A paper that tries to satisfy all four will satisfy none.

## 3. Fit rubric

The total score has two parts.

| Part | Weight | What it measures |
|---|---:|---|
| **Technical fit** | 75 | Topical fit (25), method fit (20), tolerance for simulation and negative results (15), prestige and indexing (15) |
| **Practical fit** | 25 | All-in cost against the budget (15), time and logistics (10) |

The scores are author judgment. They are not official metrics. They are a way to make the trade-offs visible.

**Technical fit** asks: will the reviewers understand the contribution, and will they accept its current evidence level?  
**Practical fit** asks: can the authors actually submit, pay, and present without damaging the work or the budget?

## 4. Venue profiles

### 4.1 IEEE I2MTC 2027 — best technical fit

| Item | Detail |
|---|---|
| Conference | IEEE International Instrumentation and Measurement Technology Conference |
| Dates | 17–20 May 2027 |
| Place | Chongqing, China |
| Mode | On-site |
| Deadline | 18 December 2026 |
| Notification | 22 January 2027 (first round); final 26 February 2027 |
| Format | 4–6 pages, IEEE template, EDAS |
| Publisher | IEEE Xplore; IEEE IMS flagship |
| Fee | Not posted; budget about USD 800 |
| Review | Full review by the Technical Program Committee |
| Fit score | **81/100** (technical 72/75, practical 9/25) |

**Why it fits.** I2MTC is the only open venue where the convergence gate is the main event, not a caveat. Its scope includes measurement theory and metrology, sensors and transducers, non-destructive testing, and communications and IoT. The 600 mm false-convergence case is a measurement-methodology result: the band-average insertion loss moves by 4.9 dB from n=64 to n=80, and the n=96 reference is another 1.3 dB lower. A model can look plausible at one mesh and still be wrong. That is exactly the kind of verification problem I2MTC reviewers work on. The dry-contact sensitivity also fits the measurement uncertainty theme.

**Why it does not fit.** The paper has no bench measurement. I2MTC is a flagship. Its reviewers expect experimental validation, or at least a measured uncertainty budget. A simulation-only paper can be accepted, but the risk is high. The fee is not posted. Travel to Chongqing and a Chinese visa add significant cost and lead time. The deadline is 10 days away.

**What the paper must become.** The paper must be a measurement-verification paper, not an antenna paper and not an IoT application paper. The title should name the convergence gate. The abstract should state the 240 mm pass and the 600 mm fail. The method should explain the mesh-refinement protocol, the band-average metric, and the 5% gate. The limitations should state that no bench S21 exists. The antenna and energy results should be secondary.

**Verdict.** Submit only if the authors can fund about USD 1,500 and travel to China. If the answer is yes, this is the venue where the work can perform best. If the answer is no, do not force it.

### 4.2 IEEE TENSYMP 2027 — best reputable compromise

| Item | Detail |
|---|---|
| Conference | IEEE Region 10 Symposium |
| Dates | 12–14 May 2027 |
| Place | University of Peradeniya, Kandy, Sri Lanka |
| Mode | Physical; online only in extreme emergency |
| Deadline | 7 January 2027 |
| Notification | 7 March 2027 |
| Format | 4–6 pages, IEEE double-column, EDAS, double-blind |
| Publisher | IEEE Xplore; IEEE R10 Symposium; h5-index 30 |
| Fee | USD 200 IEEE student; USD 300 IEEE professional (early bird) |
| Fit score | **77/100** (technical 60/75, practical 17/25) |

**Why it fits.** TENSYMP has a Cyber-Physical Systems, IoT, and Intelligent Automation track. The paper is a cross-PHY system: acoustic receive, wake detection, MCU, LoRa transmit, surface antenna. The signal-flow figure and the energy budget fit that track. TENSYMP accepts case studies, so a systems feasibility paper can fit. The 30-day window is enough to produce a strong 6-page paper from the existing report. The IEEE R10 brand is stronger than ESCI, WIE-RISE, or ICTIAIR.

**Why it does not fit.** TENSYMP is primarily a physical symposium. Online presentation is allowed only in extreme emergency. Travel to Kandy adds cost. The fee is USD 200 for a student, which is above the USD 100 cap. The review is double-blind, so the public GitHub evidence tree cannot appear in the review manuscript. The paper still has no prototype and no measured link.

**What the paper must become.** The paper must be a systems feasibility paper. The title should name the architecture and the sealed-pit problem. The lead contribution should be the end-to-end signal flow, the energy budget, and the failure analysis. The convergence gate should support the feasibility claim, not dominate it. The limitations must state TRL 2 and the missing bench measurement.

**Verdict.** This is the best choice if the authors can pay about USD 500–900 in total and want a stronger venue than ESCI. It is not an under-USD-100 option.

### 4.3 IEEE ESCI 2027 — best under USD 100 for Indian authors

| Item | Detail |
|---|---|
| Conference | 9th IEEE International Conference on Emerging Smart Computing and Informatics |
| Dates | 3–5 March 2027 |
| Place | AISSMS Institute of Information Technology, Pune, India |
| Mode | Hybrid |
| Deadline | 15 December 2026 |
| Notification | 30 December 2026 |
| Format | 6 pages, IEEE template, Microsoft CMT |
| Publisher | IEEE Xplore submission; 9th edition; Scopus claimed for 2026, not 2027 |
| Fee | ₹5,000 Indian IEEE student; ₹5,500 Indian non-member student; ₹6,000 Indian IEEE member; ₹6,500 Indian non-member; USD 100 foreign IEEE; USD 150 foreign non-member |
| Fit score | **72/100** (technical 48/75, practical 24/25) |

**Why it fits.** ESCI has a dedicated IoT and Automation track. The paper is an IoT telemetry architecture for a difficult environment. The 10-year battery budget, the wake detector, the LoRa link, and the negative cold-wake result fit the track. The conference is in its 9th edition and has a large participant base. The fee is the lowest of any open IEEE Xplore option. The hybrid mode makes virtual presentation possible. The 7-day window is tight but feasible because the full report already exists.

**Why it does not fit.** ESCI is a smart-computing conference, not a measurement conference. The reviewers may not understand why the 600 mm non-convergence is a contribution. They may see a simulation-only paper with no prototype and no AI content. The 2027 page promises IEEE Xplore, but it does not promise Scopus for 2027. The Scopus claim on the 2026 page was "subject to IEEE approval." The review model is not stated as double-blind.

**What the paper must become.** The paper must lead with the IoT system, not the acoustic method. The title should name the sealed-pit telemetry architecture. The abstract should state the battery budget, the cross-PHY link, and the negative results. The convergence gate should appear as a feasibility check. The paper should avoid deep acoustic mathematics and use one clear convergence figure.

**Verdict.** This is the best open option under USD 100 for an Indian author. It is also the best backup for a foreign IEEE student at exactly USD 100. Submit by 15 December if the budget is hard-capped.

### 4.4 ICTIAIR 2027 — safest logistics, weakest credible venue

| Item | Detail |
|---|---|
| Conference | Second International Conference on Technological Innovation and AI Research |
| Dates | 24–26 February 2027 |
| Place | Online (Milagro, Ecuador) |
| Mode | Online |
| Deadline | 13 December 2026 |
| Notification | 20 January 2027 |
| Format | 4–6 pages, up to 8 with fee; IET template; CMT; double-blind; three reviewers; similarity below 30% |
| Publisher | IET Conference Proceedings; Scopus; SJR Q4 (2025) for the series |
| Fee | USD 360; USD 180 for lower-middle-income economies; extra page USD 50 / USD 25 |
| Fit score | **60/100** (technical 39/75, practical 21/25) |

**Why it fits.** ICTIAIR is fully online. There is no travel, no visa, and no hybrid uncertainty. It has an explicit current Scopus claim for the IET Conference Proceedings series. The double-blind review with three reviewers is a real review process. The 4–6 page limit matches the existing report. The preferential fee of USD 180 is available if all authors are affiliated with eligible lower-middle-income economies.

**Why it does not fit.** The conference is broad AI and technology innovation. The paper has no AI contribution. The "Internet of Things and Blockchain" track mentions blockchain, which the paper does not use. The "Energy and Sustainability" track is a better fit, but it is still broad. The conference is in its second edition. The Q4 label belongs to the proceedings series, not to the conference or the paper. The registration page has inconsistent dates: the table says 25 January, the author text says 15 January. The publisher is IET, not IEEE.

**What the paper must become.** The paper must be a systems and sustainability paper. The title should name the sealed-pit telemetry system and the energy budget. The abstract should emphasize the field problem, the architecture, and the negative results. The paper should not pretend to be an AI paper. It should use the "Energy and Sustainability" angle and state the measurement limits clearly.

**Verdict.** Use ICTIAIR only if online delivery or an explicit Scopus claim is mandatory. It is a valid fallback, not the best fit. If the authors are eligible for the USD 180 fee, it is cheaper than TENSYMP and much easier to attend. If they are not eligible, it costs USD 360 and loses its main cost advantage.

### 4.5 IEEE WIE-RISE 2027 — cheap backup, first edition

| Item | Detail |
|---|---|
| Conference | 1st IEEE Conference on WIE-RISE: Revolutionizing Innovation in Smart Engineering |
| Dates | 1–3 April 2027 |
| Place | NIT Jamshedpur, India |
| Mode | Hybrid (virtual and physical) |
| Deadline | 15 December 2026 |
| Notification | 10 February 2027 |
| Format | 6 pages, IEEE template, Microsoft CMT |
| Publisher | IEEE Xplore submission; 1st edition; no Scopus claim |
| Fee | ₹5,000 Indian IEEE student virtual; ₹6,000 physical; USD 220 foreign IEEE student virtual; USD 270 physical |
| Fit score | **67/100** (technical 44/75, practical 23/25) |

**Why it fits.** WIE-RISE includes mechatronics, robotics, IoT, and automation. The paper fits as an IoT and automation system. The virtual option keeps the cost under USD 100 for an Indian student. The 7-day window is the same as ESCI. It is a valid second submission target if ESCI does not work.

**Why it does not fit.** It is a first edition. There is no track record, no Scopus claim, and no history of IEEE Xplore inclusion. The foreign virtual fee is USD 220, which is above the cap. The review model is not stated. A first-edition conference carries organizational risk.

**What the paper must become.** The paper should use the same IoT systems framing as ESCI. The title should name the hybrid acoustic-RF architecture. The paper should emphasize the cross-disciplinary engineering and the negative results. It should not lead with the acoustic convergence method.

**Verdict.** Use WIE-RISE as a backup to ESCI for an Indian student. Do not use it as the primary target if ESCI accepts. Do not use it for a foreign author under the USD 100 cap.

### 4.6 EM³I 2027 — best topical fit, closed

| Item | Detail |
|---|---|
| Conference | International Conference on Emerging Materials, Measurement Technologies and Machine Intelligence |
| Dates | 29–30 January 2027 |
| Place | Gauhati University, Guwahati, India |
| Mode | Hybrid |
| Deadline | Closed 30 September 2026 |
| Format | 6 pages, IEEE two-column; no extra pages |
| Publisher | IEEE Xplore submission; new conference; no Scopus claim |
| Fee | ₹5,000 Indian student early; ₹6,000 regular; USD 80 SAARC student early; USD 108 regular; USD 108 foreign student early; USD 128 regular |
| Fit score | **77/100** if a late slot is available (technical 63/75, practical 14/25) |

**Why it fits.** EM³I is the best topical match in the list. It is a measurement conference. Its scope includes measurement technologies and acoustic and ultrasonic measurement. The convergence gate, the contact sensitivity, and the acoustic link are core topics. The reviewers would understand the negative result. The SAARC student fee of USD 80 is under the cap. The conference is hybrid, so virtual presentation is possible.

**Why it does not fit.** Submissions closed on 30 September 2026. The official page says the deadline is final and has no extensions. The registration page is open only for accepted papers. A late submission is unlikely. The conference is new and has no Scopus claim. The review model is not confirmed in this report.

**What the paper must become.** The paper should be a measurement paper. The title should name mesh convergence and contact sensitivity. The lead contribution should be the convergence gate and the dry-clamp sensitivity. The IoT architecture should be secondary. The paper should state the missing bench measurement as the main limitation.

**Verdict.** Send one email only if there is a strong reason. The official page says no extensions, so treat a late slot as unlikely. If the chairs confirm a slot, this is the best under-USD-100 venue for the work. If they do not, target EM³I 2028. Do not pay any fee or plan travel without written confirmation.

### 4.7 CSNT 2027 — closed and weak

| Item | Detail |
|---|---|
| Conference | 16th IEEE International Conference on Communication Systems and Network Technologies |
| Dates | 12–14 March 2027 |
| Place | Khajuraho, Madhya Pradesh, India |
| Mode | On-site |
| Deadline | Closed 20 November 2026 |
| Format | 6 pages; extra page USD 10; maximum 8 pages |
| Publisher | IEEE technical co-sponsor; IEEE Xplore "may be eligible"; 16th edition |
| Fee | ₹4,000 Indian student; USD 100 international student; ₹4,500 / USD 125 PhD |
| Fit score | **48/100** (technical 33/75, practical 15/25) |

**Why it fits.** The through-metal acoustic channel is a communication link. CSNT is a communications and networks conference. The paper could be framed as a through-metal channel study. The Indian student fee is the lowest in the list.

**Why it does not fit.** Submissions closed on 20 November 2026. The IEEE Xplore inclusion is explicitly conditional: proceedings that meet IEEE quality standards "may be eligible." There is no Scopus claim. The conference is in its 16th edition, but the publisher guarantee is weaker than ESCI or TENSYMP. The paper is broader than a communications channel paper.

**Verdict.** Drop CSNT. It is closed, and the publication guarantee is too weak to justify a late submission request.

## 5. Head-to-head comparison

### 5.1 Technical fit

| Venue | Topical /25 | Method /20 | Negative-result tolerance /15 | Prestige /15 | Technical total /75 |
|---|---:|---:|---:|---:|---:|
| I2MTC 2027 | 25 | 20 | 12 | 15 | **72** |
| EM³I 2027 | 24 | 18 | 12 | 9 | **63** |
| TENSYMP 2027 | 21 | 15 | 11 | 13 | **60** |
| ESCI 2027 | 18 | 11 | 9 | 10 | **48** |
| WIE-RISE 2027 | 17 | 10 | 9 | 8 | **44** |
| ICTIAIR 2027 | 15 | 9 | 8 | 7 | **39** |
| CSNT 2027 | 12 | 8 | 7 | 6 | **33** |

### 5.2 Practical fit

| Venue | Cost /15 | Time and logistics /10 | Practical total /25 | All-in estimate |
|---|---:|---:|---:|---|
| ESCI 2027 | 15 | 9 | **24** | ₹5,000–6,500 / USD 100–150 |
| WIE-RISE 2027 | 14 | 9 | **23** | ₹5,000 / USD 220 |
| ICTIAIR 2027 | 11 | 10 | **21** | USD 180–360 |
| TENSYMP 2027 | 8 | 9 | **17** | USD 500–900 |
| CSNT 2027 | 15 | 0 | **15** | Closed |
| EM³I 2027 | 14 | 0 | **14** | Closed; USD 80–128 if late |
| I2MTC 2027 | 3 | 6 | **9** | USD 1,500–2,300 |

### 5.3 The four meanings of "Scopus"

| Level | Venue | What is claimed | What it means |
|---|---|---|---|
| **1. Explicit current claim for the proceedings** | ICTIAIR 2027 | IET Conference Proceedings; Scopus; SJR Q4 (2025) | Concrete, but the Q4 belongs to the proceedings series, not to the conference or the paper. Weakest publisher brand. |
| **2. Track record through IEEE Xplore** | TENSYMP 2027, I2MTC 2027 | Past editions in IEEE Xplore; a Scopus record for the series (verify); 2027 papers submitted to Xplore | Strongest combination of brand and likely Scopus. 2027 indexing happens after publication and is not guaranteed. |
| **3. Claim for a previous edition** | ESCI 2027 | The 2026 edition claimed IEEE Xplore and Scopus, "subject to IEEE approval." The 2027 page promises IEEE Xplore. | Likely, but not a current guarantee. Ask the chairs about 2027. |
| **4. No Scopus claim** | WIE-RISE 2027, EM³I 2027, CSNT 2027 | IEEE Xplore only; CSNT says "may be eligible" | Do not count on Scopus. CSNT is the weakest because even Xplore is conditional. |

Three rules follow from this table:

1. **A series metric is not a paper metric.** ICTIAIR's Q4 does not rank the conference or the paper.
2. **Acceptance is not indexing.** A paper can be accepted, presented, and still not appear in Scopus.
3. **Ask for the source title and source ID.** "Scopus-indexed" is not enough. Ask which source, which year, and whether the individual paper will have a record.

### 5.4 All-in cost

| Venue | Registration | Travel and visa | Estimated total | Within USD 100? |
|---|---|---:|---:|---|
| ESCI 2027 | ₹5,000 / USD 100 | Virtual: USD 0 | **USD 56–150** | Yes for an Indian author; exactly USD 100 for a foreign IEEE student |
| WIE-RISE 2027 | ₹5,000 / USD 220 | Virtual: USD 0 | **USD 56–220** | Yes for an Indian student; no for a foreign author |
| ICTIAIR 2027 | USD 180 / USD 360 | Online: USD 0 | **USD 180–360** | No |
| TENSYMP 2027 | USD 200 / USD 300 | About USD 300–600 | **USD 500–900** | No |
| I2MTC 2027 | About USD 800 | About USD 800–1,500 | **USD 1,600–2,300** | No |
| EM³I 2027 | USD 80–128 | Virtual: USD 0 | **USD 80–128** | Yes for a SAARC student at the early rate; no for other foreign authors; closed |
| CSNT 2027 | ₹4,000 / USD 100 | About USD 100–200 | **USD 150–300** | Fee only; total no; closed |

The travel estimates are order-of-magnitude values. They exclude visa fees, insurance, meals, and local transport. They are included to show that a low registration fee is not the same as a low total cost.

### 5.5 Deadline calendar

| Date | Days left (from 8 Dec 2026) | Venue | Action |
|---|---:|---|---|
| 13 Dec 2026 | 5 | ICTIAIR 2027 | Submit only if online delivery or Scopus is mandatory |
| 15 Dec 2026 | 7 | ESCI 2027 | Best under-USD-100 option for an Indian author |
| 15 Dec 2026 | 7 | WIE-RISE 2027 | Backup to ESCI; same deadline |
| 18 Dec 2026 | 10 | I2MTC 2027 | Best technical fit; only if funded and travel is feasible |
| 7 Jan 2027 | 30 | TENSYMP 2027 | Best reputable compromise; needs USD 200 plus travel |
| 30 Sep 2026 | Closed | EM³I 2027 | Email the chairs for a late slot |
| 20 Nov 2026 | Closed | CSNT 2027 | Drop |

The calendar has a hard conflict. ICTIAIR, ESCI, WIE-RISE, and I2MTC all close within 10 days. The authors must not submit the same paper to more than one venue. They must choose one objective before they write the final PDF.

### 5.6 Direct comparison with ICTIAIR

| Venue | Better than ICTIAIR on | Worse than ICTIAIR on | Net |
|---|---|---|---|
| **I2MTC 2027** | Technical fit, prestige, reviewer literacy, measurement audience | Cost, travel, visa, on-site requirement | A much better paper venue at a much higher price |
| **TENSYMP 2027** | Prestige, review process, time to prepare, IEEE R10 brand | Cost, travel, physical attendance | A better paper venue if the budget can reach USD 500 |
| **ESCI 2027** | Publisher brand, edition, cost, IoT track fit, decision speed | Scopus certainty for 2027, online delivery | Better value and a better fit for the IoT framing |
| **WIE-RISE 2027** | Cost for an Indian student, IEEE Xplore brand | Track record, Scopus, first-edition risk | A cheaper backup, not a stronger venue |
| **EM³I 2027** | Topical fit, measurement audience, cost | Availability | The best fit, but the deadline is closed |
| **CSNT 2027** | Cost | Availability, Xplore guarantee, Scopus | Drop |

The table gives the short answer. ICTIAIR is not the best venue and not the cheapest. It is the most explicit current Scopus claim with zero travel. That is a narrow reason to choose it.

## 6. How to angle the paper at each venue

The same work can be a measurement paper, a systems paper, or an IoT application paper. The venue decides which one it must be.

| Venue | Title angle | Lead contribution | De-emphasize | Main reviewer attack | Mitigation |
|---|---|---|---|---|---|
| **I2MTC 2027** | A convergence gate for coupled piezo-acoustic simulation of a steel water-meter lid | The 600 mm false-convergence case; the 240 mm pass; the contact sensitivity | Antenna detail; IoT protocol detail | No measured S21 | Frame as a verification study; report the uncertainty; state the bench plan |
| **TENSYMP 2027** | Through-lid acoustic telemetry for sealed water meters: architecture and simulation feasibility | The cross-PHY signal flow; the energy budget; the negative cold-wake result | Deep acoustic mathematics | No prototype; TRL 2 | State TRL 2 in the abstract; show the failure analysis as a result |
| **ESCI 2027** | A battery-budgeted IoT telemetry architecture for sealed water-meter pits | The 10-year energy budget; the wake detector; the LoRa link; the negative results | Convergence detail; antenna theory | Not enough IoT or AI novelty | Lead with the system and the energy result; use the convergence gate as a feasibility check |
| **ICTIAIR 2027** | Simulation-driven design of a sealed-pit water-meter telemetry system | The system integration; the energy and sustainability angle; the negative results | Measurement methodology; antenna theory | Not an AI paper; incremental | Do not force an AI claim; use the energy and sustainability track; state the limits |
| **WIE-RISE 2027** | A hybrid acoustic-RF telemetry architecture for sealed water-meter pits | The cross-disciplinary architecture; the energy budget; the negative results | Deep acoustics | First-edition quality; no Scopus | Use strong claims and clear limits; do not rely on the venue brand |
| **EM³I 2027** | Mesh convergence and contact sensitivity in piezo-acoustic simulation of a steel water-meter lid | The convergence gate; the dry-clamp sensitivity | IoT protocol detail | No bench measurement | Frame as a measurement-verification study; state the bench plan |
| **CSNT 2027** | Through-metal acoustic channel for sealed-pit telemetry | The channel model; the RF opacity result | IoT and energy detail | No measured channel | Not recommended; the venue is closed |

### 6.1 Six-page skeleton

| Section | Pages | Content | Source |
|---|---:|---|---|
| Title, abstract, index terms | 0.25 | Problem, method, four results, limits | [REPORT.md](REPORT.md) |
| Introduction | 0.75 | Sealed pit, legal-metrology constraint, research question, contributions | [Section 2](sections/02-problem-and-scope.md) |
| System architecture | 0.75 | Pit unit, acoustic link, tag, LoRa, surface antenna; signal-flow figure | [Section 3](sections/03-system-architecture-and-signal-flow.md) |
| Method | 1.0 | RF calculation, acoustic model, mesh-refinement protocol, 5% gate | [Section 4](sections/04-rf-physics-the-lid-is-a-faraday-cage.md) |
| Convergence results | 1.25 | 240 mm pass, 600 mm fail, n=96 reference, interpretation | [Section 9](sections/09-the-600-mm-lid-and-the-convergence-failure.md) |
| Contact and energy | 0.75 | Dry-clamp sensitivity, tag budget, cold-wake negative result | [Section 10](sections/10-dry-clamp-contact-study.md) |
| Discussion and limitations | 0.5 | TRL 2, no bench S21, 600 mm not converged, 6 mm assumption | [LIMITATIONS.md](LIMITATIONS.md) |
| Conclusion | 0.25 | What is closed, what is open, next step | [Section 14](sections/14-limitations-and-trl.md) |
| References | 0.5 | IEEE or IET style | [Appendix C](appendices/C-references.md) |

The page budget is tight. The authors must cut the antenna section to one figure and one table. The acoustic method must use equations, not prose. The claim ledger must become a short table, not a section.

### 6.2 What makes the work perform well at each venue

**I2MTC.** The work performs well when the convergence failure is the headline. The message is: "A coupled piezo-acoustic model can look converged and still be wrong. Here is a gate that catches it." That is a contribution to measurement practice. The 240 mm coupon is the control. The 600 mm plate is the failure case. The contact study shows why the boundary condition matters. This is a coherent measurement paper.

**TENSYMP.** The work performs well when the architecture is the headline. The message is: "A sealed steel pit can pass data through sound and radio, and the energy budget closes." The convergence gate supports the feasibility claim. The negative cold-wake result shows engineering judgment. This is a coherent systems paper.

**ESCI.** The work performs well when the IoT application is the headline. The message is: "A battery-powered surface tag can bridge a sealed pit without a hole." The energy budget and the wake detector are the core. The acoustic link is the enabling technology. This is a coherent IoT paper.

**ICTIAIR.** The work performs well only if the sustainability angle is the headline. The message is: "A low-energy telemetry path can support water-meter digitization without breaching the pit." The AI link is weak. The paper should not pretend otherwise.

**EM³I.** The work performs best when the measurement detail is the headline. The message is: "Mesh convergence and contact stiffness dominate the predicted acoustic loss." That is a measurement paper with a clear negative result.

## 7. Recommendation

### 7.1 Decision tree

1. **Is the submission budget hard-capped below USD 100?**
   - Yes: go to step 2.
   - No: go to step 5.
2. **Are the authors in India?**
   - Yes: submit to **ESCI 2027** by 15 December. The fee is ₹5,000–6,500, which is under USD 100. Use the virtual option. Keep **WIE-RISE 2027** as the backup.
   - No: go to step 3.
3. **Are the authors in a SAARC country?**
   - Yes: **ESCI 2027** at USD 100 is exactly at the cap. **EM³I 2027** at USD 80 is better if the chairs confirm a late slot.
   - No: go to step 4.
4. **Is a Scopus record mandatory?**
   - Yes: **ICTIAIR 2027** at USD 180 if the authors are eligible for the lower-middle-income rate, or USD 360 if not. Verify the source title and the paper-level coverage first.
   - No: a foreign IEEE student pays exactly USD 100 at **ESCI 2027**. That is at the cap, not below it. If the cap is strict, there is no reputable IEEE option under USD 100. If it can flex to USD 180, **ICTIAIR 2027** is the online fallback. If it can flex to USD 500, **TENSYMP 2027** is the better paper venue.
5. **Is measurement prestige the main goal?**
   - Yes: **I2MTC 2027** by 18 December, if the authors can fund about USD 1,500 and travel to China.
   - No: **TENSYMP 2027** by 7 January. It is the best reputable compromise and gives 30 days.

### 7.2 Primary recommendation

**If the authors are in India, submit to ESCI 2027 by 15 December.**

Reasons:

- It is the strongest open venue that combines IEEE Xplore, an IoT track, a fee under USD 100, and a realistic 7-day window.
- It has a 9th-edition track record.
- It is hybrid, so virtual presentation can avoid travel cost if the chairs confirm it.
- The paper fits Track 3: IoT and Automation.
- The fee is ₹5,000–6,500 for Indian authors.

The main risk is that ESCI is not a measurement venue. The paper must lead with the IoT system. The convergence gate is a supporting result.

### 7.3 If the budget can reach USD 500

**Submit to TENSYMP 2027 by 7 January.**

Reasons:

- It is a stronger IEEE venue than ESCI, WIE-RISE, or ICTIAIR.
- It gives 30 days, which is enough to produce a polished 6-page paper.
- The Cyber-Physical Systems, IoT, and Intelligent Automation track is a good fit.
- The double-blind review is a real review process.
- The fee is USD 200 for a student; the main cost is travel.

The main risk is that TENSYMP is primarily physical. Online presentation is allowed only in extreme emergency. The authors must plan travel and visa.

### 7.4 If measurement prestige is the goal

**Submit to I2MTC 2027 by 18 December, only if the authors can fund about USD 1,500 and travel to China.**

Reasons:

- It is the only open venue where the convergence gate is the main contribution.
- The reviewers understand measurement uncertainty, NDT, and simulation verification.
- It is an IEEE IMS flagship.

The main risk is rejection. The paper has no bench measurement. A flagship reviewer may decide that a simulation-only study is not enough. The authors must frame the paper as a verification study, not as a measured-link paper.

### 7.5 If EM³I confirms a late slot

**Take it, but treat it as unlikely.**

EM³I is the best topical fit in the list. The fee is USD 80–108 for a SAARC student and USD 108–128 for other foreign students. The conference is hybrid. The reviewers understand acoustic and ultrasonic measurement. The convergence gate and the contact study would be the main contributions.

The official page says the 30 September 2026 deadline is final and has no extensions. Send one email to the chairs only if there is a strong reason. State the paper title, the scope, and the reason for the late request. Do not pay any fee until the chairs confirm the slot in writing.

### 7.6 What not to do

- **Do not submit to CSNT 2027.** It is closed, and its IEEE Xplore inclusion is conditional.
- **Do not submit the same paper to two venues.** The deadlines overlap. Dual submission is a breach of IEEE and IET policy.
- **Do not use the 600 mm absolute insertion loss as a headline.** It is not converged.
- **Do not call any FDTD result "measured."**
- **Do not include the public GitHub links in a double-blind manuscript.** Use an anonymous mirror or omit the links until the camera-ready version.
- **Do not force an AI claim for ICTIAIR.** The paper has no AI contribution. A false framing weakens the review.

## 8. Readiness and work plan

### 8.1 What is ready

| Item | Status |
|---|---|
| Full technical report | Done: 16 sections, about 3,700 words |
| Claim ledger | Done: primary, secondary, negative, forbidden |
| Number table | Done: single source of truth |
| Evidence tree | Done: 102 real files, no symlinks |
| Figures | Done: 7 figures, including convergence and contact sensitivity |
| Webviews | Done: 9 offline pages, including a system overview |
| IET template | Downloaded for ICTIAIR |
| IEEE template | Not yet prepared for ESCI, TENSYMP, I2MTC, or WIE-RISE |
| Six-page manuscript | Not yet cut |
| Anonymized version | Not yet prepared |
| Reference list | Not yet formatted for a venue |
| Similarity check | Not yet run |
| Cover letter | Not yet written |
| Bench data | Not available |

### 8.2 Seven-day plan for ESCI or WIE-RISE

| Day | Task |
|---|---|
| 1 | Choose the venue. Cut the report to six pages. Select three figures: system flow, convergence, contact or energy. |
| 2 | Write the abstract, introduction, and system section. Check every number against [NUMBERS.md](NUMBERS.md). |
| 3 | Write the method and convergence sections. Use one table for the 240/600 gate. |
| 4 | Write the contact, energy, and limitations sections. State TRL 2 and the missing bench measurement. |
| 5 | Add references. Format in the IEEE template. Anonymize the manuscript. |
| 6 | Internal review. Check the claims against [CLAIMS.md](CLAIMS.md). Run the similarity check. |
| 7 | Fix the final issues. Submit through CMT. Keep the confirmation. |

This plan is aggressive. It works only because the full report and the evidence tree already exist. Do not start from a blank page.

### 8.3 Thirty-day plan for TENSYMP

| Week | Task |
|---|---|
| 1 | Reframe the paper as a systems feasibility study. Cut to six pages. Choose the figures. |
| 2 | Write the full draft. Add the signal-flow figure and the energy table. |
| 3 | Anonymize. Run the similarity check. Ask two readers to attack the claims. |
| 4 | Polish the PDF. Submit early. Do not wait for the 15 January flyer date. |

### 8.4 Ten-day plan for I2MTC

| Day | Task |
|---|---|
| 1–2 | Reframe the paper as a measurement-verification study. Write the abstract and introduction. |
| 3–5 | Write the method, the convergence protocol, and the uncertainty discussion. |
| 6–7 | Write the results and limitations. Make the 600 mm failure the headline. |
| 8–9 | Add references, format, and internal review. Start the visa process in parallel. |
| 10 | Submit. Confirm the fee and the on-site requirement. |

This plan is not recommended unless the authors can fund the trip and accept a high rejection risk.

## 9. Verification log

| Item | Status on 8 Dec 2026 | Source | Action |
|---|---|---|---|
| ESCI fee, deadline, track | Verified | [ESCI registration](https://aissmsioitesci.edu.in/registration-fees/) and [call for papers](https://aissmsioitesci.edu.in/call-for-paper/) | Re-check before payment |
| ESCI 2027 Scopus | Not verified | 2026 page only | Ask the chairs for the 2027 source title and ID |
| ESCI virtual presentation | Hybrid; a virtual session chair is listed | [ESCI committee](https://aissmsioitesci.edu.in/committee/) | Confirm with the chairs |
| TENSYMP fee, deadline, format | Verified | [TENSYMP registration](https://tensymp27.ieee.lk/registration.html) and [call for papers](https://tensymp27.ieee.lk/CFC/cfp.html) | Use 7 January, not the 15 January flyer |
| TENSYMP 2027 Scopus | Not verified | Past editions only | Check after publication |
| I2MTC deadline, scope, format | Verified | [I2MTC call for papers](https://i2mtc.ieee-ims.org/2027/authors/call-for-papers) and [author instructions](https://i2mtc.ieee-ims.org/2027/authors/initial-author-instructions) | Ask for the fee |
| I2MTC fee | Not posted | — | Ask the conference manager |
| I2MTC visa | Not checked | — | Check China visa requirements before submission |
| ICTIAIR fee, deadline, format | Verified | [ICTIAIR authors](https://ictiair2027.tiacon.org/?page_id=23) and [registration](https://ictiair2027.tiacon.org/?page_id=168) | Resolve the 15 vs 25 January conflict |
| ICTIAIR Scopus coverage | Series-level only | [ICTIAIR authors](https://ictiair2027.tiacon.org/?page_id=23) | Ask whether the individual paper gets a record |
| WIE-RISE fee, deadline, mode | Verified | [WIE-RISE registration](https://wierise.org/registration) | Confirm the virtual option and the CMT link |
| EM³I fee and closed status | Verified | [EM³I registration](https://em3i.in/registration/) and [important dates](https://em3i.in/important-dates/) | Ask for a late slot |
| CSNT fee and closed status | Verified | [CSNT registration](https://csnt.in/Registration.html) and [important dates](https://csnt.in/Important_Dates.html) | Drop |

### 9.1 Open questions

1. **Country of affiliation.** This decides whether the Indian or SAARC rate applies.
2. **Student status.** This decides whether the student rate applies.
3. **IEEE membership.** This decides whether the member rate applies.
4. **Virtual presentation.** ESCI and WIE-RISE are hybrid. TENSYMP is physical. I2MTC is on-site. ICTIAIR is online. Confirm the policy before paying.
5. **Scopus requirement.** If a Scopus record is required for graduation or assessment, ICTIAIR is the only venue with an explicit current claim. But the claim is series-level.
6. **Real budget.** Is the cap for the fee only, or for the fee plus travel? The answer changes the ranking.
7. **Bench measurement.** If the authors can measure S21 before the conference, the I2MTC and TENSYMP cases become much stronger. If not, the paper must stay a simulation study.

## 10. Sources

Official pages checked on 8 December 2026:

- IEEE I2MTC 2027: [call for papers](https://i2mtc.ieee-ims.org/2027/authors/call-for-papers), [author instructions](https://i2mtc.ieee-ims.org/2027/authors/initial-author-instructions).
- IEEE TENSYMP 2027: [call for papers](https://tensymp27.ieee.lk/CFC/cfp.html), [registration](https://tensymp27.ieee.lk/registration.html), [important dates](https://tensymp27.ieee.lk/CFC/dates.html).
- IEEE ESCI 2027: [call for papers](https://aissmsioitesci.edu.in/call-for-paper/), [registration](https://aissmsioitesci.edu.in/registration-fees/), [about](https://aissmsioitesci.edu.in/about-esci-2026/).
- ICTIAIR 2027: [authors and call for papers](https://ictiair2027.tiacon.org/?page_id=23), [registration](https://ictiair2027.tiacon.org/?page_id=168).
- IEEE WIE-RISE 2027: [registration](https://wierise.org/registration), [call for papers](https://wierise.org/call-for-papers).
- EM³I 2027: [registration](https://em3i.in/registration/), [about](https://em3i.in/about), [important dates](https://em3i.in/important-dates/).
- CSNT 2027: [registration](https://csnt.in/Registration.html), [important dates](https://csnt.in/Important_Dates.html).

Internal sources:

- [Main report](REPORT.md)
- [Claims](CLAIMS.md)
- [Numbers](NUMBERS.md)
- [Limitations](LIMITATIONS.md)
- [ICTIAIR submission notes](SUBMISSION.md)
- [Convergence data](../.results/numbers/acoustic/convergence.csv)
- [Contact data](../.results/numbers/acoustic/contact-600.csv)
- [Tag energy budget](../.results/numbers/energy/tag-budget.json)
- [System overview webview](../.results/webviews/system-overview.html)

