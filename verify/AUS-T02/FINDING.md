# AUS-T02: Australia 2024, CH4 national total excluding LULUCF (T02: CRT 1 + 2 + 3 + 5)

Verified 2026-12-07. Scratch and scripts: `/tmp/ghg-verify/AUS-T02/` (`decomp.py`, `edgar_dump.py`, `ct_dump.py`, `crt2024_tables.txt`, `nir1.txt`).

## 1. Recomputation from raw files (kt CH4, mass)

| Series | Pipeline | Recomputed | Reproduced? | Ratio to CRT |
|---|---|---|---|---|
| CRT (PRIMAP `AUS_CRTAI2026_V1.0`, raw `MD5E-s1254136--2329f4ba...csv`): 1 = 1,176.97, 2 = 2.68, 3 = 2,250.01, 5 = 483.13 | 3,912.79 | 3,912.79 | yes | 1.000 |
| EDGAR_2026 CH4: TOTALS BY COUNTRY 5,073.05 minus 5.B fossil fuel fires 0.60 | 5,072.45 | 5,072.45 | yes | 1.296 |
| Climate TRACE v5.13.0, CH4, all subsectors except forestry-and-land-use (incl. water-reservoirs 148 kt) and international transport | 7,149.84 | 7,149.84 | yes | 1.827 |

There is no pipeline bug. The three boundary caveats below do not change the result materially:
- **Fiscal year (P7).** CRT "2024" is July 2023 to June 2024 (NIR 2024 Vol. 1, s1, "financial year basis"). EDGAR and CT are calendar 2024.
- **Savanna burning.** Australia reports prescribed savanna and grassland fires in LULUCF 4.C (CH4 298 kt in 4.C.1), so T02 excludes them on the CRT side. The comparison is consistent because EDGAR does not estimate savanna burning and CT forestry is excluded.
- **EDGAR 2024 is a recent year**, likely fast-track or proxy-based for some sectors.

## 2. Decomposition (kt CH4, 2024)

| Source group | CRT | EDGAR | CT | EDGAR − CRT | CT − CRT |
|---|---|---|---|---|---|
| Coal mining (1.B.1 / EDGAR 1.B.1 / CT coal-mining) | 822.0 | 947.8 | 3,030.0 | +125.8 | **+2,208.0** |
| Oil & gas (1.B.2 / 1.B.2 / CT O&G production + transport + refining) | 257.3 | 518.6 | 807.6 | +261.3 | +550.4 |
| Enteric (3.A / 3.A.1 / CT enteric x3) | 2,101.2 | 2,897.9 | 2,057.5 | **+796.7** | −43.7 |
| Manure (3.B / 3.A.2 / CT manure) | 130.8 | 188.2 | 286.1 | +57.3 | +155.3 |
| Waste (5 / 4.A-E / CT waste) | 483.1 | 453.8 | 926.3 | −29.3 | +443.2 |
| Fuel combustion (1.A) | 97.7 | 33.1 | 25.1 | −64.5 | −72.6 |
| Rice, field burning, IPPU | 20.7 | 33.1 | 17.1 | +12.4 | −3.5 |
| **Total** | **3,912.8** | **5,072.5** | **7,149.9** | **+1,159.7** | **+3,237.1** |

The two "independent" datasets disagree on *where* the gap is:
- The EDGAR gap is 69% enteric, 23% oil & gas and 11% coal.
- The CT gap is 68% coal, 17% oil & gas and 14% waste. On enteric, CT agrees with the CRT to within 2%.

No single sector is above the inventory in both datasets by a similar amount.

## 3. Attribution by sector

**Enteric fermentation (EDGAR +797 kt): EMISSION-FACTOR/TIER, an independent-dataset issue. Not under-reporting.**
- Australia uses a country-specific Tier 2 method: Charmley et al. (2015), from Australian respiration-chamber data relating dry-matter intake to methane (NIR 2024 Vol. 1, s5.3, printed p.237).
- CRT Table 3.A (2024 workbook `MD5E-s4472363--e9f5ec59...xlsx`) gives implied EFs (kg CH4/head/yr) of: beef pasture **50.4** (26.9 M head), dairy 96.2, feedlot 28.9, sheep 6.67 (75.0 M head).
- EDGAR uses Tier 1-type default EFs with FAOSTAT populations. Its enteric figure is 1.38x the inventory.
- CT's cattle model (IPCC 2019 Tier 1/2, FAOSTAT/USDA cattle counts) lands at 2,058 kt, within 2% of the CRT.
- One independent line against another, with the inventory backed by published national measurement science, means this is a tier/EF difference. It is not corroborated.

**Coal mining (CT +2,208 kt, EDGAR +126 kt): EMISSION-FACTOR/TIER, with weak-to-moderate signs of some inventory underestimation for surface mines.**
- **What the CRT reports** (Table 1.B.1, 2024):
  - Run-of-mine production 575 Mt: 85.9 Mt underground, 488.8 Mt surface.
  - Underground: gross IEF 13.3 kg/t, minus 660.5 kt drained CH4 recovered or flared, giving 483.5 kt net. These are facility-measured data (NGER, Tier 3).
  - Surface: IEF **0.69 kg/t (≈1.02 m3/t)**, 338.5 kt. This is below both the state Tier 2 defaults in NIR Table 3.31 (printed p.120: NSW 3.2, Bowen Basin 1.65 m3/t). The reason is that mine-specific NGER Method 2 results and near-zero-EF brown coal pull the average down.
- **Why CT is so much higher:** CT uses GEM-modelled gas content times a 1.3-2.0 "adjacent seam" coefficient, with no Australian measurement data (CT coal README s2-3, Table S1). A 3.7x ratio (implied ~5.3 kg/t) is far outside what top-down studies show. Treat the CT coal number as an INDEPENDENT-DATASET issue for its size.
- **Corroboration for a *smaller* underestimate:**
  - EDGAR is +15%.
  - TROPOMI work over Queensland's Bowen Basin (Sadavarte et al. 2021, ES&T, doi:10.1021/acs.est.1c03976) found satellite estimates significantly higher than reported values at 2 of 3 locations. Ember's satellite synthesis reports about 40% more coal-mine methane than reported. These were read from search abstracts, not the full papers.
  - The NIR itself says NGER Method 1 for surface mines is being phased out from 1 July 2025, that Method 2 for surface mines is "under review", and that an Expert Panel on top-down methods has been set up (NIR s3.3.1.6, printed p.128).
- **Assessment:** surface-mine CH4 underestimation of roughly +15% to +40% of 1.B.1 (about 120-330 kt) is plausible and has two partly independent lines behind it (an EDGAR Tier 1 bottom-up estimate, and satellite studies). This does **not** support the CT magnitude. Label: EF/TIER (surface-mine method), with possible under-estimation flagged as "method under official review". This is not under-reporting.

**Oil & gas (EDGAR +261, CT +550 kt): EF/TIER.**
- CRT 1.B.2 = 257 kt.
- EDGAR (IEA activity data with IPCC default EFs) is 2.0x; CT (OPGEE) is 3.1x. Both are modelled bottom-up estimates, not measurements.
- The only top-down check the NIR cites supports the inventory for coal-seam-gas production in the Surat Basin. CSIRO GISERA and UNEP/Neininger et al. 2021 found losses of about 0.4-0.5% vs inventory rates of 0.40%/0.56% (NIR s3.3.2, printed p.157).
- Offshore and LNG-plant venting are not covered by that check.
- Assessment: an EF difference. Under-estimation in offshore/LNG is possible but unverified, so it is not attributable.

**Waste (CT +443 kt): INDEPENDENT-DATASET issue.**
- CRT 5.A = 372.4 kt net, after 102.6 kt flared and 204.7 kt recovered for energy. Gross generation is ≈680 kt (CRT Table 5.A).
- CT solid-waste-disposal is 869 kt, above even the gross generation with no capture. CT's method takes max(site sum, EDGAR), capped at 3x EDGAR (INDEPENDENCE.md s4), so it is unlikely to reflect Australia's ~45% landfill-gas capture.
- EDGAR 4.A (372.43) and 4.B (4.85) equal CRT 5.A/5.B exactly. EDGAR waste is **not independent** of the inventory here.

**Combustion (−65/−73 kt), manure (+57/+155 kt), other:** small, EF-driven. The CRT is higher for combustion, mainly 1.A.4.b residential wood heaters (33.3 kt) and 1.A.1.c (36.1 kt).

**No TRANSCRIPTION/REPORTING ERROR found.** The CRT sector totals sum exactly, and the implied EFs are internally consistent and within IPCC ranges.

## 4. Confidence
- Step 1 (reproduction): **high**.
- Enteric gap is a tier/EF difference, with EDGAR as the outlier: **high** (CT and the CRT agree).
- CT coal and waste excesses are dataset issues: **medium-high**.
- A modest real underestimate in surface coal-mine CH4: **low-medium**. It is plausible, not established.
- Oil & gas attribution: **low**.

## 5. What would change the conclusion
- The outcome of the NGER Method 2 surface-mine review, or the Expert Panel report. If recalculated surface IEFs rise toward the state defaults (1.65-3.2 m3/t), 1.B.1 would rise by a few hundred kt.
- Mine-level TROPOMI/EMIT or aircraft inversions for the Bowen and Hunter basins compared with NGER facility data for the same year (fiscal-year aligned).
- Top-down estimates for LNG export plants and offshore facilities, for 1.B.2.
- EDGAR's actual enteric EFs and populations for AUS. If they are 2019-refinement Tier 1 values, the enteric gap is purely methodological.

## 6. Plain-language summary
Australia reports about 3.9 million tonnes of methane for 2023-24, excluding land use. EDGAR estimates 30% more and Climate TRACE 83% more. We reproduced all three numbers exactly from the raw files. The two outside estimates disagree with each other about where the extra methane comes from, so neither confirms the other:
- **EDGAR's extra** is mostly cattle digestion. Australia calculates that with its own measured relationships, and Climate TRACE's cattle estimate matches Australia's. So this part reflects EDGAR's generic default factors.
- **Climate TRACE's extra** is mostly coal mines, plus landfills and oil and gas. Its coal number comes from a generic gas-content model that ignores the methane Australian mines capture, and its landfill number exceeds what Australia's landfills would emit even with no gas capture at all.

The one area where independent evidence points the same way is open-cut coal mines. EDGAR, satellite studies over Queensland, and the government's own review of its surface-mine method all suggest this source may be somewhat underestimated, perhaps by 15-40% of coal-mine methane. That is far less than Climate TRACE implies. Overall, the inventory differs from these datasets mainly because they use different methods, not because of clear under-reporting.
