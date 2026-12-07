#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Fetch the latest parsed CRT submission for every party from PRIMAP's
UNFCCC_non-AnnexI_data mirror and convert it to the canonical long format.

Route (see scout/data.md):
  1. GitHub git-trees API on a pinned commit of JGuetschow/UNFCCC_non-AnnexI_data
     lists extracted_data/UNFCCC/<Country>/<ISO3>_<SUBMISSION>_<VERSION>.csv.
     These are git-annex symlinks.
  2. The GitHub contents API returns the symlink target, whose basename is the
     git-annex key (MD5E-s<size>--<md5>.<ext>).
  3. The file is downloaded from PRIMAP's public Cloudflare R2 bucket at
     <R2_PUBLIC_URL>/<key>. Size and MD5 embedded in the key are verified and a
     sha256 is recorded.

Per party, the submission is chosen by preference CRTAI2026 > CRT2 > CRT1, and
within a submission the highest version (V<major>.<minor>, numeric compare).

Outputs:
  <DATA_DIR>/crt_long.csv                canonical long format (+ lulucf, derived)
  <DATA_DIR>/notation_keys.csv           notation keys found in the parsed CSVs
  <DATA_DIR>/raw/<key>                   cached raw files (verified)
  ingest/crt/MANIFEST.csv                one row per party (provenance)
  ingest/crt/FAILURES.csv                parties whose files failed (if any)

Usage:
  nice -n 19 taskset -c 6,7 /tmp/ghg-data/venv/bin/python ingest/crt/fetch.py \
      [--ref <commit-sha-or-branch>] [--data-dir /tmp/ghg-data/crt]

A GitHub token is optional (GITHUB_TOKEN env var). Without one, symlink targets
fall back to raw.githubusercontent.com at the same pinned commit, which serves
the symlink target text and is not subject to the 60 req/h API limit.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import os
import re
import sys
import time
from pathlib import Path

import pandas as pd
import requests

REPO = "JGuetschow/UNFCCC_non-AnnexI_data"
R2_PUBLIC_URL = "https://pub-550cb70a20574daa8b2d1f979876bf4b.r2.dev"
PREFERENCE = ["CRTAI2026", "CRT2", "CRT1"]
SOURCE = "UNFCCC-CRT"
HERE = Path(__file__).resolve().parent

# AR5 GWP100 (IPCC AR5 WG1 Table 8.A.1, as used by the ETF/CRT).
GWP_AR5 = {"CO2": 1.0, "CH4": 28.0, "N2O": 265.0, "SF6": 23500.0, "NF3": 16100.0}

# Mass gases kept as-is (unit Gg).
MASS_GASES = ["CO2", "CH4", "N2O", "SF6", "NF3"]
# PRIMAP basket entity -> canonical gas (unit Gg CO2e AR5).
BASKETS = {"HFCS (AR5GWP100)": "HFCs", "PFCS (AR5GWP100)": "PFCs"}
# Components of FGASES in CO2e AR5 that are not separately in HFCs/PFCs.
UNSPEC_MIX = "UnspMixOfHFCsPFCs (AR5GWP100)"
KYOTO_AR5 = "KYOTOGHG (AR5GWP100)"

FILE_RE = re.compile(
    r"^extracted_data/UNFCCC/(?P<folder>[^/]+)/(?P<iso3>[A-Z]{3})_"
    r"(?P<sub>CRTAI2026|CRT2|CRT1)_(?P<ver>[^/]+)\.csv$"
)
KEY_RE = re.compile(r"^MD5E-s(?P<size>\d+)--(?P<md5>[0-9a-f]{32})(?P<ext>\..*)?$")
NOTATION_KEYS = {"NO", "NE", "NA", "IE", "C", "NO,NE", "NE,NO", "NA,NO", "NO,NA", "IE,NO", "NO,IE"}

session = requests.Session()
session.headers["User-Agent"] = "ghg-audit-ingest/0.1 (python-requests)"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def gh_api(path: str) -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    r = session.get(f"https://api.github.com/{path}", headers=headers, timeout=60)
    r.raise_for_status()
    return r.json()


def version_key(ver: str) -> tuple:
    m = re.fullmatch(r"V(\d+(?:\.\d+)*)", ver)
    if m:
        return (1, tuple(int(x) for x in m.group(1).split(".")))
    return (0, (ver,))  # non-V names (e.g. dates) rank below any V version


def symlink_target(path: str, ref: str) -> str:
    if TOKEN:
        try:
            j = gh_api(f"repos/{REPO}/contents/{path}?ref={ref}")
            if j.get("type") == "symlink":
                return j["target"]
        except requests.HTTPError:
            pass
    r = session.get(f"https://raw.githubusercontent.com/{REPO}/{ref}/{path}", timeout=60)
    r.raise_for_status()
    return r.text.strip()


def download(key: str, raw_dir: Path) -> tuple[Path, str]:
    m = KEY_RE.match(key)
    if not m:
        raise ValueError(f"not a git-annex MD5E key: {key}")
    dest = raw_dir / key
    if not (dest.exists() and dest.stat().st_size == int(m["size"])):
        url = f"{R2_PUBLIC_URL}/{key}"
        for attempt in range(4):
            try:
                r = session.get(url, timeout=120)
                r.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(r.content)
        tmp.rename(dest)
    data = dest.read_bytes()
    if len(data) != int(m["size"]):
        raise ValueError(f"size mismatch for {key}: {len(data)}")
    if hashlib.md5(data).hexdigest() != m["md5"]:
        raise ValueError(f"md5 mismatch for {key}")
    return dest, hashlib.sha256(data).hexdigest()


def unit_factor(unit: str, entity: str) -> tuple[float, str] | None:
    """Return (factor to Gg, canonical unit) for PRIMAP unit strings."""
    u = unit.replace(" ", "")
    m = re.fullmatch(r"(?P<sub>[^*]+)\*(?P<mag>kt|Gg|t|metric_ton|Mt|Tg|g|kg)/(yr|year|a)", u)
    if not m:
        return None
    f = {"kt": 1.0, "Gg": 1.0, "t": 1e-3, "metric_ton": 1e-3, "Mt": 1e3, "Tg": 1e3,
         "kg": 1e-6, "g": 1e-9}[m["mag"]]
    return f, m["sub"]


def lulucf_flag(code: str) -> str:
    if code == "4" or code.startswith("4."):
        return "LULUCF"
    if code == "0":
        return "incl_LULUCF"
    return ""


def convert(path: Path, iso3: str, version: str, sub: str) -> tuple[pd.DataFrame, list, dict]:
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    cat_col = [c for c in raw.columns if c.startswith("category")][0]
    year_cols = [c for c in raw.columns if re.fullmatch(r"\d{4}", c)]
    id_cols = ["entity", "unit", cat_col, "class"]
    if "class" not in raw.columns:
        raw["class"] = "Total"
    long = raw.melt(id_vars=id_cols, value_vars=year_cols, var_name="year", value_name="raw")
    long = long[long["raw"].str.strip() != ""]
    num = pd.to_numeric(long["raw"], errors="coerce")
    nk_mask = num.isna()
    nks = []
    for _, r in long[nk_mask].iterrows():
        nks.append({"iso3": iso3, "version": version, "year": r["year"], "sector_code": r[cat_col],
                    "entity": r["entity"], "class": r["class"], "notation_key": r["raw"].strip()})
    long = long[~nk_mask].assign(value=num[~nk_mask])
    # Keep only class "Total" (fuel-type breakdowns of 1.A and the "Biomass"
    # class are dropped). A few files spell it "total" for party-specific
    # 1.A.3.b.v.* sub-rows; normalise, then drop exact key duplicates.
    long.loc[long["class"].str.lower() == "total", "class"] = "Total"
    info = {"classes_dropped": sorted(set(long["class"]) - {"Total"}),
            "entities": sorted(set(long["entity"]))}
    long = long[long["class"] == "Total"]
    long = long.rename(columns={cat_col: "sector_code"})
    dup = long.duplicated(["entity", "unit", "sector_code", "year"], keep="first")
    info["duplicates_dropped"] = int(dup.sum())
    long = long[~dup]

    out = []
    # Mass gases
    for ent in MASS_GASES:
        sub_df = long[long["entity"] == ent]
        for unit, g in sub_df.groupby("unit"):
            uf = unit_factor(unit, ent)
            if uf is None or uf[1] != ent:
                raise ValueError(f"unexpected unit {unit!r} for {ent}")
            out.append(pd.DataFrame({"sector_code": g["sector_code"], "year": g["year"],
                                     "gas": ent, "value": g["value"] * uf[0], "unit": "Gg", "derived": 0}))
    # Baskets reported in AR5 CO2e
    for ent, gas in BASKETS.items():
        g = long[long["entity"] == ent]
        if len(g):
            bad = set(g["unit"]) - {"CO2 * kt / yr"}
            if bad:
                raise ValueError(f"unexpected unit {bad} for {ent}")
            out.append(pd.DataFrame({"sector_code": g["sector_code"], "year": g["year"], "gas": gas,
                                     "value": g["value"], "unit": "Gg CO2e AR5", "derived": 0}))
    mass = pd.concat(out) if out else pd.DataFrame(columns=["sector_code", "year", "gas", "value", "unit", "derived"])

    # Wide table per (sector, year) for derived CO2e quantities.
    wide = mass.pivot_table(index=["sector_code", "year"], columns="gas", values="value", aggfunc="sum")
    mix = long[long["entity"] == UNSPEC_MIX].set_index(["sector_code", "year"])["value"]
    mix = mix.groupby(level=[0, 1]).sum()
    wide = wide.reindex(columns=MASS_GASES + ["HFCs", "PFCs"])
    wide["MIX"] = mix.reindex(wide.index)
    fg_parts = pd.DataFrame({
        "HFCs": wide["HFCs"], "PFCs": wide["PFCs"], "MIX": wide["MIX"],
        "SF6": wide["SF6"] * GWP_AR5["SF6"], "NF3": wide["NF3"] * GWP_AR5["NF3"]})
    fgases = fg_parts.sum(axis=1, min_count=1)
    derived = [pd.DataFrame({"sector_code": fgases.index.get_level_values(0),
                             "year": fgases.index.get_level_values(1), "gas": "FGASES",
                             "value": fgases.values, "unit": "Gg CO2e AR5", "derived": 1})]

    # CO2e_AR5: reported KYOTOGHG (AR5GWP100) where present, else computed where
    # CO2, CH4 and N2O are all present (F-gases added where reported).
    kyoto = long[long["entity"] == KYOTO_AR5]
    if len(kyoto):
        bad = set(kyoto["unit"]) - {"CO2 * kt / yr"}
        if bad:
            raise ValueError(f"unexpected unit {bad} for {KYOTO_AR5}")
    rep = kyoto.groupby(["sector_code", "year"])["value"].sum()
    core = wide[["CO2", "CH4", "N2O"]]
    comp = (core["CO2"] + core["CH4"] * GWP_AR5["CH4"] + core["N2O"] * GWP_AR5["N2O"]
            + fgases.reindex(wide.index).fillna(0.0))
    comp = comp[core.notna().all(axis=1)]
    comp = comp[~comp.index.isin(rep.index)]
    derived.append(pd.DataFrame({"sector_code": rep.index.get_level_values(0),
                                 "year": rep.index.get_level_values(1), "gas": "CO2e_AR5",
                                 "value": rep.values, "unit": "Gg CO2e AR5", "derived": 0}))
    derived.append(pd.DataFrame({"sector_code": comp.index.get_level_values(0),
                                 "year": comp.index.get_level_values(1), "gas": "CO2e_AR5",
                                 "value": comp.values, "unit": "Gg CO2e AR5", "derived": 1}))
    df = pd.concat([mass] + derived, ignore_index=True)
    df = df[df["value"].notna()]

    # Derived national total excluding LULUCF: M.0.EL = 0 - 4. A gas/year with no
    # sector-4 value is treated as 0 in sector 4 (F-gases are structurally absent
    # there; NE/NO keys were dropped upstream by PRIMAP).
    tot = df[df["sector_code"] == "0"].set_index(["year", "gas", "unit"])["value"]
    lu = df[df["sector_code"] == "4"].set_index(["year", "gas", "unit"])["value"]
    el = (tot - lu.reindex(tot.index).fillna(0.0)).dropna()
    if len(el):
        df = pd.concat([df, pd.DataFrame({"sector_code": "M.0.EL", "year": el.index.get_level_values(0),
                                          "gas": el.index.get_level_values(1), "unit": el.index.get_level_values(2),
                                          "value": el.values, "derived": 1})], ignore_index=True)

    df["year"] = df["year"].astype(int)
    df.insert(0, "source", SOURCE)
    df.insert(1, "version", version)
    df.insert(2, "iso3", iso3)
    df["sector_scheme"] = "CRT"
    df["lulucf"] = df["sector_code"].map(lulucf_flag)
    df = df[["source", "version", "iso3", "year", "sector_code", "sector_scheme", "gas", "value",
             "unit", "lulucf", "derived"]]
    return df, nks, info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="main", help="branch or commit of the PRIMAP repo (resolved to a sha)")
    ap.add_argument("--data-dir", default="/tmp/ghg-data/crt")
    ap.add_argument("--manifest-dir", default=str(HERE))
    ap.add_argument("--only", nargs="*", help="restrict to these ISO3 codes (testing)")
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    raw_dir = data_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    mdir = Path(args.manifest_dir)
    retrieved = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    commit = gh_api(f"repos/{REPO}/commits/{args.ref}")
    sha = commit["sha"]
    commit_date = commit["commit"]["committer"]["date"]
    print(f"PRIMAP repo {REPO} @ {sha} ({commit_date})", file=sys.stderr)
    tree = gh_api(f"repos/{REPO}/git/trees/{sha}?recursive=1")
    if tree.get("truncated"):
        print("WARNING: git tree listing truncated", file=sys.stderr)

    cands: dict[str, list] = {}
    for e in tree["tree"]:
        m = FILE_RE.match(e["path"])
        if m:
            cands.setdefault(m["iso3"], []).append({**m.groupdict(), "path": e["path"], "mode": e["mode"]})

    manifest, failures, frames, nk_rows = [], [], [], []
    for iso3 in sorted(cands):
        if args.only and iso3 not in args.only:
            continue
        # Best first: preferred submission type, then highest version.
        opts = sorted(cands[iso3], key=lambda c: (-PREFERENCE.index(c["sub"]), version_key(c["ver"]),
                                                  c["folder"]), reverse=True)
        available = ";".join(sorted({f"{c['sub']}_{c['ver']}" for c in cands[iso3]}))
        last_err = None
        for c in opts:  # fall back to the next-best candidate if a file fails
            version = f"{c['sub']}_{c['ver']}"
            try:
                target = symlink_target(c["path"], sha)
                key = target.rsplit("/", 1)[-1]
                path, sha256 = download(key, raw_dir)
                df, nks, info = convert(path, iso3, version, c["sub"])
                if df.empty:
                    raise ValueError("no usable rows after conversion")
                frames.append(df)
                nk_rows.extend(nks)
                tot = df[(df.gas == "CO2e_AR5") & (df.sector_code == "0")]
                manifest.append({
                    "iso3": iso3, "party_folder": c["folder"], "submission_id": version,
                    "submission_type": c["sub"], "submission_version": c["ver"],
                    "repo_path": c["path"], "file_key": key, "file_url": f"{R2_PUBLIC_URL}/{key}",
                    "size_bytes": path.stat().st_size, "md5": KEY_RE.match(key)["md5"], "sha256": sha256,
                    "first_year": int(df.year.min()), "latest_year": int(df.year.max()),
                    "latest_year_total_co2e": int(tot.year.max()) if len(tot) else "",
                    "has_national_total": bool((df.sector_code == "0").any()),
                    "n_rows_long": len(df), "n_notation_keys": len(nks),
                    "n_duplicates_dropped": info["duplicates_dropped"],
                    "fallback_from": last_err or "", "available_submissions": available,
                    "repo_commit": sha, "repo_commit_date": commit_date, "retrieved_utc": retrieved,
                })
                print(f"{iso3} {version} rows={len(df)} years={df.year.min()}-{df.year.max()}", file=sys.stderr)
                last_err = None
                break
            except Exception as ex:  # noqa: BLE001 - record and try next candidate
                msg = f"{version}: {type(ex).__name__}: {ex}"
                print(f"FAIL {iso3} {msg}", file=sys.stderr)
                failures.append({"iso3": iso3, "submission_id": version, "repo_path": c["path"], "error": str(ex)[:300]})
                last_err = msg
        if last_err:
            print(f"NO USABLE FILE for {iso3}", file=sys.stderr)

    out = pd.concat(frames, ignore_index=True)
    out = out.sort_values(["iso3", "sector_code", "gas", "year"])
    out.to_csv(data_dir / "crt_long.csv", index=False, float_format="%.10g")
    pd.DataFrame(nk_rows, columns=["iso3", "version", "year", "sector_code", "entity", "class",
                                   "notation_key"]).to_csv(data_dir / "notation_keys.csv", index=False)
    pd.DataFrame(manifest).to_csv(mdir / "MANIFEST.csv", index=False)
    fpath = mdir / "FAILURES.csv"
    pd.DataFrame(failures, columns=["iso3", "submission_id", "repo_path", "error"]).to_csv(fpath, index=False)
    with open(data_dir / "crt_long.csv", "rb") as fh:
        h = hashlib.sha256(fh.read()).hexdigest()
    (data_dir / "crt_long.csv.sha256").write_text(f"{h}  crt_long.csv\n")
    print(f"parties={len(manifest)} rows={len(out)} failures={len(failures)} crt_long sha256={h}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
