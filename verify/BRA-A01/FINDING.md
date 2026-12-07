# BRA-A01: Brazil 2022, 3.A enteric fermentation CH4. EDGAR (+11%) and Climate TRACE (-49%) disagree in sign

Verified 2026-12-07. Scratch is in `/tmp/ghg-verify/BRA-A01/`: `dl/` holds the CRT 2022 workbook, NIR, BTR1 and TERR; `t3.txt` is the Table3.A dump; `nir.txt` and `terr.txt` are text extracts; `docs/` holds the CT cattle methodology READMEs. The scripts are shared from `/tmp/ghg-verify/IDN-W04/`.

## Step 1: independent recomputation from raw files

| quantity (kt CH4, 2022) | pipeline (`gaps.csv`) | recomputed | raw source | match |
|---|---|---|---|---|
| CRT 3.A | 14430.77549 | 14430.7755 | `/tmp/ghg-data/crt/raw/MD5E-s669117--23658ee0a63c8efe2f18e37d0952f2cd.4.csv` (BRA_CRT1_V0.4), row `CH4, 3.A` | exact |
| CRT 3.A.1 cattle | 14010.80088 | 14010.8009 | same file, row `3.A.1` (= 1430.356 dairy + 12580.445 non-dairy) | exact |
| CRT non-cattle (3.A.2+3.A.3+3.A.4) | | 419.97 | same file | |
| EDGAR_2026 3.A.1 (all enteric) | 16043.957 | 16043.9571 | `EDGAR_CH4_1970_2025.xlsx`, sheet `IPCC 2006`, BRA 3.A.1, Y_2022 (same in the `IPCC 1996` sheet, 4A) | exact |
| CT cattle-operation | | 2248.688 | ctrace cache `afb6fef4604f784664139c0fed8ae11e5150ef62.json` | |
| CT cattle-pasture | | 4616.040 | `75aaf37f9c196756116ace75729ccdfa590c2457.json` | |
| CT cattle (A01a) | 6864.7274 | 6864.7274 | sum | exact |
| CT enteric-other | | 426.509 | `d87e89a986c2fbbebf0f1ffc770461b0672761ee.json` | |
| CT 3.A (A01) | 7291.2367 | 7291.2367 | sum | exact |

**The pipeline is reproduced exactly; no bug was found.** Other cross-checks:
- The raw CRT workbook `BRA-CRT-2024-V0.4-2022-...xlsx`, Table3.A, gives cattle 14,010.80 kt over 234,352.65 thousand head.
- The NIR 2024 §6.3 (p.247) gives 3.A 2022 = 404,062 kt CO2e. Divided by 28 that is 14,430.8 kt.

## Step 2: attribution. Which dataset is off? Climate TRACE, by about half.

### Decomposition

- **Non-cattle:** CT 426.5 vs CRT 420.0 (+1.6%). CT's "other" is FAOSTAT Tier 1, so this agrees.
- **Cattle:** CT 6,864.7 vs CRT 14,010.8. **The whole CT gap (-7,146 kt) is cattle.**
- **EDGAR:** +1,613 kt (+11.2%). EDGAR does not split cattle from non-cattle. Assuming its non-cattle is similar to CRT's (about 420 kt), EDGAR cattle is about 15,624 kt.

### Implied emission factors per head (herd = 234.35 M head, IBGE PPM 2022, used by CRT; FAOSTAT draws on IBGE)

| | kg CH4/head/yr |
|---|---|
| CRT (Tier 2, national parameters) | 59.8 (dairy 90.9, non-dairy 57.5); CRT Table3.A |
| IPCC 2006 Tier 1, Latin America (dairy 63, other 56; Vol.4 Table 10.11) applied to CRT populations | 56.5 (13,234 kt total) |
| EDGAR (assuming non-cattle about 420 kt) | about 66.7 |
| **Climate TRACE** | **29.3** |

CT's implied per-head value is about half of every reference point. It is also half of the IPCC Tier 1 default for Latin America.

### Cause 1, the CT gap: INDEPENDENT-DATASET ISSUE, because CT's cattle subsectors do not cover the full herd (high confidence)

CT methodology, commit 27636d7:
- **Pasture subsector** (`cattle-enteric-fermentation-manure-pasture/README.md`):
  - The scope is explicitly "cattle on pasture only ... not inclusive of all enteric fermentation" (l.31).
  - Activity = PF_i × GPPScore_i × GLW weight_i × FAOSTAT cattle (Eqs. 3-5, l.81-105). The FAOSTAT herd "was not treated as the number of cattle physically present on pasture", only as a "candidate pool" (l.73).
  - Because pasture fraction and the normalised GPP score are each at most 1 and the GLW weights are normalised within the country, summed activity is the herd times a weighted mean of PF × GPPScore. That is **below the herd by construction**.
  - The annual value is the mean of the quarterly values (Eq. 6).
  - (Eq. 2 is printed as GLW/GLW, which looks like a typo for normalising by the country sum.)
- **Operations subsector** (`cattle-operations-country-level/README.md`, §2.1.1, §2.2.1.1, l.41-115):
  - The population is FAOSTAT "Producing Animals/Slaughtered" (an annual slaughter *flow*) plus "Milk animals".
  - Explicitly not used: "Cattle, non-dairy" (the herd stock).
  - The rest of the herd (stockers, heifers, steers, bulls, cows in cow-calf systems) is said to be "accounted for" in the pasture sector (l.103). But that sector scales it down as described above.
  - **Nothing in either method conserves the national herd.**
- **Quantification.** At CRT's per-head factor, CT's 6,865 kt is about 115 M head-equivalents, about 49% of the 234 M herd. So the CT gap is essentially all activity-coverage. CT's Tier 2 per-head factors could also differ, but they cannot be isolated from the rankings API, because the cache holds no activity data.
- **Second line of evidence: the pattern is systematic.** Across the 72 parties in `gaps.csv` with CRT cattle above 50 kt, CT/CRT for A01a has a median of 0.61 (IQR 0.47-0.88). That includes Annex I Tier 2 inventories: USA 0.75, FRA 0.64, SWE 0.47, IRL 0.88. Brazil (0.49) sits near the 30th percentile. For comparison, EDGAR/CRT for A01 has a median of 1.00 (IQR 0.89-1.21; n=78).
- **Time series.** CT BRA cattle is stable at 6.7-7.3 Mt over 2015-2025. This is a structural level offset, not a one-year anomaly.

### Cause 2, the EDGAR gap: EMISSION-FACTOR/TIER, within normal uncertainty (medium confidence)

- EDGAR is +11%. That is inside EDGAR's typical spread against CRT (IQR 0.89-1.21) and inside normal enteric uncertainty (IPCC Tier 1 EF ±30-50%).
- Both use essentially the same IBGE-derived population. The difference is therefore the per-head factor: about 66.7 for EDGAR versus 59.8 for CRT.
- Brazil uses national Tier 2 parameters (CRT Table3.A: Ym 6.5%, DE 59.8% non-dairy / 64.1% dairy, weights 351 / 509 kg). The NIR §6.3.3 (p.258) says the EFs were unchanged from the previous inventory.
- EDGAR is "mainly Tier 1" (Banja 2025 s2.2). EDGAR's value is even above the 2006 Tier 1 Latin America defaults (13,234 kt), so EDGAR must use higher defaults (perhaps 2019 Refinement Tier 1 values) or a different herd split **[unverified]**.

### Checked and rejected: TRANSCRIPTION/REPORTING ERROR in CRT

- 3.A.1 equals dairy plus non-dairy exactly. NIR CO2e / 28 equals CRT mass.
- The NIR's own dairy categories (3.A.1.b.i + 3.A.1.b.ii = 17,981 + 22,068 kt CO2e = 1,430.3 kt CH4; NIR key-category table, l.22717-22738 of `nir.txt`) match the CRT dairy row.
- Population 234.35 M matches IBGE PPM 2022.
- The NIR recalculation versus the previous inventory is at most 3.7% (2020), caused by revised herd data (NIR §6.3.3, Fig 6.3).
- Two cosmetic oddities, neither affecting emissions:
  - The NIR text labels beef as 3.A.1.a and dairy as 3.A.1.b. The CRT table lists 3.A.1.a = dairy (1,430 kt).
  - Table3.A's "average" gross energy and weight are simple unweighted means across state × category cells. The weight of 350.654 = x/81 suggests 27 states × 3 categories. So GE × Ym × 365 / 55.65 gives 60.3 / 84.6 kg rather than the reported IEFs of 57.5 / 90.9.
- Nothing points to under- or over-reporting.

## Confidence

- Pipeline reproduction: **high**.
- CT is the outlier and its low value comes from documented herd-coverage scope: **high**. Two independent lines support this: the documented method, and the systematic cross-party pattern including Tier 2 Annex I parties. A third is the per-head value far below the IPCC defaults.
- EDGAR's +11% is EF/tier and within uncertainty: **medium** (EDGAR's exact EFs are undocumented here).

## What would change the conclusion

- CT asset- or country-level activity (head counts) for BRA. If CT's activity does sum to about 234 M head, the gap would instead come from CT per-head Tier 2 factors of about 29 kg, which would be implausibly low for Latin America but a different cause.
- EDGAR's cattle/non-cattle split and EFs for BRA. If EDGAR's non-cattle is much larger than 420 kt, its cattle EF and its gap shrink.
- A later Brazil submission revising the Tier 2 parameters. The NIR improvement plan (Dataframe 6.8) lists weight, weight-gain and digestibility studies.

## Plain-language summary

For 2022 Brazil reports 14.4 Mt of methane from livestock digestion. EDGAR estimates 16.0 Mt (+11%) and Climate TRACE 7.3 Mt (-49%). We recomputed all three from the original files and the pipeline's numbers are exact. The disagreement is almost entirely about cattle. Climate TRACE's cattle figure works out to about 29 kg of methane per animal across Brazil's 234 million cattle. That is half of Brazil's own estimate, half of the IPCC's simple default for Latin America, and half of EDGAR. The reason is in Climate TRACE's published method: it counts only cattle it can place on mapped productive pasture, plus slaughter and milking animals in "operations". It never makes these add up to the whole national herd, so a large part of the herd is simply not counted. The same shortfall appears for most countries, including rich countries with detailed inventories. EDGAR's 11% excess is an ordinary difference between default and Brazil-specific emission factors, well within normal uncertainty. Conclusion: Climate TRACE is the outlier and its national cattle totals should not be used to judge inventories. Brazil's inventory and EDGAR agree reasonably well.
