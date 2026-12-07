# RUS-T01: Russia 2024 fossil CO2 total (excl. LULUCF and bunkers)

Verdict: **gap CONFIRMED for EDGAR (+12.4%). Climate TRACE's +19.7% is overstated by a pipeline boundary bug (corrected: +16.3%). GCB is NOT an independent check (it *is* the inventory).** Part of the EDGAR gap is explained by an emission factor (about 25 Mt) and by vintage and step effects. The rest (about 100-195 Mt) is an activity-data and allocation difference between the IEA energy balance and the inventory's sectoral fuel data. It cannot be resolved from public files. Under-reporting is **not** established.

Inventory: RUS CRTAI2026 V1.0, year 2024.
- Parsed CSV: `/tmp/ghg-data/crt/raw/MD5E-s1110775--3b294fb5e7c9094239c520faf3f9c5bb.0.csv` (md5 verified).
- Raw workbook `RUS-CRT-2026-V1.0-2024.xlsx` (R2 key `MD5E-s3742439--45aba5a50214f3153438b91f01384300.xlsx`).
- NID 2026, vol. 1 (R2 key `MD5E-s12135891--029c676c7e0c63ca5eea7147acc4bfae.pdf`). Both came from PRIMAP's mirror (`downloaded_data/UNFCCC/Russian_Federation/`) and are md5 verified. Copies: `/tmp/ghg-verify/RUS-T01/dl/`.

## Step 1: independent recomputation

| kt CO2, 2024 | pipeline gaps.csv | recomputed from raw | reproduced? |
|---|---|---|---|
| CRT T01 = 1 + 2 + 5.C | 1,787,353.5 | 1,590,745.3 + 196,608.2 + 0.0 = 1,787,353.5 | yes (0.00%) |
| EDGAR T01 | 2,008,149.5 | all fossil 2,015,405.2 − 3.C.2 (6,904.9) − 3.C.3 (350.8) = 2,008,149.5 (IEA_EDGAR_CO2 xlsx, RUS Y_2024; no 4.C or 5.B rows for RUS) | yes |
| CT T01 | 2,139,157.9 | 2,139,157.9 (raw cached API responses; 68 subsectors; no duplicate URLs) | yes |
| GCB Total | 1,788,469.6 | 1,788.470 Mt (GCB2026v11_MtCO2_flat.csv) | yes |

Ratios: EDGAR **1.124**, CT **1.197**, GCB **1.0006**.

The arithmetic is correct. **Pipeline issues found:**
1. **CT boundary bug.** The T01 CT expression keeps `agriculture/other-agricultural-soil-emissions`. CT defines its CO2 as FAOSTAT *drained organic soils* + EDGAR liming + urea (CT methodology `2-Cross-Cutting/other-sectors` README, Table S2 "Other Agricultural Soil Emissions"; Table S3 maps it to 3.D.1.f, 3.G and 3.H).
   - For RUS 2024 this subsector is **61.3 Mt CO2**. About 54 Mt of it is drained organic soils (61.3 minus EDGAR liming 6.9 and urea 0.35), which the CRT reports under LULUCF (sector 4). The rest (liming and urea) is CRT 3.G/3.H, which the T01 CRT side excludes by design.
   - Corrected CT: 2,077.8 Mt, **+16.3%** (not +19.7%).
   - Fix: add `agriculture/other-agricultural-soil-emissions` (and `agriculture/cropland-fires` for safety) to the T01 CT exclusions.
2. **GCB is not independent for RUS.** The pipeline does label the row "not-independent for Annex I". But GCB2026v11_sources_flat.csv labels RUS 2021-2024 Total as "NGHGI and GCP-CEM", and even the GCP-CEM cement value (26.468 Mt) equals CRT 2.A.1 (26,467.8 kt). The 0.06% agreement is therefore circular and carries **zero** evidential weight. GCB should be dropped from any RUS T01 ranking (method.md P13).

## Step 2: attribution of the EDGAR gap (+220.8 Mt)

Sector decomposition (`/tmp/ghg-verify/RUS-T01/decomp_RUS.txt`, Mt CO2, 2024):

| block | CRT | EDGAR | EDGAR − CRT |
|---|---|---|---|
| 1.A.1.a power and heat | 776.4 | 896.0 | +119.6 |
| manufacturing + steel/coke complex (1.A.2 + 1.B.1 + 2.C; reallocation-invariant) | 241.9 | 354.9 | +113.0 |
| oil and gas own use + pipelines + fugitive/flaring (1.A.1.b+c + 1.A.3.e + 1.B.2) | 187.7 | 234.2 | +46.5 |
| transport excl. pipelines (1.A.3.a-d) | 255.5 | 203.1 | −52.4 (road −57) |
| buildings 1.A.4 + 1.A.5 | 233.7 | 223.5 | −10.2 |
| IPPU excl. 2.C | 92.2 | 96.5 | +4.3 |
| **T01** | **1,787.4** | **2,008.1** | **+220.8** |

Notes on the allocation:
- Steel and coke reallocation is large but is handled by the combined block.
  - NID 2026 vol. 1, p. 49 (section 3.2): all coke used in ferrous metallurgy is reported in 2.C.1. It is excluded from 1.A.2.a. Natural gas used as reductant in BF, DRI, steel and sinter is also counted in 2.C.
  - Result: CRT 2.C = 104.4 Mt vs EDGAR 17.4. Conversely EDGAR 1.B.1 = 55.4 vs CRT 0.15.
- Oil and gas own use is in CRT 1.A.1.c.ii (47.0 Mt), but EDGAR puts it in 1.A.1.bc and 1.A.3.e.

Causes, quantified where possible:

1. **EMISSION FACTOR (about 25-28 Mt, about 12% of the gap): natural gas.**
   - The CRT uses 54.4 t CO2/TJ for gaseous fuels in every sector (Table1.A(a)s1 rows 13, 20, 27, 41, 48, 62). IEA-EDGAR uses IPCC defaults (Banja2025 s2.2), and the default for natural gas is 56.1 t/TJ.
   - On the CRT's own sectoral gas use of 14,456 PJ that is 24.6 Mt. On reference-approach gas of 16,224 PJ it is 27.6 Mt.
   - 54.4 lies inside the IPCC 95% range (54.3-58.3) and suits Russia's methane-rich gas. This is a legitimate Tier 2 choice, not an error.
2. **ACTIVITY DATA / ALLOCATION (most of the remaining ~195 Mt; magnitude not separable from public data).**
   - **The inventory's own fuel balance does not reconcile fuel by fuel.** Table1.A(c) (raw workbook):

     | fuel | reference approach (excl. non-energy use) | sectoral approach | RA vs SA (energy) | RA CO2 | SA CO2 |
     |---|---|---|---|---|---|
     | gas | 16,224 PJ | 14,456 PJ | +12.2% | 882.6 Mt | 786.4 Mt |
     | liquids | 4,495 PJ | 5,673 PJ | −20.8% | 327.5 Mt | 411.5 Mt |
     | solids | 2,723 PJ | 3,174 PJ | −14.2% | | |
     | "other fossil" | 0 | 309 PJ / 44.3 Mt in SA | | | |
     | **total energy** | | | **−0.7%** | **1,465.3 Mt** | **1,516.7 Mt (−3.4%)** |

     The NID attributes the differences to transformation losses (counted in the RA but not in the SA), apparent-consumption artefacts for primary and secondary oil, and coke and blast-furnace-gas accounting (NID vol. 1, Table 3.6 and text on pp. 38-39). The **total** fuel energy matches the supply balance to within 0.7%. The inventory is therefore not missing energy in aggregate by its own check, but its fuel mix and sectoral allocation differ from the supply statistics. That is where IEA-based EDGAR, which allocates from the IEA balance, can diverge.
   - **EDGAR is higher in power (+120 Mt) and manufacturing (+113 Mt)** and lower in road transport (−57 Mt). This pattern fits a different sectoral fuel allocation and IEA's treatment of energy-industry own use and losses. It does not fit a single missing source.
   - IEA's Russia balance is not public at this level, and IEA data for Russia after 2022 are partly estimated **[unverified]**. Activity data cannot be quantified further without it.
3. **VINTAGE and step change (P8): about 33 Mt of recalculation, and a ratio step in 2021.**
   - Russia recalculated 2021 energy CO2 down by 33.3 Mt between the CRF2023 submission (sector 1 = 1,501.4 Mt) and CRTAI2025/2026 (1,468.0 Mt). The changes were in 1.A.1.a (770.5 to 741.4) and 1.A.3.e pipelines (53.7 to 33.4). Source: PRIMAP extracts `RUS_CRF2023_13042023.csv` vs `RUS_CRTAI2025_V1.0.csv`, in `/tmp/ghg-verify/RUS-T01/prev/`.
   - The EDGAR/CRT ratio was stable at 1.06-1.09 over 2005-2020. It stepped to 1.16 (2021), 1.15 (2022), 1.14 (2023) and 1.12 (2024) (`series.py` output).
   - The step comes from EDGAR 1.A.1.a rising 81 Mt in 2020-21 (CRT +23 Mt) and from the CRT pipeline-transport drop (52.0 to 33.4 to 27.1 Mt, 2020-22).
   - So about 5 percentage points of the current 12.4% gap is new since 2021. The long-run baseline is about 6-9%, which is typical for IEA-EDGAR against a Tier 2 inventory.
4. **TRANSCRIPTION ERROR: none found.**
   - IEFs are plausible: gas 54.4, solids 86-95, liquids 72.5 t/TJ, and coal in power 95.3 t/TJ.
   - Units are consistent (kt). There are no order-of-magnitude jumps.
   - The reference/sectoral difference (−3.4%) is within the 5% guideline.
5. **INDEPENDENT-DATASET ISSUES.**
   - CT is only partly independent. Its power/other-energy-use (285.8 Mt), other-solid-fuels (43.9 Mt), railways, other-transport (73.9 Mt), buildings and other-manufacturing are EDGAR- or CEDS-derived (INDEPENDENCE.md s4). CT therefore largely repeats EDGAR.
   - Corrected CT vs CRT by block: power +75.9; oil and gas (production 157.9 + transport 89.6 + refining 58.9 = 306.4 vs CRT 1.A.1.b + 1.A.1.c.ii + 1.A.3.e + 1.B.2 = 186.0) +120.4; solid fuels +54.0 (EDGAR residual); manufacturing and mining −3.1 (agrees); buildings +15.5; domestic transport +27.9.
   - CT's genuinely independent modelled parts are electricity (asset level) and oil and gas (OPGEE).

**Lead worth hand-checking (not a finding).** Two independent methods both put oil-and-gas-related CO2 above the inventory: EDGAR (IEA statistics) at 1.A.3.e 75.8 Mt and CT (OPGEE) at oil-and-gas-transport 89.6 Mt, against CRT pipeline transport of 29.8 Mt. The CRT pipeline series also fell sharply after 2020 and was recalculated down for 2021. Some of this may be reallocated to 1.A.1.c.ii, which rose 11 Mt in 2021. The collapse in pipeline exports to Europe after 2022 would also reduce compressor fuel, so this is plausible but unproven. Check NID vol. 1 section 3.2 on 1.A.3.e (around line 3239 of `nid1.txt`) and the gas-transport activity data (around line 5593) before calling it anything.

**Plausible under-reporting: not supported.**
- The inventory's reference approach closes on total energy (−0.7%).
- The only fully independent energy comparator (EDGAR) differs by an amount that was 6-9% for 15 years before 2021.
- GCB cannot be used.
- CT mostly re-uses EDGAR.
- Only the oil-and-gas lead has two partly independent lines, and it is confounded by allocation between 1.A.1.c.ii, 1.A.3.e and 1.B.2.

## Confidence
- Numbers reproduced: **high**.
- The CT and GCB pipeline issues: **high**.
- Attribution of the EDGAR gap: **medium** for the gas EF (about 25 Mt) and the vintage/step effect; **low** for the split of the remaining ~195 Mt between activity data and allocation.

## What would change the conclusion
- IEA World Energy Balances for Russia 2021-2024 (natural gas: energy-industry own use, pipeline transport, losses, statistical difference) compared with CRT Table1.A(a) TJ by sector. If IEA combusted gas exceeds the CRT sectoral 14,456 PJ by roughly 1.5-2 EJ (about 80-110 Mt), the gap is activity-data and allocation. If IEA instead takes Russian statistics but EDGAR applies different NCVs, the cause is EF/NCV.
- A review report (ARR) for Russia's 2025/2026 submissions with findings on the reference-vs-sectoral gas difference or on 1.A.3.e.
- Plant-level reporting (e.g. Gazprom sustainability reports on compressor fuel gas) to test the oil-and-gas lead.

## Plain-language summary
The pipeline's figures for Russia's 2024 fossil CO2 are correct: EDGAR is 12% and Climate TRACE 20% above the national inventory. Two corrections apply. Climate TRACE's figure wrongly includes about 54 Mt of CO2 from drained farmland soils, which Russia counts under land use, so its true excess is about 16%. Much of the rest of Climate TRACE is built from EDGAR anyway, so it is not a second independent check. The Global Carbon Budget appears to match Russia almost exactly, but only because it copies Russia's own inventory. Of EDGAR's 221 Mt excess:
- about 25 Mt comes from Russia using a lower, but legitimate, carbon factor for its natural gas;
- about a third appeared only from 2021 onwards, partly because Russia revised its earlier figures down;
- the rest reflects EDGAR (built on International Energy Agency statistics) and the inventory assigning fuel use to sectors differently.

Russia's own cross-check of total fuel supply against fuel use agrees to within 1%. So this is a methodological and data difference worth investigating, especially for gas pipelines, and not evidence that Russia under-reports.

## Files
- Scratch: `/tmp/ghg-verify/RUS-T01/`. Contents:
  - recomputation and analysis: `rus_co2_total.txt`, `edgar_raw.txt`, `ct_subsectors.txt`, `decomp_RUS.txt`, `t1a.txt`, `t1b.txt`
  - scripts: `ct_raw.py`, `edgar_raw.py`, `series.py`, `decomp.py`, `dump.py`
  - downloads: `dl/` (raw workbook and NID PDFs plus text), `prev/` (earlier submissions)
