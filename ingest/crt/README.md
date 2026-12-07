# ingest/crt: national inventories in Common Reporting Tables (CRT)

`fetch.py` downloads, for every party, the latest parsed CRT submission from
PRIMAP's mirror of UNFCCC data. It then writes the data in the project's
canonical long format.

## Provenance

- **Upstream data:** the national GHG inventories that parties submitted to the
  UNFCCC in the Common Reporting Tables. That covers BTR1 CRT ("CRT1"), BTR2 CRT
  ("CRT2") and the 2026 annual Annex I inventory submission ("CRTAI2026").
- **Parsed by:** Johannes Gütschow / PRIMAP. Repo:
  https://github.com/JGuetschow/UNFCCC_non-AnnexI_data (code Apache-2.0). The
  parsed files sit at
  `extracted_data/UNFCCC/<Country>/<ISO3>_<SUBMISSION>_<VERSION>.csv`.
- **Access route** (no credentials, and no scraping of unfccc.int):
  1. The GitHub git-trees API lists the files at a pinned commit.
  2. Each file is a git-annex symlink. Its target, the annex key
     `MD5E-s<size>--<md5>.<ext>`, comes from the GitHub contents API when
     `GITHUB_TOKEN` is set. Otherwise it comes from raw.githubusercontent.com at
     the same commit.
  3. The file itself is a GET from PRIMAP's public Cloudflare R2 bucket,
     `https://pub-550cb70a20574daa8b2d1f979876bf4b.r2.dev/<key>`. The bucket is
     listed as `publicurl` in `remote.log` on the repo's `git-annex` branch.
  4. The script checks each file's size and MD5 against its annex key and
     records a sha256.
- **Pinned run (2026-12-07):** repo commit
  `8579481e2be893e044993bdf63c3a6ea23ea04f3` on `main`, dated
  2026-11-04T11:55:52Z. Every file is listed in `MANIFEST.csv` with its party,
  submission id, repo path, annex key, R2 URL, size, md5, sha256, first and
  latest year, and the other submissions that were available.
- **Output checksum:** `/tmp/ghg-data/crt/crt_long.csv.sha256`.

## Selection rule

For each ISO3 code the script prefers **CRTAI2026, then CRT2, then CRT1**.
Within one submission type it takes the highest `V<major>.<minor>` version,
compared numerically. Names that are not versions, such as `AUS_CRT1_12042024`,
rank below any V-version. If a file fails to download, verify or convert, the
script falls back to the next candidate. The `fallback_from` column of
`MANIFEST.csv` records any fallback, and `FAILURES.csv` lists the files that
failed.

## Output: `/tmp/ghg-data/crt/crt_long.csv`

The columns are the canonical ones, plus two flags:

| column | meaning |
|---|---|
| source | `UNFCCC-CRT` |
| version | submission id, e.g. `CRTAI2026_V1.0`, `CRT1_V0.11` |
| iso3, year | party and inventory year |
| sector_code | CRT category code as written by PRIMAP (`0` = national total incl. LULUCF, `1`…`6`, `1.A.1.a`, `M.Memo.Int.Avi`, `M.Info.*`, …) plus a derived `M.0.EL` |
| sector_scheme | `CRT` |
| gas | CO2, CH4, N2O, SF6, NF3 (unit `Gg`); HFCs, PFCs, FGASES, CO2e_AR5 (unit `Gg CO2e AR5`) |
| value, unit | kt is equal to Gg; t is converted to Gg |
| lulucf | `LULUCF` for sector 4.*, `incl_LULUCF` for sector `0`, otherwise empty |
| derived | 1 if computed by this script, 0 if taken directly from the parsed file |

How each quantity is built:

- **CO2, CH4, N2O, SF6, NF3** are the reported masses.
- **HFCs and PFCs** are PRIMAP's `HFCS (AR5GWP100)` and `PFCS (AR5GWP100)`
  baskets, as reported.
- **FGASES** (derived) = HFCs + PFCs + `UnspMixOfHFCsPFCs (AR5GWP100)` +
  23500·SF6 + 16100·NF3.
- **CO2e_AR5** is the reported `KYOTOGHG (AR5GWP100)` where present
  (derived = 0). Otherwise the script computes it as CO2 + 28·CH4 + 265·N2O +
  FGASES, but only where CO2, CH4 and N2O are all present (derived = 1).
- **`M.0.EL`** (derived) is the national total excluding LULUCF, computed as
  `0` minus `4`. Where a gas or year has no sector-4 value, the script treats
  sector 4 as 0.

What the script leaves out:

- Fuel-type breakdowns (class `Solid`, `Liquid`, …) and class `Biomass`. Only
  class `Total` is kept. Biomass CO2 is still available as the memo item
  `M.Memo.Bio`.
- Indirect gases (CO, NOx, NMVOC, SOx).
- Individual F-gas species.
- The separate `CO2 removals`, `CH4 emissions` and `CH4 removals` entities.

Memo items (`M.Memo.*`) are kept, so filter them out before summing.

## Notation keys

PRIMAP's parsed CSVs contain **no notation keys**. Cells that the party marked
NO, NE, NA, IE or C are either empty or already converted to numbers upstream.
`fetch.py` scans every value cell for non-numeric strings and writes any it
finds to `/tmp/ghg-data/crt/notation_keys.csv`. In the pinned run it found
**0**. Per the method notes (R5/P10), a missing value must never be read as
zero. Recovering notation keys would mean parsing the raw per-year CRT xlsx,
which is not done here.

## Known caveats (pinned run)

- **PAK** (CRT1_V0.0, 2022 only) and **PRY** (CRT1_V0.2) have no category `0`,
  so they have no national total row and no `M.0.EL`. Their sector totals are
  present.
- For **ISR** (sectors 0 and 2), **PRY** (sector 2), **DZA** (sector 3) and
  **ECU** (sector 3), the reported `KYOTOGHG (AR5GWP100)` differs by more than
  0.5% from the sum of the gases for 58 sector-years out of 15,659. These are
  upstream inconsistencies and are left as reported. Everywhere else the
  reported value and the gas sum agree within 0.5%.
- **No EU** (EUA) file exists in the mirror's CRT sets.
- Some files spell the class `total` in lower case, for party-specific
  `1.A.3.b.v.*` sub-rows. The script normalises it to `Total`.

## Licensing

- The data are UNFCCC party submissions, obtained through PRIMAP's mirror.
  PRIMAP's parsed files carry no explicit licence (`rights: ''` in their yaml
  metadata). Cite the UNFCCC submissions and PRIMAP's repository, and check the
  UNFCCC terms before redistributing.
- The code in this directory is Apache-2.0.

## Running it

```
nice -n 19 taskset -c 6,7 /tmp/ghg-data/venv/bin/python -I ingest/crt/fetch.py \
    --ref 8579481e2be893e044993bdf63c3a6ea23ea04f3
```

Leave out `--ref` to use the current `main`. The script resolves `main` to a
commit sha and records it in `MANIFEST.csv`. Raw files are cached under
`/tmp/ghg-data/crt/raw/`, keyed by annex key, and are checked again on every run.
