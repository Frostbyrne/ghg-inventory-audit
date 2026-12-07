# IRQ-F02: Iraq 2021, 1.B.2 fugitive CH4 from oil and natural gas

Verified 2026-12-07. Scratch files are in `/tmp/ghg-verify/IRQ-F02/` (`dl/`, `ipcc/`, `lit/`). The Tier 1 script is in `/tmp/ghg-verify/RUS-F02/scripts/tier1.py` (shared).

## 1. Numbers: pipeline vs independent recomputation

| Quantity (kt CH4, 2021) | Pipeline (`gaps.csv`) | Recomputed from raw | Source |
|---|---|---|---|
| CRT 1.B.2 | 447.627 | 447.627 | `crt/raw/MD5E-s120184--bbdb28c5...1.csv` (IRQ_CRT1_V0.1), row `CH4,1.B.2,Total`, 2021. Matches CRT xlsx `IRQ-CRT-2024-V0.1-2021-...xlsx` (PRIMAP R2 key MD5E-s572217--cacf8be8...) Table1.B.2: a 399.06 + b 45.06 + c 3.51 |
| CRT 1.B.2 minus a.v, b.v, d (CT boundary) | (not computed) | **426.585** (b.v distribution = 21.04; a.v = NE; d = NO) | same |
| EDGAR_2026_GHG 1.B.2 (fossil; no bio rows for IRQ) | 4529.555 | 4529.555 | `EDGAR_CH4_1970_2025.xlsx`, "IPCC 2006", IRQ / 1.B.2 / fossil, Y_2021 |
| Climate TRACE v5.13.0 (production + transport + refining) | 2742.392 | 2742.392 (2722.885 + 19.087 + 0.419) | ctrace cache `e0efb8ff...json`, `73956ab0...json`, `2ec43fca...json` (rankings, ch4, 2021), t to kt |

**Reproduced.** All values match to better than 0.01%.

**Pipeline bug:** the same as RUS-F02. The `crosswalk.csv` F02/ClimateTRACE row has `crt_codes = 1.B.2`. The boundary subtraction (minus 1.B.2.a.v, b.v, d) exists only in the free-text caveat, and `compare.py::eval_crt` ignores it. The correct CT ratio is **2742.4 / 426.6 = 6.43** (pipeline: 6.13). The EDGAR ratio of 10.12 is correct.

Gaps to explain: EDGAR minus CRT = **+4082 kt** (10.1x). CT minus CRT (boundary-corrected) = **+2316 kt** (6.4x).

## 2. Attribution

### (a) EMISSION-FACTOR / TIER (confidence: high, as the reason the Tier 1 bottom-up numbers differ)
- **Method choice.** Iraq's BTR1 (Sept 2025, s2.3.3.2 p.57) says it used IPCC 2006 Tier 1 with the **developed-country** defaults (Table 4.2.4) rather than the defaults for developing and transition countries (Table 4.2.5). The stated reasons are that operators are foreign-owned, and that the developing-country values are "significantly higher by a factor 1,000". The CRT IEFs confirm this. Oil production IEF = 1800.75 kg/10^3 m3, exactly the midpoint of Table 4.2.4 onshore fugitives (1.5E-6 to 3.6E-3 Gg/10^3 m3); its CO2 IEF of 130.055 is the midpoint of 1.1E-7 to 2.6E-4. Gas production IEF = 1340 kg/10^6 m3, the midpoint of 3.8E-4 to 2.3E-3. Processing = 590, the midpoint of 1.5E-4 to 10.3E-4 (IPCC 2006 Vol.2 Ch.4, Table 4.2.4, pp.4.48-4.52).
- **The "factor 1,000" claim is not correct.** Table 4.2.5 keeps the same lower bounds and widens the upper bounds. For example, oil fugitives go up to 6.0E-2 (17x the developed upper bound), and gas production to 2.4E-2 (10x). The venting and flaring ranges are 7.2-9.9E-4 and 2.5-3.4E-5.
- **Tier 1 range on Iraq's own activity data** (oil 220,555 10^3 m3, gas 9,490 10^6 m3, marketable 38,258, utility sales 19,129):
  - developed-country low / mid / high: 240 / 663 / 1087 kt
  - developing-country low / mid / high: 244 / **7382** / 14520 kt
  - EDGAR (4530) and CT (2742) both fall inside the developing-country Tier 1 range. EDGAR's implied intensity is 2.05E-2 Gg per 10^3 m3 of oil, about 10x the CRT value (2.03E-3).
- **Conclusion:** the order-of-magnitude difference between bottom-up estimates comes from where each sits in the very wide IPCC Tier 1 range. Bottom-up Tier 1 cannot tell which is right.

### (b) REPORTING / COMPLETENESS errors in the CRT (confidence: high; about 0.2 Mt)
These are internal inconsistencies, checked against Table1.B.2 of the CRT xlsx:
- **Oil venting CH4 is reported as NE** (1.B.2.c.i.1). Venting **CO2 was estimated** with IEF 95 kg/10^3 m3, which is the Table 4.2.4 oil-venting CO2 default (9.5E-5) from the same row. The CH4 default on that row (7.2E-4) was not applied. Missing: **about 159 kt**.
- **Oil flaring CH4 is NE** (1.B.2.c.ii.1) even though flaring CO2 is reported (11,050 kt). Table 4.2.4 default 2.5E-5 gives **about 5.5 kt**.
- **Well drilling, testing and servicing are NE** ("number of wells not available", BTR1 Table 2-13 p.58). The Table 4.2.4 EFs for these are per 10^3 m3 of oil *production*, so the number of wells is not needed. Missing: **about 43 kt**.
- Subtotal of omissions under Iraq's own chosen method: **about 207 kt, +46% of the reported 1.B.2**.
- **Gas flaring CH4: an activity unit was applied to the wrong quantity.** 1.B.2.c.ii.2 reports 18,980 10^6 m3 flared (consistent with World Bank GGFR, which puts Iraq at about 16-18 bcm/yr) but only 0.026 kt CH4 (IEF 1.38 kg per 10^6 m3). That is an IPCC factor expressed per unit of gas *production* applied to the *flared* volume, and it implies more than 99.999% destruction. A combustion-efficiency estimate at 98% destruction, with an assumed 60-80% CH4 by volume and 0.678 kg/m3, gives **about 154-206 kt**. At the field-observed effective efficiency of about 91% (Plant et al. 2022, Science, US basins; not Iraq-specific) it would be about 690-920 kt. These are indicative values, not Iraq data.
- Related anomaly, CO2-side only: the oil flaring activity is 882,220 10^3 m3, 4x the oil production figure. The total flaring CO2 of 11.1 Mt is well below the roughly 38-49 Mt expected from burning about 19 bcm. This points to problems in the flaring block generally (see crosswalk F04).

### (c) INDEPENDENT-DATASET ISSUE: EDGAR, and to a lesser extent CT, appear too high (confidence: medium)
- Chen et al. 2023 (ACP 23:5945, Table 2) used a TROPOMI inversion for 2019, with sensitivity to observations of 0.98 for Iraq. Their posterior for Iraq is **oil 1.2 + gas 0.04 = about 1.24 Tg**. Their prior (GFEI v2, IPCC Tier 1, 2.9 Tg oil) was corrected *downward*. Caveat: Iraq's and Syria's errors are correlated and were partly aggregated (their Fig. 7).
- Shen et al. 2023 (Nat. Commun. 14:4948), an independent global inversion over 2018-2020, gives a consistent picture: Iraq's methane intensity is ">20%" of gas production. On roughly 10 bcm/yr, that is about 1.2-1.4 Tg.
- EDGAR for 2019 is 5281 kt, **about 4.3x** the satellite estimate. CT for 2020 is about 2.76 Mt, **about 2.2x**. Activity fell between 2019 and 2021 (EDGAR itself drops 14%), so the 2021 atmospheric value is unlikely to be higher.

### (d) PLAUSIBLE UNDER-REPORTING: inventory likely low, but far less than the EDGAR/CT gap implies (confidence: medium)
Three lines point the same way:
1. Two independent satellite inversions put the value at about 1.2-1.4 Tg, about 2.7x the CRT figure.
2. The CRT is internally inconsistent: venting and flaring CO2 are estimated, but the matching CH4 is not.
3. The flaring CH4 is physically implausible.

Correcting (b) gives about 0.81-0.86 Mt (about 1.9x the reported value), still below the satellite value. That fits the developed-country factors being low-end for Iraq. The evidence supports "the inventory is incomplete and uses low-end factors". It does not support any intent, and it does not support the 6-10x implied by EDGAR and CT.

### Approximate decomposition of the EDGAR gap (+4082 kt), anchored on the satellite value of about 1.24 Tg
- CRT omissions and flaring-method errors, under Iraq's own method: about +0.36-0.41 Mt (about 9-10%).
- Remaining inventory shortfall vs satellite (low-end developed-country EFs): about +0.4 Mt (about 10%).
- EDGAR above satellite (high-side Tier 1 / venting assumptions in EDGAR): about +3.3 Mt (**about 80%**).

For CT (+2316 kt, boundary-corrected): about 35% is inventory-side and about 65% is CT above satellite.

## 3. Confidence
- Step 1 reproduction: **high**.
- EF/tier explanation of the spread between bottom-up estimates: **high**.
- CRT completeness errors (b): **high**. They are visible in the party's own tables.
- Split between inventory too low and EDGAR/CT too high: **medium**. It rests on 2019 inversions with Iraq-Syria error correlation, and the year differs from 2021.

## 4. What would change the conclusion
- A 2021-2023 Iraq-specific inversion or MethaneSAT / GHGSat basin totals (for example the OGCI 2021-22 GHGSat campaign over 6 fields), if it showed more than 2.5 Tg. The attribution would then shift toward under-reporting, and EDGAR/CT would no longer look high.
- Iraq's second BTR applying the IPCC 2019 Refinement (a planned improvement, BTR1 p.59), which would show the party's own revised level.
- The actual CH4 content of Iraqi associated gas and the measured flare efficiency (Basra fields), which set the flaring term within roughly 0.15-0.9 Mt.
- EDGAR documentation of its Iraq venting assumptions. If EDGAR assumes large vented volumes that are in fact flared, that would confirm the dataset issue.

## 5. Plain-language summary
Iraq's first transparency report puts methane from its oil and gas industry at about 0.45 million tonnes in 2021. EDGAR estimates 4.5 Mt and Climate TRACE 2.7 Mt. On a like-for-like basis Climate TRACE is 6.4x the inventory, not the 6.1x in our pipeline output, which compared against a slightly wider inventory total. Our pipeline reproduced all three figures exactly. The main reason they differ is that Iraq used the IPCC's lowest default factors, the ones meant for developed countries, while the global datasets use much higher ones. The IPCC's default range for Iraq's level of activity is so wide (about 0.24 to 14.5 Mt) that all three numbers fit inside it. Iraq's tables also leave out some methane they should include under its own method: about 0.2 Mt from oil venting, well operations and oil flaring, plus a flaring calculation that almost certainly misses 0.15 Mt or more. So the inventory does look too low. Two satellite studies put the real figure at about 1.2-1.4 Mt, roughly three times the inventory but well below EDGAR (about four times the satellite figure) and Climate TRACE (about twice). Most of the headline 10x gap therefore looks like EDGAR being too high, not Iraq hiding emissions.
