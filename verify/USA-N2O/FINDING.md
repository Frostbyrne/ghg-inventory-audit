# USA-N2O: USA 2022 N2O. National total excl. LULUCF (T03) and 3.D agricultural soils (A05). CRT vs EDGAR_2026_GHG and Climate TRACE v5.13.0

Status: verified 2026-12-07. Scratch and scripts: `/tmp/ghg-verify/USA-N2O/` (`decomp.py`, `tier1_soils.py`; dump scripts in `/tmp/ghg-verify/IND-T02/scripts/`).
All values are in kt N2O, compared in mass.

## 1. Numbers: pipeline vs independent recomputation

| quantity | pipeline (`gaps.csv`) | recomputed from raw | match |
|---|---|---|---|
| CRT T03 (1+2+3+5), 2022 | 1,470.60 | 1,470.60 (1 = 158.20; 2 = 60.69; 3 = 1,162.26; 5 = 89.45) | yes |
| CRT 3.D | 1,097.36 | 1,097.36 (3.D.1 direct 990.48 + 3.D.2 indirect 106.88) | yes |
| EDGAR T03 (total minus 5.A indirect-deposition minus 5.B fires) | 797.67 | 797.67 (846.38 − 48.63 − 0.075) | yes |
| EDGAR A05 (3.C.4 + 3.C.5) | 499.77 | 499.77 (424.19 + 75.58) | yes |
| CT T03 (all sectors except forestry-and-land-use and international transport) | 727.03 | 727.03 | yes |
| CT A05 (5 agricultural-soil subsectors) | 346.70 | 346.70 (synthetic-fert 192.54 + manure-applied 36.37 + PRP-cattle 33.68 + crop-residues 61.99 + other-ag-soil 22.13) | yes |

Sources used for the recomputation:
- CRT: PRIMAP-parsed `USA_CRT1_V0.5.csv`, annex `MD5E-s1113743--5e21c831f0bade74ddacf8dd8c8d4f19` (md5 re-verified). This is the BTR1 CRT of December 2024, and the latest US CRT in the pinned mirror.
- The CRT values were cross-checked against the original workbook `USA-CRT-2024-V0.5-2022-…xlsx` (Table3.D) and the 2024 NIR (Table 5-16: 3.D 2022 = 1,097 kt).
- EDGAR: `EDGAR_N2O_1970_2025.xlsx`, sheet `IPCC 2006`, USA, Y_2022.
- CT: cached v7 ranking responses, gas = n2o, year 2022.

**Pipeline verdict:** reproduced exactly (within 0.01%). No pipeline bug. Ratios: T03 EDGAR 0.54, CT 0.49; A05 EDGAR 0.46, CT 0.32.

A side observation that is not a pipeline issue: CT `biological-treatment-of-solid-waste-and-biogenic` N2O for the USA (6.912745) equals the CRT 5.B value to 7 digits, and not EDGAR 4.B (6.889). The crosswalk already marks this CT subsector as not-comparable or non-independent.

## 2. Decomposition (2022, kt N2O)

**T03 vs EDGAR (gap −672.9):**

| group | CRT | EDGAR | diff |
|---|---|---|---|
| 3.D.1 direct soils | 990.5 | 424.2 | **−566.3 (84%)** |
| 3.D.2 indirect soils | 106.9 | 75.6 | −31.3 (5%) |
| 3.B manure | 64.1 | 17.1 | −47.1 (7%) |
| 1.A combustion | 157.5 | 136.4 | −21.1 (3%) |
| 5 waste | 89.4 | 81.4 | −8.0 |
| 2 IPPU | 60.7 | 62.6 | +1.9 |
| other | 1.5 | 0.4 | −1.1 |

So 89% of the T03 gap is in 3.D. That is why T03 and A05 are the same finding.

**CRT 3.D by N input** (CRT Table3.D, matching NIR Table 5-17, p.5-30):

| input | kt N2O |
|---|---|
| synthetic fertiliser | 234.1 |
| organic amendments | 55.9 |
| PRP manure | 52.4 |
| crop residues | 220.0 (cropland 122.3 + grassland 97.7) |
| **mineralization/immobilization and asymbiotic fixation** | **408.5** (cropland 258.1 + grassland 150.2) |
| drained organic soils | 19.6 |
| indirect: deposition | 39.7 |
| indirect: leaching | 67.2 |

**A05 vs CT (gap −750.7), by matching components:**

| component | CRT | CT | diff | share of gap |
|---|---|---|---|---|
| mineralization / asymbiotic fixation | 408.5 | none | −408.5 | 54% |
| crop residues | 220.0 | 62.0 | −158.0 | 21% |
| synthetic direct + all indirect + organic soils, vs CT synthetic (incl. indirect) + other-ag-soil | 360.6 | 214.7 | −146.0 | 19% |
| organic amendments | 55.9 | 36.4 | −19.5 | 3% |
| PRP (CT cattle only) | 52.4 | 33.7 | −18.7 | 2% |

## 3. Attribution

### 3.1 Mineralization and asymbiotic fixation (408.5 kt; 68% of the EDGAR A05 gap, 54% of the CT A05 gap): DEFINITIONAL plus EF/TIER (Tier 3 DayCent scope). Confidence: high.
- The US NIR (2024 submission, section 5.4, pp.5-35 to 5-36) says the inventory reports, "consistent with the managed land concept ... direct and indirect N2O emissions from asymbiotic fixation and mineralization of nitrogen associated with decomposition of soil organic matter and residues".
- Footnote 17 adds: "Nitrogen inputs from asymbiotic nitrogen fixation are not directly addressed in 2006 IPCC Guidelines but are a component of ... total emissions from managed lands and are included in the Tier 3 approach".
- Box 5-3 (p.5-36) states that DayCent includes the "legacy effect of nitrogen added to soils in previous years that is re-mineralized from soil organic matter".
- CRT Table3.D, 3.D.1.e (2022) reports **27.94 Tg N** of mineralized N with **408.5 kt N2O**.
- In the IPCC 2006 Tier 1 method (which EDGAR and FAOSTAT/CT follow), F_SOM counts only N released by *loss of soil carbon from land-use or management change*, not all mineralization on managed land. The NIR lists Tier 1 mineralization due to land-use conversion as a *planned improvement* (p.5-47), so it is not in the inventory now.
- Tier 1 therefore has no counterpart to this 408.5 kt. It is a boundary/scope difference: what counts as "anthropogenic" N2O on managed land.
- **Unverified from memory:** IPCC Tier 1 EF1 is derived from fertilised-minus-control field differences, so background emissions are excluded by construction. Check this against IPCC 2006 Vol.4 Ch.11 s11.2.1 before publishing.

### 3.2 Grassland residue N (97.7 kt; about 16% of the EDGAR A05 gap): DEFINITIONAL. Confidence: medium-high.
- The NIR's grassland "Residue N" (25.9 MMT CO2e = 97.7 kt) is "residual biomass, both legumes and grasses, that is ungrazed and becomes dead" (Table 5-17, footnote d, p.5-30/5-31).
- Tier 1 counts grassland residues only at pasture renewal, and FAOSTAT crop residues cover crops only.
- So this item has no counterpart in EDGAR or CT. The CT crop-residues value (62 kt) is also well below even the CRT *cropland* residue N2O (122 kt). The CRT residue N input of 15.9 Tg N (Table3.D) includes cover crops and unharvested biomass (NIR Table 5-17, footnote b).
- That cropland difference (about 60 kt) is ACTIVITY-DATA (residue N definition and amount). Confidence: medium.

### 3.3 Inventory EFs on explicit N inputs are not higher than Tier 1
- Applying IPCC 2006 Tier 1 defaults to the **USA's own** CRT activity data (`tier1_soils.py`) gives:
  - direct emissions excluding mineralization: 613.1 kt, vs CRT 582.0;
  - indirect: 160.1 kt, vs CRT 106.9;
  - total: 773.1 kt.
- The CRT's implied EFs, after fixing the unit (see 3.5), are:
  - synthetic 0.0131 and manure 0.0120 kg N2O-N/kg N, close to the 0.01 default;
  - PRP 0.0086, below the 0.02 cattle default;
  - residues 0.0088;
  - FracLEACH 0.18, vs the default 0.30.
- So DayCent does **not** inflate emissions per unit of applied N. The whole inventory-vs-Tier-1 excess comes from the mineralization/asymbiotic term, partly offset by lower PRP and leaching factors.
- The remaining EDGAR shortfall relative to Tier 1 at US activity data (773 − 500 = 273 kt) is mostly the 408.5 kt mineralization term being in the CRT but not in Tier 1. The rest is EDGAR's own (FAOSTAT-based) activity data for residues and PRP, which is ACTIVITY-DATA. Confidence: medium. EDGAR's per-input breakdown is not published in the files at hand.

### 3.4 Manure management N2O (−47 kt vs EDGAR, 7% of T03): EF/TIER. Confidence: low-medium.
The CRT 3.B N2O (64.1 kt, 47.5 kt of it cattle) vs EDGAR 3.A.2 + 3.C.6 (17.1 kt). The US uses system-specific Tier 2 EFs (dry lot, solid storage). This was not investigated further.

### 3.5 Transcription/reporting error found, but it does NOT explain the gap
- In CRT Table3.D (2022 workbook), the activity data column is labelled "t N/year" but holds values in **kg N**. For example, inorganic N = 11,350,329,163, which is 11.35 Tg N.
- As a result, the CRT software shows implied EFs of **1.31e-05 kg N2O-N/kg N** where the real value is 0.0131: a factor-1000 display error. The same applies to every 3.D row; organic soils (in ha) are unaffected.
- The emissions themselves are correct and agree with NIR Table 5-16. This is a unit-labelling error in the activity-data field. It matters only to automated screens that use CRT IEFs, which would wrongly flag the US as having EFs 1000 times below default.

### 3.6 Independent atmospheric line (supports the definitional reading)
- Deng et al. 2022 N2O inversions for UNITED_STATES (raw `Inversions_N2O_v2022.csv`, "anthropogenic flux from managed lands"):
  - 2019: four models, 0.85 / 0.96 / 1.20 / 1.69 Tg, median 1.08 Tg;
  - 2020: two models, 1.01 / 1.15 Tg.
- CRT 2019 excl. LULUCF = 1,571 kt. **CRT 2019 minus 3.D.1.e mineralization (447.6 kt) = 1,124 kt**, which is close to the inversion median.
- The inversion "anthropogenic" flux is net of a modelled natural soil flux. **[Not verified here: the exact natural-flux subtraction method in Deng 2022.]** If that natural flux overlaps the DayCent mineralization term, the inversions sit below the CRT by construction, which is the same boundary issue.
- The inversion spread is large (0.85–1.69). This line is supportive, not decisive.

### 3.7 Not supported
- **Over-reporting:** the CRT is above the comparators because it includes more processes, not because of higher EFs per unit of N.
- **CRT transcription error as the cause of the gap:** 3.5 has no effect on emissions.
- **Activity-data inflation:** the synthetic N of 11.35 Tg is consistent with US fertiliser sales (the NIR QA/QC section, p.5-46, notes a past over-application error in Tier 3 rates that has been corrected).

## 4. Summary of attribution (EDGAR A05 gap −597.6 kt)

| cause | kt | share | class |
|---|---|---|---|
| Tier 3 inclusion of mineralization + asymbiotic-fixation N2O (no Tier 1 counterpart) | −408.5 | 68% | DEFINITIONAL / EF-TIER |
| Grassland ungrazed residue N (no Tier 1/FAOSTAT counterpart) | −97.7 | 16% | DEFINITIONAL |
| Indirect N2O (US FracLEACH 0.18 vs EDGAR's indirect basis) | −31.3 | 5% | EF |
| Residual (cropland residue N, PRP, synthetic N; EDGAR inputs not published) | −60.1 | 10% | ACTIVITY-DATA (probable) |

For T03 (−672.9) add manure N2O −47.1 (EF/TIER), combustion −21.1 and waste −8.0 (minor).

**Confidence: high** that the gap is reproduced and dominated by a scope difference (Tier 3 DayCent counting mineralization/asymbiotic-fixation and grassland-residue N2O). **Medium** on splitting the residual.

Vintage caveat: the 2022 Tier 3 values are *spliced*, i.e. extrapolated with ARMA regressions on corn and soybean yields and PRISM weather, not simulated (NIR p.5-37). The NIR's own 95% interval for 2022 direct soil N2O is −28%/+28% (715–1,265 kt; Table 5-19, p.5-46). EDGAR direct (424) and CT A05 (347, including indirect) lie below that interval, which is again explained by the scope difference rather than by noise.

## 5. What would change the conclusion
- Confirming from IPCC 2006 Vol.4 Ch.11 that Tier 1 EF1 excludes background emissions, and finding that the US mineralization term overlaps that background. This would strengthen the DEFINITIONAL reading. If the term were instead shown to be mostly management-induced (e.g. legacy fertiliser N), part of it would legitimately count as an EF-tier difference that Tier 1 misses: Tier 1 would then be *under*estimating, not the US over-reporting.
- A later US submission (1990–2023 or later), if one exists, that recalculates 3.D.1.e, or that adds the planned Tier 1 land-use-change mineralization.
- EDGAR's per-input N2O breakdown for the USA (needed to split the 60 kt residual).
- The Deng 2022 natural-flux subtraction method (to judge whether the inversion agreement with "CRT minus mineralization" is meaningful).

## 6. Plain-language summary
Our pipeline's numbers are correct: the US inventory reports about 1.10 million tonnes of nitrous oxide from farm soils in 2022, roughly twice what EDGAR (0.50) and Climate TRACE (0.35) estimate. The reason is mostly a difference in what is counted. The US uses a detailed soil model (DayCent) that also counts nitrous oxide released when nitrogen already in the soil is broken down, along with nitrogen fixed by free-living soil bacteria and nitrogen in ungrazed grass. Together these add about 0.5 million tonnes. The simpler IPCC default method used by EDGAR and Climate TRACE counts mainly the nitrogen that farmers add each year. Per unit of fertiliser or manure, the US emission factors are actually close to or below the IPCC defaults. So this is neither evidence that the US over-reports nor a data error. It is a boundary choice. Any comparison with Tier 1 datasets should either remove the mineralization line (CRT 3.D.1.e) or label the gap as definitional. We also found a harmless unit-label error in the US agricultural soils table (nitrogen amounts entered in kilograms under a "tonnes" heading). It does not change the emissions, but it makes the table's displayed emission factors look 1000 times too small.
