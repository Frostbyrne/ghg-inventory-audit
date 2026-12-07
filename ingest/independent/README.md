# ingest/independent: independent national GHG estimates in canonical long format

This directory fetches four independent datasets and converts them to the project's
canonical long CSV. Only code, crosswalk tables, pins and the manifest live here. All
downloaded data, API caches and outputs go to `/tmp/ghg-data/indep/`:

| path | contents |
|---|---|
| `/tmp/ghg-data/indep/raw/<source>/` | raw downloads, verified against `PINS.json` |
| `/tmp/ghg-data/indep/cache/ctrace/<dataVersion>/` | one JSON file per Climate TRACE API response, plus `responses_index.csv` |
| `/tmp/ghg-data/indep/out/` | canonical CSVs and `coverage.csv` |

## Run

```sh
ingest/independent/run_all.sh          # all four sources plus the coverage report
# or one source at a time:
nice -n 19 taskset -c 6,7 /tmp/ghg-data/venv/bin/python -I ingest/independent/<src>/fetch.py
```

Each fetch script re-downloads only what is missing, so re-runs are cheap.

- The file-based sources (EDGAR, GCB, Deng) stop if an upstream file's sha256 differs from `PINS.json`. Re-run with `--repin` once you have reviewed the change.
- Climate TRACE pins `dataVersion` from `/v7/metadata`. It aborts if the version changes during a run. `--data-version vX.Y.Z` makes it refuse to run unless the API serves that exact version.

## Canonical format

Columns: `source, version, iso3, year, sector_code, sector_scheme, gas, value, unit, lulucf, detail`.

- **gas** is one of CO2, CH4, N2O, HFCs, PFCs, SF6, NF3, FGASES, CO2e_AR5.
- **unit** is `Gg` (mass) or `Gg CO2e AR5`. There is one documented exception: Climate TRACE F-gases use `Gg CO2e AR6` (see below).
- **lulucf** is `LULUCF` for land-use rows and empty otherwise. This matches `ingest/crt`.
- **detail** is free text, and its meaning depends on the source:
  - EDGAR: the fossil_bio class.
  - Deng: model, observation type and run.
  - GCB: a fixed label.
- **Uniqueness:** rows are unique on (source, iso3, year, sector_code, sector_scheme, gas, unit, detail). Several sources have rows that must not be added together. See the notes for each source.
- **Non-country codes** follow the GCB convention:
  - `XIA` international aviation, `XIS` international shipping, `WLD` world.
  - Pseudo codes for groups: `SCG`, `ANT`, `EUU`, `X_GULF`, `X_KAZTKM`, `X_*`.

| output file | source | sector_scheme | license |
|---|---|---|---|
| `edgar_2026_ccby_long.csv` | EDGAR_2026_GHG: CH4, N2O, SF6/NF3 mass, HFC/PFC/SF6/NF3 CO2e AR5; booklet LULUCF | EDGAR_IPCC2006, EDGAR_LULUCF | CC BY 4.0 |
| `edgar_2026_ieaco2_RESTRICTED_long.csv` | IEA-EDGAR fossil CO2 (Gg); EDGAR all-GHG CO2e_AR5 by sector | EDGAR_IPCC2006 | **CC BY-NC-ND 4.0, local use only** |
| `ctrace_v7_long.csv` | Climate TRACE v7 API, dataVersion pinned (v5.13.0 on 2026-12-07) | CTRACE | CC BY 4.0 |
| `gcb_2026v11_long.csv` | GCB fossil CO2 2026v11 by fuel | GCB_FUEL | CC BY 4.0 |
| `deng2022_inversions_long.csv` | Deng et al. 2022 inversions, one row per model run | INVERSION | CC BY 4.0 |
| `deng2022_inversions_ensemble.csv` | median/min/max across those runs | INVERSION | CC BY 4.0 |

`MANIFEST.csv` has one row per raw file and one per derived file. Columns: source, version, kind, url, retrieved_utc, upstream_date, sha256, bytes, license, local_path, note. `PINS.json` holds the sha256 pins. `COVERAGE.md` is produced by `coverage.py`. It contains counts only, never emission values.

## Licenses and redistribution (read before publishing anything)

- **IEA-EDGAR CO2 (fossil CO2 in EDGAR) is CC BY-NC-ND 4.0.** The workbook says: "IEA-EDGAR CO2 (v5) data are based on data from IEA (2025) Greenhouse Gas Emissions from Energy … licensed under CC BY-NC-ND 4.0. Users of IEA-EDGAR CO2 data should contact the IEA at compliance@iea.org for permission to use."
  - We must not redistribute it raw or in a modified form. That covers per-sector or per-country CO2 values and anything that lets someone rebuild them, such as the CO2e_AR5 totals, which contain the CO2.
  - Only derived comparison statistics may be published, for example ratios, gaps or flags against inventories.
  - For that reason the CO2 data and every CO2e_AR5 total are kept apart in `edgar_2026_ieaco2_RESTRICTED_long.csv`. Never commit, upload or attach that file.
  - The EDGAR booklet's GHG total sheets also contain IEA CO2. We read only its `LULUCF_countries` sheet.
- **The rest of EDGAR (CH4, N2O, F-gases, LULUCF) is CC BY 4.0** under the EU reuse policy (`copyright.txt` in the FTP directory).
  - Cite: Crippa, M., Guizzardi, D., Pagani, F., Banja, M., Ciarlantini, S. et al., *GHG emissions of all world countries – 2026 Report*, Publications Office of the EU, 2026, doi:10.2760/7717504. Also cite https://edgar.jrc.ec.europa.eu/dataset_ghg2026.
- **Climate TRACE is CC BY 4.0**, except for third-party datasets listed at https://climatetrace.org/terms. Cite the dataVersion you used.
- **GCB fossil CO2 2026v11 is CC BY 4.0.** Cite doi:10.5281/zenodo.23667912 and the Global Carbon Budget 2026 (Friedlingstein et al.).
- **Deng et al. reconciliation 2022 is CC BY 4.0.** Cite doi:10.5281/zenodo.13887128 and Deng et al. 2022, ESSD 14:1639.

## Source notes and pitfalls found while ingesting

### EDGAR_2026_GHG (JRC)

- **Source files:** from `https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/EDGAR/datasets/EDGAR_2026_GHG/`, each file being a zip with one xlsx inside.
  - We use the `IPCC 2006` sheet: header on row 10, unit Gg, years 1970–2025. Only 1990–2025 is kept.
  - The files are dated 2026-09-18.
- **Sector codes** are EDGAR's aggregated IPCC 2006 codes, for example `1.A.1.bc`, `1.B.1`, `3.C.7`, `5.B`. They are coarser than CRT codes and some are combined, so map them with the project crosswalk.
- **fossil_bio is in `detail`.** This flag describes the fuel or carbon class of the activity. It is not the origin of the CH4. Enteric fermentation (3.A.1), for example, is labelled `fossil`.
  - Rows are disjoint, so sum fossil and bio to get sector totals.
- **GWP basis, verified from the files:**
  - EDGAR's CO2e uses AR5 with CH4 = 30 for 1.B (fugitive), 2.B, 2.C and 5.B, and CH4 = 28 everywhere else. N2O = 265.
  - The ETF/CRT uses CH4 = 28 throughout.
  - So do not compare EDGAR's CO2e_AR5 with CRT CO2e directly. Recompute CO2e from mass with the ETF GWPs. The fugitive-CH4 artefact is +7% (30/28) on 1.B.
- **F-gases:**
  - Only SF6 and NF3 are kept in mass, because per-species HFC/PFC masses do not fit the canonical gas list.
  - HFCs, PFCs, SF6 and NF3 come in Gg CO2e AR5 from `EDGAR_AR5g_F-gases`.
  - SF6 and NF3 therefore appear twice, once per unit. Never add the two units.
  - The AR5g CO2e file has no 2025 values (it ends in 2024). Mass F-gases run to 2025.
- **LULUCF:**
  - The main EDGAR files contain no LULUCF.
  - The booklet's `LULUCF_countries` sheet comes from Grassi et al. and GWIS fires. It is in Mt CO2e AR5, converted here to Gg.
  - Its sectors become `LULUCF:Deforestation|Forest Land|Organic Soil|Other Land|Fires|Net`, with `lulucf=LULUCF`.
  - `LULUCF:Net` (CO2e_AR5) is the sum of the others, so do not add it to them.
  - CH4 and N2O from fires are in `Gg CO2e AR5`.
- **Merged country groups** (handled explicitly; see `edgar/edgar_country_groups.csv`; checked against the names on the 2026 booklet):
  - **Merged, main member's ISO3 kept:**

    | EDGAR code | covers |
    |---|---|
    | CHE | Switzerland + Liechtenstein |
    | ESP | Spain + Andorra |
    | FRA | France + Monaco |
    | ITA | Italy + San Marino + Holy See |
    | ISR | Israel + Palestine |
    | SDN | Sudan + South Sudan, all years |

  - **Non-ISO codes kept:**
    - SCG is Serbia + Montenegro (Kosovo assumed included).
    - ANT is the former Netherlands Antilles (Curaçao, Sint Maarten, BES).
  - When comparing, sum the member Parties' inventories before comparing them with the EDGAR row. The other choice is to drop the row. The PSE and SSD shares are not negligible.
  - The script fails if any member starts to appear as a separate EDGAR row, or if a merged code disappears.
  - **"India +" is not a merged country.** It is the value of `C_group_IM24_sh`, an IMAGE-24 region label (for example AFG is in region "India +"). That column is dropped. India itself is the separate row `IND`.
  - CHN is mainland China only. HKG and MAC are separate rows.
  - AIR and SEA are renamed XIA and XIS.

### Climate TRACE (API v7)

- **Endpoint:** `GET /v7/rankings/countries?gas=G&start=Y&end=Y&subsectors=S`.
  - One call returns all 252 country codes for one subsector, gas and year, so the full matrix takes 68 subsectors × 11 years × 3 gases, plus F-gases: 2,222 calls.
  - Calls are spaced at least 0.5 s apart (2 requests/s or fewer), with backoff on 429/5xx. They are cached by URL under the dataVersion.
- **Years:** 2015 to the last complete year. In v5.13.0 coverage runs to 2026-09, so 2015–2025 is fetched and the partial year 2026 is skipped.
- **Sectors and units:**
  - `sector_code` is `<sector>/<subsector>`. The subsector-to-sector map comes from the API and is saved as `ctrace/ctrace_subsector_to_sector.csv`.
  - A built-in check compares each sector total from the API with the sum of its subsectors (year 2023).
  - Units are tonnes in the API, converted to Gg.
- **GWP is AR6, verified from the API:**
  - enteric CH4: co2e_100yr / ch4 = 27.0
  - coal-mining CH4: 29.8
  - fertiliser N2O: 273
- **F-gases:** individual species are not served at country level. Only `co2e_100yr` of the fluorinated-gases sector is available, so it is output as `gas=FGASES, unit="Gg CO2e AR6"`. This is the one deliberate deviation from the canonical units: relabelling AR6 as AR5 would be wrong. Use it only as a CO2e comparison.
- **Sectors that need care:**
  - **Forestry and land use** (`lulucf=LULUCF`) mixes gross clearing, degradation and fires with `net-*` and `removals` subsectors. It is not the inventory LULUCF definition (see scout/method.md). Never sum all of its subsectors blindly.
  - **International aviation and shipping** are subsectors attributed to countries. Exclude them for comparisons with inventory national totals.
- **Older versions:** the API serves only the current dataVersion. Earlier releases are archived on Zenodo (for example https://zenodo.org/records/20414751).

### GCB fossil CO2 2026v11

- **Source file:** Zenodo 23667912, `GCB2026v11_MtCO2_flat.csv`. Territorial emissions in MtCO2, converted to Gg. Years 1990–2025 are kept.
- **Sector codes:** TOTAL, COAL, OIL, GAS, CEMENT, FLARING, OTHER. TOTAL is the sum of the others (checked to within 1e-5).
- **Codes:**
  - KSV becomes XKX.
  - Three historical rows with no ISO code get X_* codes.
  - Bunkers (XIA, XIS) are not in national totals.
- **Not independent for Annex I:** GCB national data for Annex I are largely built from the UNFCCC inventories (scout/method.md, P13), so they are not an independent check for Annex I Parties.

### Deng et al. 2022 inversions (Zenodo 13887128)

- **Coverage:** CH4 (TgCH4, 2000–2020, 15 runs), N2O (TgN2O, 1995–2020, 4 models) and CO2 NEE over managed land (TgC, kept from 1990, 9 models). Units are converted to Gg, and CO2 is also multiplied by 44/12.
  - CO2 rows use sector `LULUCF_NEE_land` or `LULUCF_NEE_land_cor`, where `land_cor` includes the lateral river and trade adjustment. They carry `lulucf=LULUCF`.
- **Areas:** 23 countries plus the EU (coded `EUU`), and two CH4-only groups, `X_GULF` and `X_KAZTKM`. See `deng/deng_country_map.csv`.
- **Prior families:** CH4 runs come in two families. `CH4_2022_V1` uses EDGAR priors, so it is not independent of EDGAR. `CH4_2022_V2` uses GAINS priors.
- **Data defects in the published files** (handled here; not reported to the authors):
  1. Exact zeros in the CH4 file are placeholders. Every V1 value of MIROC4-ACTM inv1 and of the three NIES runs is 0 for all countries and years. All 2,088 zeros are dropped as missing.
  2. The published CH4 `ant` is **not** `agrw + fos`, contrary to the record's README. Its median difference is −58%; for example BRA in 2015 has agrw 18.2, fos 1.1 and ant 1.2 Tg. Those rows are kept as `ant_published` and excluded from ensembles. `ant` is re-derived per run as `agrw + fos`. The derived values match the literature (BRA about 22–23 Tg, USA 26–34 Tg).
- **Ensemble file:** `ensemble=all|in-situ|satellite|CH4_2022_V1|CH4_2022_V2; stat=median|min|max; n=k`. Never add ensemble rows to run rows.
- **The 2025 update is restricted:** files in Zenodo 21874126 are access-restricted, so they were not used.

## Files in this directory

- `common.py`: download, pinning, manifest and canonical-CSV validation.
- `edgar/fetch.py`, `edgar/edgar_country_groups.csv`
- `ctrace/fetch.py`, `ctrace/ctrace_subsector_to_sector.csv`, `ctrace/ctrace_countries.csv` (both CSVs are written by the fetch)
- `gcb/fetch.py`
- `deng/fetch.py`, `deng/deng_country_map.csv`
- `coverage.py` writes `COVERAGE.md` and `/tmp/ghg-data/indep/out/coverage.csv`.
- `run_all.sh`, `MANIFEST.csv`, `PINS.json`
