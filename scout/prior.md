REPORT: GHG inventory audit, covering prior art, how crowded each lane is, and what would be new (as of 2026-12-07)

All sources come from web search and read-only gh. Nothing was posted and no datasets were downloaded. WebFetch auto-cached two small PDFs (3.6 MB and 1.8 MB) under ~/.claude/projects/.../tool-results/, which is on /home. Both were unreadable, so they can be deleted.

## 1. Prior art, item by item

**Washington Post, "Mind the Gap" (Nov 2021)**
- Covered 196 countries' UN reports against independent estimates. Gap of 8.5–13.3 Gt/yr.
- At least 59% of the gap comes from land/LULUCF accounting. The rest is mostly methane, then N2O and F-gases.
- Built on a dataset the Post assembled from reports in mixed formats.
- Reproducibility: no public code or data found. The washingtonpost GitHub org has no repo for it. One-off, pre-CRT, not maintained.
- Sources (secondary coverage): https://grist.org/cop26/report-exposes-the-shaky-data-undermining-the-worlds-progress-on-climate-change , https://www.stripes.com/theaters/us/2021-11-08/countries-climate-pledges-flawed-data-united-nations-3540046.html , https://planetizen.com/news/2021/11/115246-countries-underreport-greenhouse-gas-emissions

**JRC, Banja et al. 2025 (ESSD 17:6461, published 25 Nov 2025): EDGAR vs UNFCCC**
- The closest existing work. Compares CRT 2024 submissions (Annex I submissions available by Apr 2025, plus non-Annex I BUR/NC/CRT/some BTR) with EDGAR 2024. A supplement compares 2023 submissions with EDGAR v8.
- Scope: G20, all Annex I, EU27; 1990–2022; fossil CO2, CH4, N2O and total excluding LULUCF. LULUCF is apparently excluded.
- Findings:
  - CO2: Annex I median ratio 0.98–1.01.
  - CH4: diverges after 2005, Annex I median ratio 1.21 in 2022 with EDGAR higher (e.g. Russia gas transmission, Turkey landfill).
  - N2O: EDGAR runs 0.83–0.88 of UNFCCC.
  - Large total gaps for India, Saudi Arabia, South Africa, Russia, Australia.
- Causes are grouped into categories, with a few country examples. There is no systematic per-gap attribution.
- Reproducibility: no analysis code, no GitHub or Zenodo. No commitment to update.
- Only one independent dataset (EDGAR, which is the authors' own).
- Source: https://essd.copernicus.org/articles/17/6461/2025/

**Lamb et al. 2026 (ESSD 18:2549, 9 Apr 2026): "Differences in anthropogenic GHG emissions estimates explained"**
- Explains differences at the global level across PRIMAP-hist CR/TP, GCB, JRC-NGHGI LULUCF, ODS inversions and GFED fires, with EDGAR, CEDS and the GMB discussed. 2014–2023.
- Totals: 44.4 / 54.5 / 56.4 GtCO2e/yr depending on convention.
- Country cases are discussed only qualitatively. It does not analyse CRT/BTR files, and Climate TRACE is not covered.
- Code and data on Zenodo (10.5281/zenodo.15126539).
- Source: https://essd.copernicus.org/articles/18/2549/2026/

**Lamb, "Tidy GHG Inventories" (Zenodo v1.3, 2025-09-24; GitHub lambwf/Tidy-GHG-Inventories, pushed 2026-06)**
- Parses CRT files into a tidy table: 86 parties, 41 leaf sectors, AR5 GWP100, CC-BY.
- Six parties are excluded for non-standard CRTs: Tunisia, Venezuela, Zimbabwe, Paraguay, Ecuador, Sri Lanka.
- This is the CRT ingestion layer, already built. It does no comparison against independent data.
- Sources: https://www.pik-potsdam.de/~hellmann/zenodo-mirror/records/17192657/ , https://github.com/lambwf/Tidy-GHG-Inventories

**Gütschow / PRIMAP: UNFCCC_non-AnnexI_data (pip package unfccc-ghg-data)**
- Actively maintained (pushed 2026-12-06). Has datasets for CRF2021–2023, CRT1 and DI.
- Also primap-community/unfccc_di_api, pushed 2026-11.
- PRIMAP-hist "CR" prioritises inventories, so it is NOT independent of CRT.
- Sources: https://github.com/JGuetschow/UNFCCC_non-AnnexI_data , https://github.com/primap-community/unfccc_di_api , https://primap.org/primap-hist/changelog_26/html/PRIMAP-hist_v2.6_data-description.pdf

**LULUCF: Grassi et al. 2023 (ESSD 15:1093) and the JRC "LULUCF Data Hub" (Melo et al., essd-2025-631, under review; EGU26-22427)**
- Uses BTR1 inventory data (April 2025 cut-off) against GCB 2024 and GFW 2024. Translating to inventory definitions shrinks the gap from +8.1 to +1.8 Gt/yr.
- 19 countries still differ by more than ±0.1 Gt/yr.
- Interactive hub hosted by the EU Forest Observatory. Zenodo 10.5281/zenodo.17140775.
- This lane is crowded and run by the JRC/GCP community.
- Sources: https://essd.copernicus.org/articles/15/1093/2023/ , https://essd.copernicus.org/preprints/essd-2025-631/ , https://meetingorganizer.copernicus.org/EGU26/EGU26-22427.html

**Inversions: Deng et al. 2022 (ESSD 14:1639) and the "Global GHG Reconciliation 2022" update (ESSD 17:1121, Mar 2025)**
- Covers CO2, CH4 and N2O inversions (GCP ensembles) against harmonised Annex I/non-Annex I inventories, for selected large countries, with inversions to about 2020–2021.
- Inventory side is the pre-CRT vintage. Zenodo data available.
- Finds CH4 systematically under-reported by Central Asian and Gulf oil/gas producers.
- Sources: https://essd.copernicus.org/articles/14/1639/2022/ , https://essd.copernicus.org/articles/17/1121/2025/

**Satellite methane (crowded)**
- Worden et al. 2022, ACP 22:6811 (GOSAT national budgets for the GST): https://acp.copernicus.org/articles/22/6811/2022/
- Scarpelli GFEI vs UNFCCC fossil CH4, ACP 2022, finding US, Venezuela, Uzbekistan, Canada, Turkmenistan under-reported: https://acp.copernicus.org/articles/22/3235/2022/
- East, Jacob et al., Nature Communications 16:11004 (Dec 2025):
  - TROPOMI inversion for 161 countries in 2023, using UNFCCC priors.
  - Anthropogenic CH4 15% above UNFCCC, oil/gas 32% above. A quarter of countries are more than 50% above.
  - Public portal at worldwidemethaneemissions.com.
  - Links: https://salatainstitute.harvard.edu/research-brief-worldwide-national-methane-emissions , https://doaj.org/article/3a83c86beb3043eca21e2ccddfc4e19b
- Sun et al., ACP 26:14981 (2026): NL, DE and IT 18–80% above UNFCCC. https://acp.copernicus.org/articles/26/14981/2026/

**IEA Global Methane Tracker (annual; 2025 and 2026 editions)**
- Energy CH4 about 80% above what countries report to the UNFCCC (2025 edition), using the latest year in the UNFCCC DI.
- Maintained annually. The comparison is country-level for energy only, and the methods/data are not fully open.
- Sources: https://iea.org/reports/global-methane-tracker-2025/key-findings , https://www.iea.org/reports/global-methane-tracker-2026/key-findings

**EU PARIS project (Horizon Europe 101081430) and EYE-CLIMA**
- Builds inversion-verification annexes to national inventory documents for UK, CH, DE, NL, IT, NO, HU, IE. Ireland's 2026 NID Annex 6 is one example.
- The Europe and inversion lane is occupied by institutions working with inventory agencies.
- Sources: https://cordis.europa.eu/project/id/101081430/reporting , https://meetingorganizer.copernicus.org/EGU25/EGU25-20141.html , https://www.epa.ie/publications/monitoring--assessment/climate-change/air-emissions/Annex-6-Ireland-NID-2026.pdf

**Climate TRACE**
- 2021 launch claims: oil/gas about 2x reported among major reporters, and more than 1 Gt uncounted from non-Annex I. https://www.axios.com/2021/09/16/global-carbon-emissions-inventory-surprises
- Framing piece: https://climatetrace.org/news/filling-the-post-paris-gap
- Framework paper, arXiv 2511.19277 v2 (Jul 2026): https://arxiv.org/abs/2511.19277
- No systematic Climate TRACE-vs-CRT/BTR country comparison was found.

**OECD**
- WP 252 (Nov 2024), "filling the gaps in official data": compares PRIMAP, EDGAR and Climate Watch against official data. Per search snippets only (the PDF did not parse), energy has the largest spread and LULUCF large discrepancies. https://www.oecd.org/content/dam/oecd/en/publications/reports/2024/11/national-greenhouse-gas-emission-inventories-filling-the-gaps-in-official-data_a10006d5/f19f1663-en.pdf
- The Climate Action Monitor relies on inventories and fills gaps with PRIMAP.

**BTR process and qualitative reviews (none compare against independent estimates)**
- UNFCCC BTR synthesis reports, 2025 (101 BTR1s by 15 Apr 2025) and 2026 (138 Parties, about 85% of 2020 emissions): https://unfccc.int/sites/default/files/resource/cma2025_16.pdf , https://unfccc.int/2026-Synthesis-Report-of-Biennial-Transparency-Reports
- OECD CCXG 2025(2): https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/06/early-insights-from-biennial-transparency-reports-btrs-to-enhance-the-next-nationally-determined-contributions-ndcs_76019219/d1f0986a-en.pdf
- CIFOR-ICRAF quality scoring: https://www.cifor-icraf.org/knowledge/publication/9394/
- WRI G20 BTR analysis (targets, not data gaps): https://www.wri.org/insights/g20-climate-progress-reports-BTR-analysis
- Commonwealth review: https://thecommonwealth.org/publications/first-biennial-transparency-reports-review

**Other**
- Tufts Climate Policy Lab GST submission (2023): inconsistencies between UNFCCC submissions and national publications for the top 20 emitters. https://unfccc.int/sites/default/files/resource/GST%20Submission_Climate%20Policy%20Lab_2023.pdf
- Carbon Brief: no BTR-vs-independent analysis found. Climate Watch: hosts datasets side by side, but no gap analysis found. UNEP Emissions Gap: no national inventory comparison found.

## 2. Is anyone systematically and reproducibly comparing BTR/CRT against independent datasets?

Not in the form proposed. What exists:
- **JRC Banja 2025:** CRT 2024 vs EDGAR only, G20 and Annex I, one-off, no code.
- **JRC LULUCF Data Hub:** BTR1 vs GCB and GFW for LULUCF only, maintained.
- **East et al. 2025:** satellite CH4 vs UNFCCC priors for 161 countries. Methane only, and the priors are not specifically CRT.
- **IEA:** energy CH4, annual.
- **Ingestion tooling** (Lamb Tidy-GHG-Inventories, Gütschow unfccc-ghg-data) is open and maintained, but does no independent comparison.

On GitHub, searches for "UNFCCC CRT", "biennial transparency report" and "UNFCCC inventory EDGAR comparison" found no comparison pipeline. Only unrelated small repos turned up (bodong66/norway-lulucf-r, raul-climate/ghgmontecarlo).

No cross-party, multi-dataset (EDGAR + CEDS + Climate TRACE + GCB + PRIMAP-TP + inversions), all-sector, living CRT-vs-independent audit with per-gap attribution was found.

## 3. Gap assessment

**Crowded lanes (avoid leading with these):**
- LULUCF/forest-sink gap: Grassi/JRC Data Hub with BTR1 data, GCB.
- Satellite/inversion methane at national scale: East 2025, Deng 2025, Worden, PARIS for Europe, IEA for energy CH4.
- Global-total reconciliation across datasets: Lamb 2026.
- EDGAR vs UNFCCC for G20/Annex I: JRC 2025, an agency that will likely repeat it.
- CRT parsing: Lamb, Gütschow. Reuse their work rather than rebuild it.
- Qualitative BTR completeness and quality reviews: UNFCCC synthesis, OECD, CIFOR.

**What would be NEW and valuable:**
1. **A multi-dataset CRT/BTR comparison across all parties at sector level (CRT category to dataset sector).** EDGAR + CEDS + Climate TRACE + GCB/Andrew-Peters + PRIMAP-hist TP, covering non-Annex I BTR1 parties that previously had only sporadic BURs. JRC did EDGAR only. Nobody has done Climate TRACE vs CRT systematically.
2. **Hand-verified attribution of every large gap** into definitional (bunkers, managed land, biomass, GWP vintage, category mapping, reporting year), data/activity-data, emission-factor/tier, CRT transcription errors (e.g. the Netherlands NID notes a 3.B.4.h CH4 inconsistency in its own CRT: https://unfccc.int/sites/default/files/resource/Biennial%20Transparancy%20Report%20of%20the%20Netherlands%202024%20(revised).pdf), and residual possible under-reporting. Citations must point to the NID page or table. No existing work does this per gap.
3. **A living, versioned pipeline.** Re-run on each CRT resubmission (BTR2 is due end-2026) and each EDGAR, GCB or Climate TRACE release, and track how gaps change between vintages, including recalculations. JRC and WaPo were one-offs.
4. **An independence audit of the "independent" datasets.** GCB fossil CO2 refines Annex I with UNFCCC data, and PRIMAP-hist CR prioritises inventories. Agreement between them can be circular, so a dependency map that labels which comparisons are truly independent is itself new.
5. **Narrow but open niches:**
   - N2O agriculture, where EDGAR runs below UNFCCC: https://essd.copernicus.org/articles/17/6461/2025/
   - F-gases (CRT vs atmospheric inversions, beyond ODS) for non-Annex I parties.
   - The six parties with non-standard CRTs that Lamb excludes.
   - Cross-checking CRT against each party's own NID and BTR text.

**Risks:**
- The JRC may extend its EDGAR comparison to BTR1/BTR2.
- Climate TRACE could publish its own comparison.
- BTR2 at end-2026 is a natural trigger for the incumbents.

The most defensible framing is attribution with verified evidence for each gap, built as a living pipeline. Avoid leading with headline under-reporting claims, which WaPo, East and the IEA already own.

Not found: WaPo code or data; any Climate TRACE-vs-BTR comparison; any Carbon Brief or Climate Watch BTR gap analysis; a GitHub CRT-vs-independent comparison repo.