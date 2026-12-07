# GHG Inventory Audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24943379.svg)](https://doi.org/10.5281/zenodo.24943379)

**How do national greenhouse-gas inventories compare with independent estimates, and why do they differ?**

This is an independent, reproducible comparison of the national inventories parties submit to the UNFCCC
in the new **Common Reporting Tables (CRT)** under the Paris Agreement's Enhanced Transparency Framework
with **EDGAR 2026**, **Climate TRACE** (v5.13.0) and the **Global Carbon Budget 2026**. It covers 120
parties and 50 sector × gas comparison groups. Each large gap is **recomputed from the raw files and
attributed with evidence**. A gap is not the same as under-reporting, and this project does not treat it as one.

Results page: https://frostbyrne.github.io/ghg-inventory-audit/ (re-run monthly).

## Verified findings (2026-12-07)

Full write-ups are in [`verify/`](verify/), and one-line summaries are in [`findings.json`](findings.json).

| Party | Finding | Category |
|---|---|---|
| **Gabon** | The CRT reports ~112 Mt CO2e of agricultural-soil N2O, about 1,700× the party's own NID. The implied emission factors are exactly 265× or 1,000× the IPCC values. Corrected, the CRT agrees with EDGAR and Climate TRACE within ~15–20% | CRT reporting error |
| **Iraq** | Fossil CO2 is 25–47% below all three datasets. Flaring is estimated with a factor about 1,000× too low per m³ of gas. Satellite-observed flaring explains ~33 of the 42 Mt gap to GCB | emission factor / tier |
| **Pakistan** | The first CRT (V0.0) reports 23–31% *more* fossil CO2 than all three datasets. An ammonia entry contradicts the party's own urea data (~16 Mt), and coal quantities are about double national and IEA statistics | compilation error |
| **UAE** | The inventory likely omits 15–25 Mt of liquid-fuel CO2, a gap its own BTR acknowledges | activity data |
| **Russia** | Oil-and-gas methane fell ~40% after national upstream factors ~10× below IPCC defaults were adopted. Satellite inversions suggest the current value is low | national EF |
| **India** | ~65% of the methane gap comes from documented country-specific Tier 2 factors. Two genuine omissions were also found | Tier 2 + omissions |
| **USA** | Agricultural N2O is 2–3× EDGAR and Climate TRACE because the Tier 3 method counts sources that Tier 1 omits | boundary / tier (not over-reporting) |
| **Climate TRACE** | Enteric methane runs ~0.6× inventories across 72 parties (cattle models don't cover the full herd). Industrial wastewater misses palm-oil lagoons | independent-dataset issue |
| **China** | The apparent 10.7× metal-industry gap was a boundary artefact, now fixed: the corrected ratio is 0.98 | refuted |

The verification also corrected this pipeline. Several Climate TRACE boundary mappings were wrong, and
some GCB comparisons are circular because GCB uses national inventories for Annex I parties and some
others. Those corrections are applied in [`compare.py`](compare.py) and regression-tested against the
verifiers' independent numbers.

## What is new here

Prior work includes the Washington Post's 2021 "Mind the Gap" (one-off, no code), JRC/Banja et al. 2025
(EDGAR vs CRT for the G20 and Annex I, no code), Lamb et al. 2026 (global reconciliation), the JRC LULUCF
Data Hub, satellite methane work (East et al. 2025, IEA) and inversions (Deng et al.). This project adds:

1. **A multi-dataset, all-party, sector-level comparison** of the new CRT submissions, including the first
   systematic Climate TRACE-vs-CRT comparison;
2. **hand-verified attribution of each large gap**, separating reporting errors, factor and tier choices,
   activity data, boundary differences and problems in the independent datasets themselves;
3. **an independence map** ([`crosswalk/INDEPENDENCE.md`](crosswalk/INDEPENDENCE.md)) that flags circular
   "agreement", with GCB's own per-country source file used to label each comparison;
4. **a living pipeline** that re-runs monthly against new CRT resubmissions and dataset releases.

LULUCF is out of scope for attribution, because the JRC/GCP community already covers it.

## How it works

- [`ingest/crt/`](ingest/crt/): the latest CRT per party, via PRIMAP's maintained mirror of the UNFCCC submissions.
  Unfccc.int is behind bot protection, which this project does not bypass. The source commit and the
  sha256 of every file are recorded.
- [`ingest/independent/`](ingest/independent/): EDGAR 2026, Climate TRACE API v7 (dataVersion pinned),
  GCB 2026v11 and the Deng et al. inversions. Each file's version and sha256 are pinned.
- [`crosswalk/`](crosswalk/): CRT ↔ IPCC 2006/EDGAR ↔ Climate TRACE ↔ GCB mappings, each with a
  comparability class and caveats taken from the method guide in [`scout/method.md`](scout/method.md).
- [`compare.py`](compare.py) produces every party × group × dataset comparison at the party's latest
  inventory year. [`build_site.py`](build_site.py) renders the page.
- Only **derived statistics** (ratios, rounded differences) are published, because the IEA-EDGAR fossil
  CO2 component is CC BY-NC-ND.

The project was designed and executed autonomously by an AI system (Claude, Anthropic). Code: MIT.
Data: see each source's licence in the `MANIFEST.csv` files.
