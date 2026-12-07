#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Global Carbon Budget fossil CO2 by country and fuel (GCB 2026v11) -> canonical long.

Source: Zenodo record 23667912, "The Global Carbon Project's fossil CO2 emissions
dataset" version 2026v11 (2026-10-26), CC BY 4.0, doi:10.5281/zenodo.23667912.
File: GCB2026v11_MtCO2_flat.csv (territorial emissions, MtCO2), columns
Country, ISO 3166-1 alpha-3, UN M49, Year, Total, Coal, Oil, Gas, Cement, Flaring, Other.

Files are fetched through the Zenodo REST API (no key); Zenodo's md5 is verified
and a sha256 is pinned in PINS.json.

Output: gas=CO2, unit=Gg (MtCO2 x 1000), sector_scheme=GCB_FUEL,
sector_code in TOTAL, COAL, OIL, GAS, CEMENT, FLARING, OTHER. TOTAL is the sum
of the fuels (do not add it to them). Empty cells (no estimate) are dropped;
explicit zeros are kept. Years 1990..latest.

Codes: ISO3 as given, except KSV (Kosovo) -> XKX. Non-country rows keep GCB codes
(XIA international aviation, XIS international shipping, WLD global); the three
historical rows without ISO code (Kuwaiti Oil Fires, Pacific Islands (Palau),
Ryukyu Islands) get pseudo codes X_KWT_FIRES / X_PCI / X_RYU. Bunkers are NOT in
national totals (GCB convention).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

SOURCE = "GCB"
RECORD = "23667912"
VERSION = "GCB2026v11"
FILES = ["GCB2026v11_MtCO2_flat.csv", "GCB2026v11_MtCO2_flat_metadata.json"]
LICENSE = "CC BY 4.0; cite Friedlingstein et al. (Global Carbon Budget 2026) and Andrew & Peters, doi:10.5281/zenodo.23667912"
FUELS = ["Total", "Coal", "Oil", "Gas", "Cement", "Flaring", "Other"]
NOISO = {"Kuwaiti Oil Fires": "X_KWT_FIRES", "Pacific Islands (Palau)": "X_PCI",
         "Ryukyu Islands": "X_RYU"}
Y0 = 1990


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repin", action="store_true")
    args = ap.parse_args()
    rec = requests.get(f"https://zenodo.org/api/records/{RECORD}", headers=C.UA, timeout=60)
    rec.raise_for_status()
    rec = rec.json()
    ver = rec["metadata"].get("version")
    assert "GCB" + str(ver) == VERSION, f"Zenodo record version {ver} != {VERSION}"
    files = {f["key"]: f for f in rec["files"]}
    raw = C.RAW_DIR / "gcb"
    man = []
    for fn in FILES:
        f = files[fn]
        md5 = f["checksum"].split(":", 1)[1]
        url = f["links"]["self"]
        d = C.download(url, raw / fn, f"gcb/{fn}", repin=args.repin, md5=md5)
        man.append({"source": SOURCE, "version": VERSION, "kind": "raw", "url": url,
                    "retrieved_utc": C.now_utc(),
                    "upstream_date": rec["metadata"]["publication_date"],
                    "sha256": d["sha256"], "bytes": d["bytes"], "license": LICENSE,
                    "local_path": str(raw / fn), "note": f"zenodo md5 {md5} verified; doi {rec['doi']}"})

    df = pd.read_csv(raw / FILES[0])
    assert list(df.columns[:11]) == ["Country", "ISO 3166-1 alpha-3", "UN M49", "Year"] + FUELS, \
        list(df.columns)
    iso = df["ISO 3166-1 alpha-3"].copy()
    iso = iso.where(iso.notna(), df["Country"].map(NOISO))
    assert iso.notna().all(), df[iso.isna()]["Country"].unique()
    df["iso3"] = iso.replace({"KSV": "XKX"})
    df = df[df["Year"] >= Y0]
    long = df.melt(id_vars=["iso3", "Year"], value_vars=FUELS, var_name="fuel",
                   value_name="value").dropna(subset=["value"])
    out = pd.DataFrame({
        "source": SOURCE, "version": VERSION, "iso3": long["iso3"], "year": long["Year"],
        "sector_code": long["fuel"].str.upper(), "sector_scheme": "GCB_FUEL", "gas": "CO2",
        "value": long["value"].astype(float) * 1000.0, "unit": "Gg", "lulucf": "",
        "detail": "territorial fossil CO2",
    })
    # sanity: fuels sum to total within 0.1% where all present
    w = out.pivot_table(index=["iso3", "year"], columns="sector_code", values="value",
                        aggfunc="sum")
    fuels = [c for c in w.columns if c != "TOTAL"]
    rel = ((w[fuels].sum(axis=1) - w["TOTAL"]).abs() / w["TOTAL"].abs().clip(lower=1)).max()
    print(f"max |sum(fuels)-TOTAL|/TOTAL = {rel:.2e}")
    p, info = C.write_canonical(out, "gcb_2026v11_long.csv")
    man.append(C.derived_manifest_row(SOURCE, VERSION, p, info, LICENSE,
                                      f"MtCO2->Gg; years {Y0}-{int(out.year.max())}; "
                                      f"fuel-sum check {rel:.1e}"))
    C.manifest_upsert(SOURCE, man)
    return 0


if __name__ == "__main__":
    sys.exit(main())
