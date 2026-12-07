"""Compare national CRT inventories with independent datasets per crosswalk comparison group.

Usage: compare.py DATA_DIR OUT_DIR
  DATA_DIR = /tmp/ghg-data (crt/crt_long.csv, indep/out/*.csv)
Writes OUT_DIR/gaps.csv (every party x group x dataset at the party's latest inventory year),
OUT_DIR/unparsed.csv (crosswalk expressions the evaluator could not interpret), and prints a summary.
"""
import csv
import os
import re
import sys
from collections import defaultdict

import pandas as pd

DATA, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
GWP_AR5 = {"CO2": 1.0, "CH4": 28.0, "N2O": 265.0, "CO2e_AR5": 1.0}

xw = list(csv.DictReader(open(os.path.join(HERE, "crosswalk", "crosswalk.csv"))))

# ------------------------------------------------------------------ load data
crt = pd.read_csv(os.path.join(DATA, "crt", "crt_long.csv"), dtype={"sector_code": str})
latest = crt.groupby("iso3")["year"].max().rename("latest_year")
crt = crt.merge(latest, left_on="iso3", right_index=True)
crt = crt[crt["year"] == crt["latest_year"]]
crt_idx = crt.groupby(["iso3", "sector_code", "gas"])["value"].sum()

ind = os.path.join(DATA, "indep", "out")
edgar = pd.concat([pd.read_csv(os.path.join(ind, f), dtype={"sector_code": str})
                   for f in ("edgar_2026_ccby_long.csv", "edgar_2026_ieaco2_RESTRICTED_long.csv")])
edgar = edgar[~edgar["sector_code"].str.startswith("LULUCF")]
edgar["flag"] = edgar["detail"].fillna("").str.split(";").str[0]
ct = pd.read_csv(os.path.join(ind, "ctrace_v7_long.csv"), dtype={"sector_code": str})
gcb = pd.read_csv(os.path.join(ind, "gcb_2026v11_long.csv"), dtype={"sector_code": str})


def year_slice(df, iso, yr):
    return df[(df["iso3"] == iso) & (df["year"] == yr)]


# ------------------------------------------------------------------ expression evaluators
def split_terms(expr):
    """'a + b - c' -> [(+1,'a'),(+1,'b'),(-1,'c')]; codes contain '.', '-' inside tokens are kept."""
    toks, sign, buf = [], 1, ""
    for part in re.split(r"(\s[+-]\s)", " " + expr.strip() + " "):
        p = part.strip()
        if p in ("+", "-"):
            if buf.strip():
                toks.append((sign, buf.strip()))
            sign, buf = (1 if p == "+" else -1), ""
        else:
            buf += part
    if buf.strip():
        toks.append((sign, buf.strip()))
    return toks


def eval_crt(iso, expr, gas):
    total, found = 0.0, False
    for sgn, code in split_terms(expr):
        v = crt_idx.get((iso, code, gas))
        if v is None and gas == "CO2e_AR5":
            v = crt_idx.get((iso, code, "FGASES"))
        if v is not None and pd.notna(v):
            total += sgn * v
            found = True
    return total if found else None


def eval_edgar(df, expr, gas):
    gasses = ["HFCs", "PFCs", "SF6", "NF3"] if gas == "CO2e_AR5" else [gas]
    d = df[df["gas"].isin(gasses)]
    if d.empty:
        return None
    total = 0.0
    for sgn, term in split_terms(expr):
        m = re.match(r"TOTALS BY COUNTRY", term)
        if m:
            total += sgn * d["value"].sum()  # all non-LULUCF codes; exclusions are explicit terms
            continue
        m = re.match(r"^([0-9A-Za-z.]+)(?:\[([a-z+]+)\])?$", term)
        if not m:
            raise ValueError(term)
        code, flag = m.group(1), m.group(2)
        sel = d[(d["sector_code"] == code) | d["sector_code"].str.startswith(code + ".")]
        if flag and flag != "fossil+bio":
            sel = sel[sel["flag"] == flag]
        total += sgn * sel["value"].sum()
    return total


def eval_ct(df, expr, gas):
    if gas == "CO2e_AR5":
        return None  # CT CO2e uses AR6 GWPs; compare F-gases in mass only (not implemented)
    d = df[df["gas"] == gas]
    if d.empty:
        return None
    m = re.match(r"all sectors except (.*?)(?:\s*\(gas=[a-z0-9]+\))?$", expr)
    if m:
        ex = [e.strip() for e in re.split(r",| and ", m.group(1)) if e.strip()]
        keep = d
        for e in ex:
            if e == "international transport":
                keep = keep[~keep["sector_code"].isin(["transportation/international-aviation",
                                                       "transportation/international-shipping"])]
            elif "/" in e:
                keep = keep[keep["sector_code"] != e]
            else:
                keep = keep[~keep["sector_code"].str.startswith(e + "/")]
        return keep["value"].sum()
    total = 0.0
    for sgn, term in split_terms(re.sub(r"\s*\(gas=[a-z0-9]+\)\s*$", "", expr)):
        if not re.match(r"^[a-z\-]+/(\*|[a-z\-]+)$", term):
            raise ValueError(term)
        sec, sub = term.split("/")
        sel = d[d["sector_code"].str.startswith(sec + "/")] if sub == "*" else d[d["sector_code"] == term]
        total += sgn * sel["value"].sum()
    return total


def eval_gcb(df, expr, gas):
    if gas != "CO2":
        return None
    total = 0.0
    for sgn, term in split_terms(expr):
        code = term.strip().upper()
        if code not in {"TOTAL", "COAL", "OIL", "GAS", "CEMENT", "FLARING", "OTHER"}:
            raise ValueError(term)
        total += sgn * df[df["sector_code"] == code]["value"].sum()
    return total


# Per-dataset boundary corrections found by the independent verification (verify/*/FINDING.md).
# The crosswalk states these boundaries in its caveat text; here they are applied in code.
CRT_OVERRIDE = {  # (group_id, dataset prefix) -> CRT expression for that dataset's comparison
    ("I06", "ClimateTRACE"): "2.C.1 + 1.A.2.a + 2.C.3 + 1.A.2.b",          # CT steel/aluminium = combustion + process (CHN-I06)
    ("F02", "ClimateTRACE"): "1.B.2 - 1.B.2.a.v - 1.B.2.b.v - 1.B.2.d",     # CT excludes distribution (RUS-F02, IRQ-F02)
    ("F03", "ClimateTRACE"): "1.B.2 - 1.B.2.a.v - 1.B.2.b.v - 1.B.2.d + 1.A.1.c",
    ("E04", "ClimateTRACE"): "1.A.1.b + 1.B.2.a.iv",                       # CT refining = process + combustion + fugitive
    ("F01", "ClimateTRACE"): "1.B.1.a",                                     # CT coal mining only
}
SKIP = {("I01", "ClimateTRACE")}  # CT cement includes kiln combustion; no clean CRT counterpart (use I00)
DS_OVERRIDE = {  # CT T01 must also exclude drained organic soils / liming / urea (CRT LULUCF and 3.G/3.H) (PAK-, RUS-T01)
    ("T01", "ClimateTRACE"): "all sectors except forestry-and-land-use, transportation/international-aviation, "
                             "transportation/international-shipping, transportation/non-broadcasting-vessels, "
                             "agriculture/other-agricultural-soil-emissions",
}

gsrc = pd.read_csv(os.path.join(DATA, "indep", "raw", "gcb", "GCB2026v11_sources_flat.csv"))
gsrc = gsrc.rename(columns={"ISO 3166-1 alpha-3": "iso3", "Year": "year"}).set_index(["iso3", "year"])["Total"]


def gcb_independence(iso, yr):
    src = str(gsrc.get((iso, yr), ""))
    return "not-independent (GCB total sourced from " + src + ")" if ("NGHGI" in src or "Official" in src) else "independent (GCB source: " + src + ")"


EVAL = {"EDGAR_2026_GHG": (edgar, eval_edgar), "GCB2026v11": (gcb, eval_gcb)}
for k in {r["dataset"] for r in xw}:
    if k.startswith("ClimateTRACE"):
        EVAL[k] = (ct, eval_ct)

# ------------------------------------------------------------------ run
rows, unparsed = [], set()
parties = sorted(latest.index)
for r in xw:
    if r["dataset"] not in EVAL or r["comparability"] == "not-comparable":
        continue
    df, fn = EVAL[r["dataset"]]
    gas = r["gas"]
    pfx = r["dataset"].split("_")[0]
    if (r["comparison_group_id"], pfx) in SKIP:
        continue
    crt_expr = CRT_OVERRIDE.get((r["comparison_group_id"], pfx), r["crt_codes"])
    ds_expr = DS_OVERRIDE.get((r["comparison_group_id"], pfx), r["dataset_codes"])
    for iso in parties:
        yr = int(latest[iso])
        c = eval_crt(iso, crt_expr, gas)
        if c is None:
            continue
        try:
            v = fn(year_slice(df, iso, yr), ds_expr, gas)
        except ValueError as e:
            unparsed.add((r["comparison_group_id"], r["dataset"], str(e)))
            break
        if v is None:
            continue
        gwp = GWP_AR5.get(gas, 1.0)
        rows.append({"iso3": iso, "year": yr, "group_id": r["comparison_group_id"], "group": r["comparison_group"],
                     "gas": gas, "dataset": r["dataset"], "crt_Gg": c, "indep_Gg": v,
                     "diff_Gg": v - c, "ratio": (v / c) if c else None,
                     "diff_MtCO2e": (v - c) * gwp / 1000.0, "abs_diff_MtCO2e": abs(v - c) * gwp / 1000.0,
                     "comparability": r["comparability"], "group_class": r["group_class"],
                     "independence": gcb_independence(iso, yr) if pfx == "GCB2026v11" else r["independence"],
                     "crt_expr": crt_expr, "caveat": r["caveat"][:300]})

gaps = pd.DataFrame(rows).sort_values("abs_diff_MtCO2e", ascending=False)
gaps.to_csv(os.path.join(OUT, "gaps.csv"), index=False)
pd.DataFrame(sorted(unparsed), columns=["group_id", "dataset", "term"]).to_csv(os.path.join(OUT, "unparsed.csv"), index=False)
print(f"{len(gaps)} comparisons; {gaps['iso3'].nunique()} parties; {gaps['group_id'].nunique()} groups; unparsed {len(unparsed)}")
print(gaps.head(25)[["iso3", "year", "group_id", "group", "dataset", "crt_Gg", "indep_Gg", "ratio", "diff_MtCO2e", "comparability"]].to_string())
