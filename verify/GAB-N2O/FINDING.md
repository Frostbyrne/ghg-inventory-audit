# GAB-N2O: Gabon 2022, N2O national total (T03) and 3.D agricultural soils N2O (A05)

Verified 2026-12-07. Scratch: /tmp/ghg-verify/GAB-N2O/. All values are in kt (Gg) N2O unless stated otherwise.

## 1. Numbers: pipeline vs independent recomputation

| quantity (2022) | pipeline (gaps.csv) | recomputed from raw | source of recomputation |
|---|---|---|---|
| CRT N2O total excl. LULUCF (cat. 0 minus 4) | 432.6755 | 433.4767 - 0.8012 = **432.6755** | PRIMAP parse `crt/raw/MD5E-s397941--30f04231ea2557be60f077ef7cbad049.0.csv` (GAB_CRT1_V1.0), entity N2O, class Total |
| CRT 3.D N2O | 423.8637 | **423.8637** | same file, cat. 3.D. Identical to the original CRT workbook, Table3.D row 10 + row 21 and Table3 row 23 (`GAB-CRT-2024-V1.0-2022-20260306-091606_awaiting submission.xlsx`) |
| EDGAR 3.D (3.C.4 + 3.C.5 fossil) | 0.32341 | 0.284834 + 0.038572 = **0.32341** | `EDGAR_N2O_1970_2025.xlsx`, sheet IPCC 2006, GAB rows 3.C.4/3.C.5, Y_2022 |
| EDGAR T03 (TOTALS minus 5.A, 5.B) | 1.23356 | 1.7613 - 0.527737 - 0 = **1.23356** | same xlsx, TOTALS BY COUNTRY and 5.A rows |
| Climate TRACE 3.D (5 soil subsectors, n2o) | 0.31577 | **0.315772** (123.55 + 71.15 + 13.89 + 12.78 + 94.40 t) | cached `rankings/countries` responses, e.g. `ee894977…json` (synthetic-fertilizer), `8c3ddd6d…json`, `e5540b40…json`, `237cfc35…json`, `c4395f11…json` |
| Climate TRACE T03 (all subsectors excl. intl. aviation/shipping, forestry) | 1.43239 | 1.455755 - 0.003282 - 0.020084 = **1.43239** | all cached n2o 2022 ranking responses |

**The pipeline is reproduced exactly (difference < 0.01%).** PRIMAP parsed the submitted workbook correctly: Table3.D reports 423.86 kt N2O and Table3 reports 112,323.9 kt CO2e for 3.D. The ~114 Mt CO2e figure is what the CRT says. It is not an artefact of our pipeline.

## 2. Attribution: TRANSCRIPTION/REPORTING ERROR in the CRT (emission-factor unit error). Explains about 100% of the gap.

### Evidence 1: the implied emission factors in the CRT are 265x or 1000x the IPCC defaults and the NID's own factors
CRT workbook Table3.D (2022), with columns AD / IEF / emissions:

| row | category | AD | CRT IEF | EF stated in NID (Tableau 5.31, p.127) | ratio |
|---|---|---|---|---|---|
| 11 | 3.D.1.a inorganic N | 4,295.95 t N | 2.65 kg N2O-N/kg N | EF1 = 0.01 | **265** (= AR5 GWP of N2O) |
| 13 | 3.D.1.b.i manure applied | 76.91 t N | 2,650 | 0.01 | **265,000** (265 x 1000) |
| 16 | 3.D.1.c PRP | 556.75 t N | 1.0187 | EF3 0.003-0.004 | **~265** (1.0187/265 = 0.0038) |
| 17 | 3.D.1.d crop residues | 3,607.03 t N | 2.65 | 0.01 | **265** |
| 19 | 3.D.1.f organic soils | 11,931 ha | 1,325 kg N2O-N/ha | EF2 = 5 (2013 Wetlands Suppl. Table 2.5) | **265** |
| 22 | 3.D.2.a atm. deposition | 605.62 t N | 10 | EF4 0.01 | **1000** |
| 23 | 3.D.2.b leaching | 2,048.80 t N | 11 | EF5 0.011 | **1000** |

The emissions in each row equal AD x IEF x 44/28 (for example 4,295.95 t x 2.65 x 44/28 = 17.89 kt). The error therefore sits in the emission factor that was entered, not in PRIMAP's parsing or in the activity data. The pattern fits the EFs having been entered as CO2e-weighted values (x265) for the direct categories, and with a g/kg vs kg/kg (x1000) slip for the indirect ones. This mechanism is an inference: the data cannot tell us how the values were entered.

The same x1000 pattern also appears in the CRT outside 3.D:
- Table3.B(b) 3.B.5 indirect manure N2O uses EF 10 and 11 (expected 0.01 and 0.011), giving 1.046 kt.
- Table3.F 3.F.4 sugar cane burning has IEF CH4 = 2,700 and N2O = 70 g/kg dm. The IPCC defaults are 2.7 and 0.07, so the reported 3.F CH4 is 286.3 kt and 3.F N2O is 7.42 kt.

### Evidence 2: the party's own NID gives three orders of magnitude less
NIR_Gabon_2024.pdf (PRIMAP mirror, `downloaded_data/UNFCCC/Gabon/BTR1/`):
- Tableau 5.29, p.124: 2022 3.C.4 direct = 53.32 Gg CO2e and 3.C.5 indirect = 12.36 Gg CO2e. That totals 65.7 Gg CO2e = **0.248 kt N2O**, against 423.86 kt in the CRT (a factor of about 1,700).
- The subcategory values in the CRT, read as kt N2O, are close to the NID's subcategory values in Gg CO2e. Inorganic N is 17.89 in the CRT vs 15.99 in the NID, crop residues 15.02 vs 13.12, organic soils 24.84 vs 20.99. This is the x265 signature.
- Tableau RE.3, p.5 (year 2023): agriculture N2O = 70.5 (Gg CO2e), and total agriculture is 2,601.8 Gg CO2e. The CRT gives 122,934 kt CO2e for agriculture in 2022.

### Evidence 3: the earlier submission (NC3) agrees with the NID, not the CRT
TROISIEME_COMMUNICATION_NATIONALE (NC3), table at nc3.txt l.1765-1766: 2005 3.C.4 = 58 and 3.C.5 = 14 Gg CO2e (SAR GWP 310), which is about **0.23 kt N2O**. The NC3 national N2O for 2005 is 442 Gg CO2e (about 1.4 kt). The CRT series gives 7,320.7 kt for 3.D in 2005. The CRT time series is also erratic (1994 1,610; 2005 7,321; 2010 454; 2022 424 kt), while the NID and NC3 series are flat at about 60-70 Gg CO2e.

### Quantification
Correcting each 3.D row by its factor (265, 265,000 or 1000) gives **0.2674 kt N2O** for 3.D in 2022. That is 0.2225 direct plus 0.0449 indirect, within 8% of the NID's 0.248 kt.
- Corrected CRT / EDGAR = 0.83 and corrected CRT / CT = 0.85. The remaining gap of -0.05 kt (about -0.015 Mt CO2e) is small and typical for Tier 1 vs FAOSTAT-based soils N2O. This is the least robust class (method.md s3).
- The reported gap with EDGAR is 423.54 kt. The unit correction removes 423.60 kt, so **about 100% of the 3.D gap is the reporting error**.
- T03: correcting 3.D, 3.B.5 (to 0.00105) and 3.F N2O (to 0.00742) gives a national N2O excluding LULUCF of **0.620 kt**: energy 0.1717 + agriculture 0.2759 + waste 0.1720. That is 0.50x EDGAR (1.234) and 0.43x CT (1.432). The remaining T03 gap of about -0.6 to -0.8 kt (-0.16 to -0.21 Mt CO2e) is a separate, small issue. It mostly comes from biomass-combustion N2O: EDGAR 1.A.2 bio is 0.46 kt and 1.A.4 bio 0.19 kt, while CT other-manufacturing is 0.46 kt and residential 0.17 kt, against CRT 1.A at 0.17 kt. CT manure-management-other is 0.24 kt. That gap has not been attributed here.

No other cause is needed. Activity data, Tier choice and the independent datasets explain at most the residual ~15-20% on 3.D.

## 3. Confidence: HIGH
That the CRT 2022 3.D N2O value is a reporting/unit error of about 1,600x is high confidence. Three independent lines support it:
1. CRT-internal IEFs are exactly 265x or 1000x the defaults that the NID says it uses.
2. The NID's own 3.D table is about 0.25 kt.
3. NC3 and EDGAR/CT are all about 0.2-0.3 kt.

The exact mechanism (GWP-weighted EF entry vs other software/unit slip) is medium confidence.

## 4. What would change the conclusion
- A resubmitted or corrected Gabon CRT (V1.1 or later), or a UNFCCC review finding, that gives different values. That would confirm or replace the corrected magnitude, though not the existence of the error.
- If the NID tables turned out to be in kt N2O rather than Gg CO2e. This is unlikely because the axis labels say "Gg de CO2 eq", and the result would not fit EDGAR/CT anyway.
- This does not affect our pipeline logic. However, the pipeline has no implied-EF or order-of-magnitude plausibility screen. Agriculture CH4 (3.F CH4 286 kt, x1000) and any CO2e aggregates for GAB in gaps.csv are contaminated by the same error and should be flagged.

## 5. Plain-language summary
Gabon's 2022 inventory tables (CRT) report about 424 thousand tonnes of nitrous oxide from farm soils, roughly 112 million tonnes CO2-equivalent. That is more than Gabon's entire net emissions, and about 1,300 times what EDGAR and Climate TRACE estimate. Our pipeline read the tables correctly. The problem is inside the submitted tables. The emission factors typed into them are exactly 265 times (the global-warming potential of N2O) or 1,000 times the standard IPCC factors that Gabon's own inventory report says it used. Gabon's report text and its earlier Third National Communication both put the same emissions at about 0.25 thousand tonnes, which agrees with the independent datasets to within about 20%. This is a data-entry/unit error in the reporting tables. It is not evidence that Gabon over-reports or under-reports its emissions. The same kind of error also inflates the CRT's crop-burning CH4 and N2O and its indirect manure N2O.
