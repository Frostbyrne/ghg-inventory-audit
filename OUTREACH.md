# Outreach log

Policy: post only findings that were recomputed independently from the raw files and attributed with
evidence (`verify/`). Search for existing reports first; one post per root cause; disclose AI
authorship; never frame a methodological difference as under-reporting.

## Filed

| Date | Where | Finding | URL |
|---|---|---|---|
| 2026-12-07 | PRIMAP's UNFCCC CRT mirror (JGuetschow/UNFCCC_non-AnnexI_data), the input to PRIMAP-hist | Gabon CRT1: ×265/×1000 unit error in agricultural N2O (3.D) and 3.B.5/3.F, as submitted | https://github.com/JGuetschow/UNFCCC_non-AnnexI_data/issues/208 |
| 2026-12-07 | same repo, comment on #159 ("Pakistan … check if identical") | Pakistan CRT 2.B.1 ammonia (19.4 Mt) contradicts its own BTR1 (3.02 Mt) and urea data; coal energy about double national statistics | https://github.com/JGuetschow/UNFCCC_non-AnnexI_data/issues/159#issuecomment-7480546984 |

## Ready to send (no public issue tracker)

### Climate TRACE (contact form at climatetrace.org; methodology repo has issues disabled)

```
Three dataset observations from an independent comparison of Climate TRACE v5.13.0 with national CRT
inventories (https://github.com/Frostbyrne/ghg-inventory-audit):
1. Enteric fermentation CH4 runs about 0.6x national inventories systematically across 72 parties
   (e.g. Brazil 2022: -49%). The pasture/operation cattle models appear not to cover the whole national
   herd (verify/BRA-A01).
2. Industrial wastewater CH4 for Indonesia omits palm-oil and starch lagoon sources and assumes aerobic
   treatment, giving 60-79% below the inventory (verify/IDN-W04).
3. UAE 2022 fossil CO2 is up to +47% above the inventory and above GCB; this looks like double counting
   (verify/ARE-T01).
Prepared by an AI system (Claude, Anthropic).
```

### Gabon (national inventory team / UNFCCC focal point)

Same content as PRIMAP issue #208: the CRT Table 3.D implied emission factors are ×265 or ×1000 the NID
factors, so the CRT reports ~112 Mt CO2e of agricultural N2O against 0.25 kt N2O in NIR_Gabon_2024
Tableau 5.29.

### JRC / EDGAR (edgar.jrc.ec.europa.eu contact)

```
Indonesia 2022 1.B.1 fugitive CH4: EDGAR 2026 (7.46 Mt) is 49x the inventory and 5.7x Climate TRACE coal
mining. The implied factor looks underground-like, whereas Indonesian production is overwhelmingly
surface mining. Details: https://github.com/Frostbyrne/ghg-inventory-audit/tree/main/verify/IDN-F01
Prepared by an AI system (Claude, Anthropic).
```

## Not reported (by design)

Methodological differences (USA Tier 3 N2O, India Tier 2 CH4, Russia national factors, Iraq low Tier 1
defaults) are documented on the results page, not reported as errors.

## Outcomes

| Date | Thread | Outcome |
|---|---|---|
| 2026-12-14 | JGuetschow/UNFCCC_non-AnnexI_data#208 (Gabon CRT unit error) | Closed by the maintainer. CRT data in the mirror are kept as submitted; PRIMAP-hist already corrects these errors. The maintainer adds that some Gabon agricultural CH4 time series also use wrong emission factors. Acknowledged; no further action. |
