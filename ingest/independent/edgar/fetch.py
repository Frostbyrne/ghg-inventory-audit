#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""EDGAR_2026_GHG (JRC) -> canonical long format.

Raw files (JRC FTP-over-HTTPS, no login):
  https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/EDGAR/datasets/EDGAR_2026_GHG/
    EDGAR_CH4_1970_2025.zip         CH4, Gg, by IPCC 2006 code, fossil/bio split   (CC BY 4.0)
    EDGAR_N2O_1970_2025.zip         N2O, Gg                                        (CC BY 4.0)
    EDGAR_F-gases_1990_2025.zip     F-gas species, Gg  (only SF6 and NF3 kept)     (CC BY 4.0)
    EDGAR_AR5g_F-gases_1990_2025.zip HFC/PFC/SF6/NF3 groups, Gg CO2e GWP100 AR5    (CC BY 4.0)
    IEA_EDGAR_CO2_1970_2025.zip     fossil CO2, Gg                    (IEA-derived, CC BY-NC-ND 4.0)
    EDGAR_AR5_GHG_1970_2025.zip     all-GHG CO2e AR5 (contains IEA-EDGAR CO2 -> CC BY-NC-ND 4.0)
  https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2026_GHG_booklet_2026.xlsx
    sheet LULUCF_countries (Mt CO2e AR5; Grassi et al. / GWIS) -> LULUCF-flagged rows

Outputs (DATA_DIR/out):
  edgar_2026_ccby_long.csv          CH4, N2O, SF6, NF3 (mass) + HFCs/PFCs/SF6/NF3 (CO2e AR5)
                                    + LULUCF rows. Redistributable under CC BY 4.0 with attribution.
  edgar_2026_ieaco2_RESTRICTED_long.csv   fossil CO2 (Gg) and total CO2e_AR5 by sector.
                                    CC BY-NC-ND 4.0: NEVER commit/publish; only derived
                                    comparison statistics may leave this machine.

Country handling: see edgar_country_groups.csv. EDGAR codes are kept as iso3
(merged groups like ITA = ITA+SMR+VAT keep the main member code; SCG and ANT
keep their non-ISO codes); AIR/SEA become XIA/XIS. The column C_group_IM24_sh
(e.g. "India +") is an IMAGE-24 *region* label, not a merged country, and is
dropped.

Years: 1990-2025 kept (EDGAR goes back to 1970; inventories start 1990).
"""
from __future__ import annotations

import argparse
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

SOURCE = "EDGAR"
VERSION = "EDGAR_2026_GHG"
BASE = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/EDGAR/datasets/EDGAR_2026_GHG/"
BOOKLET = "https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2026_GHG_booklet_2026.xlsx"
LIC_CCBY = "CC BY 4.0 (EU/JRC); cite Crippa et al. 2026 doi:10.2760/7717504"
LIC_NCND = "CC BY-NC-ND 4.0 (IEA-EDGAR CO2 v5; IEA data as modified by JRC) - DO NOT REDISTRIBUTE"
FILES = {
    "EDGAR_CH4_1970_2025.zip": LIC_CCBY,
    "EDGAR_N2O_1970_2025.zip": LIC_CCBY,
    "EDGAR_F-gases_1990_2025.zip": LIC_CCBY,
    "EDGAR_AR5g_F-gases_1990_2025.zip": LIC_CCBY,
    "IEA_EDGAR_CO2_1970_2025.zip": LIC_NCND,
    "EDGAR_AR5_GHG_1970_2025.zip": LIC_NCND + " (contains IEA-EDGAR CO2)",
    "copyright.txt": "n/a",
}
Y0, Y1 = 1990, 2025
CODE_MAP = {"AIR": C.INTL_AVIATION, "SEA": C.INTL_SHIPPING}
EXPECTED_MERGED = {"CHE", "ESP", "FRA", "ITA", "ISR", "SDN", "SCG", "ANT"}
ABSENT_MEMBERS = {"LIE", "AND", "MCO", "SMR", "VAT", "PSE", "SSD", "SRB", "MNE", "XKX",
                  "CUW", "SXM", "BES"}
FGAS_GROUP = {"GWP_100_AR5_HFC": "HFCs", "GWP_100_AR5_PFC": "PFCs",
              "GWP_100_AR5_SF6": "SF6", "GWP_100_AR5_NF3": "NF3"}


def read_ipcc2006(zpath: Path) -> pd.DataFrame:
    zf = zipfile.ZipFile(zpath)
    name = [n for n in zf.namelist() if n.endswith(".xlsx")][0]
    raw = zf.read(name)
    meta = pd.read_excel(io.BytesIO(raw), sheet_name="IPCC 2006", header=None, nrows=9)
    unit = meta.iloc[4, 1]
    assert unit == "Gg", f"{name}: unexpected unit {unit}"
    df = pd.read_excel(io.BytesIO(raw), sheet_name="IPCC 2006", header=9)
    ycols = [c for c in df.columns if isinstance(c, str) and c.startswith("Y_")
             and Y0 <= int(c[2:]) <= Y1]
    long = df.melt(id_vars=["Country_code_A3", "Name", "ipcc_code_2006_for_standard_report",
                            "Substance", "fossil_bio"], value_vars=ycols,
                   var_name="year", value_name="value")
    long["year"] = long["year"].str[2:].astype(int)
    long = long[long["value"].notna()]
    return long


def to_canon(long: pd.DataFrame, gas: str | dict, unit: str) -> pd.DataFrame:
    out = pd.DataFrame({
        "source": SOURCE, "version": VERSION,
        "iso3": long["Country_code_A3"].map(lambda c: CODE_MAP.get(c, c)),
        "year": long["year"],
        "sector_code": long["ipcc_code_2006_for_standard_report"],
        "sector_scheme": "EDGAR_IPCC2006",
        "gas": long["Substance"].map(gas) if isinstance(gas, dict) else gas,
        "value": long["value"].astype(float), "unit": unit, "lulucf": "",
        "detail": long["fossil_bio"],
    })
    # rows sharing the same key (should not happen) are summed defensively
    key = [c for c in out.columns if c != "value"]
    return out.groupby(key, as_index=False, dropna=False)["value"].sum()


def read_lulucf(booklet: Path) -> pd.DataFrame:
    info = pd.read_excel(booklet, sheet_name="info", header=None)[0].astype(str)
    assert info.str.contains("LULUCF").any()
    df = pd.read_excel(booklet, sheet_name="LULUCF_countries")
    ycols = [c for c in df.columns if isinstance(c, int) and Y0 <= c <= Y1]
    long = df.melt(id_vars=["Substance", "Sector", "EDGAR Country Code"], value_vars=ycols,
                   var_name="year", value_name="value").dropna(subset=["value"])
    gas = {"CO2": ("CO2", "Gg"), "GWP_100_AR5_CH4": ("CH4", "Gg CO2e AR5"),
           "GWP_100_AR5_N2O": ("N2O", "Gg CO2e AR5"),
           "GWP_100_AR5_GHG": ("CO2e_AR5", "Gg CO2e AR5")}  # sector "Net" = sum of the rest
    unknown = set(long["Substance"]) - set(gas)
    assert not unknown, unknown
    out = pd.DataFrame({
        "source": SOURCE, "version": VERSION + "_booklet",
        "iso3": long["EDGAR Country Code"].map(lambda c: CODE_MAP.get(c, c)),
        "year": long["year"].astype(int),
        "sector_code": "LULUCF:" + long["Sector"].astype(str),
        "sector_scheme": "EDGAR_LULUCF",
        "gas": long["Substance"].map(lambda s: gas[s][0]),
        "value": long["value"].astype(float) * 1000.0,  # Mt -> Gg
        "unit": long["Substance"].map(lambda s: gas[s][1]),
        "lulucf": "LULUCF", "detail": "booklet LULUCF_countries (Mt->Gg)",
    })
    key = [c for c in out.columns if c != "value"]
    return out.groupby(key, as_index=False)["value"].sum()


def gwp_check(co2: pd.DataFrame, ch4: pd.DataFrame, n2o: pd.DataFrame, fg: pd.DataFrame,
              tot: pd.DataFrame) -> str:
    """Infer the CH4 GWP EDGAR used in its CO2e by fossil_bio class (global sums)."""
    def s(df):
        return df.groupby(["year", "detail"])["value"].sum()
    y = 2020
    lines = []
    for fb in ["fossil", "bio"]:
        t = s(tot).get((y, fb), 0.0)
        c = s(co2).get((y, fb), 0.0)
        n = s(n2o).get((y, fb), 0.0)
        f = s(fg).get((y, fb), 0.0)
        m = s(ch4).get((y, fb), 0.0)
        if m:
            g = (t - c - 265.0 * n - f) / m
            lines.append(f"{fb}: implied CH4 GWP = {g:.2f} (year {y}, assuming N2O=265)")
    return "; ".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repin", action="store_true", help="accept changed upstream sha256")
    args = ap.parse_args()
    raw = C.RAW_DIR / "edgar"
    man = []
    for fn, lic in FILES.items():
        url = BASE + fn
        d = C.download(url, raw / fn, f"edgar/{fn}", repin=args.repin)
        man.append({"source": SOURCE, "version": VERSION, "kind": "raw", "url": url,
                    "retrieved_utc": C.now_utc(), "upstream_date": d["upstream_date"],
                    "sha256": d["sha256"], "bytes": d["bytes"], "license": lic,
                    "local_path": str(raw / fn)})
    d = C.download(BOOKLET, raw / "EDGAR_2026_GHG_booklet_2026.xlsx",
                   "edgar/booklet", repin=args.repin)
    man.append({"source": SOURCE, "version": VERSION + "_booklet", "kind": "raw", "url": BOOKLET,
                "retrieved_utc": C.now_utc(), "upstream_date": d["upstream_date"],
                "sha256": d["sha256"], "bytes": d["bytes"],
                "license": LIC_CCBY + " (only LULUCF_countries sheet used; GHG totals in the "
                "booklet contain IEA-EDGAR CO2)",
                "local_path": str(raw / "EDGAR_2026_GHG_booklet_2026.xlsx")})

    ch4 = to_canon(read_ipcc2006(raw / "EDGAR_CH4_1970_2025.zip"), "CH4", "Gg")
    n2o = to_canon(read_ipcc2006(raw / "EDGAR_N2O_1970_2025.zip"), "N2O", "Gg")
    fsp = read_ipcc2006(raw / "EDGAR_F-gases_1990_2025.zip")
    fsp = fsp[fsp["Substance"].isin(["SF6", "NF3"])]
    fmass = to_canon(fsp, {"SF6": "SF6", "NF3": "NF3"}, "Gg")
    fgl = read_ipcc2006(raw / "EDGAR_AR5g_F-gases_1990_2025.zip")
    assert set(fgl["Substance"]) <= set(FGAS_GROUP), set(fgl["Substance"])
    fco2e = to_canon(fgl, FGAS_GROUP, "Gg CO2e AR5")
    co2 = to_canon(read_ipcc2006(raw / "IEA_EDGAR_CO2_1970_2025.zip"), "CO2", "Gg")
    tot_l = read_ipcc2006(raw / "EDGAR_AR5_GHG_1970_2025.zip")
    assert set(tot_l["Substance"]) == {"GWP_100_AR5_GHG"}
    tot = to_canon(tot_l, "CO2e_AR5", "Gg CO2e AR5")
    lulucf = read_lulucf(raw / "EDGAR_2026_GHG_booklet_2026.xlsx")

    codes = set(ch4["iso3"]) | set(co2["iso3"]) | set(n2o["iso3"])
    missing_merged = EXPECTED_MERGED - codes
    present_members = ABSENT_MEMBERS & codes
    if missing_merged or present_members:
        raise SystemExit(f"EDGAR country set changed: missing {missing_merged}, "
                         f"members now separate {present_members}; update edgar_country_groups.csv")

    gwp_note = gwp_check(co2, ch4, n2o, fco2e, tot)
    print("GWP check:", gwp_note)

    p1, i1 = C.write_canonical(pd.concat([ch4, n2o, fmass, fco2e, lulucf], ignore_index=True),
                               "edgar_2026_ccby_long.csv")
    p2, i2 = C.write_canonical(pd.concat([co2, tot], ignore_index=True),
                               "edgar_2026_ieaco2_RESTRICTED_long.csv")
    man.append(C.derived_manifest_row(SOURCE, VERSION, p1, i1, LIC_CCBY,
                                      "CH4,N2O,SF6,NF3 mass + F-gas groups CO2e AR5 + LULUCF; "
                                      + gwp_note))
    man.append(C.derived_manifest_row(SOURCE, VERSION, p2, i2, LIC_NCND,
                                      "fossil CO2 + CO2e_AR5 totals; local use only"))
    C.manifest_upsert(SOURCE, man)
    return 0


if __name__ == "__main__":
    sys.exit(main())
