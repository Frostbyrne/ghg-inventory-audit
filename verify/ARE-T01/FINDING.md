# ARE-T01: United Arab Emirates 2022, fossil CO2 (T01: CRT 1 + 2 + 5.C)

Verified 2026-12-07. Scratch and scripts: `/tmp/ghg-verify/ARE-T01/` (`decomp.py`, `edgar_dump.py`, `ct_dump.py`, `btr.txt`, `crt2022_tables.txt`).

## 1. Recomputation from raw files

| Series | Pipeline (gaps.csv), kt CO2 | Recomputed, kt CO2 | Reproduced? | Ratio to CRT |
|---|---|---|---|---|
| CRT (PRIMAP `ARE_CRT1_V0.0`, raw `MD5E-s234083--61b11cbc...csv`): 1 = 162,087.10, 2 = 21,568.40, 5.C = 26.08 | 183,681.58 | 183,681.58 | yes (0.00%) | 1.000 |
| GCB2026v11 `Total`, ARE 2022 (flat CSV) | 213,149.35 | 213,149.35 | yes | 1.160 |
| EDGAR_2026 IEA_EDGAR_CO2, sheet `IPCC 2006`, all ARE rows (no 5.B or 3.C rows exist) = TOTALS BY COUNTRY | 194,721.52 | 194,721.51 | yes | 1.060 |
| Climate TRACE v5.13.0, all subsectors except forestry-and-land-use, international aviation/shipping (raw API cache) | 270,760.46 | 270,760.46 | yes | 1.474 |

There is no pipeline bug. Checks on vintage and boundary:
- GCB extrapolates only Y-2 and Y-1 (2024, 2025) for non-Annex I countries (GCB note s2.2.32), so 2022 is CDIAC-FF data built on UN energy statistics, not an extrapolation.
- The ARE CRT is non-Annex I, so GCB is not NGHGI-sourced here and counts as independent of the CRT emissions.
- The workbook labels itself `ARE-CRT-2024-V0.1`, while PRIMAP names the file V0.0. This is the only UAE CRT submission.

## 2. Attribution

### 2a. GCB (+29.5 Mt, +16%): mostly ACTIVITY-DATA incompleteness in the sectoral approach, which the Party acknowledges. A smaller share is an apparent-consumption issue on the independent side.

**Key evidence: the UAE's own reference approach reproduces the GCB level.** BTR1 submission document (`UAE's_First_BTR_-_Submission_Document.pdf`, PRIMAP key `MD5E-s9699754--2154e99f...pdf`), s2.1, printed pp. 37-39 (PDF pp. 41-43), Table 15:
- The Party compared its 2021 sectoral approach (SA) with a reference approach (RA) built from UNStats energy statistics.
- RA total CO2 = 201.5 Mt vs SA 167.4 Mt, a difference of **+20.3%**.
- By fuel: liquids **+69.5%** (RA 64.2 vs SA 37.9 Mt), gas +4.6% (126.8 vs 121.2), solids +28.8% (10.3 vs 8.0).
- GCB 2021 (CDIAC-FF, also built on UNStats) is oil 62.3 / gas 124.6 / coal 10.1 Mt. That is within about 2-3% of the Party's own RA for each fuel.
- So the CRT-vs-GCB gap is essentially the RA-SA gap that the Party itself reports. The CRT does not carry the RA: Table 1.A(b) and 1.A(d) in the 2022 workbook are all "NE", and Table 1.A(c) shows -100%.

Decomposition of the 2022 GCB-minus-CRT gap. CRT fossil IPPU is mapped onto GCB fuel columns: 2.C.3 and 2.D go to oil; 2.B and 2.C.1 go to gas.

| Component | GCB − CRT (Mt) | Attribution |
|---|---|---|
| Oil | **+24.8** | ACTIVITY-DATA in the CRT (see below), about 15 Mt corroborated by EDGAR/IEA. The remaining ~10 Mt is unresolved: either more SA incompleteness or an apparent-consumption artefact in UNStats for a re-export and bunkering hub (GCB note s2.2.24 documents the same failure mode for Singapore). |
| Gas | **+12.1** | Not corroborated by EDGAR: EDGAR 1.A.1+1.A.2 is 3.0 Mt *below* the CRT. Most likely an INDEPENDENT-DATASET issue (apparent consumption / non-energy-use netting in UNStats/CDIAC). Confidence low. |
| Flaring | +1.5 | DEFINITIONAL/ALLOCATION, possibly partly coverage. See below. |
| Cement | −5.8 | The CRT is *higher*. CRT 2.A.1 = 11.2 Mt is built from plant-level clinker data, 23.76 Mt clinker (BTR Table 29, printed p.65; IEF 0.47 t CO2/t clinker). GCB (5.4) and EDGAR (6.0) are lower, probably because the UAE exports clinker. This is an independent-dataset activity issue that offsets the gap. |
| Coal | −2.5 | Small. GCB coal falls from 10.1 (2021) to 3.9 (2022), while CRT solids are 6.4. |
| CRT items with no GCB column (2.A other, 1.A other fossil, 5.C) | −0.7 | — |
| **Sum** | **+29.5** | Matches the gap. |

**Evidence that the CRT sectoral approach is incomplete for liquid fuels.** All from the BTR1 text:
- s2.1, printed p.38: the Party states the "areas not captured under the sectoral approach include domestic aviation and navigation and ... diesel consumption (except road transportation) by other entities, which may have been unintentionally disregarded".
- s2.6.2, printed p.55: road-transport cross-checks found "a notable discrepancy between the diesel values, suggesting that diesel emissions may not have been fully accounted for and that the country's diesel consumption statistics may be underestimated". The CRT has only 3.08 Mt CO2 of road diesel (1.A.3.b DieselOil).
- s2.5, printed p.46: 1.A.2.d, 1.A.2.e and 1.A.2.g.i-v (including construction) are reported NE. 1.A.3.d navigation and 1.A.3.e.i pipelines are NE (s2.6, printed p.51).
- s2.7.1, printed p.56: 1.A.4 activity data are "total fuel mass ... without specifying fuel type". They are scaled by population/GDP proxies, with an assumed 70/30 diesel/LPG split.
- EDGAR (IEA statistics) sees the same pattern: 1.A.3 is +5.3 Mt vs the CRT (including civil aviation +1.2) and 1.A.4 is +9.9 Mt. That makes **+15.3 Mt in liquid end-use sectors**.
- Whether the NE categories breach the MPG para 32 significance thresholds was not tested.

### 2b. EDGAR (+11.0 Mt, +6.0%): offsetting allocation differences plus the same liquid-fuel coverage gap

| EDGAR − CRT (Mt) | Value | Reading |
|---|---|---|
| 1.A.1.a | −5.6 | ALLOCATION: autoproducers and desalination are allocated differently. |
| 1.A.1.b+c | −22.0 | ALLOCATION: the CRT puts the largest O&G operator's combustion *and* fugitive emissions in 1.A.1.b (BTR printed p.44 and p.58). IEA/EDGAR puts most O&G own use in 1.A.2. |
| 1.A.2 | +24.6 | Same as above, opposite sign. 1.A.1 + 1.A.2 together is −3.0. |
| 1.A.3 | +5.3 | ACTIVITY-DATA (diesel, aviation). |
| 1.A.4 | +9.9 | ACTIVITY-DATA (1.A.4 is proxy-based). |
| 1.B | +2.2 | ALLOCATION: CRT flaring is mostly inside 1.A.1.b. The BTR (printed p.59) says "Flared gas provided has been assumed to be CH4", so CRT 1.B.2.c CO2 is only 0.07 Mt. |
| 2.A | −4.9 | Clinker, as above (the CRT is higher). |
| 2.B / 2.C / 2.D | +3.3 / −1.9 / +0.1 | EF/allocation (ammonia/urea netting, aluminium anode). |

Net: about +15 Mt of liquid-fuel ACTIVITY-DATA, partly offset by cement (−4.9). The total gap (+6%) is within the ±8% band for fossil CO2 (method.md s3) but sits at the top of what the literature expects.

### 2c. Climate TRACE (+87.1 Mt, +47%): INDEPENDENT-DATASET ISSUE. Not corroborated, and probably partly double counting.
- **Where CT's excess sits:**
  - CT fossil-fuel-operations is 75.4 Mt: OPGEE production 44.2, transport 21.1, refining 10.1. That is +51.0 vs CRT 1.A.1.b+1.B.
  - CT manufacturing is 102.4 Mt (+51.6 vs CRT 1.A.2+2). Within it, other-manufacturing alone is 76.0 Mt.
  - Together: **CT 177.9 Mt vs EDGAR 76.7 vs CRT 75.3**. The CRT and EDGAR agree within 2% on this combined block.
- **Where CT is at or below the CRT:** CT power matches (66.8 vs CRT 71.1 vs EDGAR 65.5). CT is *below* the CRT in transport (−5.1) and buildings (−6.1).
- **Likely mechanism:**
  - CT other-manufacturing is a CEDS-derived residual: CEDS 1A2g "other" combustion plus EDGAR 2.D (CT `2-Cross-Cutting__other-sectors__README.md`, "Example 3: Other Manufacturing").
  - CEDS/IEA place UAE O&G own-use gas in industry (compare EDGAR 1.A.2 = 53.9 Mt).
  - OPGEE also counts upstream combustion. The same own-use gas therefore very likely appears twice in CT.
  - This is a plausible-mechanism inference. CEDS raw data were not inspected.
- CT's total is EDGAR-floored and only partly independent (INDEPENDENCE.md s4), so it is not a second line of evidence for any gap.

### Not supported
**PLAUSIBLE UNDER-REPORTING** is not asserted. The gap is explained by coverage gaps that the Party documents, plus differences between energy-statistics datasets. Two caveats:
- The GCB and RA lines are not independent of each other: both rest on UNStats.
- EDGAR rests on IEA data, which for the UAE also derive from national submissions.

## 3. Confidence
- Step 1 (reproduction): **high**.
- GCB/EDGAR gap is mostly SA coverage of liquid fuels (activity data): **medium-high**. The Party's own RA, its own text and the EDGAR sector pattern all point the same way. The size of the true missing CO2 (somewhere between ~15 and ~25 Mt) is uncertain.
- GCB gas +12 Mt is an independent-dataset artefact: **low-medium**.
- CT gap is a CT dataset issue: **medium**. It is clearly not corroborated. The double-count mechanism is inferred, not proven.

## 4. What would change the conclusion
- A UAE energy balance for 2022 (the BTR says the latest comprehensive one is from 2015) showing diesel/gasoil demand. If total domestic liquid-fuel CO2 is ~60+ Mt, the whole oil gap is SA incompleteness; if ~45 Mt, about half of it is an RA/UNStats artefact.
- UN/IEA marine-bunker figures for the UAE. The CRT memo item is only 3.2 PJ (0.25 Mt CO2; CRT Table 1.D), estimated from a trade proxy (BTR s2.2.2, printed p.40) even though Fujairah is a major bunkering hub. Bunker misclassification in either dataset could move liquids by tens of Mt.
- CEDS v_2025_03_18 ARE 1A2g values, to confirm or refute the CT overlap with OPGEE.
- A BTR2 recalculation adding NE categories (construction, off-road, navigation) would close the gap from the inventory side.

## 5. Plain-language summary
The UAE's first transparency report puts 2022 fossil CO2 at 184 Mt. The Global Carbon Budget says 213 Mt and EDGAR says 195 Mt. We reproduced all of these numbers exactly from the raw files. The UAE's own report, using UN energy statistics, explains most of the difference with GCB: its fuel-by-sector method found about 20% less CO2 than a simple "fuel supplied to the country" calculation. The report says this is because some fuel uses, mainly diesel outside road transport, construction, boats and domestic flights, were not yet captured, and it flags road diesel as probably undercounted. EDGAR shows the same pattern in transport and in commercial and residential fuel use. So the inventory is very likely incomplete for oil products, by roughly 15-25 Mt. The UAE has said so and plans to fix it, which is different from deliberate under-reporting. Part of the GCB difference, mainly natural gas, may instead come from the UN statistics themselves. Climate TRACE's much higher figure (271 Mt) is not credible here: it exceeds both the inventory and EDGAR only in oil-and-gas operations and "other manufacturing", most likely because it counts the same gas burned at oil and gas facilities twice.
