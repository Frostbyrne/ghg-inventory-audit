"""Build crosswalk/crosswalk.csv: CRT categories -> EDGAR_2026_GHG IPCC2006 codes,
Climate TRACE v5.13.0 (API v7) sector/subsector, GCB2026v11 fuel columns.

Run:  python -I tools/build_crosswalk.py   (from anywhere; paths are relative to this file)

Validation: every EDGAR code is checked against edgar2026_ipcc2006_codes.csv (extracted from
the EDGAR 2026 xlsx "IPCC 2006" sheets), every CT subsector against ct_v7_definitions.json.

Notation in dataset_codes:
  EDGAR  "<ipcc2006 code>[fossil|bio|fossil+bio]" joined with " + ". Only country rows
         (AIR/SEA are separate pseudo-countries in EDGAR and are never part of a country value).
  CT     "<sector>/<subsector>" joined with " + " (API v7 names).
  GCB    column name in GCB2026v11_MtCO2_flat.csv (Total, Coal, Oil, Gas, Cement, Flaring, Other).
  crt_codes uses PRIMAP CRT codes (as in UNFCCC_non-AnnexI_data CRT1/CRTAI2026 files):
         " + " = sum, " - " = subtract.  M.Memo.* are memo items (not in national totals).
comparability: robust | caveated | not-comparable  (boundary comparability of the mapping)
independence:  independent | partial | not-independent  (vs the national inventory; see INDEPENDENCE.md)
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XW = os.path.dirname(HERE)

E = "EDGAR_2026_GHG"
C = "ClimateTRACE_v5.13.0"
G = "GCB2026v11"
VERS = {E: "EDGAR_2026_GHG (files 2026-09-18)", C: "Climate TRACE dataVersion v5.13.0 (API 7.3.0, release 2026-11-23)",
        G: "GCB2026v11 (Zenodo 10.5281/zenodo.23667912, 2026-10-26)"}

# ---------------------------------------------------------------------------
# groups: (id, name, gas, lulucf, crt_codes, group_class, group_caveat, group_refs, [dataset rows])
# dataset row: (dataset, codes, mapping_type, comparability, caveat, refs, independence)
# ---------------------------------------------------------------------------
R = []
def g(gid, name, gas, crt, gclass, gcav, grefs, rows, lulucf=False):
    R.append(dict(gid=gid, name=name, gas=gas, crt=crt, gclass=gclass, gcav=gcav, grefs=grefs, rows=rows, lulucf=lulucf))

NOIND_CT_EDGAR = "not-independent (CT value = EDGAR or EDGAR residual; CT-OS Table S2)"

# ---------------- totals / aggregates ----------------
g("T01", "fossil CO2 total excl. LULUCF and bunkers", "CO2", "1 + 2 + 5.C",
  "robust", "Compare CO2 summed over energy+IPPU(+fossil waste incineration) before any split (P5). Exclude memo items (bunkers M.Memo.Int, biomass M.Memo.Bio) and indirect CO2 (M.Memo.IndCO2). 3.G/3.H/3.I (liming/urea/other C fertiliser CO2) are reported as a separate boundary line because GCB 'Total' does not document them.",
  "method.md P4,P5,P6,P12; Andrew2020",
  [(E, "1.A.1.a[fossil] + 1.A.1.bc[fossil] + 1.A.2[fossil] + 1.A.3.a[fossil] + 1.A.3.b[fossil] + 1.A.3.c[fossil] + 1.A.3.d[fossil] + 1.A.3.e[fossil] + 1.A.4[fossil] + 1.A.5[fossil] + 1.B.1[fossil] + 1.B.2[fossil] + 2.A.1[fossil] + 2.A.2[fossil] + 2.A.3[fossil] + 2.A.4[fossil] + 2.B[fossil] + 2.C[fossil] + 2.D[fossil] + 4.C[fossil]",
    "many-to-many (aggregate)", "robust", "Exclude EDGAR 5.B fossil fuel fires (no CRT equivalent) and 3.C.2/3.C.3 (compare with CRT 3.G/3.H separately). IEA-EDGAR CO2 uses default carbon contents/NCVs vs national values in CRT (Banja2025 s2.2): expect a few % for Annex I.",
    "Banja2025 s2.2,s3.1; method.md P5", "independent of CRT emissions; shares national energy statistics via IEA (activity data)"),
   (G, "Total", "one-to-one (aggregate)", "robust", "GCB Total = coal+oil+gas+cement+flaring+other, territorial, bunkers excluded (XIA/XIS separate). Units MtCO2 in the flat CSV (MtC in the xlsx: x44/12). Final year often extrapolated with Energy Institute growth rates (P7): compare only non-extrapolated years.",
    "GCPnote2026 s2.2.1,s2.2.25; method.md P4,P7,P9", "not-independent for Annex I and other NGHGI/Official-sourced country-years (GCB sources file 'NGHGI'/'Official'); independent elsewhere"),
   (C, "all sectors except forestry-and-land-use, transportation/international-aviation, transportation/international-shipping, transportation/non-broadcasting-vessels", "many-to-many (aggregate)", "caveated", "CT total includes ~17% EDGAR/FAOSTAT/CEDS implicit estimates and its per-sector 'other' subsectors are EDGAR residuals, so CT sector totals are floored at EDGAR where the residual is positive. CT co2e uses AR6 GWPs: compare in mass.",
    "CT-OS s1 (17% implicit), Table S2; method.md P1", "partial (EDGAR-floored)")])

g("T02", "CH4 national total excl. LULUCF", "CH4", "1 + 2 + 3 + 5",
  "caveated", "Sum of sectors; CH4 GWP basis irrelevant in mass. Exclude 3.E prescribed savanna burning on the EDGAR side (not estimated by EDGAR) and report it as a boundary item.",
  "method.md P1,P6; Banja2025",
  [(E, "TOTALS BY COUNTRY (CH4) - 5.B[fossil]", "aggregate", "caveated", "EDGAR CH4 includes bio-flagged rows (biomass combustion, charcoal) that inventories also count in totals; keep them. Remove 5.B fossil fuel fires.", "EDGARds2026; Banja2025 s3", "partial (waste recovery from UNFCCC submissions)"),
   (C, "all sectors except forestry-and-land-use and international transport (gas=ch4)", "aggregate", "caveated", "Includes EDGAR/FAOSTAT-derived subsectors; oil-and-gas CH4 from OPGEE is far above inventories (CT O&G doc).", "CT-OS Table S2/S3", "partial")])

g("T03", "N2O national total excl. LULUCF", "N2O", "1 + 2 + 3 + 5",
  "caveated", "Exclude indirect N2O from non-agricultural sources (M.Memo.IndN2O; EDGAR 5.A) on both sides (P12).",
  "method.md P12; Banja2025 s3.4",
  [(E, "TOTALS BY COUNTRY (N2O) - 5.A[fossil] - 5.B[fossil]", "aggregate", "caveated", "EDGAR 5.A (indirect N2O from NOx/NH3 deposition) is not part of CRT totals.", "Banja2025 s3.4; MPG para 52", "independent (mostly Tier 1 EFs, FAOSTAT AD)"),
   (C, "all sectors except forestry-and-land-use and international transport (gas=n2o)", "aggregate", "caveated", "Agricultural soils partly FAOSTAT-derived; synthetic-fertilizer subsector includes indirect N2O (3.D.2).", "CT-OS Table S3", "partial")])

g("T04", "F-gases total (HFCs+PFCs+SF6+NF3)", "CO2e_AR5", "2.B.9 + 2.C + 2.E + 2.F + 2.G + 2.H",
  "caveated", "CRT reports HFC/PFC baskets in CO2e (AR5); convert EDGAR species masses with AR5 GWP100 (EDGAR also ships an AR5g_F-gases file). Non-Annex I Parties may omit F-gases under flexibility (MPG para 48): 'coverage gap (allowed)', not a discrepancy.",
  "method.md P1,P11",
  [(E, "2.B + 2.C + 2.E + 2.F + 2.G (F-gas species, EDGAR_F-gases file)", "many-to-many", "caveated", "EDGAR 2026 F-gas codes/emissions updated 'based on UNFCCC reporting'.", "EDGARds2026; PRIMAP25cl", "not-independent for Annex I (and some non-Annex I)"),
   (C, "fluorinated-gases/fluorinated-gases", "one-to-one", "not-comparable", "CT F-gases = EDGAR[fluorinated-gases] (technique 5); not an independent estimate.", "CT-OS Table S2", NOIND_CT_EDGAR)])

# ---------------- 1.A fuel combustion ----------------
g("E01", "1.A fuel combustion CO2 (sectoral approach)", "CO2", "1.A",
  "robust", "Domestic only: CRT 1.A excludes international bunkers (memo). Energy-vs-IPPU allocation of non-energy use/feedstocks differs (MPG para 54) -> check against T01 before attributing a gap.",
  "method.md P4,P5; MPG paras 53-54",
  [(E, "1.A.1.a[fossil] + 1.A.1.bc[fossil] + 1.A.2[fossil] + 1.A.3.a[fossil] + 1.A.3.b[fossil] + 1.A.3.c[fossil] + 1.A.3.d[fossil] + 1.A.3.e[fossil] + 1.A.4[fossil] + 1.A.5[fossil]", "many-to-one", "robust",
    "Country 1.A.3.a/1.A.3.d rows are domestic (international aviation/shipping are separate AIR/SEA rows, verified in the 2026 xlsx).", "EDGAR xlsx; Banja2025 s3.1", "independent of CRT emissions; shares IEA energy statistics"),
   (G, "Coal + Oil + Gas", "partial", "caveated", "GCB fuel columns also contain fossil IPPU CO2 allocated to fuels for Annex I (metals->coal, ammonia/urea->gas, solvents/waste incineration->oil, chemicals split equally) and exclude flaring (separate column). Not a clean 1.A match; prefer T01.", "GCPnote2026 s2.2.1", "not-independent for NGHGI countries")])

g("E02", "1.A.1.a public electricity and heat production CO2", "CO2", "1.A.1.a",
  "robust", "Autoproducer plants: inventories (and IEA) allocate autoproducers to the consuming sector (1.A.2/1.A.4); CT electricity-generation includes all grid power plants incl. CHP.",
  "Banja2025 s3.1; CT-power doc",
  [(E, "1.A.1.a[fossil]", "one-to-one", "robust", "IEA allocation; median EDGAR/UNFCCC CO2 ratio ~1 for Annex I.", "Banja2025 s3.1", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "power/electricity-generation + power/heat-plants", "one-to-one", "caveated", "Use only the modelled subsectors. Do NOT add power/other-energy-use: it is EDGAR 1.A.1.a minus CT electricity minus heat, so the CT power sector total equals EDGAR whenever the residual is positive. CT validated its country totals against EDGAR 1.A.1.a (R=0.997).", "CT-OS Table S2/S3; CT-power doc s validation", "independent (asset-level), but validated against EDGAR")])

g("E03", "1.A.1.a public electricity and heat CH4+N2O", "CH4", "1.A.1.a",
  "caveated", "Small, EF-driven; include biomass-fuel CH4/N2O (they count in totals, P6).", "method.md P6",
  [(E, "1.A.1.a[fossil+bio]", "one-to-one", "caveated", "Default Tier 1 EFs.", "Banja2025 s2.2", "independent"),
   (C, "power/electricity-generation + power/heat-plants", "one-to-one", "caveated", "EF-based non-CO2 from asset model.", "CT-power doc", "independent")])
g("E03b", "1.A.1.a public electricity and heat N2O", "N2O", "1.A.1.a", "caveated", "As E03.", "method.md P6",
  [(E, "1.A.1.a[fossil+bio]", "one-to-one", "caveated", "Default Tier 1 EFs.", "Banja2025 s2.2", "independent"),
   (C, "power/electricity-generation + power/heat-plants", "one-to-one", "caveated", "EF-based.", "CT-power doc", "independent")])

g("E04", "1.A.1.b+1.A.1.c refining, solid-fuel manufacture and other energy industries CO2", "CO2", "1.A.1.b + 1.A.1.c",
  "caveated", "EDGAR merges 1.A.1.b and 1.A.1.c. Allocation between 1.A.1.c (coke ovens, oil/gas extraction own use), 1.B (fugitive/transformation) and 2.C (metallurgical coke) differs between IEA and inventories.",
  "Banja2025 s3.2-3.3; method.md P5",
  [(E, "1.A.1.bc[fossil]", "one-to-one", "caveated", "IEA may assign solid fuels to 1.B.1 that countries report elsewhere.", "Banja2025 s3.3", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "fossil-fuel-operations/oil-and-gas-refining", "partial", "caveated", "Maps to 1.A.1.b only (CT Table S3). PRELIM is a refinery systems model (process + combustion + fugitive), so compare with CRT 1.A.1.b + 1.B.2.a.iv rather than 1.A.1.b alone. CT oil-and-gas-production includes 1.A.1.c.ii (see F03).", "CT-OS Table S3; CT-refining doc", "independent")])

g("E05", "1.A.2 manufacturing industries and construction CO2", "CO2", "1.A.2",
  "caveated", "Energy/IPPU boundary (reductants in iron & steel, feedstocks) and autoproducer allocation (MPG para 54).",
  "method.md P5; Banja2025 s2.3",
  [(E, "1.A.2[fossil]", "one-to-one", "caveated", "No 1.A.2 sub-split in EDGAR 2026 (only 1.A.2 total present in xlsx).", "EDGAR xlsx", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "manufacturing/* + mineral-extraction/*", "not-clean", "not-comparable", "CT manufacturing subsectors combine combustion (1.A.2.x) and process (2.x) emissions; use group I00.", "CT-OS Table S3", "partial")])

g("E06", "1.A.3.a domestic aviation CO2", "CO2", "1.A.3.a",
  "caveated", "Domestic/international split: inventories use fuel sales split by flight type; CT uses OAG schedules + ICAO calculator.",
  "method.md P4; CT-aviation doc",
  [(E, "1.A.3.a[fossil]", "one-to-one", "caveated", "Country rows exclude international (AIR row).", "EDGAR xlsx", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "transportation/domestic-aviation", "one-to-one", "caveated", "Scheduled flights (OAG); military/general aviation coverage differs (military is CRT 1.A.5.b).", "CT-aviation doc", "independent")])

g("E07", "1.A.3.b road transportation CO2", "CO2", "1.A.3.b",
  "robust", "Fuel-sold (inventory) vs fuel-used (CT traffic model) territorial differences in small/transit countries; biofuel CO2 is memo.",
  "method.md P6",
  [(E, "1.A.3.b[fossil]", "one-to-one", "robust", "", "Banja2025 s3.1", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "transportation/road-transportation", "one-to-one", "caveated", "Activity scaled by a single global factor (0.7882) to match EDGAR v2025 road CO2 for 2021-2022, and 2015-2020 back-projected using EDGAR v2025: country pattern is independent, the global level is EDGAR-anchored.", "CT-road doc s2.3.7, s2.3.9", "partial (global level EDGAR-anchored)")])

g("E08", "1.A.3.c railways CO2", "CO2", "1.A.3.c", "caveated", "Small.", "",
  [(E, "1.A.3.c[fossil]", "one-to-one", "caveated", "", "", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "transportation/railways", "one-to-one", "not-comparable", "CT railways = EDGAR['Railways'].", "CT-OS Table S2", NOIND_CT_EDGAR)])

g("E09", "1.A.3.d domestic navigation CO2", "CO2", "1.A.3.d",
  "caveated", "Domestic vs international split; fishing is CRT 1.A.4.c.iii, not 1.A.3.d.",
  "method.md P4; CT-shipping doc",
  [(E, "1.A.3.d[fossil]", "one-to-one", "caveated", "Country rows exclude international (SEA row).", "EDGAR xlsx", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "transportation/domestic-shipping", "one-to-one", "caveated", "AIS-based; trips between two ports in the same country, port-attributed; vessel-type coverage (fishing) differs from CRT 1.A.3.d.", "CT-shipping doc (Port attribution)", "independent")])

g("E10", "1.A.3.e other transportation CO2", "CO2", "1.A.3.e", "caveated", "Pipeline transport (1.A.3.e.i) vs 1.A.1.c/1.B.2 allocation.", "method.md P5",
  [(E, "1.A.3.e[fossil]", "one-to-one", "caveated", "", "", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "transportation/other-transport", "one-to-one", "not-comparable", "CT other-transport = EDGAR['Other Transportation'].", "CT-OS Table S2", NOIND_CT_EDGAR)])

g("E11", "1.A.4 other sectors (commercial, residential, agriculture/forestry/fishing) CO2", "CO2", "1.A.4",
  "caveated", "1.A.4 vs 1.A.5 split and fishing (1.A.4.c.iii) allocation differ (Banja2025 s2.3).",
  "Banja2025 s2.3",
  [(E, "1.A.4[fossil]", "one-to-one", "caveated", "", "Banja2025 s2.3", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "buildings/residential-onsite-fuel-usage + buildings/non-residential-onsite-fuel-usage", "one-to-one", "not-comparable", "CT buildings = EDGAR (gridded and country-level) emissions spatially redistributed by floor area; country totals are EDGAR's.", "CT-buildings doc (disaggregation of EDGAR); CT-OS Table S3", "not-independent (= EDGAR)")])

g("E12", "1.A.5 other/non-specified (incl. military) CO2", "CO2", "1.A.5",
  "caveated", "Military fuel (1.A.5.b) often confidential or reported elsewhere; EDGAR splits 1.A.5 differently.", "Banja2025 s2.3",
  [(E, "1.A.5[fossil]", "one-to-one", "caveated", "", "Banja2025 s2.3", "independent of CRT emissions; shares IEA energy statistics"),
   (C, "buildings/other-onsite-fuel-usage", "one-to-one", "not-comparable", "= EDGAR['Non-Specified'].", "CT-OS Table S2", NOIND_CT_EDGAR)])

g("E13", "1.A fuel combustion CH4 (incl. biomass fuels)", "CH4", "1.A", "caveated",
  "Residential biomass dominates in many non-Annex I countries; activity data from IEA/UN biomass statistics.", "Banja2025 s3.1; method.md P6",
  [(E, "1.A.1.a[fossil+bio] + 1.A.1.bc[fossil+bio] + 1.A.2[fossil+bio] + 1.A.3.a[fossil+bio] + 1.A.3.b[fossil+bio] + 1.A.3.c[fossil+bio] + 1.A.3.d[fossil+bio] + 1.A.3.e[fossil+bio] + 1.A.4[fossil+bio] + 1.A.5[fossil+bio]", "many-to-one", "caveated", "", "", "independent")])
g("E14", "1.A fuel combustion N2O (incl. biomass fuels)", "N2O", "1.A", "caveated", "As E13.", "Banja2025 s3.1",
  [(E, "1.A.1.a[fossil+bio] + 1.A.1.bc[fossil+bio] + 1.A.2[fossil+bio] + 1.A.3.a[fossil+bio] + 1.A.3.b[fossil+bio] + 1.A.3.c[fossil+bio] + 1.A.3.d[fossil+bio] + 1.A.3.e[fossil+bio] + 1.A.4[fossil+bio] + 1.A.5[fossil+bio]", "many-to-one", "caveated", "", "", "independent")])

# ---------------- 1.B fugitive ----------------
g("F01", "1.B.1 fugitive CH4 from solid fuels", "CH4", "1.B.1",
  "caveated", "Coal-mine CH4 is a real-signal target (method.md s4), but EFs (Tier 1 vs mine-specific), abandoned mines and post-mining emissions differ.",
  "method.md s3,s4",
  [(E, "1.B.1[fossil] + 1.B.1[bio]", "one-to-one", "caveated", "EDGAR 1.B.1 has bio-flagged CH4 rows (146 countries; probably charcoal production, which inventories may report in 1.B.1.b/1.B.1.c or 1.A): report fossil and bio separately.", "EDGAR xlsx", "independent"),
   (C, "fossil-fuel-operations/coal-mining", "partial", "caveated", "Maps to CRT 1.B.1.a only. Do NOT add other-solid-fuels (= EDGAR 1.B.1 minus CT coal-mining). CT coal mining excludes abandoned mines and solid-fuel transformation.", "CT-OS Table S2/S3; CT-coal doc s2.1.3", "independent (CH4); combustion CO2 uses UNFCCC BTR fuel data")])

g("F02", "1.B.2 fugitive CH4 from oil and natural gas", "CH4", "1.B.2",
  "caveated", "Largest literature signal (UNFCCC oil/gas CH4 >=40% below other bottom-up). Venting/flaring EFs dominate.",
  "method.md s3 item 3; Scarpelli2022",
  [(E, "1.B.2[fossil] + 1.B.2[bio]", "one-to-one", "caveated", "Separate the small bio-flagged 1.B.2 rows (69 countries, content undocumented).", "EDGAR xlsx; Banja2025 s3", "independent"),
   (C, "fossil-fuel-operations/oil-and-gas-production + fossil-fuel-operations/oil-and-gas-transport + fossil-fuel-operations/oil-and-gas-refining", "partial", "caveated",
    "CT covers 1.B.2.a.i-iii, 1.B.2.b.i-iv, 1.B.2.c (+refining). It does NOT list 1.B.2.a.v/1.B.2.b.v (distribution to end users) or 1.B.2.d: compare CT with CRT 1.B.2 - 1.B.2.a.v - 1.B.2.b.v - 1.B.2.d. Do not add other-fossil-fuel-operations (EDGAR residual). OPGEE-based CT values are >2x UNFCCC for Annex I (CT's own comparison).",
    "CT-OS Table S2/S3; CT-O&G doc Fig 9", "independent")])

g("F03", "1.B.2 + 1.A.1.c.ii oil and gas operations CO2", "CO2", "1.B.2 + 1.A.1.c",
  "caveated", "CT production includes own-use combustion (1.A.1.c.ii) with fugitive; flaring CO2 sources differ (GGFR satellite vs reported).",
  "CT-OS Table S3; GCPnote2026 s2.2.28",
  [(C, "fossil-fuel-operations/oil-and-gas-production + fossil-fuel-operations/oil-and-gas-transport", "partial", "caveated", "CRT side: 1.B.2 (excl. distribution) + 1.A.1.c (only 1.A.1.c.ii is in CT; 1.A.1.c is not split in many CRTs).", "CT-OS Table S3", "independent"),
   (E, "1.B.2[fossil]", "one-to-one (1.B.2 only)", "caveated", "Compare with CRT 1.B.2 only; EDGAR flaring updated with World Bank/GFMR data (2012+).", "EDGARds2026", "independent")])

g("F04", "1.B.2.c flaring CO2", "CO2", "1.B.2.c-fla",
  "caveated", "GCB uses GGFR satellite flaring for non-Annex I (omits vented CO2) and inventory 1.B.2.c for NGHGI countries; CDIAC 'flaring' also contains venting.",
  "GCPnote2026 s2.2.28",
  [(G, "Flaring", "one-to-one", "caveated", "Vented CO2 (1.B.2.c-ven) is excluded in GGFR-based years.", "GCPnote2026 s2.2.28; GCB sources file", "not-independent for NGHGI countries; independent (GGFR) elsewhere")])

g("F05", "1.C CO2 transport and storage", "CO2", "1.C", "not-comparable", "No comparator category.", "", [])

# ---------------- IPPU ----------------
g("I00", "industry combustion + process CO2 (1.A.2 + 2 excl. F-gases)", "CO2", "1.A.2 + 2.A + 2.B + 2.C + 2.D + 2.H",
  "caveated", "Boundary-robust aggregate for comparing CT manufacturing (combustion+process mixed) and avoiding energy/IPPU reallocation artefacts (P5).",
  "method.md P2,P5",
  [(E, "1.A.2[fossil] + 2.A.1[fossil] + 2.A.2[fossil] + 2.A.3[fossil] + 2.A.4[fossil] + 2.B[fossil] + 2.C[fossil] + 2.D[fossil]", "many-to-many", "caveated", "No EDGAR 2.H.", "EDGAR xlsx", "independent of CRT emissions"),
   (C, "manufacturing/* + mineral-extraction/*", "many-to-many", "caveated", "Several CT manufacturing subsectors are EDGAR/CEDS-derived (other-chemicals, other-metals, other-manufacturing, glass, lime, wood, other-mining-quarrying); CEDS combustion terms enter several equations.", "CT-OS Table S2/S3", "partial")])

g("I01", "2.A.1 cement production process CO2", "CO2", "2.A.1",
  "robust", "Clinker-based process CO2; CRT 2.A.1 excludes kiln fuel combustion (in 1.A.2.f).", "Andrew2019; GCPnote2026 s2.2.24",
  [(E, "2.A.1[fossil]", "one-to-one", "robust", "", "", "independent (USGS/industry statistics)"),
   (G, "Cement", "one-to-one", "robust", "GCP-CEM (Andrew) cement series is used for all countries incl. Annex I (sources file).", "GCB sources file; GCPnote2026 s2.2.24", "partial (Andrew's series uses official/UNFCCC clinker data for many countries; verify per country)"),
   (C, "manufacturing/cement", "partial", "caveated", "CT cement = 1.A.2.f (kiln combustion) + 2.A.1: compare with CRT 2.A.1 + cement share of 1.A.2.f, or use I00.", "CT-OS Table S3", "independent (asset-level)")])

g("I02", "2.A.2-2.A.4 lime, glass, other carbonate uses CO2", "CO2", "2.A.2 + 2.A.3 + 2.A.4",
  "caveated", "Lime often omitted/under-reported (e.g. China lime per GCP); 2.A.4 heterogeneous.", "GCPnote2026 s2.2.3",
  [(E, "2.A.2[fossil] + 2.A.3[fossil] + 2.A.4[fossil]", "one-to-one per code", "caveated", "", "", "independent"),
   (G, "Other", "partial", "caveated", "GCB 'Other' = carbonate decomposition in sector 2 except cement (plus country-specific items, e.g. China lime); empty ([NONE]) for many countries.", "GCPnote2026 s2.2.1, s2.2.3", "not-independent for NGHGI countries"),
   (C, "manufacturing/lime + manufacturing/glass", "partial", "not-comparable", "lime = EDGAR 2.A.2 + combustion; glass = EDGAR 2.A.3 + combustion (technique 4).", "CT-OS s2.2 equations", NOIND_CT_EDGAR)])

g("I03", "2.B chemical industry CO2", "CO2", "2.B", "caveated",
  "Ammonia CO2 net of urea use (IPCC 2006 2.B.1) vs CT gross; feedstock reporting (MPG para 54).", "CT-chemicals doc; method.md P5",
  [(E, "2.B[fossil]", "one-to-one", "caveated", "", "", "independent"),
   (C, "manufacturing/chemicals + manufacturing/petrochemical-steam-cracking", "partial", "caveated", "CT chemicals includes 1.A.2.c combustion; CT states its ammonia totals are not comparable with 2.B.1. Do not add other-chemicals (EDGAR 2.B residual).", "CT-chemicals doc; CT-OS Table S2/S3", "independent (modelled subsectors)")])
g("I04", "2.B chemical industry N2O (nitric, adipic, caprolactam acid)", "N2O", "2.B", "caveated", "Abatement-technology assumptions dominate.", "EDGARds2026",
  [(E, "2.B[fossil]", "one-to-one", "caveated", "EDGAR 2026 updated nitric/adipic AD, EFs and abatement.", "EDGARds2026", "partial (abatement info for Annex I plants likely from national/EU reporting; unverified)")])
g("I05", "2.B + 2.C process CH4", "CH4", "2.B + 2.C", "caveated", "Small.", "",
  [(E, "2.B[fossil] + 2.C[fossil]", "one-to-one", "caveated", "", "", "independent")])

g("I06", "2.C metal industry CO2", "CO2", "2.C", "caveated",
  "Reductant/coke allocation between 1.A.1.c, 1.A.2.a, 1.B.1.b and 2.C.1 differs widely.", "method.md P5; Banja2025 s3.3",
  [(E, "2.C[fossil]", "one-to-one", "caveated", "", "", "independent"),
   (C, "manufacturing/iron-and-steel + manufacturing/aluminum", "partial", "caveated", "CT iron-and-steel = 1.A.2.a + 2.C.1; aluminum = 1.A.2.b + 2.C.3. Compare with CRT 1.A.2.a + 2.C.1 (+ 1.A.2.b + 2.C.3). other-metals is EDGAR residual.", "CT-OS Table S3", "independent (asset-level)")])

g("I07", "2.D non-energy products from fuels and solvent use CO2", "CO2", "2.D", "caveated",
  "Lubricant/wax oxidation fractions, feedstock reporting differences.", "MPG para 54",
  [(E, "2.D[fossil]", "one-to-one", "caveated", "", "", "independent")])

g("I08", "2.F ODS substitutes HFCs", "HFCs", "2.F", "caveated", "Stock models; EDGAR redistributes residual global HFCs by HCFC use.", "PRIMAP25cl",
  [(E, "2.F (HFC species)", "one-to-one", "caveated", "Sum HFC species x AR5 GWP to compare with CRT HFC basket.", "PRIMAP25cl; EDGARds2026", "not-independent for Annex I")])
g("I09", "2.B.9 fluorochemical production HFCs/PFCs/SF6/NF3 (incl. HFC-23 by-product)", "FGASES", "2.B.9", "caveated", "HFC-23 by-product is a known inventory/atmosphere divergence for non-Annex I producers.", "",
  [(E, "2.B (F-gas species)", "one-to-one", "caveated", "EDGAR 2.B F-gases = CRT 2.B.9 (other 2.B gases are CO2/CH4/N2O).", "EDGAR xlsx", "not-independent for Annex I")])
g("I10", "2.C metal industry PFCs and SF6", "PFCs", "2.C", "caveated", "Aluminium anode effects.", "",
  [(E, "2.C (CF4, C2F6, C3F8, SF6, HFCs)", "one-to-one", "caveated", "", "", "not-independent for Annex I")])
g("I11", "2.E electronics industry F-gases", "FGASES", "2.E", "caveated", "", "",
  [(E, "2.E (F-gas species)", "one-to-one", "caveated", "", "", "not-independent for Annex I")])
g("I12", "2.G other product manufacture and use SF6/PFCs", "SF6", "2.G", "caveated", "", "",
  [(E, "2.G (SF6, PFCs, HFCs)", "one-to-one", "caveated", "", "", "not-independent for Annex I")])
g("I13", "2.G other product use N2O", "N2O", "2.G", "caveated", "Medical/aerosol N2O (2.G.3) often NE.", "method.md P10",
  [(E, "2.G[fossil]", "one-to-one", "caveated", "", "", "independent")])
g("I14", "2.H other (pulp and paper, food and beverages)", "CO2", "2.H", "not-comparable", "No EDGAR code; CT food-beverage-tobacco/pulp-and-paper mix 1.A.2.d/e combustion.", "CT-OS Table S3", [])

# ---------------- Agriculture ----------------
g("A01", "3.A enteric fermentation CH4", "CH4", "3.A", "caveated",
  "Tier 1 vs Tier 2 EFs; livestock numbers from FAOSTAT (national statistics) on independent side.", "method.md s3 item 7; Banja2025 s3",
  [(E, "3.A.1[fossil]", "one-to-one", "caveated", "IPCC2006 3.A.1 = CRT 3.A.", "IPCC2006; Banja2025 s2.3", "independent of CRT emissions; shares FAOSTAT livestock statistics"),
   (C, "agriculture/enteric-fermentation-cattle-operation + agriculture/enteric-fermentation-cattle-pasture + agriculture/enteric-fermentation-other", "one-to-one", "caveated", "enteric-fermentation-other = FAOSTAT non-cattle emissions (technique 5).", "CT-OS Table S2/S3", "partial (non-cattle = FAOSTAT)")])
g("A01a", "3.A.1 enteric fermentation cattle CH4", "CH4", "3.A.1", "caveated", "Tier 2 (IPCC 2019) in CT vs national Tier 2.", "CT-cattle docs",
  [(C, "agriculture/enteric-fermentation-cattle-operation + agriculture/enteric-fermentation-cattle-pasture", "one-to-one", "caveated", "Cattle counts scaled to FAOSTAT national totals.", "CT-cattle docs; CT-OS Table S3", "independent of CRT emissions; shares FAOSTAT cattle statistics")])

g("A02", "3.B manure management CH4", "CH4", "3.B", "caveated", "EDGAR codes manure as IPCC2006 3.A.2 (CRT 3.B).", "Banja2025 s2.3",
  [(E, "3.A.2[fossil]", "one-to-one", "caveated", "", "Banja2025 s2.3", "independent"),
   (C, "agriculture/manure-management-cattle-operation + agriculture/manure-management-other", "one-to-one", "caveated", "manure-management-other = FAOSTAT.", "CT-OS Table S2/S3", "partial")])
g("A03", "3.B manure management N2O (direct + indirect)", "N2O", "3.B", "caveated", "Indirect manure N2O: CRT 3.B.5 = IPCC2006 3.C.6.", "IPCC2006",
  [(E, "3.A.2[fossil] + 3.C.6[fossil]", "many-to-one", "caveated", "", "", "independent")])

g("A04", "3.C rice cultivation CH4", "CH4", "3.C", "caveated", "Water regime / EF assumptions.", "",
  [(E, "3.C.7[fossil]", "one-to-one", "caveated", "IPCC2006 3.C.7 = CRT 3.C.", "IPCC2006", "independent"),
   (C, "agriculture/rice-cultivation", "one-to-one", "caveated", "", "CT-rice doc", "independent")])

g("A05", "3.D agricultural soils N2O (direct + indirect)", "N2O", "3.D", "caveated",
  "Least-robust class (EDGAR/UNFCCC 0.83-0.88; Tier 1 vs country-specific EFs).", "method.md s3 item 6; Banja2025 s3.4",
  [(E, "3.C.4[fossil] + 3.C.5[fossil]", "many-to-one", "caveated", "IPCC2006 3.C.4 = CRT 3.D.a; 3.C.5 = CRT 3.D.b.", "IPCC2006", "independent"),
   (C, "agriculture/synthetic-fertilizer-application + agriculture/manure-applied-to-soils + agriculture/manure-left-on-pasture-cattle + agriculture/crop-residues + agriculture/other-agricultural-soil-emissions", "many-to-one", "caveated",
    "manure-applied-to-soils, crop-residues: FAOSTAT-based; other-agricultural-soil-emissions mixes FAOSTAT N2O with EDGAR liming/urea CO2 (filter gas=n2o). synthetic-fertilizer includes indirect N2O.", "CT-OS Table S2/S3", "partial")])

g("A06", "3.F field burning of agricultural residues CH4", "CH4", "3.F", "caveated",
  "EDGAR excludes large-scale biomass burning and savannah burning, so EDGAR 3.C.1 ~ residue burning only (verify).", "EDGARds2026",
  [(E, "3.C.1[bio]", "one-to-one (assumed)", "caveated", "", "EDGARds2026", "independent"),
   (C, "agriculture/cropland-fires", "one-to-one", "caveated", "", "CT-cropland-fires doc", "independent")])
g("A06b", "3.F field burning of agricultural residues N2O", "N2O", "3.F", "caveated", "As A06.", "EDGARds2026",
  [(E, "3.C.1[bio]", "one-to-one (assumed)", "caveated", "", "EDGARds2026", "independent"),
   (C, "agriculture/cropland-fires", "one-to-one", "caveated", "", "CT-cropland-fires doc", "independent")])
g("A07", "3.E prescribed burning of savannas CH4/N2O", "CH4", "3.E", "not-comparable", "Not estimated by EDGAR (large-scale biomass burning excluded).", "EDGARds2026", [])
g("A08", "3.G liming and 3.H urea application CO2", "CO2", "3.G + 3.H", "caveated", "", "",
  [(E, "3.C.2[fossil] + 3.C.3[fossil]", "one-to-one per code", "caveated", "IPCC2006 3.C.2 = CRT 3.G; 3.C.3 = CRT 3.H.", "IPCC2006", "independent (IFA/FAOSTAT)")])
g("A09", "3.I other carbon-containing fertilisers, 3.J other", "CO2", "3.I + 3.J", "not-comparable", "No comparator.", "", [])

# ---------------- LULUCF (flagged) ----------------
L = dict(lulucf=True)
g("L01", "4.A forest land CO2 (net)", "CO2", "4.A", "not-comparable",
  "Managed-land and indirect-effect definitions (Grassi); CT forest emissions largely gross; never compare raw (use Grassi-adjusted estimates).",
  "method.md P3; Grassi2023; CarbonPlan",
  [(C, "forestry-and-land-use/net-forest-land + forestry-and-land-use/forest-land-clearing + forestry-and-land-use/forest-land-degradation + forestry-and-land-use/forest-land-fires + forestry-and-land-use/removals", "partial", "not-comparable", "CTrees model; CT maps 4.A only to net-forest-land. Clearing/degradation/removals/fires cross land categories.", "CT-OS Table S3; CT-forestry doc", "independent")], **L)
g("L02", "4.B cropland CO2", "CO2", "4.B", "not-comparable", "Managed land / soil carbon method differences.", "method.md P3",
  [(C, "forestry-and-land-use/net-soil-organic-carbon", "partial", "not-comparable", "CT maps to 4.B.1 only.", "CT-SOC doc", "independent")], **L)
g("L03", "4.C grassland CO2", "CO2", "4.C", "not-comparable", "", "method.md P3",
  [(C, "forestry-and-land-use/net-shrubgrass + forestry-and-land-use/shrubgrass-fires", "partial", "not-comparable", "", "CT-OS Table S3", "independent")], **L)
g("L04", "4.D wetlands CO2/CH4 (incl. flooded land)", "CH4", "4.D", "not-comparable", "Reservoir CH4 is optional/often NE in inventories (P10).", "method.md P3,P10",
  [(C, "forestry-and-land-use/net-wetland + forestry-and-land-use/water-reservoirs + forestry-and-land-use/wetland-fires", "partial", "not-comparable", "CT: reservoirs 4.D.1.b/4.D.2.b; net-wetland 4.D.1.c/4.D.2.", "CT-OS Table S3; CT-reservoirs doc", "independent")], **L)
g("L05", "4.E-4.H settlements, other land, HWP, other", "CO2", "4.E + 4.F + 4.G + 4.H", "not-comparable", "No comparator.", "", [], **L)

# ---------------- Waste ----------------
g("W01", "5.A solid waste disposal CH4", "CH4", "5.A", "caveated",
  "FOD model inputs (waste generation, DOC, recovery); non-Annex I waste CH4 a real-signal target but implausible values reported (DRC).",
  "method.md s3 item 7, s4; Petrescu2024",
  [(E, "4.A[fossil]", "one-to-one", "caveated", "IPCC2006 4.A = CRT 5.A. EDGAR takes landfill CH4 recovery rates from UNFCCC submissions where available and Eurostat inputs for EU.", "Banja2025 s3.3", "partial (recovery rates from UNFCCC submissions)"),
   (C, "waste/solid-waste-disposal", "one-to-one", "caveated", "Country value = max(site-level sum, EDGAR 4.A), site sum capped at 3x EDGAR; EDGAR-only where no sites. Floored at EDGAR -> not independent of EDGAR.", "CT-SWD doc s2.3", "not-independent of EDGAR (floor); partial vs CRT")])

g("W02", "5.B biological treatment of solid waste CH4", "CH4", "5.B", "caveated", "", "",
  [(E, "4.B[fossil]", "one-to-one", "caveated", "IPCC2006 4.B = CRT 5.B.", "IPCC2006", "independent"),
   (C, "waste/biological-treatment-of-solid-waste-and-biogenic", "one-to-one", "not-comparable", "= EDGAR 4.B.", "CT-OS Table S2", NOIND_CT_EDGAR)])
g("W02b", "5.B biological treatment of solid waste N2O", "N2O", "5.B", "caveated", "", "",
  [(E, "4.B[fossil]", "one-to-one", "caveated", "", "", "independent")])

g("W03", "5.C incineration and open burning of waste CO2 (fossil)", "CO2", "5.C", "caveated",
  "Incineration with energy recovery is reported in 1.A in inventories; EDGAR does not distinguish incineration vs open burning of biogenic waste.", "Banja2025 s3.3; method.md P6",
  [(E, "4.C[fossil]", "one-to-one", "caveated", "", "Banja2025 s3.3", "independent"),
   (C, "waste/incineration-and-open-burning-of-waste", "one-to-one", "not-comparable", "= EDGAR 4.C.", "CT-OS Table S2", NOIND_CT_EDGAR)])
g("W03b", "5.C incineration and open burning CH4", "CH4", "5.C", "caveated", "As W03.", "Banja2025 s3.3",
  [(E, "4.C[fossil+bio]", "one-to-one", "caveated", "", "", "independent")])
g("W03c", "5.C incineration and open burning N2O", "N2O", "5.C", "caveated", "As W03.", "Banja2025 s3.3",
  [(E, "4.C[fossil+bio]", "one-to-one", "caveated", "", "", "independent")])

g("W04", "5.D wastewater treatment and discharge CH4", "CH4", "5.D", "caveated", "Pathway shares and MCFs.", "",
  [(E, "4.D[fossil]", "one-to-one", "caveated", "IPCC2006 4.D = CRT 5.D.", "IPCC2006", "independent"),
   (C, "waste/domestic-wastewater-treatment-and-discharge + waste/industrial-wastewater-treatment-and-discharge", "one-to-one", "caveated", "CT domestic = 5.D.1, industrial = 5.D.2.", "CT-OS Table S3; CT-WWT doc", "independent (uses EEA/EPA national asset data for verification)")])
g("W04b", "5.D wastewater treatment and discharge N2O", "N2O", "5.D", "caveated", "", "",
  [(E, "4.D[fossil]", "one-to-one", "caveated", "", "", "independent"),
   (C, "waste/domestic-wastewater-treatment-and-discharge + waste/industrial-wastewater-treatment-and-discharge", "one-to-one", "caveated", "", "CT-WWT doc", "independent")])
g("W05", "5.E other waste CH4", "CH4", "5.E", "caveated", "EDGAR 4.E content undocumented in the xlsx (present for 208 countries).", "EDGAR xlsx",
  [(E, "4.E[fossil]", "one-to-one (assumed)", "caveated", "", "", "independent")])

# ---------------- memo items and EDGAR-only codes ----------------
g("M01", "international aviation bunkers CO2 (memo)", "CO2", "M.Memo.Int.Avi", "not-comparable",
  "Not in national totals (MPG para 53). Inventories: fuel sold for international flights. CT: each international route split 50/50 between origin and destination country. EDGAR/GCB: global AIR/XIA rows only.",
  "method.md P4; CT-aviation doc; GCPnote2026 s2.2.25",
  [(C, "transportation/international-aviation", "one-to-one", "not-comparable", "Different allocation rule (route split vs fuel sales).", "CT-aviation doc", "independent"),
   (E, "AIR pseudo-country 1.A.3.a", "none at country level", "not-comparable", "", "EDGAR xlsx", "independent")])
g("M02", "international marine bunkers CO2 (memo)", "CO2", "M.Memo.Int.Mar", "not-comparable",
  "Inventories: fuel sold; CT: trip emissions split equally between origin and destination ports.", "method.md P4; CT-shipping doc",
  [(C, "transportation/international-shipping", "one-to-one", "not-comparable", "Port-split allocation; non-broadcasting-vessels has no IPCC equivalent and UNK country.", "CT-shipping doc; CT-OS Table S3", "independent"),
   (E, "SEA pseudo-country 1.A.3.d", "none at country level", "not-comparable", "", "EDGAR xlsx", "independent")])
g("M03", "CO2 from biomass combustion (memo)", "CO2", "M.Memo.Bio", "caveated", "Excluded from totals; only for diagnosing P6. EDGAR CO2bio file exists (not used here).", "method.md P6; EDGARds2026", [])
g("M04", "indirect N2O from non-agricultural deposition (memo)", "N2O", "M.Memo.IndN2O", "caveated",
  "Optional, not in totals (MPG para 52); EDGAR reports it as IPCC2006 5.A for 216 countries: exclude from EDGAR totals.", "method.md P12",
  [(E, "5.A[fossil]", "one-to-one", "caveated", "", "EDGAR xlsx", "independent")])
g("M05", "EDGAR fossil fuel fires (no CRT category)", "CO2", "", "not-comparable",
  "EDGAR 5.B (coal fires, 5 countries, CO2/CH4/N2O); closest CRT is 1.B.1.c but inventories rarely include it: exclude from EDGAR side.", "EDGAR xlsx",
  [(E, "5.B[fossil]", "none", "not-comparable", "", "EDGAR xlsx", "independent")])


# ---------------------------------------------------------------------------
def validate():
    codes = {}
    with open(os.path.join(XW, "edgar2026_ipcc2006_codes.csv")) as f:
        for r in csv.DictReader(f):
            codes.setdefault(r["ipcc2006_code"], set()).add(r["fossil_bio"])
    ct = json.load(open(os.path.join(XW, "ct_v7_definitions.json")))
    sect, sub = set(ct["sectors"]), set(ct["subsectors"])
    import re
    errs = []
    for gr in R:
        for (ds, dcodes, *_rest) in gr["rows"]:
            if ds == E:
                for code, fb in re.findall(r"(\d\.[A-Z0-9.a-z]+)\[(fossil\+bio|fossil|bio)\]", dcodes):
                    if code not in codes:
                        errs.append(f"{gr['gid']}: EDGAR code {code} not in EDGAR 2026 xlsx")
                    for part in fb.split("+"):
                        if part not in codes.get(code, set()):
                            errs.append(f"{gr['gid']}: EDGAR {code}[{part}] has no rows")
            if ds == C:
                for s, ss in re.findall(r"([a-z-]+)/([a-z*-]+)", dcodes):
                    if s not in sect: errs.append(f"{gr['gid']}: CT sector {s}")
                    if ss != "*" and ss not in sub: errs.append(f"{gr['gid']}: CT subsector {ss}")
    return errs


def main():
    errs = validate()
    for e in errs: print("VALIDATION:", e, file=sys.stderr)
    cols = ["comparison_group_id", "comparison_group", "gas", "lulucf", "crt_codes", "group_class", "group_caveat", "group_refs",
            "dataset", "dataset_version", "dataset_codes", "mapping_type", "comparability", "caveat", "refs", "independence"]
    out = os.path.join(XW, "crosswalk.csv")
    n = 0
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for gr in R:
            base = [gr["gid"], gr["name"], gr["gas"], "yes" if gr["lulucf"] else "no", gr["crt"], gr["gclass"], gr["gcav"], gr["grefs"]]
            if not gr["rows"]:
                w.writerow(base + ["none", "", "", "none", gr["gclass"], "no comparator mapped", "", ""]); n += 1
            for (ds, dcodes, mtype, comp, cav, refs, ind) in gr["rows"]:
                w.writerow(base + [ds, VERS[ds], dcodes, mtype, comp, cav, refs, ind]); n += 1
    print(f"wrote {out}: {n} rows, {len(R)} groups, {len(errs)} validation errors")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
