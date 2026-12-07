# CHN-I06: China 2021, 2.C metal industry CO2 (plus a check on the T01 fossil CO2 total)

Verdict: **REFUTED as a discrepancy.** The pipeline's numbers reproduce exactly, but both "gaps" come from category boundaries.
- Climate TRACE: the 10.7x ratio is a pipeline boundary bug. On the boundary Climate TRACE documents, the ratio is 0.98.
- EDGAR: the 1.3x is a reallocation of coke and reductant inside the steel complex. On a reallocation-invariant boundary, EDGAR is *lower* than the inventory.
- T01: the fossil CO2 total differences do remain after reallocation (EDGAR +7.6%). They are not consistent across independent sources, though: GCB/CDIAC is −2.8%.

Inventory: CHN CRT1 V0.11 (BTR1, file dated 2024-12-31), year 2021.
- Parsed CSV: `/tmp/ghg-data/crt/raw/MD5E-s178511--f0df8dad3cf429c03f5ff401076a74a6.11.csv` (md5 verified).
- Raw workbook: `CHN-CRT-2024-V0.11-2021-...xlsx`, fetched from the PRIMAP R2 mirror as key `MD5E-s2505366--f4527a20390ee754a9569a8900581c11.xlsx` (md5 verified). Copy: `/tmp/ghg-verify/CHN-I06/dl/`.

## Step 1: independent recomputation (from raw files only)

| quantity (kt CO2, 2021) | pipeline gaps.csv | recomputed from raw | reproduced? |
|---|---|---|---|
| CRT 2.C | 179,432.9 | 179,432.9 (parsed CSV row `2.C`; workbook Table2(I).A-H) | yes (0.00%) |
| EDGAR 2.C [fossil] | 237,417.5 | 237,417.5 (IEA_EDGAR_CO2_1970_2025.xlsx, sheet "IPCC 2006", CHN 2.C, Y_2021) | yes |
| CT iron-and-steel + aluminum | 1,926,558.0 | 1,926,557.9 = 1,730,324.6 + 196,233.4 (raw API responses in `indep/cache/ctrace/v5.13.0`, `/rankings/countries?gas=co2&start=2021&subsectors=...`) | yes |
| CRT T01 = 1 + 2 + 5.C | 11,628,009.3 | 10,095,043.2 + 1,523,983.3 + 8,982.7 = 11,628,009.3 | yes |
| EDGAR T01 | 12,515,117.8 | all fossil codes 12,561,431.6 − 3.C.2 (3,758.9) − 3.C.3 (14,174.9) − 5.B (28,380.0) = 12,515,117.8 | yes |
| CT T01 | 13,319,159.8 | 13,319,159.7 | yes |
| GCB T01 | 11,304,717 | 11,304.717 Mt (GCB2026v11_MtCO2_flat.csv, China 2021) | yes |

The arithmetic is correct. **Pipeline issues found:**
1. **Boundary bug for I06 / Climate TRACE (the cause of the 10.7x).** `compare.py` takes the CRT side from the group-level `crt_codes` (`2.C`) for every dataset. The CT row of the crosswalk (crosswalk.csv line 60) maps `iron-and-steel + aluminum`. Its own caveat says CT iron-and-steel = 1.A.2.a + 2.C.1 and aluminum = 1.A.2.b + 2.C.3, so the CRT side must include 1.A.2.a and 1.A.2.b. `eval_crt` has no per-dataset CRT expression, so the comparison sets combustion plus process emissions (CT) against process emissions only (CRT). Fix: add a per-row CRT-code override to crosswalk.csv and use it in `compare.py`, or move this row to a separate group ("iron & steel + aluminium, combustion + process").
2. **Boundary bug for T01 / Climate TRACE (affects the T01 check).** The CT expression "all sectors except forestry-and-land-use, international ..." keeps `agriculture/other-agricultural-soil-emissions`. CT defines that CO2 as FAOSTAT *drained organic soils* (a LULUCF item in CRT) + EDGAR liming + urea (CRT 3.G/3.H). See CT methodology, `2-Cross-Cutting/other-sectors` README, Table S2 "Other Agricultural Soil Emissions" and Table S3 (3.D.1.f, 3.G, 3.H). For CHN 2021 this adds 19.8 Mt CO2 that is outside the CRT side `1 + 2 + 5.C`. The bug is small for China and larger for Russia (61 Mt).
3. **Independence label for GCB CHN.** The crosswalk calls it "independent elsewhere", but GCB China cement for 2021 is 802.485 Mt. That equals CRT 2.A.1 (802,485 kt) exactly, and 2020 also matches (828.710). GCP-CEM therefore uses China's official cement figure, so GCB-CHN is *partial* for cement. Energy (CDIAC) stays independent.

## Step 2: attribution

### 2a. Climate TRACE 10.7x: DEFINITIONAL/ALLOCATION (explains 100%; it is a pipeline artefact)
On CT's documented boundary (CT iron-and-steel README, metadata table line ~443: "2.C.1 Iron and steel production and 1.A.2.a Iron and steel (fuel combustion)"):

| boundary (Mt CO2, 2021) | CRT | CT | CT/CRT |
|---|---|---|---|
| iron & steel + aluminium: 1.A.2.a + 2.C.1 + 1.A.2.b + 2.C.3 | 1,523.2 + 65.5 + 314.9 + 54.3 = **1,957.9** | **1,926.6** | **0.98** |
| iron & steel only: 1.A.2.a + 2.C.1 | 1,588.7 | 1,730.3 | 1.09 |
| iron & steel + coke ovens: 1.A.2.a + 2.C.1 + 1.A.1.c | 1,754.2 | 1,730.3 | 0.99 |

- CT steel uses the IPCC Tier 1 factor of 1.9 t CO2/t for BF-BOF outside the EU and US. It includes coke ovens and sinter (the "blast furnace group"), and it excludes off-gas captive power, which CT counts as indirect (CT steel README, s2.2 and lines ~99-101, 153, 181).
- China reports autoproducer and off-gas use inside 1.A.2.a. CT/CRT therefore falls between 0.99 and 1.09 depending on where coke-oven and off-gas emissions sit. That is within CT's stated ±13-20% uncertainty for direct emissions.
- 1.A.2.b covers all non-ferrous metals, not only aluminium, which slightly overstates the CRT side of the aluminium comparison.
- **No discrepancy remains.**

### 2b. EDGAR 1.3x (+58 Mt): DEFINITIONAL/ALLOCATION (reductant and coke allocation)
- **What China's 2.C.1 contains.** Workbook Table2(I).A-H row 46 shows China's 2.C.1 is *sinter only*: activity 868,568 kt sinter, IEF 0.0754 t/t, 65,490 kt. Rows 2.C.1.a-c (steel, pig iron, DRI) are blank. Coke and coal used as blast-furnace reductant are therefore reported as fuel combustion in 1.A.2.a (1,490 Mt of the 1,523 Mt there is solid fuel; Table1.A(a)s2). The implied 2.C.1 factor, 65.5 Mt / ~1,033 Mt crude steel (worldsteel 2021, external figure, not re-fetched) ≈ 0.06 t/t, is far below the IPCC Tier 1 2.C.1 factor that would include the reductant. That is consistent with this allocation and is not a unit error. The time series is also smooth: 2.C.1 was 67.0 Mt in 2020 and 65.5 Mt in 2021.
- **What EDGAR does.** IEA-EDGAR puts part of the reductant and transformation CO2 in 2.C and 1.B.1 (EDGAR 1.B.1 = 360.4 Mt for CHN 2021), and autoproducer power in 1.A.1.a.
- **Reallocation-invariant comparison.** Use 1.A.1.b+c + 1.A.2 + 1.B + 2.C: CRT 4,138.5 Mt vs EDGAR 3,548.9 Mt, so **EDGAR is 590 Mt lower** on that boundary. The +58 Mt in 2.C is fully explained by allocation. There is no evidence that the inventory under-counts metal-industry CO2.
- **Notation keys.** China reports CO2 from 1.B (fugitive, including solid fuel transformation) as NE (Table 9, rows 10-39). The coke-oven combustion it does estimate sits in 1.A.1.c (165.5 Mt). So EDGAR's 1.B.1 does not show a missing source either.

### 2c. T01 fossil CO2 total: do differences remain after reallocation? Yes for EDGAR and CT, no for GCB
Sector decomposition (`/tmp/ghg-verify/CHN-I06/decomp_CHN.txt`, Mt CO2):

| block | CRT | EDGAR | EDGAR − CRT |
|---|---|---|---|
| power + all industry/energy-industry + 1.B + 2.C (reallocation-invariant: autoproducers, coke, reductant) | 8,676.9 | 9,492.0 | **+815.1 (+9.4%)** |
| domestic transport 1.A.3 | 991.3 | 1,099.4 | +108.1 (road +80) |
| buildings 1.A.4 + 1.A.5 | 606.3 | 591.2 | −15.1 |
| IPPU excl. 2.C | 1,344.6 | 1,305.4 | −39.1 (lime +44, 2.B −111, cement −7) |
| waste incineration | 9.0 | 18.0 | +9.0 |
| **T01** | **11,628.0** | **12,515.1** | **+887.1 (+7.6%)** |

The sector-level swings net out: 1.A.1.a +1,405, 1.A.2 −595, 1.A.1.b/c −413, 1.B.1 +360. The aggregate residual is concentrated in fuel combustion (1.A + 1.B: +859 Mt, +8.5%).

Attribution of the T01 residual (low confidence; most of it is not resolvable with the data available here):
- **The inventory is internally consistent.** In China's own reference approach (Table1.A(c)), RA CO2 is 10,219.6 Mt vs sectoral 10,095.0 Mt (+1.2%). Solid fuels are +3.0%, liquids −5.3%, gas +1.5%. At most about 125 Mt of the gap could come from the inventory's own supply-versus-demand difference.
- **EMISSION-FACTOR/NCV and ACTIVITY-DATA between the IEA balance and the inventory's (NBS-based) data are the likely cause, but not quantified.** Coal in power has an IEF of 96.2 t/TJ (Table1.A(a)s1 row 26), close to the IPCC default for sub-bituminous coal. So the per-TJ factor is not the obvious lever. The difference is more likely in coal energy content (physical tonnes converted to TJ) and in IEA versus NBS fuel quantities. Liu et al. 2015 (Nature 524:335; cited from memory, not re-read) found a similar EDGAR-over-China gap caused by coal quality.
- **Reporting anomaly (not an emissions error).** The liquid-fuel activity column in Table1.A(a)s1 row 11 is 39,224 PJ with an IEF of 42.5 t/TJ. That factor is implausible for oil products (IPCC defaults are about 69-77). The reference approach gives 21,759 PJ (−44.5%), while liquid CO2 agrees within 5%. Activity data are therefore inconsistent with emissions for liquids. Likely causes are aggregation or inclusion of non-energy and feedstock quantities in the AD column. This does not change the CO2 total.
- **The independent comparators bracket the inventory.**
  - GCB (CDIAC from UN energy statistics, independent for energy) is **−2.8%**.
  - EDGAR is **+7.6%**.
  - CT is +14.5%, or +14.4% after removing the 19.8 Mt of agricultural-soil CO2 (pipeline issue 2). CT is EDGAR-floored: CT power = electricity-generation 4,885.7 + EDGAR-residual other-energy-use 1,049.5 = 5,935 ≈ EDGAR 1.A.1.a 5,943. So CT is not a second independent line for T01.
  - The two independent energy datasets disagree in sign and span about 10%, and the CRT lies between them. That does **not** support under-reporting.

## Confidence
- I06 refuted (CT boundary artefact; EDGAR is a reallocation): **high**. It rests on CRT Table2(I).A-H, CT's documented boundary, and an exact recomputation.
- The T01 residual is real in the EDGAR comparison, but its attribution to EF/NCV and IEA-vs-NBS activity data is **low** confidence.

## What would change the conclusion
- Fuel-level IEA-EDGAR data for China (not in the public file), compared with CRT Table1.A(a) TJ by fuel. A large coal-TJ difference would confirm activity data; similar TJ with higher CO2 would point to EF/NCV.
- China's BTR1 NID, chapter on energy and IPPU 2.C. Its text was not readable here: unfccc.int is behind Incapsula, and no mirror was found. It would confirm the reductant allocation in its own words.
- If CT's China steel production (satellite-calibrated to national statistics) were found to be well below the ~1,033 Mt of 2021 crude steel, the near-agreement in 2a would be partly coincidental.

## Plain-language summary
The pipeline flagged China's metal-industry CO2 as 10.7 times lower than Climate TRACE and 1.3 times lower than EDGAR. That is a comparison of different things. China reports coal and coke burned in blast furnaces as "fuel combustion in the iron and steel industry", not as "metal industry process" emissions. Its process category holds only sinter-plant emissions (65 Mt). Climate TRACE's steel and aluminium figures include the fuel combustion. When China's combustion and process emissions for steel and aluminium are added together (1,958 Mt), Climate TRACE (1,927 Mt) agrees within 2%. EDGAR splits the same emissions differently again, and on a common boundary it is lower than China's figure. For China's total fossil CO2, EDGAR is 7.6% higher than the inventory, but the Global Carbon Budget's independent energy-based estimate is 2.8% lower. The inventory sits between two independent estimates, so this is a difference in methods and data, not evidence that China under-reports.

## Files
- Scratch and recomputation scripts: `/tmp/ghg-verify/CHN-I06/`. Contents: `chn_co2_total.txt`, `ct_raw_chn_rus.csv`, `ct_subsectors.txt`, `decomp_CHN.txt`, `dump.txt` (CRT workbook tables 2(I).A-H, 1.A(c), 1.B.1, 9).
- Sources: [China BTR1 (unfccc.int, not fetchable here)](https://unfccc.int/sites/default/files/resource/The%20People%E2%80%99s%20Republic%20of%20China%20First%20Biennial%20Transparency%20Report%20on%20Climate%20Change.pdf); press figure "steel smelting 65.5 Mt" consistent with 2.C.1: [The Standard](https://www.thestandard.com.hk/china/article/224773/China-says-greenhouse-gas-emissions-hit-13-billion-tons-in-2021).
