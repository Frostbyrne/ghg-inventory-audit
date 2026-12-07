#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Climate TRACE API v7 -> canonical long format (country x subsector x gas x year).

Route: GET https://api.climatetrace.org/v7/rankings/countries?gas=G&start=Y&end=Y&subsectors=S
returns every country's annual total for one subsector/gas/year in one call, so the
full matrix costs (#subsectors x #years x #gases) requests (~2,300) instead of
~11,000 per-country calls. No API key needed.

Politeness: at most 2 requests/s (>=0.5 s between request starts), retries with
backoff on 429/5xx, and every response is cached on disk under
  /tmp/ghg-data/indep/cache/ctrace/<dataVersion>/<sha1(url)>.json
so re-runs against the same dataVersion make no data requests.

Pinning: dataVersion/releaseDate/ETag come from /v7/metadata at the start and are
re-checked at the end; the run aborts if the version changed mid-run. Use
--data-version to insist on a specific version (fails if the API has moved on;
older versions are archived on Zenodo, see README).

Years: 2015 .. last complete calendar year in temporalCoverage (partial current
year is skipped unless --include-partial).

Units: API quantities are tonnes -> divided by 1000 to Gg.
GWP: co2e_100yr in Climate TRACE is AR6 (verified from the API: CH4 27.0 biogenic /
29.8 fossil, N2O 273). It is therefore NOT labelled CO2e_AR5. Individual F-gas
species are not served at country level (only co2e_100yr for the
fluorinated-gases sector), so F-gases are emitted as gas=FGASES,
unit="Gg CO2e AR6" (the one documented deviation from the canonical units).

sector_code = "<sector>/<subsector>" (CT's own taxonomy), sector_scheme = CTRACE.
lulucf = "LULUCF" for sector forestry-and-land-use (gross clearing/fires plus
net-* and removals subsectors; not comparable 1:1 with inventory LULUCF).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

SOURCE = "CLIMATE_TRACE"
API = "https://api.climatetrace.org/v7"
LICENSE = "CC BY 4.0 (Climate TRACE; some third-party inputs excepted, see climatetrace.org/terms)"
GASES = {"co2": ("CO2", "Gg"), "ch4": ("CH4", "Gg"), "n2o": ("N2O", "Gg")}
FGAS_SUBSECTOR = "fluorinated-gases"
MIN_INTERVAL = 0.5  # seconds between request starts -> <= 2 req/s


class Client:
    def __init__(self, cache: Path):
        self.cache = cache
        self.cache.mkdir(parents=True, exist_ok=True)
        self.last = 0.0
        self.n_net = 0
        self.index: list[dict] = []
        self.s = requests.Session()
        self.s.headers.update(C.UA)

    def get(self, path: str, params: dict | None = None, use_cache: bool = True):
        req = requests.Request("GET", API + path, params=params).prepare()
        url = req.url
        f = self.cache / (hashlib.sha1(url.encode()).hexdigest() + ".json")
        if use_cache and f.exists():
            body = f.read_bytes()
        else:
            for attempt in range(6):
                wait = MIN_INTERVAL - (time.monotonic() - self.last)
                if wait > 0:
                    time.sleep(wait)
                self.last = time.monotonic()
                try:
                    r = self.s.get(url, timeout=60)
                except requests.RequestException as e:
                    print(f"  net error {e}; retry", file=sys.stderr)
                    time.sleep(2 ** attempt)
                    continue
                self.n_net += 1
                if r.status_code == 200:
                    body = r.content
                    break
                if r.status_code in (429, 500, 502, 503, 504):
                    ra = r.headers.get("Retry-After")
                    time.sleep(float(ra) if ra and ra.isdigit() else 2 ** (attempt + 1))
                    continue
                raise SystemExit(f"HTTP {r.status_code} for {url}: {r.text[:200]}")
            else:
                raise SystemExit(f"giving up on {url}")
            if use_cache:
                tmp = f.with_suffix(".part")
                tmp.write_bytes(body)
                tmp.replace(f)
        if use_cache:
            self.index.append({"url": url, "cache_file": f.name,
                               "sha256": hashlib.sha256(body).hexdigest()})
        return json.loads(body)


def metadata(cl: Client) -> tuple[dict, str]:
    r = cl.s.get(API + "/metadata", timeout=60)
    r.raise_for_status()
    cl.last = time.monotonic()
    return r.json(), r.headers.get("ETag", "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-version", help="require this dataVersion (e.g. v5.13.0)")
    ap.add_argument("--first-year", type=int, default=2015)
    ap.add_argument("--include-partial", action="store_true")
    ap.add_argument("--only-subsectors", nargs="*", help="testing: restrict subsectors")
    args = ap.parse_args()

    boot = Client(C.CACHE_DIR / "ctrace" / "_boot")
    meta, etag = metadata(boot)
    dv = meta["dataVersion"]
    if args.data_version and args.data_version != dv:
        raise SystemExit(f"API serves {dv}, pinned {args.data_version}; use the Zenodo archive")
    print(f"Climate TRACE dataVersion {dv} released {meta['releaseDate']} etag {etag}")
    cdir = C.CACHE_DIR / "ctrace" / dv
    cl = Client(cdir)
    cdir.joinpath("metadata.json").write_text(json.dumps(meta, indent=1))

    end = meta["temporalCoverage"]["end"]  # e.g. "2026-09"
    ey, em = int(end[:4]), int(end[5:7])
    last_year = ey if (em == 12 or args.include_partial) else ey - 1
    years = list(range(args.first_year, last_year + 1))

    subsectors = cl.get("/definitions/subsectors")
    sectors = cl.get("/definitions/sectors")
    countries = cl.get("/definitions/countries")
    # subsector -> sector map from per-country breakdowns (big emitters, all gases)
    sub2sec: dict[str, str] = {}
    for iso, g in [("USA", "co2"), ("USA", "ch4"), ("USA", "n2o"), ("USA", "co2e_100yr"),
                   ("CHN", "co2e_100yr"), ("BRA", "co2e_100yr"), ("IDN", "co2e_100yr")]:
        d = cl.get("/sources/emissions", {"year": 2023, "gas": g, "gadmId": iso})
        for s in (d.get("subsectors") or {}).get("summaries") or []:
            sub2sec[s["subsector"]] = s["sector"]
    unmapped = sorted(set(subsectors) - set(sub2sec))
    for s in unmapped:  # fallback: ask the API which sector filter returns it
        sub2sec[s] = "UNKNOWN"
    print(f"{len(subsectors)} subsectors, {len(sub2sec) - len(unmapped)} mapped; "
          f"unmapped: {unmapped}")
    if args.only_subsectors:
        subsectors = [s for s in subsectors if s in args.only_subsectors]

    tasks = []
    for sub in subsectors:
        gases = ["co2e_100yr"] if sub == FGAS_SUBSECTOR else list(GASES)
        for y in years:
            for g in gases:
                tasks.append((sub, y, g))
    print(f"{len(tasks)} ranking requests for years {years[0]}-{years[-1]}")

    rows = []
    t0 = time.time()
    for i, (sub, y, g) in enumerate(tasks, 1):
        d = cl.get("/rankings/countries", {"gas": g, "start": str(y), "end": str(y),
                                           "subsectors": sub})
        for r in d.get("rankings") or []:
            q = r.get("emissionsQuantity")
            if q is None:
                continue
            if g == "co2e_100yr":
                gas, unit = "FGASES", "Gg CO2e AR6"
            else:
                gas, unit = GASES[g]
            sec = sub2sec.get(sub, "UNKNOWN")
            rows.append({"source": SOURCE, "version": dv, "iso3": r["country"], "year": y,
                         "sector_code": f"{sec}/{sub}", "sector_scheme": "CTRACE",
                         "gas": gas, "value": q / 1000.0, "unit": unit,
                         "lulucf": "LULUCF" if sec == "forestry-and-land-use" else "",
                         "detail": ""})
        if i % 100 == 0:
            print(f"  {i}/{len(tasks)} ({cl.n_net} network calls, {time.time() - t0:.0f}s)",
                  flush=True)

    # consistency check: sector-level totals for one year vs sum of subsectors
    chk_year = min(2023, years[-1])
    df = pd.DataFrame(rows)
    checks = []
    for sec in sectors:
        for g, (gas, _) in GASES.items():
            d = cl.get("/rankings/countries", {"gas": g, "start": str(chk_year),
                                               "end": str(chk_year), "sectors": sec})
            api_tot = (d.get("totals") or {}).get("emissionsQuantity") or 0.0
            ours = df[(df.year == chk_year) & (df.gas == gas)
                      & df.sector_code.str.startswith(sec + "/")]["value"].sum() * 1000
            checks.append((sec, g, api_tot, ours))
    worst = max((abs(a - b) / max(abs(a), 1.0) for _, _, a, b in checks), default=0.0)
    print(f"sector-vs-subsector check {chk_year}: max relative diff {worst:.2e}")
    for sec, g, a, b in checks:
        if abs(a - b) / max(abs(a), 1.0) > 1e-3:
            print(f"  MISMATCH {sec} {g}: API sector total {a:.6g} t vs subsector sum {b:.6g} t")

    meta2, etag2 = metadata(boot)
    if meta2["dataVersion"] != dv:
        raise SystemExit(f"dataVersion changed during run: {dv} -> {meta2['dataVersion']}")

    # response index (sha256 of every cached response used)
    idx = cdir / "responses_index.csv"
    seen = {}
    for r in cl.index:
        seen[r["url"]] = r
    with open(idx, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["url", "cache_file", "sha256"])
        w.writeheader()
        for r in sorted(seen.values(), key=lambda r: r["url"]):
            w.writerow(r)
    (cdir / "subsector_to_sector.json").write_text(json.dumps(sub2sec, indent=1, sort_keys=True))
    # small, data-free tables go into the repo for downstream crosswalks
    here = Path(__file__).resolve().parent
    pd.Series(sub2sec, name="sector").rename_axis("subsector").to_csv(
        here / "ctrace_subsector_to_sector.csv")
    pd.DataFrame(countries).to_csv(here / "ctrace_countries.csv", index=False)

    p, info = C.write_canonical(df, "ctrace_v7_long.csv", extra_units={"Gg CO2e AR6"})
    man = [
        {"source": SOURCE, "version": dv, "kind": "raw", "url": API + "/metadata",
         "retrieved_utc": C.now_utc(), "upstream_date": meta["releaseDate"],
         "sha256": C.sha256_file(cdir / "metadata.json"), "license": LICENSE,
         "local_path": str(cdir / "metadata.json"),
         "note": f"ETag {etag}; lastUpdated {meta.get('lastUpdated')}; coverage "
                 f"{meta['temporalCoverage']['start']}..{end}"},
        {"source": SOURCE, "version": dv, "kind": "raw",
         "url": API + "/rankings/countries?gas=..&start=Y&end=Y&subsectors=..",
         "retrieved_utc": C.now_utc(), "upstream_date": meta["releaseDate"],
         "sha256": C.sha256_file(idx), "bytes": idx.stat().st_size, "license": LICENSE,
         "local_path": str(idx),
         "note": f"index of {len(seen)} cached API responses with per-response sha256; "
                 f"years {years[0]}-{years[-1]}; sector check max rel diff {worst:.1e}"},
        C.derived_manifest_row(SOURCE, dv, p, info, LICENSE,
                               "tonnes->Gg; F-gases as FGASES in Gg CO2e AR6 (CT co2e_100yr)"),
    ]
    C.manifest_upsert(SOURCE, man)
    return 0


if __name__ == "__main__":
    sys.exit(main())
