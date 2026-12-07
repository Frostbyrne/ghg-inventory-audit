# IDN-F01: Indonesia 2022, 1.B.1 fugitive CH4 from solid fuels

Verified 2026-12-07. Scratch: /tmp/ghg-verify/IDN-F01/. Units are kt (Gg) CH4.

## 1. Numbers: pipeline vs independent recomputation

| quantity (2022) | pipeline (gaps.csv) | recomputed from raw | source |
|---|---|---|---|
| CRT 1.B.1 CH4 | 151.5702 | **151.5702** | PRIMAP parse `crt/raw/MD5E-s447160--dcde4037b8912ed5b7297766e8efd889.16.csv` (IDN_CRT1_V0.16). Identical to the original workbook `IDN-CRT-2024-V0.16-2022-20241212-204251_started.xlsx`, Table1.B.1 row 10 |
| EDGAR 1.B.1 (fossil + bio) | 7458.4587 | 7404.2261 + 54.2326 = **7458.4587** | `EDGAR_CH4_1970_2025.xlsx`, sheet IPCC 2006, IDN rows 1.B.1 fossil/bio, Y_2022 |
| Climate TRACE coal-mining | 1309.2862 | **1309.2862** | cached response `80f9816891c8e3cf7911e2d8c40f31f5784e3811.json` (rankings, gas=ch4, 2022, subsectors=coal-mining) |

**Reproduced exactly.** One minor issue: the crosswalk caveat for F01 says to report EDGAR fossil and bio separately, but the pipeline sums them (`dataset_codes = 1.B.1[fossil] + 1.B.1[bio]`). The bio part (54.2 kt, probably charcoal production) has no counterpart in the CRT, where 1.B.1.b is "NE". Fossil-only EDGAR is 7404.2 kt, a ratio of **48.9x** instead of 49.2x. This changes nothing material.

## 2. Attribution

### CRT construction (Table1.B.1 2022 and NID1 s3.6.1, pp.47-50)
- All coal is treated as surface mining: AD = 565.56 Mt. Underground rows (1.B.1.a.i) are "NE". Abandoned mines, 1.B.1.b and 1.B.1.c are NE/NO.
- IEF mining = 0.201 kg/t, which is 0.3 m3/t x 0.67 kg/m3. That is the **IPCC 2006 *low* Tier 1 surface EF** (for overburden < 25 m). IEF post-mining = 0.067 kg/t (0.1 m3/t). The total is 0.268 kg CH4/t.
- The NID states the method is Tier 1, all "surface mines with a maximum depth of 25 meters" (s3.6.1.1). Its improvement plan (s3.6.1.7, p.50) itself says that pit depths may now exceed 25 m "requiring EF replacement". It also says underground mining must be covered and that the 2019 Refinement EFs should be adopted.

### (a) ACTIVITY DATA: explains about 2.5% of the CT gap and about 0.4% of the EDGAR gap
The production implied by the CRT (emissions / 0.268) is 563.7 Mt in 2020, 614.0 Mt in 2021 and **565.6 Mt in 2022**. The 2020 and 2021 values match published national production (2021 = 614 Mt). For 2022, published production is 668.75 Mt (ESDM tally to 27 Dec 2022, via Argus) to about 687 Mt (Statista/ESDM). The NID's own text gives 347 Mtoe for 2022 (s3.6.1.2), which at about 0.5 toe/t corresponds to about 690 Mt, not 566 Mt. So the 2022 AD appears to be **15-18% low**. That is +27.6 to +32.6 kt at the CRT's IEF. Cause not determined: it could be a stale value or a unit/conversion slip in the 2022 AD (medium confidence).

### (b) EMISSION FACTOR / TIER: the main driver of the gap with Climate TRACE
At 668.75-687.4 Mt:
- IPCC 2006 Tier 1 surface *average* (1.2 + 0.1 m3/t = 0.871 kg/t) gives 582-599 kt.
- IPCC 2006 Tier 1 surface *high* (2.0 + 0.2 m3/t = 1.474 kg/t) gives 986-1013 kt.
- CT coal-mining (1309 kt) implies about 1.9-2.0 kg/t (about 2.9 m3/t). CT computes this from mine-level GEM data, with gas content by depth and rank (Kholod et al. 2020) x 1.65 (CT coal doc s2.2.2.1).

Of the CT gap of 1,158 kt:
- AD accounts for about 30 kt (3%).
- Moving from the low to the average default accounts for about 410 kt (35%).
- Moving to the high default accounts for a further about 410 kt (35%).
- The remaining about 300 kt (25%) is consistent with CT's deeper/gassier mine-level gas contents and/or some underground production, which the CRT reports as NE.

Ember (2024, "Uncovering Indonesia's hidden methane problem") independently argues the same two points: the surface EF is outdated (about 4x if corrected) and underground mines are omitted. Ember is an advocacy analysis and was not re-verified here.

### (c) INDEPENDENT-DATASET ISSUE (EDGAR): most of the EDGAR gap is not explained by the inventory's choices
EDGAR fossil 1.B.1 divided by the CRT-implied production gives about 7.3 kg/t in 2000-2008, rising to **10.6 kg/t in 2018-2021** and about 10.8-11.1 kg/t in 2022 at 669-687 Mt (computed in `/tmp/ghg-verify/IDN-F01/ts.py`). That is about 16 m3/t, which is in the range of IPCC *underground* Tier 1 factors (18 + 2.5 m3/t = 13.7 kg/t). It is also 7x the IPCC high surface default, and 5.6x CT's mine-level estimate. Indonesian production is overwhelmingly open-pit (NID s3.6.1; GEM via CT). So EDGAR's level is hard to reconcile with any published surface-mining factor. Even a fully "high-EF + correct AD" inventory (about 1,000 kt) or CT (1,309 kt) explains only about 15-20% of the EDGAR gap. The remaining roughly 6,100 kt is attributable to EDGAR's EF/mine-type assumption for Indonesia. I did not check EDGAR's Indonesia-specific coal-mining assumption against its documentation; this is the main open item.

### Not supported
"Under-reporting" in the sense of deliberate omission is not supported. The inventory applies a documented IPCC Tier 1 method transparently. Choosing the *low* default and leaving underground mines NE is a methodological choice that the party itself flags for improvement. Together with the probable low 2022 AD, this plausibly makes the inventory a substantial underestimate: on the order of 4-9x, judging from the IPCC average/high defaults and CT. That rests on two independent lines (IPCC default ranges + CT mine-level model, also Ember), but it is not established by direct measurement.

## 3. Confidence
- Pipeline reproduction: high.
- Inventory uses IPCC low surface EF, all-surface assumption, underground NE: **high** (CRT Table1.B.1 + NID text).
- 2022 AD about 15-18% low: **medium** (published production figures vary between 669 and 687 Mt; HEESI 2023 not checked directly).
- Inventory likely low by about 4-9x relative to IPCC average/high defaults and CT: **medium**.
- EDGAR's 49x ratio is driven mainly by an underground-like EF in EDGAR, i.e. an independent-dataset issue: **medium-low** (inferred from implied EF; EDGAR's country assumption not documented here).

## 4. What would change the conclusion
- HEESI 2023 coal production table for 2022. If it gives about 566 Mt, the AD part disappears.
- EDGAR documentation showing a large Indonesian underground share or basin-specific gas contents. That would shift part of (c) toward "inventory omits underground mines".
- Satellite CH4 inversions over the Kalimantan/Sumatra coal basins (for example TROPOMI-based studies). These could arbitrate between about 0.6, 1.3 and 7.4 Mt CH4/yr.
- A BTR2/NID2 recalculation adopting 2019 Refinement EFs and underground mines, as the NID plans.

## 5. Plain-language summary
Indonesia's inventory reports about 152 thousand tonnes of methane from coal mining in 2022. Climate TRACE estimates about 1.3 million tonnes and EDGAR about 7.4 million tonnes. We reproduced all three numbers from the raw files. Indonesia's figure comes from treating all its coal as shallow open-pit mining and using the lowest IPCC default emission factor. Its own report says that assumption is out of date and should be revised. The 2022 coal tonnage used also appears to be about 15-18% below published production. Using IPCC's average or high default factors would raise the estimate 4-7-fold, to 0.6-1.0 million tonnes, which is close to Climate TRACE's mine-by-mine estimate. EDGAR's much higher number implies a per-tonne factor typical of deep underground mines, which does not fit Indonesia's mostly open-pit industry. EDGAR is therefore probably the outlier rather than a measure of the "true" gap. The inventory differs from independent estimates mainly because of emission-factor choices. This is likely an underestimate, but it is not evidence of deliberate under-reporting.

## Sources
- CRT workbook and NID1 from the PRIMAP mirror (`downloaded_data/UNFCCC/Indonesia/BTR1/`, commit 8579481e).
- [Argus: Indonesia raises 2023 coal output target (2022 output 668.75 Mt)](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2406030-viewpoint-indonesia-raises-2023-coal-output-target)
- [Statista: coal production in Indonesia (2022 >687 Mt)](https://www.statista.com/statistics/1091859/coal-production-in-metric-tons-in-indonesia/)
- [Tempo: 2022 target 663-664 Mt; 2021 = 614 Mt](https://en.tempo.co/amp/1541693/2022-coal-production-will-grow-to-664-million-tons-says-esdm)
- [Ember (2024): Uncovering Indonesia's hidden methane problem](https://ember-energy.org/latest-insights/uncovering-indonesias-hidden-methane-problem/)
- [Climate TRACE coal-mining methodology](https://github.com/climatetracecoalition/emissions-methodology/blob/27636d7537519ca09259c302249aede8dd4e00b5/Sector-Methodologies/1-Sectors/fossil-fuel-operations/coal-mining/README.md)
