# SPDX-License-Identifier: Apache-2.0
"""Shared helpers for the independent-estimate ingesters.

Every fetch script:
  * downloads raw files into DATA_DIR/raw/<source>/ (never into the repo),
  * verifies them against PINS.json (sha256) when a pin exists, otherwise pins
    them on first download (use --repin to accept a changed upstream file),
  * writes canonical long CSVs into DATA_DIR/out/,
  * upserts its rows into ingest/independent/MANIFEST.csv.

Canonical columns (shared with ingest/crt):
  source, version, iso3, year, sector_code, sector_scheme, gas, value, unit,
  lulucf ("LULUCF" or ""), detail (free text: fossil/bio split, model name, ...)
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
DATA_DIR = Path("/tmp/ghg-data/indep")
RAW_DIR = DATA_DIR / "raw"
OUT_DIR = DATA_DIR / "out"
CACHE_DIR = DATA_DIR / "cache"
MANIFEST = HERE / "MANIFEST.csv"
PINS = HERE / "PINS.json"

CANON_COLS = ["source", "version", "iso3", "year", "sector_code", "sector_scheme",
              "gas", "value", "unit", "lulucf", "detail"]
GASES = {"CO2", "CH4", "N2O", "HFCs", "PFCs", "SF6", "NF3", "FGASES", "CO2e_AR5"}
MANIFEST_COLS = ["source", "version", "kind", "url", "retrieved_utc", "upstream_date",
                 "sha256", "bytes", "license", "local_path", "note"]

# Non-country pseudo-codes used across all independent sources (GCB convention).
INTL_AVIATION = "XIA"
INTL_SHIPPING = "XIS"
WORLD = "WLD"

UA = {"User-Agent": "ghg-audit-ingest/0.1 (research; python-requests)"}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_pins() -> dict:
    return json.loads(PINS.read_text()) if PINS.exists() else {}


def save_pins(pins: dict) -> None:
    PINS.write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")


def download(url: str, dest: Path, pin_key: str, repin: bool = False,
             md5: str | None = None, force: bool = False) -> dict:
    """Download url to dest (cached), verify md5 (if given) and sha256 pin.

    Returns a dict with sha256, bytes, upstream_date (Last-Modified if any).
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    pins = load_pins()
    pin = pins.get(pin_key)
    upstream_date = ""
    if force or not dest.exists() or (pin and sha256_file(dest) != pin["sha256"]):
        tmp = dest.with_suffix(dest.suffix + ".part")
        with requests.get(url, headers=UA, stream=True, timeout=120) as r:
            r.raise_for_status()
            upstream_date = r.headers.get("Last-Modified", "")
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        tmp.replace(dest)
        time.sleep(0.5)
    elif pin:
        upstream_date = pin.get("upstream_date", "")
    if md5 and md5_file(dest) != md5:
        raise SystemExit(f"MD5 mismatch for {dest} (expected {md5})")
    sha = sha256_file(dest)
    if pin and pin["sha256"] != sha and not repin:
        raise SystemExit(f"sha256 of {url} changed: pinned {pin['sha256']} got {sha}. "
                         "Upstream file changed; re-run with --repin after review.")
    if not pin or repin:
        pins[pin_key] = {"url": url, "sha256": sha, "bytes": dest.stat().st_size,
                         "upstream_date": upstream_date, "pinned_utc": now_utc()}
        save_pins(pins)
    return {"sha256": sha, "bytes": dest.stat().st_size,
            "upstream_date": upstream_date or (pin or {}).get("upstream_date", "")}


def manifest_upsert(source: str, rows: list[dict]) -> None:
    """Replace all MANIFEST rows of `source` with `rows`."""
    old = []
    if MANIFEST.exists():
        with open(MANIFEST, newline="") as f:
            old = [r for r in csv.DictReader(f) if r["source"] != source]
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_COLS)
        w.writeheader()
        for r in old + rows:
            w.writerow({k: r.get(k, "") for k in MANIFEST_COLS})


def write_canonical(df: pd.DataFrame, name: str,
                    extra_units: set | None = None) -> tuple[Path, dict]:
    """Validate and write a canonical long CSV to OUT_DIR/name."""
    for c in CANON_COLS:
        if c not in df.columns:
            df[c] = ""
    df = df[CANON_COLS].copy()
    df["year"] = df["year"].astype(int)
    df["value"] = pd.to_numeric(df["value"], errors="raise")
    df = df[df["value"].notna()]
    bad = set(df["gas"].unique()) - GASES
    if bad:
        raise SystemExit(f"{name}: non-canonical gas labels {bad}")
    bad_u = set(df["unit"].unique()) - {"Gg", "Gg CO2e AR5"} - (extra_units or set())
    if bad_u:
        raise SystemExit(f"{name}: non-canonical units {bad_u}")
    key = ["source", "iso3", "year", "sector_code", "sector_scheme", "gas", "unit", "detail"]
    dup = df.duplicated(key, keep=False)
    if dup.any():
        print(df[dup].sort_values(key).head(20).to_string(), file=sys.stderr)
        raise SystemExit(f"{name}: duplicate keys")
    df = df.sort_values(["iso3", "year", "gas", "sector_code", "detail"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p = OUT_DIR / name
    df.to_csv(p, index=False, float_format="%.8g")
    info = {"rows": len(df), "sha256": sha256_file(p), "bytes": p.stat().st_size}
    print(f"wrote {p}: {len(df)} rows")
    return p, info


def derived_manifest_row(source: str, version: str, path: Path, info: dict,
                         license_: str, note: str = "") -> dict:
    return {"source": source, "version": version, "kind": "derived", "url": "",
            "retrieved_utc": now_utc(), "sha256": info["sha256"], "bytes": info["bytes"],
            "license": license_, "local_path": str(path), "note": note}
