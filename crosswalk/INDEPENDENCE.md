# Independence audit of the "independent" datasets

Question: when a dataset agrees with a party's CRT, is that agreement evidence, or is it circular? For each
comparator below, this file records which parts use national inventories (CRF/CRT/BUR/NIR) or another
comparator as inputs. The `independence` column of `crosswalk.csv` applies these findings row by row.

Status: written 2026-12-07 from primary documentation. Versions and sha256 hashes are in `MANIFEST.csv`; citation keys are in `refs.csv`.
Claims marked **[unverified]** come from secondary text or memory and must be checked before they are published.

Definitions used in `crosswalk.csv`:
- **independent**: no national GHG-inventory emissions data enters the estimate. It may still share *activity data*
  with the inventory, such as national energy statistics reported to the IEA/UN or livestock numbers reported to
  FAO. In that case agreement tests emission factors and allocation, not whether activities are complete.
- **partial**: inventory data enters only some components, or enters as a parameter (recovery rates, gas ratios, a
  global scale factor).
- **not-independent**: the value is the inventory value (or a rescaling of it), or it equals another comparator.
  A comparison with it carries no extra information.

## 1. Global Carbon Budget fossil CO2 (GCB2026v11)

- **Annex I and some other countries: the inventory value is used directly.** "Reported values are always used
  for national total emissions, and sums over categories always equal national totals" (GCPnote2026 s2.2.1). The
  CRF/CRT sector data are re-mapped onto GCB fuel columns (coal/oil/gas/cement/flaring/other). IPPU fossil CO2
  is assigned to fuels by rule: metals go to coal, ammonia/urea to gas, solvents and waste incineration to oil,
  and chemicals are split equally (same section).
- **Per-value lineage is published.** `GCB2026v11_sources_flat.csv` labels the source of every country-year-fuel
  value. For 2022 the Total is labelled `NGHGI` for **40 countries**: AUS AUT BEL BGR BLR CAN CHE CYP CZE DEU
  DNK ESP EST FIN GRC GRL HRV HUN IRL ISL ITA JPN KAZ LIE LTU LUX LVA MLT NLD NZL POL PRT ROU RUS SVK SVN SWE TUR
  UKR USA. Other labels:
  - `Official` / national sources: GBR, NOR (and NLD in 2024).
  - `CITEPA France`: FRA and its overseas departments.
  - National official data: BRA (inventory from BUR4, s2.2.14), KOR (national inventory, s2.2.12), THA (Ministry
    of Energy data matching its BUR4, s2.2.9), IDN (official coal energy data, s2.2.4), TWN, NCL, SGP.
  - India uses Andrew's monthly series, which is independent of the inventory.
- **Cement:** the GCP-CEM (Andrew) series is used for all countries, including Annex I. Andrew 2019 draws on
  official clinker/emissions data for many countries, so for those countries treat GCB cement as partial
  **[unverified per country]**.
- **Flaring:** GGFR satellite data for non-Annex I (independent; it omits venting), and NGHGI values for Annex I
  (s2.2.28).
- **Verdict:**
  - GCB versus CRT is **not independent** for every country-year whose source label contains `NGHGI`, `Official`,
    `CITEPA` or a national inventory.
  - For the other ~150 countries GCB is CDIAC (UN energy statistics) plus EI, GGFR and GCP-CEM, which is
    **independent** of the inventory but shares UN/national energy statistics.
  - Pipeline rule: join the sources file and drop or flag non-independent country-years automatically (method.md P13).

## 2. PRIMAP-hist v2.8

- **HISTCR** "prioritizes data that individual countries report to the UNFCCC" (CRT for Annex I and BTR parties,
  then BUR/NC/NIR and DI). Gaps are filled with CDIAC, EI, Andrew, FAOSTAT and EDGAR 2025 ("all sectors for CO2,
  N2O, CH4, HFCs, PFCs, SF6, NF3, except energy CO2"). Lower-priority data are harmonised to higher-priority
  data (PRIMAP28 s1, s11.2). For the USA it uses Center for Global Sustainability data, because no 2026
  submission was made.
- **HISTTP** prioritises third-party data (CDIAC, FAO, Andrew, EDGAR, BP), but "gaps in the third party data are
  filled from country reported data sources". It is "no longer actively maintained" and "builds heavily on EDGAR
  and FAOSTAT" (PRIMAP28 s1, s6, s10).
- **Verdict:**
  - HISTCR versus CRT is circular by design. **Do not use it as a comparator.**
  - HISTTP versus CRT is mostly a re-run of EDGAR/FAOSTAT versus CRT, falls back to CRT where third-party data are
    missing, and is harmonised to it. It is **not independent of EDGAR** and is **partial** relative to CRT.
  - The `CR_to_TP` workbook is still a useful screen for discrepancies, but it does not count as a second
    independent confirmation of an EDGAR gap.

## 3. EDGAR_2026_GHG (JRC)

- **Method:** "mainly a Tier 1 bottom-up inventory incorporating elements of Tier 2"; it "primarily employs
  default emission factors" and "selectively incorporates country-specific information" (Banja2025 s2.2).
- **Explicit uses of national or UNFCCC data:**
  - **F-gases:** the 2026 release includes an "Update of EDGAR codes and emissions for fluorinated gases based on
    UNFCCC reporting" (EDGARds2026). Since v7.0, "for all AnnexI and some non-AnnexI countries country reported
    data are now used as a basis for EDGAR f-gas emissions", and the remaining global HFC total is spread using
    HCFC consumption (PRIMAP25cl). The F-gas comparison is therefore **not independent for Annex I**.
  - **Waste (4.A, = CRT 5.A):** "Landfill CH4 recovery rates are included where available from UNFCCC
    submissions", and EU27/Annex I first-order-decay (FOD) inputs come from Eurostat (Banja2025 s3.3). Landfill
    CH4 is therefore **partial**.
  - **Activity data, general:** "UNFCCC and World Steel Association ... recent statistics are also used for
    activity data" (EDGARds2026). Which sectors this covers is not documented.
  - **Statistics:** "The EDGAR 2024 dataset incorporates or is consistent with the updated statistical data
    reported by Annex I countries" (Banja2025 s3.1).
- **Fossil CO2 from fuel combustion** is IEA-EDGAR CO2 v5, built on IEA *GHG Emissions from Energy* and World
  Energy Balances, using default carbon contents and NCVs (Banja2025 s2.2; xlsx citation sheet). IEA energy
  balances come from national energy statistics, the same statistics most parties use for CRT 1.A. The comparison
  is therefore independent in emission factors and calculation but **shares activity data**. Close agreement
  (Annex I median ratio 0.98-1.01) mainly confirms consistent fuel statistics, not complete reporting.
- **Agriculture** uses FAOSTAT activity data (FAO questionnaires filled in by national statistical offices).
  Emissions are independent of CRT, but livestock and fertiliser numbers are shared.
- **Verdict:**
  - Independent of CRT *emissions* for CO2, CH4 and N2O, except landfill recovery (partial).
  - Not independent for Annex I F-gases.
  - Shares activity data for energy and agriculture.

## 4. Climate TRACE v5.13.0

Sources: the CT methodology repo, pinned at commit 27636d7 (CT-OS Tables S2/S3 and the individual sector documents).
About **17% of 2025 global emissions** are "implicitly estimated ... using EDGAR and FAOSTAT" (CT-OS s1). Each
sector's "other" subsector is defined as an **EDGAR residual**: EDGAR sector minus the CT modelled subsectors.
Wherever the residual is positive, the CT sector total therefore equals the EDGAR sector total. Only negative
residuals are excluded (CT-OS Table 6).

| CT subsector(s) | Input lineage | Verdict vs CRT | Verdict vs EDGAR |
|---|---|---|---|
| power/other-energy-use | EDGAR 1.A.1.a - CT electricity - CT heat | not independent | not independent |
| transportation/railways, other-transport | = EDGAR 1.A.3.c / 1.A.3.e | not independent of EDGAR | not independent |
| buildings/residential-, non-residential-onsite-fuel-usage | EDGAR gridded/country emissions redistributed by floor area (CT-buildings doc) | same as EDGAR | not independent |
| buildings/other-onsite-fuel-usage | = EDGAR 1.A.5 | same as EDGAR | not independent |
| fossil-fuel-operations/other-solid-fuels, other-fossil-fuel-operations | EDGAR 1.B.1 / 1.B.2+1.A.1.bc residuals | same as EDGAR | not independent |
| manufacturing/other-chemicals, other-metals | EDGAR 2.B / 2.C + CEDS combustion residuals | partial | not independent |
| manufacturing/other-manufacturing, wood-and-wood-products, mineral-extraction/other-mining-quarrying | CEDS (+EDGAR) | depends on CEDS (see s5) | partial |
| manufacturing/glass, lime | EDGAR 2.A.3 / 2.A.2 + combustion share (technique 4) | same as EDGAR | not independent |
| manufacturing/food-beverage-tobacco, glass, lime, textiles (data-informed disaggregation) | CH4/N2O derived from CO2 using the "country-and-sector gas ratio implied by the national inventory"; food direct emissions use a UNFCCC 2.H.2/1.A.2.e ratio (CT-OS s2.1.3.2.6, s2.2) | partial (non-CO2 shaped by inventory ratios) | partial |
| fluorinated-gases | = EDGAR F-gases | not independent for Annex I (via EDGAR) | not independent |
| waste/biological-treatment, incineration-and-open-burning | = EDGAR 4.B / 4.C | same as EDGAR | not independent |
| waste/solid-waste-disposal | max(site sum, EDGAR 4.A), site sum capped at 3x EDGAR; EDGAR only where there are no sites (CT-SWD s2.3) | partial | floored at EDGAR, not independent |
| agriculture/enteric-fermentation-other, manure-management-other, crop-residues, manure-applied-to-soils, other-agricultural-soil-emissions | FAOSTAT emissions (+EDGAR liming/urea) | independent of CRT emissions; FAOSTAT | partial |
| transportation/road-transportation | ML traffic model. Global activity scale factor 0.7882 fitted to EDGAR v2025 road CO2 (2021-22); 2015-2020 back-projected from EDGAR (CT-road s2.3.7, s2.3.9) | independent pattern, EDGAR-anchored global level | partial |
| power/electricity-generation, heat-plants | Asset-level (WattTime/TZ/GEM); validated against EDGAR 1.A.1.a and UNFCCC heat-plant data | independent | independent (validation only) |
| fossil-fuel-operations/coal-mining | GEM mines + EFs for CH4; combustion CO2 uses "UNFCCC Biennial Transparency Report data" on fuel consumption (CT-coal s2.1.3) | CH4 independent; CO2 partial | independent |
| fossil-fuel-operations/oil-and-gas-production, -transport, -refining | OPGEE/PRELIM (RMI); UNFCCC used only for comparison (2021 submissions) | independent | independent |
| manufacturing/cement, iron-and-steel, aluminum, chemicals, petrochemical-steam-cracking, pulp-and-paper; mineral-extraction mining/quarrying | Asset-level (TransitionZero, RMI, Hypervine) | independent | independent |
| transportation/domestic-aviation, domestic-shipping (+international) | OAG/ICAO; AIS (OceanMind/GFW) | independent | independent |
| agriculture/cattle (enteric, manure), rice, synthetic fertilizer, cropland fires | IPCC 2019 Tier 1/2 with FAOSTAT/USDA cattle counts; remote sensing | independent of CRT emissions (shares FAOSTAT counts) | independent |
| waste/wastewater | HydroWASTE + EEA/EPA asset data; IPCC 2019 EFs | independent (uses national asset registries) | independent |
| forestry-and-land-use/* | CTrees, MSU, JHU-APL remote sensing | independent (but not comparable, see crosswalk L01-L05) | n/a |

**Verdict:**
- Treat CT as an independent check only for its modelled subsectors: power generation, O&G, coal-mine CH4,
  heavy industry, aviation, shipping, rice, cattle, fertiliser, wastewater and road (relative pattern only).
- Never use a CT sector *total*, or any EDGAR-derived subsector, as a second confirmation of an EDGAR gap.
- `crosswalk.csv` maps CT only through the modelled subsectors wherever a residual subsector exists.

## 5. Other comparators named in scout/ (not mapped in crosswalk.csv yet)

- **CEDS** (used inside Climate TRACE): CEDS scales its default estimates to national inventories where they are
  available (Hoesly et al. 2018, GMD 11:369), including UNFCCC CRF for Annex I. CEDS-derived values are
  therefore **partial or not independent for Annex I** **[unverified for the CEDS v_2025_03_18 GHG species]**.
- **GFEI (Scarpelli 2022)**: built by spatially allocating national emissions reported to the UNFCCC, so
  **not independent** by construction (Scarpelli2022). A Climate TRACE versus GFEI comparison tells us nothing
  about CRT completeness.
- **Atmospheric inversions** (Deng 2022/2025 GCP ensembles; East et al. 2025 TROPOMI; Worden 2022 GOSAT):
  - Their priors are inventories (UNFCCC priors in East 2025; GFEI/EDGAR-type priors elsewhere). Where
    observations constrain a country weakly, the posterior stays close to the prior (method.md P13, P14;
    scout/prior.md).
  - Treat as **partial**. Report the posterior-minus-prior shift or the averaging kernel, not just the posterior.
- **IEA Global Methane Tracker**: compares with UNFCCC DI data but is its own model; its methods are not fully
  open (scout/prior.md). Lineage is **not assessed**.

## 6. Which comparisons are truly independent

| Comparison | Independent? |
|---|---|
| CRT vs GCB, NGHGI/Official-sourced country-years (Annex I, BRA, KOR, THA, FRA, GBR, NOR, ...) | **No** (identical by construction, apart from re-mapping and extrapolated years) |
| CRT vs GCB, other countries (CDIAC/GGFR/GCP-CEM) | Yes for emissions; shares UN energy statistics |
| CRT vs PRIMAP-hist HISTCR | **No** |
| CRT vs PRIMAP-hist HISTTP | Partial; effectively EDGAR/FAOSTAT plus a CRT fallback |
| CRT vs EDGAR, fossil CO2 (1.A, 1.B, 2.A-2.D) | Yes for emissions; shares energy statistics (tests EFs/NCVs/allocation) |
| CRT vs EDGAR, CH4/N2O agriculture and energy | Yes (Tier 1 EFs; FAOSTAT/IEA activity data) |
| CRT vs EDGAR, landfill CH4 (5.A) | Partial (recovery rates from UNFCCC submissions) |
| CRT vs EDGAR, F-gases, Annex I | **No** (based on UNFCCC reporting) |
| CRT vs Climate TRACE modelled subsectors (see s4) | Yes |
| CRT vs Climate TRACE residual/implicit subsectors and sector totals | **No independent information beyond EDGAR/FAOSTAT/CEDS** |
| EDGAR vs Climate TRACE agreement as "two sources" | Counts once wherever CT is EDGAR-derived, EDGAR-floored or EDGAR-scaled |
| CRT vs inversions | Partial (prior dependence) |
