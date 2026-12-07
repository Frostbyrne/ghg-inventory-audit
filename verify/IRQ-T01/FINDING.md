# IRQ-T01: Iraq 2021 fossil CO2 total (T01). EDGAR, GCB and Climate TRACE are 25-47% ABOVE the inventory

Verified 2026-12-07. Scratch and scripts are in `/tmp/ghg-verify/IRQ-T01/` (`scripts/`, `dl/`, `btr.txt`, `ggfr.txt`).

Licensing note: IEA-EDGAR CO2 is CC BY-NC-ND. EDGAR appears here only as a ratio and as a qualitative pattern.

## Step 1: Independent recomputation. All three pipeline numbers are reproduced.

| quantity | pipeline (gaps.csv) | recomputed from raw | match |
|---|---|---|---|
| CRT 2021 T01 = 1 + 2 + 5.C (kt CO2) | 164,431.42 | 164,431.42 (1: 139,094.79; 2: 24,242.91; 5.C: 1,093.72) | exact |
| GCB2026v11 Total 2021 (kt) | 206,142.29 | 206,142.29 (flat CSV, row Iraq 2021) | exact |
| EDGAR_2026 fossil CO2 excl. 5.B, 3.C.2, 3.C.3 | ratio 1.321 | ratio 1.321 (IEA_EDGAR_CO2 xlsx, sheet `IPCC 2006`) | exact |
| Climate TRACE v5.13.0, non-FOLU excl. intl aviation/shipping (kt) | 241,089.89 | 241,089.89 (cached `/v7/rankings/countries`, gas=co2, 2021) | exact |

Sources used:
- CRT: `/tmp/ghg-data/crt/raw/MD5E-s120184--bbdb28c5f58db2d2c9e9640c4ad568ed.1.csv`, i.e. IRQ_CRT1_V0.1.
- CRT cross-check: the original workbook `IRQ-CRT-2024-V0.1-2021-20241216-142723_started.xlsx` from the PRIMAP R2 mirror, MD5-verified.

There is no pipeline bug. The CT agriculture-CO2 boundary issue noted in PAK-T01 is negligible here (115 kt).

## Is flaring reported? Yes, but at a level far below satellite-based volumes.

CRT Table1.B.2 (2021) reports 1.B.2.c.ii flaring = **11,090 kt CO2**:

| row | activity | IEF (CO2) | emissions |
|---|---|---|---|
| 1.B.2.c.ii.1 Oil | 882,220 10^3 m3 "Oil production" | 12,525 kg/10^3 m3 | 11,050 kt |
| 1.B.2.c.ii.2 Gas | 18,980 10^6 m3 | **2,100 kg/10^6 m3** | **39.9 kt** |

Points to note:
- **Method:** BTR1 §2.3.3.2 (p. 57) says flaring uses **Tier 1, 2006 IPCC *developed-country* default factors applied to oil and gas *production***. It notes that the developing-country defaults are "significantly higher by a factor 1,000" and were deliberately not used. Table 2-13 (p. 58) confirms that the flaring activity is "total amount of oil/natural gas produced".
- **Physics:** burning 18,980 10^6 m3 of gas releases roughly 2.0-2.6 kg CO2/m3, i.e. about 38,000-49,000 kt. The reported IEF of 2,100 kg per 10^6 m3 (0.0021 kg/m3) is about 1000x lower.
- **Activity values are exact multiples of production:**
  - 882,220 = 4 × 220,555, the oil production used in 1.B.2.a.ii.
  - 18,980 = 2 × 9,490, the gas production in 1.B.2.b.ii.
  - So these are not measured flared volumes. The closeness of 18,980 to the World Bank flared volume is a coincidence.
  - The oil venting activity (220,055) differs from oil production (220,555) by exactly 500, which looks like a typo.
- **Independent volume:** World Bank GGFR puts Iraq's flaring at about 17-18 bcm/yr: 17.37 bcm in 2020 (World Bank via S&P Global, 22 Nov 2021) and 17.7 bcm in 2023 (CCSI/Capterio, June 2025). The exact 2021 value was not extracted; the GGFR 2022 tracker shows it only in charts.
  - GCB flaring for 2020 is 44.78 Mt, i.e. 2.58 t CO2 per 1000 m3. Its 2021 value of 44.52 Mt therefore implies about 17.3 bcm.
  - The inventory's 11.09 Mt corresponds to only about 4.3 bcm at the same factor.

**Attribution: EMISSION-FACTOR/TIER.** A production-based Tier 1 factor designed for low-flaring, developed-country systems cannot represent Iraq, which is the world's second-largest flarer and flares more gas than it markets. Confidence: high.

- Against GCB, flaring explains **+33.4 Mt** (GCB flaring 44.52 vs CRT flaring 11.09). That is about 80% of the 41.7 Mt gap.
- Against EDGAR, 1.B.2 explains about +37 Mt of the 52.9 Mt gap.
- Against CT, `oil-and-gas-production` + `oil-and-gas-transport` (70.1 Mt) exceed CRT 1.B (11.5 Mt) by about 58 Mt. This is the largest part of the CT gap.

## Decomposition against GCB (gap = +41.7 Mt; GCB is independent for IRQ)

| block | CRT 2021 (Mt) | GCB 2021 (Mt) | GCB - CRT |
|---|---|---|---|
| Flaring: CRT 1.B.2.c-fla vs GCB Flaring | 11.09 | 44.52 | **+33.4** |
| Other CRT 1.B (venting, oil/gas fugitive CO2) | 0.43 | - | -0.4 |
| Liquid fuels: CRT 1.A Liquid vs GCB Oil | 88.19 | 112.76 | **+24.6** |
| Gaseous fuels: CRT 1.A Gaseous vs GCB Gas | 39.38 | 36.13 | -3.2 |
| Cement: CRT 2.A.1 vs GCB Cement | 7.88 | 12.73 | +4.9 |
| Steel: CRT 2.C.1 (GCB has no column) | 14.43 | - | **-14.4** |
| Lime, ammonia, waste incineration/open burning | 3.03 | - | -3.0 |
| **total** | 164.43 | 206.14 | **+41.7** |

## Other causes

### TRANSCRIPTION/REPORTING: 2.C.1 steel is overstated, which offsets about 14 Mt in the inventory's favour. Confidence: high.

- **CRT Table2(I).A-H:** 2.C.1.a activity 13,617.2 × 1.06 t/t = 14,434 kt. The value is identical in 2020 and 2021.
- **BTR p. 64:** "Actual production data was unavailable… figures used are based on the maximum capacities… totaling 13.6 Mt… Actual production is likely lower". The factor is the IPCC global average (65% BOF), yet Iraq has no BOF capacity. The state company was idle, and the remaining output is from Kurdistan mills.
- **Effect:** EDGAR 2.C is about 0.1 Mt. Correcting 2.C.1 would **widen** the T01 gap by about 14 Mt.

### ACTIVITY-DATA: liquid fuel combustion is about 25 Mt lower than GCB oil. Confidence: low-medium.

- **Where the gap sits:** the 1.A gap is all in liquids, and against EDGAR it is concentrated in 1.A.1.a power (CT electricity-generation is 85.0 Mt against CRT 1.A.1.a at 56.5 Mt).
- **Data source:** the CRT uses the UN energy balance (BTR Table 2-13), while EDGAR and GCB use IEA/UN and EI data.
- **Reference approach:** Table1.A(c) gives 121.1 Mt against a sectoral 127.6 Mt (-5.1%). But Table1.A(b) has evident entry anomalies:
  - Refinery output of gasoline, diesel and kerosene is entered as "Production" on top of crude.
  - Residual fuel oil "Imports" of 316,239 TJ yield a *negative* apparent consumption of -326,696 TJ.
  - So the RA cannot be used to test 1.A completeness. Depending on how these cells are read, RA liquids range from about 66 to 115 Mt.
- **Status:** not resolved. Possible causes are crude oil burned directly in power plants, captive or private generation, or a different balance vintage.

### Cement (+4.9 Mt against GCB). Small and not pursued.

CRT clinker is 15.14 Mt at 0.520 t/t, which is consistent with IPCC Tier 1.

## Corroboration and independence

- EDGAR (1.B.2), GCB (GGFR satellite flaring) and CT (oil and gas production) all point the same way.
- GCB flaring rests on GGFR/VIIRS and is independent of the inventory.
- CT oil-and-gas and EDGAR are not fully independent of each other: CT is partly EDGAR-floored.

The BTR's own mitigation chapter (Table 3-5, printed p. 112) puts "CH4 that was flared" at 163 Mt CO2eq for 2030, and its Pathway 3 targets a 50% flaring cut. The government therefore treats flaring as very large. This is consistent with the conclusion, but the metric is not directly comparable to the CO2 line.

## Verdict

- **Gap confirmed:** the gap is real and reproduced.
- **Main cause:** the dominant cause is that the inventory estimates flaring CO2 with production-based Tier 1 default factors. These give about 11 Mt, against roughly 35-45 Mt implied by satellite-observed flared volumes of about 17 bcm. One flaring row also shows an IEF about 1000x below combustion stoichiometry.
- **Steel:** a capacity-based steel estimate adds about 14 Mt that probably does not exist. That hides part of the gap.
- **Liquid fuels:** a further 20-25 Mt difference in liquid fuel combustion is unexplained (activity data).
- **Wording:** this is a methodological under-estimate of flaring in the inventory. It does not show deliberate under-reporting: the method is documented transparently, and the BTR plans a move to the 2019 Refinement (p. 59).

## Confidence

- High on reproduction.
- High that flaring is the main driver and that the cause is EF/Tier.
- High on the steel overstatement.
- Low on the cause of the liquid-fuel residual.

## What would change the conclusion

- An Iraqi Ministry of Oil flared-volume series well below 17 bcm for 2021. Ministry and Central Bank figures are around 18 bcm, so this is unlikely.
- Evidence that part of the flared gas CO2 is reported under 1.A.1.c (own use), or that GGFR over-attributes flares. There is no such evidence: 1.A.1.c is only 3.9 Mt.
- A BTR2/CRT2 recalculation using the 2019 Refinement or measured flare volumes (P8).
- Real steel production data.

## Plain-language summary

Iraq's 2021 inventory reports about 164 Mt of fossil CO2, while EDGAR, the Global Carbon Budget and Climate TRACE estimate 206-241 Mt. We rebuilt all these numbers from the raw files and they are correct. The main reason for the difference is gas flaring. Iraq does report it (about 11 Mt), but it calculates it with generic factors based on how much oil and gas it produces. Those factors suit countries that flare very little. Satellites show Iraq burns about 17 billion cubic metres of gas a year in flares, which works out to roughly 35-45 Mt of CO2. The inventory also counts about 14 Mt from steel mills by assuming they run at full capacity, which almost certainly overstates steel and partly hides the flaring shortfall. Iraq documents all of this openly and plans to improve its method. The gap is a methodology problem, not evidence of concealment.
