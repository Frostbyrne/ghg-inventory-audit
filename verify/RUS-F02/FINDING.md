# RUS-F02: Russia 2024, 1.B.2 fugitive CH4 from oil and natural gas

Verified 2026-12-07. Scratch files are in `/tmp/ghg-verify/RUS-F02/`. The scripts are `scripts/tier1.py` and `scripts/vint.py`.

## 1. Numbers: pipeline vs independent recomputation

| Quantity (kt CH4, 2024) | Pipeline (`gaps.csv`) | Recomputed from raw | Source of recomputation |
|---|---|---|---|
| CRT 1.B.2 | 2256.124 | 2256.124 | `crt/raw/MD5E-s1110775--3b29...0.csv` (RUS_CRTAI2026_V1.0), row `CH4,1.B.2,Total`, col 2024. Matches CRT xlsx `RUS-CRT-2026-V1.0-2024.xlsx` Table1.B.2 (sum of a+b+c = 276.90+1606.76+372.46) |
| CRT 1.B.2 minus 1.B.2.a.v, 1.B.2.b.v, 1.B.2.d (the CT boundary in the crosswalk) | (not computed) | **1785.00** (1.B.2.b.v = 471.12; a.v = NE; d is empty) | same |
| EDGAR_2026_GHG 1.B.2 (fossil; no bio rows exist for RUS) | 5178.025 | 5178.025 | `EDGAR_CH4_1970_2025.xlsx`, sheet "IPCC 2006", RUS / 1.B.2 / fossil, Y_2024 |
| Climate TRACE v5.13.0 (production + transport + refining) | 9554.266 | 9554.266 (9256.258 + 294.123 + 3.885) | cache `c94083ad...json`, `3a2781e3...json`, `906553...json` (rankings?gas=ch4&start=2024, per `responses_index.csv`), divided by 1000 (t to kt) |

**Reproduced.** The CRT, EDGAR and CT values all match to better than 0.01%.

**Pipeline bug (boundary, not arithmetic).** For the Climate TRACE row of group F02, `crosswalk/crosswalk.csv` says in its free-text `caveat` column that CT must be compared with "CRT 1.B.2 - 1.B.2.a.v - 1.B.2.b.v - 1.B.2.d". The row's `crt_codes` field is still just `1.B.2`. `compare.py::eval_crt` evaluates only `crt_codes` and never reads the caveat, so CT was compared with the full 1.B.2, which includes 471 kt of gas distribution. The correct CT ratio is therefore **9554.3 / 1785.0 = 5.35**, not 4.23. This makes the gap larger, not smaller. Fix: set `crt_codes` on that row to `1.B.2 - 1.B.2.a.v - 1.B.2.b.v - 1.B.2.d`. `split_terms` already handles the minus signs. The same bug affects every party in the CT/F02 rows. EDGAR is unaffected (5178 / 2256 = 2.30).

Gaps to explain: EDGAR minus CRT = **+2922 kt** (2.30x). CT minus CRT (boundary-corrected) = **+7769 kt** (5.35x).

## 2. Attribution

### (a) EMISSION-FACTOR / TIER: the main cause of the EDGAR gap (confidence: high)
Russia replaced IPCC Tier 1 factors for upstream oil and gas with national factors that are about 10x lower:
- **Oil production (1.B.2.a.ii).** The national EF of 2.7E-4 Gg/10^3 m3 covers fugitives and venting together. Oil venting is reported as IE inside a.ii (NID 2026 vol.1, Table 3.39 p.101-102 and Table 3.41 p.107; CRT Table1.B.2 shows 1.B.2.c.i.1 as IE). The IEF in CRT Table1.B.2 is 258 kg/10^3 m3. The IPCC 2006 Table 4.2.4 (developed countries) defaults are onshore fugitives 1.5E-6 to 3.6E-3 (midpoint 1.8E-3) **plus** venting 7.2E-4, which sum to 2.5E-3. The national factor is about 10x lower.
- **Gas production and processing (1.B.2.b.ii, with b.iii reported as IE).** The national EF is 1.42E-4 Gg/10^6 m3 for 2017 onwards (NID Table 3.43 p.111, from Ishkov et al. 2025). The IEF is 228 kg/10^6 m3. That is below the *lower bound* of the IPCC 2006 Table 4.2.4 developed-country production range (3.8E-4 to 2.3E-3), before adding processing (1.5E-4 to 1.03E-3).
- **Size of the effect.** Using Russia's own 2024 activity data (oil 576,363 10^3 m3; gas 578,700 10^6 m3), I replaced only these two upstream lines with the IPCC 2006 *developed-country* midpoints. That raises 1.B.2 from 2256 to **4545 kt (+2289 kt, about 78% of the EDGAR gap)** (`scripts/tier1.py`). EDGAR is "mainly Tier 1" with default EFs (INDEPENDENCE.md s3), so most of the EDGAR-CRT difference is this EF choice.
- **Recalculation history.** The national oil factors came from a 2023-2024 government project (NID p.103, p.106: "VIP GZ" company-operator data for 2019-2021). Comparing PRIMAP-parsed submissions, CRT 1.B.2 CH4 for the year 2021 was **3996 kt in the CRF2023 submission** and **2451 kt in CRTAI2025**, a change of -1546 kt (-39%). Most of that is oil (1.B.2.a: 1235 to 272 kt) and flaring (1.B.2.c: 749 to 310 kt). For 2019, the 2021 submission had 4034 kt and the 2026 submission has 2403 kt. Before that, Shen et al. 2023 (Nat. Commun. 14:4948, p.3) report that Russia had already switched from developing-country to developed-country IPCC factors, which cut oil-gas CH4 "by a factor of 5 (from 20.5 to 2.1 Tg a-1 for oil and from 4.5 to 2.0 Tg a-1 for gas)". Under the 2023-vintage methods the 2024 value would be about 4.0 Mt, about 1.3x below EDGAR rather than 2.3x.
- **Offset.** Transmission and storage (1.B.2.b.iv, 1003 kt, national EF 1.53E-3, based on Gazprom data for 2019-2022) is about 3x *higher* than the IPCC 2006 developed-country midpoints (about 310 kt). This line works against the gap. However, that EF was cut from 6.0E-3 (used for 1990-2000) to 1.53E-3 (NID Table 3.43). At the old factor this line alone would be 3871 kt.

### (b) DEFINITIONAL / ALLOCATION (confidence: high, but it does not reduce the gap)
- Distribution (471 kt) is outside the CT boundary. This is the pipeline issue above; correcting it raises the CT ratio.
- Venting (1.B.2.c.i) is reported as IE within a.ii, b.ii and b.iv, so it stays inside 1.B.2. No CH4 leaves the group.
- CT production also contains combustion own-use (1.A.1.c.ii). This mainly affects CO2 (crosswalk F03) and should be negligible for CH4.

### (c) ACTIVITY DATA (confidence: medium; small effect)
Oil activity data for 2023 and 2024 are **frozen at 2022 values** (493.5 Mt crude, 41.7 Mt condensate), because national oil statistics are classified under Government order No. 1074-r of 26.04.2023 (NID Table 3.40 note 3, p.106). The oil-linked CH4 lines (a.i, a.ii, a.iii) total about 264 kt, so a ±5% production error changes them by about ±13 kt, under 0.5% of the gap. The visible symptom is that 1.B.2.a.i and a.ii are identical in 2023 and 2024 in the raw CRT file. Gas activity data (578.7 bcm in 2024, Rosstat) are current.

### (d) INDEPENDENT-DATASET ISSUE (confidence: medium for CT)
- CT oil-and-gas-production CH4 for RUS falls from 11.51 Mt in 2023 to 9.26 Mt in 2024 (-20%; same cache files for 2023). Russia's own activity data show gas production rising 8.6% (532.7 to 578.7 bcm) and oil unchanged. The CT year-to-year change is not explained by activity, so CT levels for Russia are unstable at the ±20% level.
- CT's OPGEE-based estimates run more than 2x UNFCCC for Annex I by CT's own comparison (crosswalk F02 caveat). Satellite evidence (below) does not support CT's 9.6 Mt for 2023/2024.

### (e) PLAUSIBLE UNDER-REPORTING: partially supported, magnitude uncertain (confidence: medium-low)
Two independent top-down lines both place Russian oil-gas CH4 above the *current* inventory:
1. Shen et al. 2023 (TROPOMI, May 2018 to Feb 2020): **9.4 Tg (95% CI 4.5-16.6)**, against current CRT 2019 = 2.40 Tg. Their conclusion was that the then-current UNFCCC report "needs to be corrected upward by a factor of two" (p.3). That report was the 4.0 Tg vintage.
2. East et al. 2025 (Nat. Commun., doi:10.1038/s41467-025-67122-8; TROPOMI with GHGSat, year 2023): **3.6 Tg (2.9-6.5)**. They call this "in line with Russia's UNFCCC report of 3.9 Tg", which matches the CRF2023-vintage value, not the current one. Current CRT 2023 is 2.32 Tg, **below the lower bound of East et al.'s range**. They note that other inversions find 8-11 Tg.

Both inversions have weak constraint at high latitudes and overlap with wetlands, and East et al. used the UNFCCC prior. Taken together, they suggest the current Russian 1.B.2 is probably low by roughly 1.3-3x. The 2024 EDGAR value (5.2 Mt) is inside both CIs. CT (9.6 Mt) is inside Shen's CI but above East's. This is "the inventory is below atmospheric estimates", not proof of deliberate under-reporting. The national EFs come from company data that cannot be checked independently (NID Annex V.2).

### Approximate decomposition of the EDGAR gap (+2922 kt)
- Upstream EF choice (national Tier 2 vs IPCC 2006 Tier 1 developed midpoints): about +2290 kt (78%).
- Remainder of about 630 kt: other EF and method differences (EDGAR venting and flaring assumptions, T&S offset). Not attributed.
- Activity data: under 15 kt.

### CT gap (+7769 kt, boundary-corrected)
EF choice explains about 2290 kt (about 30%). The rest reflects CT/OPGEE assumptions, which are not corroborated at that level by East et al. 2025.

## 3. Confidence
- Step 1 reproduction: **high**.
- EF/tier attribution of the EDGAR gap: **high**. The EFs, IEFs and recalculation are documented in the party's own NID and CRT.
- Whether true emissions exceed the inventory: **medium-low**. The direction is supported by two inversions; the magnitude is not established.

## 4. What would change the conclusion
- Publication of the company measurement data behind the national EFs (NID Annex V.2; Ishkov et al. 2024/2025), showing direct measurements that support EFs about 10x below IPCC defaults.
- A Russia-specific inversion with good high-latitude coverage (for example MethaneSAT or GOSAT-GW) landing near 2.3 Tg. That would move the attribution toward "independent datasets too high".
- Release of actual 2023/2024 oil production data (small effect).
- Checking the CRT1_V1.0 (2024) vintage, not downloaded here, to pin which submission introduced the oil EF revision (somewhere between CRF2023 and CRTAI2025).

## 5. Plain-language summary
Russia's 2026 inventory reports about 2.3 million tonnes of methane from its oil and gas industry in 2024. EDGAR estimates 5.2 Mt and Climate TRACE about 9.6 Mt. On a like-for-like basis Climate TRACE is 5.4x the inventory, not the 4.2x in our pipeline output, which compared it against a slightly wider inventory total. Most of the EDGAR difference comes from emission factors. In its last two submissions Russia switched to its own national factors for oil and gas production, about ten times lower than the IPCC defaults for developed countries. That revision alone cut the reported figure by about 40% (about 1.5 Mt) for the same historical years. Swapping the IPCC defaults back in closes about three-quarters of the EDGAR gap. Two satellite studies both put Russia's oil and gas methane above the current inventory figure, though with wide uncertainty, so the inventory is probably too low. The evidence does not support a figure as high as Climate TRACE's, and it does not show by how much the inventory is low.
