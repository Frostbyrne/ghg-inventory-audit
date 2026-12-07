#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Deng et al. "Global greenhouse gas reconciliation 2022" inversions -> canonical long.

Source: Zenodo record 13887128 (2024-10-04), CC BY 4.0, doi:10.5281/zenodo.13887128.
Paper: Deng et al. 2022 ESSD 14:1639 and the 2022 update (ESSD 17:1121, 2025).
Files used (README.md in the record documents units/sectors):
  Inversions_CH4_v2022.csv  TgCH4/yr, 2000-2020, sector agrw|fos|ant(=agrw+fos), 15 runs
  Inversions_N2O_v2022.csv  TgN2O/yr, 1995-2020, sector ant, 4 models
  Inversions_CO2_v2022.csv  TgC/yr NEE over managed land, 1960-2021, sector land|land_cor
                            (land_cor = with lateral river/trade C flux adjustment), 9 models
(NGHGIs_v2022.csv - the authors' inventory compilation - is not ingested: the
UNFCCC side comes from ingest/crt.)

Output 1, deng2022_inversions_long.csv: one row per model run. source=DENG2022,
version=<file version tag>, sector_scheme=INVERSION, sector_code = Deng sector
(CO2: LULUCF_NEE_land / LULUCF_NEE_land_cor, flagged LULUCF), unit Gg
(Tg x 1000; CO2 also x 44/12 from C), detail="model=..;obs=in-situ|satellite;run=<version>"
(the same CH4 model name appears in both V1 and V2 runs).
CH4 version CH4_2022_V1 uses EDGAR priors, CH4_2022_V2 uses GAINS priors - so
V1 runs are not independent of EDGAR.

Output 2, deng2022_inversions_ensemble.csv: per (iso3, year, gas, sector) the
ensemble median/min/max over all runs, over in-situ-only, satellite-only, and
(CH4) per prior family; detail="ensemble=<all|in-situ|satellite|CH4_2022_V1|CH4_2022_V2>;stat=<..>;n=<k>".
Never sum ensemble rows with run rows.

QA applied (see README): CH4 exact zeros dropped as placeholders; the published
CH4 "ant" rows are inconsistent with agrw+fos, so they are kept as sector
"ant_published" (excluded from ensembles) and "ant" is re-derived as agrw+fos per run.

Countries: 23 countries/EU plus two CH4 region groups; see deng_country_map.csv.
Sign: values as published (positive = net flux to the atmosphere for CO2 NEE).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

SOURCE = "DENG2022"
RECORD = "13887128"
LICENSE = "CC BY 4.0; cite Deng et al. 2022 ESSD 14:1639 and doi:10.5281/zenodo.13887128"
FILES = {"Inversions_CH4_v2022.csv": ("CH4", 1000.0),
         "Inversions_N2O_v2022.csv": ("N2O", 1000.0),
         "Inversions_CO2_v2022.csv": ("CO2", 1000.0 * 44.0 / 12.0)}
HERE = Path(__file__).resolve().parent
Y0 = 1990


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repin", action="store_true")
    args = ap.parse_args()
    rec = requests.get(f"https://zenodo.org/api/records/{RECORD}", headers=C.UA, timeout=60)
    rec.raise_for_status()
    rec = rec.json()
    files = {f["key"]: f for f in rec["files"]}
    raw = C.RAW_DIR / "deng"
    cmap = pd.read_csv(HERE / "deng_country_map.csv").set_index("deng_name")["iso3"].to_dict()
    man, parts = [], []
    for fn in ["README.md"] + list(FILES):
        f = files[fn]
        md5 = f["checksum"].split(":", 1)[1]
        url = f["links"]["self"]
        d = C.download(url, raw / fn, f"deng/{fn}", repin=args.repin, md5=md5)
        man.append({"source": SOURCE, "version": "zenodo-" + RECORD, "kind": "raw", "url": url,
                    "retrieved_utc": C.now_utc(),
                    "upstream_date": rec["metadata"]["publication_date"],
                    "sha256": d["sha256"], "bytes": d["bytes"], "license": LICENSE,
                    "local_path": str(raw / fn), "note": f"zenodo md5 {md5} verified"})
    for fn, (gas, fac) in FILES.items():
        df = pd.read_csv(raw / fn, encoding="utf-8-sig")
        assert list(df.columns) == ["year", "country", "value", "sector", "source", "gas",
                                    "observation", "version"], list(df.columns)
        assert set(df["gas"]) == {gas}
        unk = set(df["country"]) - set(cmap)
        assert not unk, f"unmapped Deng countries {unk}"
        df = df[df["value"].notna() & (df["year"] >= Y0)]
        if gas == "CH4":
            # QA 1: exact zeros are placeholders for runs that do not exist (all V1 runs of
            # MIROC4-ACTM inv1 and NIES are 0 for every country/year) -> treated as missing.
            nzero = int((df["value"] == 0).sum())
            df = df[df["value"] != 0]
            # QA 2: the published "ant" does NOT equal agrw+fos as the README states
            # (median -58%; e.g. BRA 2015 agrw 18.2, fos 1.1, ant 1.2 Tg). Published rows are
            # kept as "ant_published" and a derived ant = agrw + fos is added per run.
            df = df.assign(sector=df["sector"].replace({"ant": "ant_published"}))
            w = df[df["sector"].isin(["agrw", "fos"])].pivot_table(
                index=["year", "country", "source", "gas", "observation", "version"],
                columns="sector", values="value").dropna().reset_index()
            w["value"] = w["agrw"] + w["fos"]
            w["sector"] = "ant"
            df = pd.concat([df, w[df.columns]], ignore_index=True)
            print(f"CH4: dropped {nzero} placeholder zeros; derived {len(w)} ant=agrw+fos rows")
        if gas == "CO2":
            sec = "LULUCF_NEE_" + df["sector"]
        else:
            sec = df["sector"]
        parts.append(pd.DataFrame({
            "source": SOURCE, "version": df["version"], "iso3": df["country"].map(cmap),
            "year": df["year"], "sector_code": sec, "sector_scheme": "INVERSION", "gas": gas,
            "value": df["value"].astype(float) * fac, "unit": "Gg",
            "lulucf": "LULUCF" if gas == "CO2" else "",
            "detail": "model=" + df["source"] + ";obs=" + df["observation"]
                      + ";run=" + df["version"],
        }))
    runs = pd.concat(parts, ignore_index=True)

    p1, i1 = C.write_canonical(runs, "deng2022_inversions_long.csv")
    runs = runs[runs["sector_code"] != "ant_published"]  # not used in ensembles
    runs["obs"] = runs["detail"].str.extract(r"obs=([^;]*)")[0]
    ens = []
    key = ["source", "iso3", "year", "sector_code", "sector_scheme", "gas", "unit", "lulucf"]
    groups = [("all", runs)] + [(o, runs[runs.obs == o]) for o in ["in-situ", "satellite"]]
    # CH4 runs come in two prior families (V1 = EDGAR priors, V2 = GAINS priors)
    groups += [(v, runs[runs.version == v]) for v in ["CH4_2022_V1", "CH4_2022_V2"]]
    for grp, sub in groups:
        g = sub.groupby(key)["value"]
        stats = pd.concat({"median": g.median(), "min": g.min(), "max": g.max()}, axis=1)
        n = g.size()
        vers = sub.groupby(key)["version"].agg(lambda s: "+".join(sorted(set(s))))
        for st in ["median", "min", "max"]:
            e = stats[st].rename("value").reset_index()
            e["version"] = vers.values
            e["detail"] = [f"ensemble={grp};stat={st};n={k}" for k in n.values]
            ens.append(e)
    ens = pd.concat(ens, ignore_index=True)
    p2, i2 = C.write_canonical(ens, "deng2022_inversions_ensemble.csv")
    man.append(C.derived_manifest_row(SOURCE, "zenodo-" + RECORD, p1, i1, LICENSE,
                                      "per-run rows; Tg->Gg, TgC->Gg CO2"))
    man.append(C.derived_manifest_row(SOURCE, "zenodo-" + RECORD, p2, i2, LICENSE,
                                      "ensemble median/min/max (all, in-situ, satellite)"))
    C.manifest_upsert(SOURCE, man)
    return 0


if __name__ == "__main__":
    sys.exit(main())
