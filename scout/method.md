METHODOLOGY PITFALLS GUIDE: comparing UNFCCC inventories (CRT/CRF) with independent estimates
Role: methodology pitfalls. Date: 2026-12-07. Scratch: /tmp/ghg-scout-methodology/ (only two small PDFs pulled as text: the MPG decision and the GCP fossil CO2 methods note).

== 0. Top rules (apply before computing any gap) ==
R1. Compare per gas in mass units (kt CH4, kt N2O, kt CO2), never in CO2e. Apply GWPs only for display. Most GWP problems disappear this way.
R2. Compare on a common category tree at the lowest level both sources resolve. Report a gap only at a level where both boundaries are documented.
R3. Use the same geography (territory definition), year type (calendar vs fiscal), and submission vintage on both sides. Record the inventory submission date and version for every number.
R4. Check that the "independent" source really is independent. Several reuse inventory data (see P13).
R5. Treat notation keys (NE, IE, NO, NA, C) as metadata, never as zeros (P10).
R6. Check whether the gap is inside the combined uncertainty for that sector before you flag it (Section 3).

== 1. Pitfalls: what each is, how to detect it, how to normalize ==

P1. GWP basis (AR2 / AR4 / AR5 / AR6; fossil vs biogenic CH4)
- Facts:
  - The ETF MPG (decision 18/CMA.1 annex, para 37) requires AR5 100-year GWPs, or values from a later AR if the CMA agrees: https://unfccc.int/sites/default/files/resource/CMA2018_03a02E.pdf
  - Decision 5/CMA.3 (para 25) specifies AR5 WG1 table 8.A.1, "excluding the value for fossil methane". So inventories use a single CH4 value of 28, not the fossil value of 30: https://unfccc.int/sites/default/files/resource/sbsta2022_L25a01E.pdf and https://unfccc.int/sites/default/files/resource/Common_metrics_decision.pdf
  - The EU and its member states have used AR5 since the 2023 submission: https://www.eea.europa.eu/en/analysis/publications/annual-european-union-greenhouse-gas-inventory-2025/eu-nid-2025-1.pdf/@@download/file
  - Banja et al. 2025 (ESSD) say Annex I Parties other than the EU moved from AR4 to AR5 in 2024, and some non-Annex I Parties still use AR2: https://essd.copernicus.org/articles/17/6461/2025/
  - Climate TRACE used AR5 from its launch (September 2021) and switched to AR6 in July 2022. Its dashboard can also show GWP20: https://climatetrace.org/news/feeling-the-heat-global-warming-potentials-and-20-vs-100
  - AR6 GWP100 is 29.8 for fossil CH4 and 27.0 for biogenic CH4; AR5 is 30 (fossil) and 28 (non-fossil): https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf
  - The IPCC AR6 WGIII dataset (built on EDGARv6) used AR6 GWP100: https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_Chapter_02_SupplementaryMaterial.pdf
  - EDGAR_2025_GHG GWP basis: NOT FOUND on the report page (https://edgar.jrc.ec.europa.eu/report_2025). Read the dataset metadata before using EDGAR CO2e.
  - Values used below, taken from the standard AR tables (verify against the GHG Protocol table above): CH4 is 21 / 25 / 28 / 27.0 or 29.8 (AR2 / AR4 / AR5 / AR6). N2O is 310 / 298 / 265 / 273.
- Detect:
  - Divide the reported CO2e by the reported mass for each gas. Every CRT and CRF file carries both.
  - A CH4 gap of about +12% (28/25) or +33% (28/21) that appears suddenly in a CO2e comparison is a GWP artefact.
  - So is an N2O CO2e gap of about −11% (265/298).
  - Read the "Metrics" section of the national inventory document (MPG para 37 requires it to name the AR used).
- Normalize: work in mass, then recompute CO2e on a single basis (AR5, to match the ETF). Never mix CH4 = 27/29.8 split by fossil or biogenic with inventory CO2e.

P2. Sector mapping (CRT/CRF vs IPCC 2006 codes vs EDGAR vs Climate TRACE)
- Facts:
  - CRT keeps the CRF sector numbering: 1 Energy, 2 IPPU, 3 Agriculture, 4 LULUCF, 5 Waste.
  - The 2006 IPCC Guidelines merge agriculture and land into AFOLU (3.A livestock, 3.B land, 3.C aggregate sources) and number Waste as 4. Some CRF agriculture and LULUCF data do not map 1:1, and the 1.A.2 subcategories are optional (PRIMAP-crf, Jeffery et al. 2018): https://essd.copernicus.org/articles/10/1427/2018/essd-10-1427-2018.html
  - Example: EDGAR puts manure management under 3.A.2, while UNFCCC tables put it under 3.B. EDGAR also splits 1.A.5.b and similar categories differently (Banja et al. 2025, link above).
  - Climate TRACE uses ten non-IPCC sectors with about 64 subsectors (power, fossil fuel operations, manufacturing, mineral extraction, transportation, buildings, agriculture, waste, forestry and land use, fluorinated gases): https://climatetrace.org/sectors and https://climatetrace.org/news/climate-trace-data-show-global-greenhouse-gas-emissions-hit-a-new-record-high-in-2025
  - An official Climate TRACE-to-IPCC crosswalk: NOT FOUND. You will have to build one from the per-sector methodology documents (https://climatetrace.org/data).
  - A reference mapping of sector aggregates to IPCC 2006 codes is in the AR6 WGIII Ch.2 SM (link above).
- Detect:
  - Large equal-and-opposite gaps in neighbouring categories (for example 1.A.1 vs 1.A.2, 1.A vs 1.B, 1.A vs 2) mean a reallocation, not a missing source.
  - Totals agree while subcategories disagree.
- Normalize:
  - Keep a versioned crosswalk file (CRT code, IPCC2006 code, EDGAR code, Climate TRACE subsector), with many-to-one flags.
  - Compare at the coarsest node that closes on both sides, such as 1.A + 1.B + 2 fossil CO2, before drilling down.

P3. LULUCF and managed land (Grassi)
- Facts:
  - Inventories report all fluxes on land each country defines as "managed", including indirect effects such as CO2 fertilization. Bookkeeping and global models count only direct human effects.
  - Grassi et al. 2018 (Nature Climate Change) found a gap of about 4 GtCO2/yr, about 3.2 GtCO2/yr of it conceptual: https://ore.exeter.ac.uk/repository/handle/10871/34447 (UNFCCC copy: https://unfccc.int/sites/default/files/resource/323_Reconciling%20global%20estimates%20and%20country%20reporting%20of%20forest%20CO2%20sinks.pdf)
  - Grassi et al. 2023 (ESSD 15:1093) add the DGVM sink on managed forest (−6.4 GtCO2/yr) to bookkeeping-model estimates. The residual gap is then about 0.3 GtCO2/yr globally, and they provide country-level data: https://essd.copernicus.org/articles/15/1093/2023/
  - Climate TRACE forest emissions are gross clearing, not net with sequestration, so they are not directly comparable to inventories (CarbonPlan): https://carbonplan.org/blog/climate-trace-release
  - The Washington Post (2021) attributed at least 59% of its "emissions gap" to land accounting. Malaysia's claimed sink of about 243 Mt is a contested example: https://www.sej.org/node/40095 and https://reddmonitor.substack.com/p/how-malaysia-is-using-forests-to
  - Inversions vs inventories (Deng et al. 2022, ESSD 14:1639) needed an intact-forest mask, river export, and crop and wood trade adjustments. Even then, inversions give much larger sinks: managed land 1.3 GtC/yr in inversions vs 0.3 GtC/yr in inventories globally, 2010–2015; Canada 217 vs about 2 TgC/yr: https://essd.copernicus.org/articles/14/1639/2022/
- Detect: compare the country's managed-land area (CRT Table 4.1 land matrix) with total area. Check whether the forest sink per hectare is far outside the range for peers in the same biome. Check whether harvested wood products and natural disturbance are included (MPG paras 55–56).
- Normalize: never compare LULUCF raw. Use the Grassi 2023 country-level adjusted model estimates, or exclude LULUCF and report it separately as "not comparable without adjustment".

P4. International aviation and shipping bunkers
- Facts:
  - MPG para 53: Parties should report international aviation and marine bunkers separately and not include them in national totals.
  - GCP allocates bunker fuel to countries by sales but excludes it from national totals: https://zenodo.org/records/13981696/files/GCP%20fossilCO2%202024v17.pdf
  - EDGAR shows International Aviation and International Shipping as separate non-country rows (report_2025 page).
  - Iceland and Singapore are large-bunker cases (GCP note).
  - How Climate TRACE allocates international transport by country: NOT FOUND. Verify before comparing transport.
- Detect: an independent transport total that exceeds the inventory by roughly the memo-item bunker amount (CRT memo items). Port and hub states will show large gaps.
- Normalize: compare domestic transport only (1.A.3). Compare bunkers separately against the memo items.

P5. Fugitive vs combustion, and energy vs IPPU (non-energy use, feedstocks)
- Facts:
  - MPG para 54 requires Parties to state whether feedstocks and non-energy use are reported under Energy or IPPU.
  - Andrew 2020 (ESSD 12:1437) found that harmonizing system boundaries alone cuts the spread of global fossil CO2 estimates to about 5%: https://essd.copernicus.org/articles/12/1437/2020/
  - GCP adds an "other" category for carbonate CO2 outside cement (link above).
  - Banja 2025: coal allocation to fugitives and gross vs net calorific values drive EDGAR vs UNFCCC differences.
- Detect: 1.A shortfall plus 1.B or 2 surplus of similar size. Look for flaring that is in 1.B.2.c in the inventory but in a separate "flaring" category in GCP/CDIAC. Look for refinery own-use (1.A.1.b) vs fugitive.
- Normalize: compare fossil CO2 summed over 1.A + 1.B + 2.A–2.D (excluding biogenic) first, and only then split.

P6. CO2 from biomass
- Facts: inventories report biomass-combustion CO2 as a memo item, excluded from totals. Its land-side carbon loss is counted in LULUCF instead.
  - EDGAR separates CO2_excl_short-cycle_org_C from CO2_short-cycle_org_C (biofuels): https://edgar.jrc.ec.europa.eu/dataset_ghg50
  - EDGAR v6 excludes large-scale biomass burning and LULUCF: https://edgar.jrc.ec.europa.eu/dataset_ghg60
  - Banja 2025 lists biomass activity data as a source of differences.
- Detect: an independent CO2 total that exceeds the inventory in countries with heavy biomass use.
- Normalize: use fossil-only CO2 on both sides. Note that CH4 and N2O from biomass burning do count in totals.

P7. Reporting year vs calendar year, and latency
- Facts: Australia reports its inventory by fiscal year (July–June), so GCP uses calendar-year quarterly data instead (GCP note, section 2.2.17).
  - MPG para 58: the latest year may be two years before submission, or three under flexibility.
  - Non-Annex I inventories are often old or irregular (Banja 2025).
  - Climate TRACE has about a two-month lag and is monthly from 2021: https://arxiv.org/abs/2511.19277
- Detect: an annual series shifted by half a year. Gaps concentrated in the latest year, where the independent source has extrapolated (GCP extends with Energy Institute growth rates).
- Normalize: compare only years both sides actually estimated (not extrapolated). Flag any fiscal-year Party.

P8. Recalculations between submissions
- Facts: MPG para 28 requires recalculation of the whole time series when methods change. Para 43 requires reporting recalculations with justification.
  - GCP notes that its dataset gets revised as Annex I submissions change, and that CRT software delays in 2024 forced the use of EU-submitted CRF data (GCP note, section 2.2.1).
- Detect: diff the same year across submission vintages. A "gap" that closes in the next submission was an old-vintage artefact.
- Normalize: pin each comparison to one named inventory vintage. Check which vintage the independent dataset ingested (PRIMAP, GCP, and EDGAR all document it). Report recalculation magnitude as its own diagnostic.

P9. Units
- Facts: CRT/CRF report in kt. Gg is identical to kt (1 Gg = 10^9 g = 1 kt; SI definition, no source needed).
  - EDGAR uses metric units, mostly Mt (report_2025). GCP often uses MtC or GtC: multiply by 44/12 to get CO2.
  - US EPA reports unweighted kt so users can apply their own GWPs: https://www.epa.gov/system/files/documents/2024-04/us-ghg-inventory-2024-annex-6-additional-information.pdf
- Detect: ratios near 3.667 (C vs CO2) or 1000.
- Normalize: convert to kt of gas at ingest and run unit assertions.

P10. Notation keys (NO, NE, NA, IE, C)
- Facts: MPG para 31 defines them:
  - NO: not occurring.
  - NE: not estimated, activity may occur.
  - NA: not applicable.
  - IE: included elsewhere.
  - C: confidential.
  - Para 32 allows NE for insignificant categories: below 0.05% of the national total excluding LULUCF or 500 kt CO2e, whichever is lower, with all such categories together below 0.1%. Under flexibility the limits are 0.1% / 1000 kt / 0.2%.
  - PRIMAP-crf hit unlocatable "IE" entries (Germany) that broke category checks (PRIMAP-crf link above).
  - CRT Table 9 lists NE and IE use (for example the 2025 review report for Norway): https://unfccc.int/sites/default/files/resource/srr2025_NOR.pdf
- Detect: parse cell strings rather than coercing them to NaN or 0. Cross-check against CRT Table 9.
- Normalize:
  - NO / NA: true zero.
  - IE: zero at this node, but find the host category from Table 9 and move the independent estimate there too.
  - NE: missing. It may be a real completeness gap, but by para 32 it may also be legitimately small.
  - C: missing, with the total still including it. Compare at the parent level.
  - Never flag an NE or IE cell as "underreporting" without that check.

P11. Party-specific quirks
- EU vs member states: the EU submits its own inventory. Do not add EU and member-state rows together (double count).
- Territory: Denmark (DNM vs DNK incl. Greenland and Faroes), France (FRK vs FRA incl. overseas territories; Monaco reported separately) and the UK (GBK vs GBR incl. Crown Dependencies) each submit multiple geographies (GCP note, section 2.2.1).
- Annex I vs non-Annex I: Annex I Parties have annual CRF series from 1990. Non-Annex I Parties used to report through BURs and national communications, irregular and often in AR2.
  - Non-Annex I BUR CH4 differs widely from global inventories, and DR Congo's reported waste CH4 was judged implausible (Petrescu et al. 2024): https://essd.copernicus.org/articles/16/4325/2024/
- ETF flexibility provisions (developing countries self-determine; MPG link above):
  - Para 48: only 3 gases instead of 7.
  - Para 57: time series from 2020 plus the NDC reference year, instead of from 1990.
  - Para 58: three-year lag.
  - Para 25: key-category threshold 85% instead of 95%.
  - Para 29: qualitative uncertainty.
  - Para 32: larger NE thresholds.
  - How flexibility shows up inside CRT cells was left open in draft decisions: https://unfccc.int/sites/default/files/resource/DT.CMA3_.i5.2.pdf
- Detect: missing F-gases or missing pre-2020 years in a BTR is often flexibility, not a gap. Read the national inventory document's list of flexibility provisions used.
- Normalize: compare only gases and years the Party reports. Note F-gases omitted under flexibility separately as a "coverage gap (allowed)", not a "discrepancy".

P12. Indirect emissions
- Facts: MPG para 52: indirect CO2 is optional and, if reported, totals must be shown with and without it. Indirect N2O outside agriculture and LULUCF is a memo item, not in totals. PRIMAP keeps indirect CO2 out of its totals (PRIMAP-crf).
  - Deng 2022: missing indirect N2O (deposition, leaching) is part of why inversions exceed inventories in the tropics. Indirect N2O is about 20% of direct.
- Normalize: use totals without indirect CO2, and add or remove indirect N2O consistently.

P13. Non-independence and circularity
- Facts:
  - GCP national fossil CO2 for Annex I Parties is taken from their UNFCCC CRF submissions ("Reported values are always used for national total emissions"), and also for some others such as Korea and Brazil (GCP note, sections 2.2.1 ff).
  - PRIMAP-hist has a "country-reported priority" variant built from inventories and a "third-party priority" variant built from CEDS, EDGAR, FAO and others: https://zenodo.org/records/13752654/files/PRIMAP-hist_v2.6_updated_figures.pdf
  - Inversions depend on their priors, and inventories share emission factors (Petrescu 2024).
- Normalize:
  - For Annex I fossil CO2, GCP and PRIMAP-CR are not independent checks. Use EDGAR/IEA, CEDS, or PRIMAP-TP.
  - Record the lineage of every comparator series.

P14. Top-down (inversion and satellite) system boundary
- Facts: inversions see total flux. Natural CH4 (wetlands, inland waters, geological) must be removed. For the EU, natural CH4 is about 6.6 Tg/yr against about 15 Tg/yr anthropogenic in the inventory.
  - Optional reporting of managed wetlands risks double counting. Interannual variability means you must average over several years (Petrescu 2024, link above).
  - Worden et al. 2022 (GOSAT) resolve total CH4 for only about 57 countries and caution about systematic errors: https://acp.copernicus.org/articles/22/6811/2022/
- Normalize: subtract natural and fire priors, average over 3 or more years, and use the ensemble spread as the uncertainty.

== 2. Recommended pipeline order ==
ingest (mass, kt) → unit and notation-key parser → territory and vintage pinning → crosswalk to a common tree → remove memo items (bunkers, biomass CO2, indirect) → fossil-CO2 aggregate comparison → subsector drill-down → per-sector uncertainty test → hand-verify residual gaps against the national inventory document text.

== 3. Robustness ranking by sector (literature) ==
Global 90% uncertainty, from Minx et al. 2021 (ESSD 13:5213; the basis for AR6 WGIII Ch.2): https://essd.copernicus.org/articles/13/5213/2021/
- Fossil CO2 (energy and industry): 38 ± 3.0 Gt, about ±8%.
- CH4: 10 ± 3.1 GtCO2e, about ±31%.
- N2O: 2.6 ± 1.6, about ±62%.
- F-gases: 1.3 ± 0.4, about ±31%.
- CO2-LULUCF: 5.7 ± 4.0, about ±70%.
(The percentages are my arithmetic from the stated values.)

MOST ROBUST
1. Fossil CO2 from fuel combustion (1.A) and cement.
   - EDGAR/UNFCCC median ratio for Annex I is 0.98–1.01. Most of the G20 are within ±10%; Germany, the UK, Italy and Japan are within ±3%; the US is −5.3% (2022) (Banja 2025).
   - Andrew 2020: the global spread is about 5% after boundary harmonization.
   - Caveat: a non-Annex I Party with poor energy statistics can still differ a lot (GCP Indonesia example, GCP note fig. 4).
2. Total GHG excluding LULUCF for the EU27: EDGAR within ±3.5%, although single member states differ (Estonia above 30%) (Banja 2025).

MODERATE
3. CH4 fossil fuel operations (1.B).
   - The comparison is feasible, but it is where real underreporting signals concentrate.
   - UNFCCC oil and gas CH4 is at least 40% below other bottom-up estimates, mainly because of venting and flaring emission factors: https://www.nature.com/articles/s43247-023-01190-w (abstract via search; full text paywalled, not read).
   - National inventories underestimate oil and gas CH4 for the US, Venezuela, Uzbekistan, Canada and Turkmenistan (Scarpelli et al. 2022, GFEI v2): https://acp.copernicus.org/articles/22/3235/2022/
   - Inversions are about 4x the inventories for the Persian Gulf and about 2x for Kazakhstan and Turkmenistan (Deng 2022).
   - Climate TRACE is up to an order of magnitude above GFEI for Russia, the US and the Middle East (Scarpelli 2022, older Climate TRACE version).
   - Global fossil CH4 is 115 Tg/yr top-down vs 120 Tg/yr bottom-up (Saunois et al. 2025, ESSD 17:1873): https://essd.copernicus.org/articles/17/1873/2025/
4. Total anthropogenic CH4.
   - The Annex I EDGAR/UNFCCC median ratio rises to 1.21 by 2022 (Banja 2025).
   - US inversions about 30 vs UNFCCC 29 Tg; Brazil inversions about 23 vs UNFCCC 16.6 Tg (Petrescu 2024).
5. F-gases. Uncertainty about ±30% (Minx 2021). A literature-based robustness ranking for country-level F-gas comparisons: NOT FOUND.

LEAST ROBUST
6. Agriculture N2O (managed soils).
   - The EDGAR/UNFCCC median ratio is 0.83–0.88 (UNFCCC higher), driven by Tier 1 vs country-specific emission factors (Banja 2025).
   - EU N2O: bottom-up 0.9 vs top-down 1.4 Tg/yr (Petrescu et al. 2023, ESSD 15:1197): https://essd.copernicus.org/articles/15/1197/2023/
   - Global bottom-up range is 10.6–27.0 TgN (Tian et al. 2024, ESSD 16:2543): https://essd.copernicus.org/articles/16/2543/2024/
7. Waste and agriculture CH4.
   - Globally, top-down 228 vs bottom-up 211 Tg/yr, with wide ranges (Saunois 2025).
   - Country waste figures can be implausible (DR Congo, Petrescu 2024).
   - Manure (3.B) gets EF-driven differences (Banja 2025).
8. LULUCF CO2 (least robust).
   - Uncertainty about ±70% (Minx 2021).
   - It is dominated by definitions (P3; Grassi 2018 and 2023).
   - Inversions vs inventories differ by about 1 GtC/yr over managed land (Deng 2022).
   - Recommendation: report LULUCF only after Grassi-style adjustment, and never put it in headline "gap" rankings.

== 4. Practical flags for the audit ==
- Rank discrepancies as a ratio relative to the sector uncertainty band (Section 3), not in absolute Mt. Otherwise LULUCF and N2O dominate on noise alone.
- Use these labels: DEFINITIONAL (P1–P7, P9, P11, P12), VINTAGE (P8), COVERAGE-ALLOWED (P10 NE under para 32, P11 flexibility), NON-INDEPENDENT (P13), CANDIDATE-DISCREPANCY (whatever remains, hand-verified against the national inventory document).
- Most promising real-signal targets (from the literature): oil and gas fugitive CH4 in major producers, coal mine CH4, and non-Annex I waste CH4. Implausible LULUCF sinks are only reportable with managed-land caveats.

== NOT FOUND / unverified ==
- EDGAR_2025 GWP basis (likely AR5 per Banja 2025, which converted to AR5, but not confirmed on the EDGAR site).
- An official Climate TRACE-to-IPCC crosswalk, and how Climate TRACE allocates international aviation and shipping.
- A public bulk CRT JSON download: the JSON format is documented at https://unfccc.int/sites/default/files/resource/DataExchangeJSON_DescriptionDocument_v1.3.pdf and the ETF tools at https://unfccc.int/node/631718, but no bulk public endpoint was confirmed.
- The global 8.5–13.3 Gt figures from the Washington Post 2021 investigation.
- A published paper comparing Climate TRACE and UNFCCC country by country.
- A quantified literature survey of recalculation magnitudes between submissions.

Local files: /tmp/ghg-scout-methodology/dl/mpg.txt (MPG decision text, paragraph numbers quoted above) and /tmp/ghg-scout-methodology/dl/gcp.txt (GCP fossil CO2 2024v17 methods note).