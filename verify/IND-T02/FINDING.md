# IND-T02: India 2022 national CH4 total (excl. LULUCF). CRT vs EDGAR_2026_GHG and Climate TRACE v5.13.0

Status: verified 2026-12-07. Scratch and scripts: `/tmp/ghg-verify/IND-T02/` (`decomp.py`, `tier1_enteric.py`, `scripts/*.py`).
All values are in kt CH4 (= Gg), compared in mass (method.md R1).

## 1. Numbers: pipeline vs independent recomputation

| quantity | pipeline (`gaps.csv`) | recomputed from raw | match |
|---|---|---|---|
| CRT 1+2+3+5, 2022 | 18,991.89 | 18,991.89 (1 = 1,476.29; 2 = 36.89; 3 = 14,702.78; 5 = 2,775.93) | yes (0.00%) |
| EDGAR_2026 total CH4 minus 5.B fossil fires | 29,013.38 | 29,013.38 (all 31 IND rows = 29,058.38, minus 5.B 45.00) | yes (0.00%) |
| Climate TRACE, all sectors except forestry-and-land-use and international transport | 27,693.82 | 27,693.8 (sum of 37 subsectors) | yes (0.00%) |
| ratio EDGAR/CRT, CT/CRT | 1.528, 1.458 | 1.528, 1.458 | yes |

Sources used for the recomputation:
- CRT: PRIMAP-parsed `IND_CRT1_V0.0.csv`, annex key `MD5E-s303641--6714b0c668dfa9a5608a8f4df549c222` (md5 re-verified), entity CH4, class Total, column 2022. These values were cross-checked against the original BTR1 workbook `BTR1_CRT_2022_All Sectors_INDIA.xlsx` (Summary1: national total 19,036.66 incl. LULUCF, sector 4 = 44.77).
- EDGAR: `EDGAR_CH4_1970_2025.xlsx`, sheet `IPCC 2006`, Country_code_A3 = IND, Y_2022.
- Climate TRACE: 37 cached `/v7/rankings/countries?gas=ch4&start=2022&end=2022&subsectors=*` responses, country = IND. `water-reservoirs` (966 kt, forestry-and-land-use) and international aviation and shipping were excluded.

**Pipeline verdict:** reproduced exactly, and I found no pipeline bug for this group. Two notes for the crosswalk (they are not computation errors):
- **EDGAR 4.A (solid waste disposal) for India equals the CRT value exactly: 982.975 = 982.975.** EDGAR has adopted India's own inventory number. For IND, W01 should be labelled **not-independent**, not "partial".
- The CT total contains EDGAR-derived parts. Residential and other onsite fuel use (1,382 kt) is EDGAR redistributed by floor area, and `other-solid-fuels` (967 kt) is an EDGAR 1.B.1 residual (INDEPENDENCE.md s4). About 2,350 kt of the CT-minus-CRT gap is therefore not independent of EDGAR.

## 2. Sector decomposition of the gap (2022, kt CH4)

| group | CRT | EDGAR | EDGAR−CRT | share of EDGAR gap | CT | CT−CRT | share of CT gap |
|---|---|---|---|---|---|---|---|
| 3.A enteric fermentation | 10,720.4 | 14,625.5 | **+3,905.2** | 39% | 12,882.5 | +2,162.2 | 25% |
|   cattle (3.A.1) | 6,024.8 | – | – | – | 5,563.6 | **−461.2** | – |
|   buffalo, sheep, goats, other | 4,695.5 | – | – | – | 7,318.9 (FAOSTAT) | +2,623.4 | 30% |
| 5.D wastewater | 1,785.5 | 3,460.0 | **+1,674.5** | 17% | 3,942.6 | +2,157.1 | 25% |
|   5.D.1 domestic | 780.6 | – | – | – | 3,753.6 | **+2,973.0** | 34% |
|   5.D.2 industrial | 1,004.9 | – | – | – | 189.1 | −815.8 | −9% |
| 1.B.1 solid fuels (coal mining) | 930.9 | 2,511.3 | **+1,580.4** | 16% | 2,372.0 | +1,441.1 | 17% |
| 1.A fuel combustion | 131.5 | 1,686.2 | **+1,554.7** | 16% | 1,501.3 | +1,369.9 | 16% |
|   of which 1.A.4 | 3.2 | 1,378.8 | +1,375.5 | 14% | 1,346.6 | +1,343.4 | 15% |
| 3.B manure management | 185.6 | 1,250.8 | **+1,065.2** | 11% | 879.1 | +693.5 | 8% |
| 3.C rice | 3,497.1 | 3,613.7 | +116.6 | 1% | 4,365.8 | +868.7 | 10% |
| 3.F field burning | 299.7 | 394.7 | +95.0 | 1% | 158.6 | −141.1 | −2% |
| 1.B.2 oil and gas | 413.9 | 423.4 | +9.4 | 0% | 893.5 | +479.5 | 6% |
| 5.A solid waste disposal | 983.0 | 983.0 | 0.0 | 0% | 645.3 | −337.6 | −4% |
| 5.B, 5.C, EDGAR 4.E, 2 IPPU | 44.4 | 65.0 | +20.6 | 0% | 53.1 | +8.7 | 0% |
| **total** | **18,991.9** | **29,013.4** | **+10,021.5** | 100% | **27,693.8** | **+8,701.9** | 100% |

Rows are mapped as in crosswalk.csv. The CT 1.A row also contains CT manufacturing and transport subsectors. The full output is produced by `/tmp/ghg-verify/IND-T02/decomp.py`.

## 3. Attribution

### 3.1 Enteric fermentation (+3,905 kt vs EDGAR, 39% of the gap): EMISSION-FACTOR/TIER. Confidence: high.
- India uses Tier 2 with country-specific gross energy (GE) and Ym values (CRT Table3.A, 2022):
  - cattle: Ym 5.39%, implied EF 31.2 kg/head/yr;
  - buffalo: Ym 5.76%, implied EF 33.2 kg/head (mature dairy buffalo 49.0; growing buffalo, 48% of the herd, 17.9).
  - IPCC 2006 default Ym is 6.5% ± 1.0.
- The IPCC 2006 Tier 1 EFs (Vol.4 Ch.10, Tables 10.10/10.11: dairy cattle 58 and other cattle 27 for the Indian subcontinent; buffalo 55; sheep and goats 5), multiplied by India's **own** CRT populations (cattle 193.2 M, buffalo 110.3 M, goats 154.8 M, sheep 78.2 M), give **14,873 kt**. That is within 1.7% of EDGAR's 14,626 kt (`tier1_enteric.py`).
- So the whole EDGAR enteric gap is the Tier 1 vs Tier 2 EF choice. Livestock numbers do not explain it, because they agree. Split by animal type, the Tier 1 minus CRT difference is:
  - buffalo +2,409 kt (62%)
  - cattle +1,580 kt (40%)
  - sheep and goats +164 kt
- Climate TRACE gives the same picture:
  - Its **modelled** cattle subsectors (IPCC 2019 Tier 2) are **8% below** India's cattle value (5,564 vs 6,025).
  - All of CT's enteric excess sits in `enteric-fermentation-other`. That subsector is FAOSTAT Tier 1 for non-cattle animals (7,319 kt), which matches Tier 1 × CRT populations for non-cattle (7,268 kt).
- The one independent Tier 2 comparator therefore supports India's cattle number. The remaining question is buffalo: India's 33 kg/head vs the 55 kg/head default.
- India's Ym and GE values are documented and cited in the NID (BTR1 NID ch.5, Enteric Fermentation, around p.254), so this is a method difference, not an error.

### 3.2 Domestic wastewater (5.D.1; +2,973 kt vs CT, 34% of the CT gap): EF/pathway difference plus an internal inconsistency in the CRT. Confidence that the CRT activity data are inconsistent: high. Confidence in how much of the gap this explains: low.
- CRT Table5.D (2022) reports domestic total organic waste (TOW) = **913 kt BOD/yr** for a population of 1,375.6 M, which is 0.66 kg BOD/person/yr. The NID (Table 7.10, p.348, and the text just before it) says BOD = **41 g/person/day**. That implies 41 × 365 × 1,375.586 M = **20,586 kt BOD/yr**, about 22.5 times more.
- The reported gross emission of 867.34 kt with Bo = 0.6 needs TOW × MCF_w = 1,446 kt.
  - With TOW = 913 this gives MCF_w = 1.58, which is physically impossible (MCF ≤ 1). The CRT implied EF of 0.95 kg CH4/kg BOD also exceeds Bo = 0.6.
  - With TOW = 20,586 it gives MCF_w = 0.070.
- An MCF_w of 0.07 is hard to reconcile with the NID's statement that septic tanks (MCF 0.5) are "used ... in most households" and that the IPCC Table 6.5 default pathways are used (NID p.347).
- So either the TOW figure in the CRT is wrong (a transcription or unit error), or the pathway/MCF weighting is wrong. If MCF_w were 0.2–0.3, emissions would be roughly 2,500–3,700 kt, which is the CT range.
- **Classified as TRANSCRIPTION/REPORTING ERROR (activity data, certain) plus EF/pathway difference (magnitude uncertain).** The 10% recovery (86.7 kt) that India applies is minor.
- Industrial wastewater goes the other way: CT is 816 kt *below* the CRT. Note that the CRT reports 1,207 kt of CH4 "flared/recovered" from industrial wastewater against 1,005 kt net emitted (Table5.D). That recovery figure deserves its own check.

### 3.3 Coal mining (1.B.1; +1,580 kt vs EDGAR, 16%): EMISSION-FACTOR/TIER. Confidence: medium.
- India's implied EFs (CRT Table1.B.1):
  - underground 4.39 kg/t, i.e. about 5.3 m³/t mining + 1.25 m³/t post-mining, weighted by DGMS gassiness class (NID Table 3.27, p.92);
  - surface 0.89 kg/t (1.18 + 0.15 m³/t).
- The surface EF equals the IPCC Tier 1 average. The underground EF is well below the IPCC Tier 1 low value of 10 m³/t.
- IPCC Tier 1 averages applied to India's production (34.4 Mt underground, 874.9 Mt surface) give about 1,235 kt, or +304 kt vs the CRT, all from underground mines.
- EDGAR's 2,372 kt fossil implies about 2.6 kg/t overall, more than Tier 1 average. That EF basis is not documented in the files at hand.
- EDGAR also has 139 kt of 1.B.1 "bio" CH4 (probably charcoal production), which India reports as NO (CRT Table1.B.1, 1.B.1.b.i). That part is DEFINITIONAL/coverage.
- CT's modelled `coal-mining` (GEM mines) is 1,405 kt, +474 kt vs CRT, which is close to Tier 1 average. The other 967 kt of CT 1.B.1 is the EDGAR residual and carries no independent weight.
- India's NID notes that DGMS gassiness-class production data were discontinued after 2016 (p.92). How 2020–2022 production is allocated to gassiness classes is therefore an open activity-data question.

### 3.4 Fuel combustion, mainly residential biomass (1.A; +1,555 kt vs EDGAR, 16%). Three separate causes:
- **(a) TRANSCRIPTION/REPORTING (omission): about 240 kt. Confidence: high.**
  - India's BUR-4 (2020 inventory; PRIMAP `India_BUR4_2020_inventory.csv`, annex `MD5E-s5211--bbadfc27…`) reports a line "1.A.4.d Biomass burnt for energy" with **238.07 kt CH4** and 31.75 kt N2O.
  - The BTR1 CRT for the **same year 2020** reports 1.A.4 CH4 = 3.06 kt. All residential and commercial "Biomass" rows are NO (CRT Table1.A(a)s4, 2022). The 1.A.1 biomass rows are NE (NID p.49).
  - Agriculture and waste CH4 for 2020 are identical between BUR-4 and BTR1 (3.A 10,601.54; 5.A 911.53; 5.D 1,808.63). The NID says "no recalculations have been performed" (e.g. p.85).
  - The BUR-4 vs BTR1 differences for 2020 are 1.A +240.3 kt and 2 +194.1 kt (BUR-4 "2.H.1 Pulp & paper" 199 kt CH4 vs BTR1 2.H = 0). Together they explain the whole difference in 2020 national CH4 (18,770.7 vs 18,336.3 excl. LULUCF).
  - The biomass activity is still in the BTR1, but only as a memo item. **1.D.3 CO2 from biomass = 805,332 kt (2022) and 797,908 kt (2020), identical to BUR-4.** The sectoral 1.A tables contain only 109,657 TJ of biomass (7,753 kt CO2), so the memo item is not supported by any sectoral activity data.
  - This looks like a category that was lost when the BUR format was converted to CRT. It is not a methodological choice. The 2022 value is not reported; about 240 kt assumes the 2020 value. The pulp & paper CH4 (about 199 kt, in IPPU) appears to have been dropped the same way, but EDGAR has no matching 2.H line, so it does not enter this gap.
- **(b) EMISSION-FACTOR: about 60 kt.** Residential and commercial coal (312,860 TJ) uses an IEF of **1 kg CH4/TJ** (Table1.A(a)s4). The IPCC 2006 Vol.2 defaults are 300 kg/TJ for residential coal (Table 2.5) and 10 kg/TJ for commercial coal (Table 2.4). This alone gives about +60 kt.
- **(c) ACTIVITY-DATA / EMISSION-FACTOR for biomass: the remaining about 1,250 kt.**
  - EDGAR has 1,461 kt of "bio" 1.A CH4, of which residential is 1,329.
  - Even BUR-4's 238 kt would imply about 33 kg CH4/TJ if the memo item's biomass (about 7,100 PJ at 112 tCO2/TJ; my assumption) were the activity. That is about one-ninth of the IPCC residential wood default of 300 kg/TJ.
  - CT residential (1,272 kt) is EDGAR-derived and is not a second confirmation.

### 3.5 Manure management CH4 (3.B; +1,065 kt vs EDGAR, 11%): EMISSION-FACTOR/TIER (manure management system allocation). Confidence: medium-high.
- India's implied EFs are 0.53 kg/head (cattle) and 0.66 kg/head (buffalo). They use Bo = 0.10 and VS 1–3.5 kg/day (CRT Table3.B(a)).
- The CRT allocates **about 45% of mature-dairy-cattle dung (similar for other cattle and buffalo) to "Burned for fuel or as waste"** and about 10% to "Construction" and "Flooring". Under 3.B these have essentially zero methane conversion factor.
- The weighted methane conversion factor is about 1.1% (for mature dairy cattle: 0.665 = 2.38 × 365 × 0.10 × 0.67 × MCF_w).
- EDGAR's 1,251 kt is about 4 kg/head over cattle and buffalo, which is typical of Tier 1 warm-climate defaults.
- Note that the dung moved to "burned for fuel" should then appear as biomass combustion in 1.A.4. That combustion is the omitted category in 3.4(a). So the dung pathway currently has no CH4 in either sector.

### 3.6 Smaller items
- **Rice** (+117 EDGAR, +869 CT): within method uncertainty. CT's rice is satellite-based.
- **O&G** (+480 CT): the known OPGEE excess (crosswalk F02 caveat).
- **SWD** (−338 CT): CT is site-capped; EDGAR is identical to the CRT (see 1).
- **Field burning** (+95 / −141): within method uncertainty.

### 3.7 Independent atmospheric line (context only)
Deng et al. 2022 inversions (raw `Inversions_CH4_v2022.csv`, `ant` re-derived as agrw+fos per run, zeros dropped):
- India anthropogenic CH4 in 2020: median **30.9 Tg** (n=10, EDGAR priors) and **32.8 Tg** (n=13, GAINS priors).
- CRT 2020: 18.3 Tg.

This is consistent with the bottom-up comparators being closer to the atmosphere than the CRT. However, the posteriors depend on the priors, sector attribution comes from the priors, and the inversion years end in 2020 (method.md P13/P14). It is not used here as proof of under-reporting.

## 4. Summary of attribution (share of EDGAR gap of 10,021 kt)

| cause | kt | share | class |
|---|---|---|---|
| Tier 2 country-specific enteric EFs (mainly buffalo) vs Tier 1 | ~3,905 | 39% | EMISSION-FACTOR/TIER |
| Wastewater (domestic TOW/MCF inconsistency; industrial recovery; EDGAR not split) | ~1,675 | 17% | REPORTING ERROR (activity data) + EF, magnitude uncertain |
| Coal mine EFs (underground CS EF below the IPCC low value; EDGAR above Tier 1 avg) + charcoal 139 | ~1,580 | 16% | EF/TIER (+ DEFINITIONAL 139) |
| Biomass combustion: omitted BUR-4 category ~240; residential coal EF ~60; biomass AD/EF ~1,250 | ~1,555 | 16% | REPORTING ERROR (~300) + AD/EF (~1,250) |
| Manure management system allocation (dung burned as fuel, low MCF) | ~1,065 | 11% | EF/TIER |
| Rice, burning, other | ~240 | 2% | within uncertainty |

**Confidence:**
- high that the gap is real and reproduced;
- high for the enteric and residential-omission attributions;
- medium for coal and manure;
- low for how much of the wastewater gap is due to the CRT inconsistency.

**Not concluded:** that India "under-reports" CH4. Most of the gap (enteric, manure, coal: about 6,500 kt, 65%) comes from documented country-specific Tier 2 parameters that are lower than IPCC defaults. Whether those parameters are right is a scientific question that neither EDGAR nor CT can settle. Only about 300 kt (3%) is a clear reporting defect (an omitted category plus a misapplied EF), and the wastewater inconsistency could add an uncertain further amount.

## 5. What would change the conclusion
- Peer-reviewed measurements of Indian buffalo Ym/GE (respiration-chamber or SF6 studies) showing about 33 kg/head is too low would move part of the enteric gap from "method choice" to "likely underestimate". CT's Tier 2 cattle agreeing with India points the other way for cattle.
- India's NID documenting where biomass-combustion CH4/N2O sits in the BTR1 (if it was moved into another category, the omission finding falls). I searched the NID for "biomass", "fuelwood" and "dung cake" and found no such reallocation.
- The domestic-wastewater calculation sheet (TOW, pathway shares, MCF) from India's NID annex or a BTR2 recalculation. A corrected TOW with an unchanged emission would point to a pure activity-data transcription error. Otherwise the emission estimate itself is affected.
- EDGAR's coal-mine CH4 EF documentation for India. If it uses depth-based EFs, the 1.B.1 gap would partly reflect missing Indian gassiness data and not an EDGAR overestimate.
- A BTR2 CRT (when India submits it) restoring 1.A.4 biomass CH4 would confirm 3.4(a).

## 6. Plain-language summary
Our pipeline's numbers are correct: India's inventory reports about 19.0 million tonnes of methane for 2022, while EDGAR and Climate TRACE estimate 29.0 and 27.7. Most of the difference comes from India using its own, lower emission factors for cattle and especially buffalo digestion, for manure and for coal mines, in place of the generic IPCC defaults the independent datasets use. These choices are documented. On cattle, Climate TRACE's more detailed model actually agrees with India, so the difference tells us more about which method is used than about whether the inventory is right. There are also two genuine reporting problems. First, methane from burning wood and dung for household energy, about 240 thousand tonnes in India's previous (2020) report, is missing from the new report, even though the related biomass CO2 is still listed as a memo item. Second, the domestic wastewater table has activity data that cannot be squared with the emissions reported. These problems explain only a few percent of the gap with certainty. The evidence does not support a claim that India deliberately under-reports methane. It does support asking India to restore the biomass-combustion line and to fix its wastewater figures.
