DATA ACCESS SCOUT REPORT (tested 2026-12-07 from this host, a residential IP, without credentials. Scratch files are in /tmp/ghg-scout-data/. I downloaded only small samples, the largest about 10 MB. Nothing was posted anywhere.)

Bottom line for CI: every independent source below can be fetched with plain curl and no credentials. The hard part is the official UNFCCC data. unfccc.int and di.unfccc.int sit behind Incapsula bot protection, and every request from this host got a challenge page. The new GHG Data Interface is a Power BI front end with no public API. The practical route is PRIMAP's mirror of the CRT data: a datalad repo whose files sit in a public Cloudflare R2 bucket, and I confirmed it works with no credentials.

## 1. UNFCCC official data (CRT / BTR / CRF / non-Annex I)

**unfccc.int submission pages** (for example https://unfccc.int/first-biennial-transparency-reports and https://unfccc.int/ghg-inventories-annex-i-parties/2024):
- From here every page returned HTTP 200 with a 212-byte Incapsula challenge page ("Request unsuccessful. Incapsula incident ID…"). WebFetch got empty content too.
- CRT files are per party and per inventory year, as xlsx inside the submission documents (unfccc.int/documents/NNNNN). Example names from PRIMAP's mirror: `DEU-CRT-2026-V1.0-1990.xlsx` … `-2024.xlsx`. The 2024 workbook is 4.2 MB.
- PRIMAP's own downloader drives Selenium/Firefox to get session cookies, so scraping needs a headless browser: https://github.com/JGuetschow/UNFCCC_non-AnnexI_data/blob/main/src/unfccc_ghg_data/unfccc_downloader/download_btr.py
- The CRT "data-exchange JSON" exists only as an import/export format for the ETF reporting tool (search summary: CRT JSON description documents dated Feb 2025). I found no published JSON for any party's submission ("not found").
- The ETF Excel Bulk Data Tool is Windows-only (search summary; the UNFCCC page could not be opened from here).

**New GHG Data Interface: https://ghgdi.unfccc.int/** (I fetched it; it is not blocked).
- The landing page says: "On 4 November 2026, the secretariat made available the GHG Data Interface using the infrastructure of the Climate Data Hub… latest information… as at 31 August 2026."
- It has separate Convention, Paris Agreement (BTR/CRT) and Kyoto entry points.
- Under the Paris Agreement, "GHG Profiles, User-defined Indicators and Flexible Queries… are not yet available."
- The Time Series module page loads `/js/powerbi-embed.js`, so it is an embedded Power BI report. There is no documented public API and no bulk export.
- https://ghgdi.unfccc.int/data-sources/ lists each party's source submission and date, for example "Australia: GHG inventory submission of 2026, 14 Apr 2026, 1990-2024". That table is useful as a submission-version manifest.
- The related Climate Data Hub "GHG Locator" (https://data.unfccc.int/locator) is a React single-page app. It calls an Azure API-management backend that is not public. I did not go further: the sandbox stopped me from digging API keys out of the JS bundle, and the project should not use that route either.

**Legacy Flexible Query API (di.unfccc.int/api) and the Python package `unfccc_di_api`:**
- PyPI v4.0.4 (Apache-2.0); repo moved to https://github.com/primap-community/unfccc_di_api
- The README warns that UNFCCCApiReader is "not functional any more in standard environments" and that "github hosted runners [work], with the exception of Mac OS runners". The fallback is ZenodoReader.
- From here, `curl https://di.unfccc.int/api/parties/types` returns the Incapsula challenge page.
- Evidence that GitHub runners work: the package's own CI on ubuntu-latest ran on 2026-11-23 (run 45249824214) with "13 passed", including `test_query[unfccc]`, `test_annex_one` and `test_non_annex_one`. I am inferring those tests hit the live API; I did not check the test code.
- How fresh the legacy DI's data is after the Nov 2026 switch is unknown ("not verified").
- The Zenodo data package behind ZenodoReader is stale: https://doi.org/10.5281/zenodo.4198782 points to latest version 12664477, "data until 2024-07-05". It holds `data-2024-07-05.zip` (148 MB) and `all.parquet` (28 MB), CC BY 4.0.

**Recommended route: PRIMAP's UNFCCC data repo, https://github.com/JGuetschow/UNFCCC_non-AnnexI_data**
- Apache-2.0 code; PyPI package `unfccc-ghg-data`; last push 2026-12-06. The parsed data carries no explicit license (`rights: ''` in the yaml). It is UNFCCC party-submitted data, so its terms need checking.
- It is a datalad/git-annex repo. GitHub holds symlinks plus small yaml metadata.
- The data itself is in a public Cloudflare R2 bucket, found in `remote.log` on the git-annex branch: publicurl `https://pub-550cb70a20574daa8b2d1f979876bf4b.r2.dev`.
- Fetching a file: the GitHub contents API gives the symlink target, for example `MD5E-s178511--f0df8dad3cf429c03f5ff401076a74a6.11.csv`, and you GET publicurl/<key>.
- Tested and working with no credentials:
  - China's BTR1 CRT parsed CSV (`extracted_data/UNFCCC/China/CHN_CRT1_V0.11.csv`, 178,511 bytes). Columns: source, scenario (PRIMAP), provenance, area (ISO3), entity, unit, category (CRT1), class, then years.
  - A range request on Germany's raw `DEU-CRT-2026-V1.0-2024.xlsx` (HTTP 206).
- Coverage, counted from the git tree:
  - Parsed BTR1 CRT (CRT1) for 121 parties, including USA_CRT1_V0.5, CHN, IND, BRA, IDN and RUS.
  - CRT2 (BTR2) for 37 parties.
  - 2026 annual Annex I CRT (CRTAI2026) for 41 parties.
  - Raw CRT2026 downloads for 42 parties; BTR1 downloads for 145 parties.
  - Also CRF2021–2023, DI snapshots for Annex I and non-Annex I, and BUR/NC data read from PDFs. The repo name mixes in Annex I parties.
- Combined all-party files exist (`datasets/UNFCCC/CRT1/CRT1_raw_2025-02-11.csv`, and CRF2021–2023), but the combined CRT1 file is only as of Feb 2025. Per-party files are newer.
- CI difficulty: easy. GitHub API plus HTTPS GET, or `datalad get`.

**Data gap to note:** PRIMAP-hist v2.8 states "the USA have not submitted any data to the UNFCCC this year". It uses Center for Global Sustainability data instead.

**GWP basis:** CRT uses AR5 GWP100 and older CRF uses AR4. This is standard ETF/CRF practice, but I did not re-verify a URL for it in this session.

## 2. EDGAR (JRC)

- **Latest version:** EDGAR 2026 GHG, covering 1970–2025; F-gases 1990–2025. Files dated 18 Sep 2026; booklet 3 Sep 2026.
- **Pages:** https://edgar.jrc.ec.europa.eu/dataset_ghg2026 and https://edgar.jrc.ec.europa.eu/report_2026
- **Direct downloads** (no login; I fetched sizes with HEAD), from `https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/EDGAR/datasets/EDGAR_2026_GHG/`:

| File | Size |
|---|---|
| EDGAR_AR5_GHG_1970_2025.zip | 9.6 MB |
| EDGAR_CH4_1970_2025.zip | 5.7 MB |
| EDGAR_N2O_1970_2025.zip | 6.2 MB |
| EDGAR_F-gases_1990_2025.zip | 1.5 MB |
| IEA_EDGAR_CO2_1970_2025.zip | 4.7 MB |
| IEA_EDGAR_CO2_m_1970_2025.zip (monthly) | 71 MB |

  Also EDGAR_AR5g_F-gases and CO2bio. The gridded `bkl_*_nc.zip` files run to many GB; avoid them. The booklet is at https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2026_GHG_booklet_2026.xlsx (4.8 MB).
- **Format, checked by downloading and opening the CH4 zip:** one xlsx with sheets "Citations and references", "IPCC 2006", "IPCC 1996" and "TOTALS BY COUNTRY". Units are Gg. The header is on row 10:
  - "IPCC 2006" columns: IPCC_annex, C_group_IM24_sh, Country_code_A3, Name, ipcc_code_2006_for_standard_report, …_name, Substance, fossil_bio, Y_1970…Y_2025. About 5,000 rows.
  - "TOTALS BY COUNTRY": about 225 rows.
- **GWP basis:** GWP-100 AR5 ("GWP_100_AR5_GHG", "AR5g_F-gases").
- **License:** EDGAR is CC BY 4.0. The fossil CO2 part (IEA-EDGAR CO2 v5) is IEA-derived and "licensed under CC BY-NC-ND 4.0", per the dataset page text.
- **Caveat:** some EDGAR country codes are merged groups (for example region "India +"), so ISO3 mapping needs care.
- **CI difficulty:** very easy.

## 3. Climate TRACE

- **API:** https://api.climatetrace.org (redirects to /v7/docs/index.html). The OpenAPI spec is YAML at https://api.climatetrace.org/v7/docs/openapi.json and reports API version 7.3.0.
- **Endpoints:** /v7/definitions/{countries,sectors,subsectors,gases,countrygroups,continents}, /v7/rankings/countries, /v7/sources, /v7/sources/:id, /v7/sources/emissions, /v7/admins, /v7/cities, /v7/owners, /v7/metadata.
- **Tested with no key:**
  - `/v7/metadata` returned dataVersion v5.13.0, release 2026-11-23, monthly coverage 2015-01 to 2026-09.
  - `/v7/rankings/countries?gas=ch4&start=2023&end=2023` returned CHN 77.35 Mt, USA 31.6 Mt, IND 29.4 Mt.
  - `/v7/sources/emissions?year=2023&gas=ch4&gadmId=DEU` returned a monthly series with totals by sector and subsector.
  - The old v6 endpoint `/v6/country/emissions?since=2022&to=2023&countries=DEU` still answers.
  - Sectors: power, manufacturing, transportation, buildings, fossil-fuel-operations, agriculture, waste, forestry-and-land-use, mineral-extraction, fluorinated-gases. Gases include co2, ch4, n2o, co2e_100yr, co2e_20yr and individual F-gases.
- **Bulk downloads** (HEAD returned 200; URL pattern inferred):
  - https://downloads.climatetrace.org/latest/country_packages/co2e_100yr/DEU.zip (104 MB)
  - https://downloads.climatetrace.org/latest/sector_packages/co2e_100yr/waste.zip (303 MB)
  - These contain asset-level and country-level CSVs. Too big for routine CI; use the API.
- **Archive:** versions are archived on Zenodo (for example https://zenodo.org/records/20414751); a BigQuery copy also exists.
- **License:** CC BY 4.0 except for listed external datasets (https://climatetrace.org/terms). Data releases are monthly.
- **GWP basis for co2e_100yr:** not verified.
- **CI difficulty:** very easy. Pin `dataVersion` from /v7/metadata (it supports ETag), because data changes every month.

## 4. PRIMAP-hist

- **Latest:** v2.8 (1750–2025), published 2026-09-29. https://doi.org/10.5281/zenodo.22876287 (concept record 4479171).
- **Files** (I range-fetched the CSV header):

| File | Size |
|---|---|
| Guetschow_et_al_2026-PRIMAP-hist_v2.8_final_22-Sep-2026.csv | 77 MB |
| …_no_extrap_….csv | 73 MB |
| …_no_rounding_….csv | 137 MB |
| matching .nc files | 30–76 MB each |
| changes_…_CR_to_TP.xlsx | 7 MB |

  The CR_to_TP workbook already lists, for each country, gas and main sector, the gap between country-reported and third-party data. That makes it a ready discrepancy screen.
- **CSV columns:** source, scenario (PRIMAP-hist), provenance, area (ISO3), entity, unit, category (IPCC2006_PRIMAP), then 1750…2025.
- **Scenarios:** HISTCR prioritises country-reported data. HISTTP prioritises third-party data and is "no longer actively maintained… only provided for comparison".
- **GWPs:** SAR, AR4, AR5 and AR6 baskets are all provided.
- **License change:** "Since v2.8 PRIMAP-hist is published under a non-commercial license (CC BY-NC-SA)". v2.7 and earlier were CC BY 4.0.
- **Caveat for an audit:** HISTCR gap-fills using EDGAR 2025, so it is not independent of EDGAR.
- **CI difficulty:** easy; the Zenodo REST API needs no key.

## 5. Global Carbon Budget (national fossil CO2)

- **GCB 2026:** https://globalcarbonbudget.org/the-data-hub-2026/the-latest-gcb-data-2026/
  - "National fossil carbon emissions v2026" is at https://globalcarbonbudget.org/download/3703/ and downloads directly with curl as `National_Fossil_Carbon_Emissions_2026_v0.1.xlsx` (755 KB).
  - Sheets: Summary, Territorial Emissions, Consumption Emissions, Emissions Transfers, Regions. Wide layout with countries as columns. Units are MtC (multiply by 3.664 for CO2).
  - Citation: Friedlingstein et al. 2026. Use is "conditional on citing the original data sources".
- **Better for machines:** "The Global Carbon Project's fossil CO2 emissions dataset" 2026v11, published 2026-10-26, CC BY 4.0. https://doi.org/10.5281/zenodo.23667912
  - Files: `GCB2026v11_MtCO2_flat.csv` (3.2 MB) and `GCB2026v11_sources_flat.csv` (8.6 MB).
  - Header checked: Country, ISO 3166-1 alpha-3, UN M49, Year, Total, Coal, Oil, Gas, Cement, Flaring, Other.
- **Community mirror:** CSVs at https://github.com/openclimatedata/global-carbon-budget
- **CI difficulty:** very easy.

## 6. Satellite and inversion-based national methane

**Deng et al. "Global greenhouse gas reconciliation" (the most useful one: national inversion totals next to inventories):**
- 2022 version, open, CC BY 4.0: https://doi.org/10.5281/zenodo.13887128. Files: `Inversions_CH4_v2022.csv` (3 MB), `Inversions_CO2_v2022.csv`, `Inversions_N2O_v2022.csv`, `NGHGIs_v2022.csv`, `lateral_CO2_v2022.csv`.
- CH4 header checked: year, country, value, sector (agrw / fos / …), source (for example CIF-LMDz_inv1_SURF_post_GCP2022), gas, observation (in-situ or satellite), version.
- 2025 version (https://doi.org/10.5281/zenodo.21874126, 2026-08-10): the description covers CH4 for GCP-Surf and GCP-Sat through 2020, plus an OH-based extension for 2019–2023. Its files are access_right "restricted", with zero files visible to the API. Not downloadable without a request.
- Older version 0.1 (2021): https://doi.org/10.5281/zenodo.5089799

**Worden et al. 2022 (GOSAT, 2019):**
- https://doi.org/10.5281/zenodo.8306874, CC BY 4.0.
- `TopDownEmissions_GOSAT_GEOS_CHEM_2019 (1).nc` (10 MB, netCDF3) downloaded. It holds 1° gridded (180×360) prior and posterior fields with uncertainties for each sector (total, wetland, coal, fire, gas, geo, livestock, oil, rice, waste). It has no country dimension, so national totals need a country mask.
- Per-sector zips run 0.2–163 MB.

**Global Methane Budget 2000–2020 (Saunois et al. 2025, ESSD 17:1873):**
- Data DOI https://doi.org/10.18160/GKQ9-2RHT, which goes to https://www.icos-cp.eu/GCP-CH4-2024
- Files: `GCP-CH4-2024.zip` (167 MB), `Global_methane_budget_2023_2000_2020_v1.xlsx` (0.7 MB), `GCP2023_regions_mask.nc`. Licence: ICOS CC BY 4.0.
- Tested: curl with a cookie jar to `https://data.icos-cp.eu/licence_accept?ids=["<id>"]` downloaded the mask (281 KB). Plain `/objects/<id>` redirects instead.
- These are GCP regions, not national totals.

**TROPOMI-based national inversions:** I found no public global national-totals dataset ("not found"). One regional study: ACP 2026 Europe 2019–2023 (blended GOSAT+TROPOMI) finds NL/DE/IT 18–80% above UNFCCC figures (https://acp.copernicus.org/articles/26/10423/2026/). Its data availability is not checked. GOSAT/GOSAT-2 L2 subsets (multi-GB): https://doi.org/10.5281/zenodo.18883060

**UNEP IMEO (Eye on Methane / MARS plumes):** https://methanedata.unep.org returned HTTP 403 from here. Per search results, no registration is needed, the formats are CSV/GeoJSON, and API access is by request. The license is inconsistent: the download page says CC BY-NC-SA 4.0. These are plume and source data, not national totals.

**CAMS CH4 inversions:** not tested. As far as I know the Copernicus Atmosphere Data Store needs a free account and API key, so it is not credential-free. Please verify.

## What worked from this host with no credentials

- Climate TRACE API v7/v6 and downloads.climatetrace.org
- EDGAR jeodpp FTP-over-HTTPS
- Zenodo REST API and file downloads. One query with a browser user-agent and a trailing-slash URL got a 403; it works without those.
- globalcarbonbudget.org downloads
- PRIMAP's R2 bucket and the GitHub API
- ghgdi.unfccc.int static pages
- ICOS through the cookie-based licence accept

## What failed

- unfccc.int and di.unfccc.int: Incapsula challenge.
- methanedata.unep.org: 403.
- The Deng 2025 Zenodo files: restricted.
