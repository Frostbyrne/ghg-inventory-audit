# PAK-T01: Pakistan 2022 fossil CO2 total (T01). The inventory is 23-31% ABOVE EDGAR, GCB and Climate TRACE

Verified 2026-12-07. Scratch and scripts are in `/tmp/ghg-verify/PAK-T01/` (`scripts/`, `dl/`).

Licensing note: IEA-EDGAR CO2 is CC BY-NC-ND. This file gives EDGAR only as a ratio and as a qualitative
sector pattern. The sector-level EDGAR numbers stay in scratch (`scripts/ed2.py` output).

## Step 1: Independent recomputation. All three pipeline numbers are reproduced.

| quantity | pipeline (gaps.csv) | recomputed from raw | match |
|---|---|---|---|
| CRT 2022 T01 = 1 + 2 + 5.C (kt CO2) | 270,307.83 | 270,307.83 (1: 221,086.83; 2: 49,109.09; 5.C: 111.90) | exact |
| GCB2026v11 Total 2022 (kt) | 205,521.3 | 205,521.3 (`GCB2026v11_MtCO2_flat.csv`, row Pakistan 2022) | exact |
| EDGAR_2026 fossil CO2 excl. 5.B, 3.C.2, 3.C.3 | ratio 0.687 | ratio 0.687 (IEA_EDGAR_CO2_1970_2025.xlsx, sheet `IPCC 2006`) | exact |
| Climate TRACE v5.13.0, all non-FOLU sectors excl. intl aviation/shipping (kt) | 208,746.74 | 208,746.74 (sum of 67 cached `/v7/rankings/countries` responses, gas=co2, 2022) | exact |

Sources used:
- CRT: `/tmp/ghg-data/crt/raw/MD5E-s95551--6696832e419373125cb0ba942a7e3e50.0.csv`, i.e. PAK_CRT1_V0.0, class `Total`.
- CRT cross-check: the original workbooks `ENERGY-PAK-CRT.xlsx` and `IPPU-PAK-CRT.xlsx` from the PRIMAP R2 mirror, MD5-verified.

There is no pipeline arithmetic bug. One small boundary inconsistency does exist:
- The CT T01 definition ("all sectors except forestry-and-land-use") keeps CT `agriculture/other-agricultural-soil-emissions`, which is 5,125 kt CO2 (urea/liming-type CO2).
- The CRT side excludes 3.G/3.H (CRT 3.H = 4,651 kt), and so does the EDGAR side (3.C.2/3.C.3 excluded).
- On a consistent boundary CT is about 203.6 Mt, a ratio of 0.753 instead of 0.772. The gap gets slightly *larger*.
- Fix: drop `agriculture` subsectors from the CT T01 mapping in `crosswalk.csv`, or add CRT 3.G/3.H on that row.

## Step 2: Attribution

### Decomposition against GCB (gap = -64.8 Mt; GCB Total is independent for PAK, not NGHGI-sourced)

| block | CRT 2022 (Mt) | GCB 2022 (Mt) | GCB - CRT |
|---|---|---|---|
| Coal: CRT 1.A Solid vs GCB Coal | 82.40 | 44.92 | **-37.5** |
| Oil+gas: CRT 1.A Liquid+Gaseous vs GCB Oil+Gas | 138.67 | 143.47 | +4.8 |
| Cement: CRT 2.A.1 vs GCB Cement | 27.91 | 16.92 | **-11.0** |
| Ammonia: CRT 2.B.1 (no explicit GCB column) | 19.40 | - | **-19.4** |
| Other CRT IPPU and waste (2.A.2-4, 2.D, 2.H, 5.C) | 1.91 | - | -1.9 |
| Flaring: CRT 1.B vs GCB Flaring | 0.01 | 0.21 | +0.2 |
| **total** | 270.31 | 205.52 | **-64.8** |

Against EDGAR the same pattern appears:
- Most of the gap is in 1.A, mainly 1.A.2 (manufacturing/construction, where CRT holds 50.7 Mt of coal CO2) and 1.A.4.
- 2.B and 2.A.1 are each roughly 12-13 Mt lower in EDGAR.
- In the other direction, EDGAR 1.B.2 is about 7.6 Mt higher than CRT 1.B. CRT 1.B CO2 is only 12 kt. So CRT may omit CO2 vented in gas processing, which is a gap in the opposite direction.

### Cause 1: TRANSCRIPTION/ACTIVITY-DATA ERROR in CRT 2.B.1 ammonia. Explains about 16 Mt. Confidence: high.

- **IPPU-PAK-CRT.xlsx, Table2(I).A-H, row 2.B.1:**
  - Activity 11,467.472 kt NH3.
  - IEF 2.10375 t CO2/t (the IPCC Tier 1 natural-gas value).
  - Gross 24,125 kt, recovery -4,724.4 kt, net 19,400.3 kt.
- **Internal inconsistency:**
  - The recovery of 4,724.4 kt CO2 equals urea production of 4,724.4 / (44/60) = 6,442 kt.
  - That urea needs only about 3,650 kt NH3 (0.567 t NH3 per t urea). It cannot be 11,467 kt.
  - With about 3.65 Mt NH3, net 2.B.1 would be about 3.0 Mt, not 19.4 Mt.
- **Previous submission:** Pakistan's BTR1 (2024), Table 1.4 (p. 7) and Table 1.6 (p. 11), reports 2.B.1 ammonia = **3.02 Mt CO2 for 2021**.
  - A 6.4x jump in one year with no capacity change is not plausible.
- **Likely mechanism:** the 2.B.1 activity is about 3.1x the NH3 that the urea implies. Possibly total fertiliser product tonnage, or a mis-entered unit, was used as the NH3 activity. **[mechanism not confirmed]**

### Cause 2: ACTIVITY-DATA in coal combustion (1.A Solid). Explains about 30-37 Mt. Confidence: medium.

- **ENERGY-PAK-CRT.xlsx, Table1.A(a)s1/s2:**
  - Solid fuels total 844.2 PJ, made up of 1.A.1.a.i at 324.7 PJ and 1.A.2.g.v "Construction" at 519.4 PJ.
  - The IEF of 97.6 t/TJ is normal for coal, so this is not an emission-factor problem.
- **Plausibility check:**
  - 844 PJ needs about 34-40 Mt of coal at 21-25 GJ/t.
  - Reported Pakistani coal use is about 20-23 Mt/yr: the IEA figure of 23 Mt for 2021 (via Dawn), and 15.4 Mt for Jul-Mar of FY2022-23 in the Pakistan Economic Survey 2022-23.
  - 23 Mt of coal at 844 PJ would mean 36.7 GJ/t, which is physically impossible for coal.
- **Split:** the CRT allocation of 62% to industry/construction is also above the Economic Survey split (power 47%, cement and industry 31%, brick kilns 21.5%).
- **Mechanism:** not identified. Possible causes are an NCV or TOE-to-TJ conversion error, or double counting of cement and brick-kiln coal. The CRT has **no reference approach**: Table1.A(b) is empty and Table1.A(c) shows "-100%". So the energy data cannot be checked inside the submission itself.
- **Cross-check against GCB:** GCB coal is 59.0 Mt in 2021 and 44.9 Mt in 2022. The CRT's 82.4 Mt is above both.

### Cause 3: DEFINITIONAL, fiscal year vs calendar year (P7). Explains 0-20 Mt. Confidence: medium that the convention applies.

- **Convention:** the BTR (p. 3) states that Pakistan's inventories label fiscal years by their ending year ("fiscal year 1993-94 (referred to as 1994)", "2011-12 (referred to as 2012)"). The energy source is the Pakistan Energy Yearbook 2021-22 (BTR Table 1.2, p. 6).
- **Effect:** "2022" is therefore very likely Jul 2021 to Jun 2022.
  - Calendar 2022 was a sharp dip: GCB fell from 246.0 to 205.5 Mt and EDGAR from about 226 to 186 Mt, during the 2022 coal-price and foreign-exchange crisis.
  - Averaging 2021 and 2022 approximates the fiscal year. That gives GCB 225.7 (gap -16.5%), EDGAR about 206 (-24%) and CT 208.7 (-23%).
- **Conclusion:** this narrows the gap but does not close it.

### Cause 4: EMISSION-FACTOR/ACTIVITY in cement (2.A.1). Explains up to about 11 Mt. Confidence: low.

- **CRT:** activity 50,245.5 kt (type not specified) × 0.55539 = 27.9 Mt.
- **BTR 2021:** 25.76 Mt on "over 57.43 million tons of cement" (BTR p. 12). That implies 0.45 t/t cement, against an implied 0.555 in 2022.
- **Interpretation:** if 50.2 Mt is clinker, 0.555 is a little above the IPCC 0.52 plus CKD correction. If it is cement, the factor is too high.
- **Independent datasets:** GCB (GCP-CEM) and EDGAR are 11-12 Mt lower. That is more than the EF question alone can explain, so the independent clinker assumptions may also be low. Not resolved.

### Not a total effect: fuel-type allocation

- 1.A.1.a reports **no gaseous fuel** (NE) for power generation. Its "Liquid" (452.5 PJ) has an IEF of 68.85 t/TJ, below fuel oil (77.4) or diesel (74.1).
- Total 1.A gas is 606 PJ, about half of what GCB gas implies (about 1,400 PJ). Liquid is 1,490 PJ against about 920 PJ implied by GCB.
- This looks like natural gas or RLNG to power booked as "Liquid". It raises CO2 by only about 13-14 t/TJ on the shifted energy (a few Mt). Oil+gas in total agree with GCB within 3.5%.

### Residual

After causes 1 and 2, the CRT is about 217-224 Mt against GCB at 205.5 (calendar 2022) or 225.7 (fiscal-year average). The remainder is within cement uncertainty and the fiscal-year effect.

## Verdict

- **Gap confirmed:** the gap is real arithmetically and is not a pipeline bug.
- **Direction:** the inventory is *higher* than all three independent estimates.
- **Causes:** the gap is best explained by an apparent CRT activity-data or transcription error in ammonia (about 16 Mt, high confidence) and by coal energy quantities well above national and IEA coal statistics (about 30-37 Mt, medium). Fiscal-year labelling and cement assumptions account for the rest.
- **Not over-reporting:** this does **not** show deliberate over-reporting. It points to data-entry and compilation problems in a first CRT (version V0.0).

## Confidence

- High that the gap reproduces.
- High on ammonia.
- Medium on coal: the magnitude is clear, the mechanism is not.
- Low on cement.

## What would change the conclusion

- The Pakistan NID/BTR2 energy chapter, or Pakistan Energy Yearbook 2021-22 table data, showing coal use of 34 Mt or more. That would make coal a real independent-dataset undercount, possibly from brick kilns missing in IEA/UN statistics.
- A documented reason for 11.47 Mt NH3, for example a new plant or different product accounting.
- Confirmation that "2022" is calendar 2022, not FY2021-22. That would *widen* the gap.
- A V0.1 or later CRT resubmission that revises 2.B.1 or 1.A coal (P8).

## Plain-language summary

Pakistan's 2022 inventory reports about 270 Mt of fossil CO2, while EDGAR, the Global Carbon Budget and Climate TRACE all put it at 186-209 Mt. We rebuilt every number from the raw files and the comparison is correct. Looking inside the inventory's own tables, most of the excess comes from two lines:
- **Ammonia:** the fertiliser-industry entry is about six times higher than Pakistan reported for 2021, and it contradicts the inventory's own urea figure.
- **Coal:** coal use is recorded at an energy level that would need roughly 35-40 million tonnes of coal, while national and IEA statistics show about 20-23 million tonnes.

Part of the rest comes from Pakistan using a July-June fiscal year, during a period when emissions fell sharply in calendar 2022. This is most likely a set of compilation errors in a first-version submission, not a sign that Pakistan exaggerates its emissions.
