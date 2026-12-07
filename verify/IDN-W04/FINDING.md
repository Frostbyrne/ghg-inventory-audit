# IDN-W04: Indonesia 2022, 5.D wastewater CH4. EDGAR and Climate TRACE are 60-79% below the inventory

Verified 2026-12-07. Scratch and scripts are in `/tmp/ghg-verify/IDN-W04/`: `crt.py`, `ed.py`, `ed96.py`, `dump.py`, `get.sh`, the downloaded workbooks and PDFs in `dl/`, and the text extracts `nid.txt`, `bur3.txt` and `terr.txt`.

## Step 1: independent recomputation from raw files

| quantity (kt CH4, 2022) | pipeline (`gaps.csv`) | recomputed from raw | raw source | match |
|---|---|---|---|---|
| CRT 5.D | 3907.992691 | 3907.99269 | `/tmp/ghg-data/crt/raw/MD5E-s447160--dcde4037b8912ed5b7297766e8efd889.16.csv` (IDN_CRT1_V0.16), row `CH4, 5.D` | exact |
| of which CRT 5.D.1 domestic | (not in gaps.csv) | 1030.496 | same file, row `5.D.1` | |
| of which CRT 5.D.2 industrial | (not in gaps.csv) | 2877.497 | same file, row `5.D.2` | |
| EDGAR_2026 4.D | 1567.4257 | 1567.42573 | `EDGAR_CH4_1970_2025.zip` > xlsx, sheet `IPCC 2006`, IDN 4.D, Y_2022 | exact |
| CT domestic WW | | 771.950 | ctrace cache `da74cee8111811a7061c0a7d40cfa9a3bfb47a34.json` (rankings, ch4, 2022) | |
| CT industrial WW | | 53.582 | ctrace cache `081ab1de3a6b9b5c168f60e89e5d11ad82378d91.json` | |
| CT sum | 825.532152 | 825.53215 | | exact |

**The pipeline is reproduced exactly; no bug was found.** Other cross-checks:
- The raw CRT workbook `IDN-CRT-2024-V0.16-2022-...xlsx`, Table5.D, shows 5.D.1 = 1030.50 and 5.D.2 = 2877.50 kt.
- The NID1 (Table 7-13, p.193) gives 5.D.2 2022 = 80,569.06 kt CO2e. Divided by 28 that is 2877.5 kt.
- The EDGAR public files give 4.D only as a single total. The `IPCC 1996` sheet has only "6B Wastewater handling" (= 1567.43), so there is no domestic/industrial split.

## Step 2: attribution

### Decomposition of the gap

| | CRT | CT | CT gap | share of CT gap |
|---|---|---|---|---|
| 5.D.1 domestic | 1030.5 | 772.0 | -258.5 | 8% |
| 5.D.2 industrial | 2877.5 | 53.6 | -2823.9 | **92%** |

For EDGAR (gap -2340.6) the split cannot be observed. A bound is still possible. Write EDGAR's hidden domestic share as D_E. Then the industrial gap = 2877.5 - (1567.4 - D_E) = 1310 + D_E.
- Even with D_E = 0, at least 1310 kt (56%) of the EDGAR gap must be in industrial wastewater.
- If D_E lies between CT's and CRT's domestic values (772-1030), the industrial gap is 2080-2340 kt, i.e. 89-100% of the EDGAR gap.

So **almost the whole gap sits in 5.D.2 industrial wastewater**. The domestic difference (CT -25%) is within the NID's own 5.D.1 uncertainty of ±84% (NID Table 7-3).

### Cause 1, about 92% of the CT gap: INDEPENDENT-DATASET ISSUE and DEFINITIONAL scope (high confidence)

Climate TRACE industrial wastewater does not cover the industries that dominate Indonesia's 5.D.2.
- **CT coverage.** The CT-WWT methodology README (commit 27636d7, §2.2 l.81, §2.5.2 l.245) says:
  - Asset-level industrial WW is modelled only for steel and pulp & paper.
  - The country-level model covers "meat production, pulp and paper, petroleum refinery and petrochemical manufacturing, steel production, fruit and vegetable production, beer production, and ethanol refining".
  - "It is assumed that aerobic advanced treatment is used". Aerobic treatment means a near-zero MCF.
  - Palm oil, starch/tapioca, sugar, rubber and vegetable oils are absent.
  - The same doc (l.405) itself says CT methane is "significantly smaller" than EDGAR's.
- **Inventory content.**
  - NID1 §7.7.2-7.7.3 (pp.193-195): 22 industry types, with growth driven by "palm oil and margarine, dairy, palm-based oleochemicals, biodiesel, ... sugar refining, vegetable oils". Agro-industrial lagoons are treated as the dominant source, with MCF set to "Lagoons, poorly managed treatment plants" (NID uncertainty table, p.175-176).
  - BUR3 (2021, pp.2-42/2-43): POME open ponds use the ISPO/BLE (2010) EF of 0.51 kg CO2e/kg CPO (3.25 kg POME/kg CPO). Starch WWTPs use MCF 0.9 (deep anaerobic lagoons), based on field surveys in Lampung.
- **Size of palm oil alone.** GAPKI 2022 CPO production is 46.729 Mt (reported by Detik/Kontan, Jan 2023). Multiplied by 0.51 kg CO2e/kg that gives about 23.8 Mt CO2e, i.e. 1,135 kt CH4 at GWP 21 or 953 kt at GWP 25. The GWP basis of the BLE factor is not stated in BUR3. **POME alone is about 950-1,135 kt CH4, roughly 33-39% of 5.D.2.**
  - This is about 18-21 times CT's entire Indonesian industrial-WW estimate of 53.6 kt.
  - The remainder (starch at MCF 0.9, sugar, rubber, pulp & paper lagoons, and others) cannot be split further from public documents.
- **Supporting pattern.** CT industrial WW is 240.5 kt for Brazil versus 53.6 kt for Indonesia. CT's IDN industrial series is also frozen at 53.6 for 2022-2025 in the cache, which suggests forward-filling.
- **Conclusion.** CT's industrial number is not a like-for-like comparator for 5.D.2 in a palm-oil economy. The 2,824 kt CT gap is a coverage and treatment-assumption artefact. I cannot apportion it between missing industries and the aerobic assumption.

### Cause 2, most of the EDGAR gap: probably EMISSION-FACTOR/TIER and coverage in EDGAR industrial WW (medium-low confidence)

EDGAR publishes no domestic/industrial split, and its industrial-wastewater industry list and MCFs are not documented in enough detail to rebuild. The CT-WWT doc l.405 says the same. So the bound above is the strongest supportable statement: at least 56%, and plausibly about 90-100%, of the EDGAR gap is industrial.

Whether EDGAR omits POME and starch lagoons, or applies a lower MCF or COD to them, is **[unverified]**. To settle it, read the EDGAR wastewater method (Janssens-Maenhout et al. 2019, ESSD 11:959, and the EDGAR_2026 documentation) for the industry list and the Indonesian MCF.

### Checked and rejected: TRANSCRIPTION/REPORTING ERROR in CRT

- **Internal consistency.** Table5.D 2022 industrial: TOW 19,195.8 kt COD, sludge 42.0, IEF 0.15012 kg CH4/kg COD, recovery 4.16. (19195.8 - 42.0) × 0.15012 = 2875.3, plus about 2 kt rounding/recovery treatment, gives 2877.5 reported. Domestic: TOW 4,026.3 kt BOD over 275.77 M people is 40.0 g BOD/cap/day, which is the IPCC 2006 default for Asia.
- **IEF plausibility.**
  - 0.150 kg CH4/kg COD = Bo 0.25 × MCF 0.60, which fits mostly anaerobic lagoons.
  - It also matches the BUR3 POME factor: 0.16 kg CO2e/kg POME at GWP 21 is 7.6 g CH4/kg POME. At a typical POME COD of about 50 g/kg (literature value, **[assumption]**) that is about 0.15 kg CH4/kg COD.
  - 2016 IEF = 0.1463 (2016 workbook), so the factor is stable over time.
- **Previous submission.** BUR3 2019 industrial WW = 52,832 Gg CO2e at SAR GWP 21 (BUR3 p.2-43), i.e. 2,516 kt CH4. BTR1 2019 is 2,651.9 kt (+5%). There is no unit or decimal jump.
- **Growth driver.** TOW rose from 13,190.9 (2016) to 19,195.8 kt COD (2022), +46%, while the IEF barely changed. The growth comes from activity data.

### Open caveat on the CRT level itself (not attributable)

- The NID rates the 5.D.2 activity-data uncertainty at 103-144% and the category at ±111% (NID Table 7-3; §7.7.4).
- 2020-2022 production data come partly from SIINas, which the NID calls incomplete and fluctuating, supplemented by "projection figures through extrapolation" (NID §7.7.3).
- 5.D.2 rose 8.5% from 2019 to 2022 while CPO output was flat or declining (GAPKI: "fourth straight year" of stagnation).

This is a legitimate review question about the activity data for non-palm industries. It is **not** evidence of over-reporting: only one weak line points that way, and both comparators fail to cover the sources concerned.

## Confidence

- Pipeline reproduction: **high** (exact).
- 92% of the CT gap is industrial WW, caused by CT's documented scope and aerobic assumption: **high**.
- POME is about a third of 5.D.2: **medium** (depends on the GWP basis of the BLE factor and on GAPKI production).
- Most of the EDGAR gap is industrial: **medium** (only the 56% lower bound is high).
- Why EDGAR is low: **low/unverified**.

## What would change the conclusion

- An EDGAR domestic/industrial split for IDN, or its industry list and MCFs. If EDGAR covers POME with anaerobic MCFs and is still low, the explanation moves from coverage to activity data, i.e. production or COD per tonne.
- Indonesia's per-industry TOW worksheet (not in the NID). If POME and starch are much smaller than estimated here, the CRT TOW for other industries would need scrutiny.
- A CT release that adds palm oil and starch with anaerobic lagoons.

## Plain-language summary

Indonesia's inventory puts 2022 wastewater methane at 3.9 Mt. Climate TRACE says 0.83 Mt and EDGAR says 1.57 Mt. We recomputed all three numbers from the original files and they match the pipeline exactly. Nearly all of the difference is in industrial wastewater (2.9 Mt in the inventory), which in Indonesia is dominated by open anaerobic ponds at palm-oil mills and starch factories. Palm-oil mill effluent alone is roughly 1 Mt of methane, using Indonesia's documented factor and 2022 palm-oil output. Climate TRACE's industrial model does not include palm oil or starch at all and assumes aerobic treatment, so its 0.05 Mt figure cannot be compared with the inventory. EDGAR does not publish the split, but arithmetic shows that at least 56%, and probably almost all, of its shortfall must also be industrial. Why EDGAR is low there is undocumented. The inventory is internally consistent and in line with Indonesia's previous report. Its industrial activity data are acknowledged to be very uncertain (±111%), but nothing here shows that Indonesia over-reports: the comparators simply do not cover the same industries in the same way.
